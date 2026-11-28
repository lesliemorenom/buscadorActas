
import pymupdf
import re
import unicodedata
import sqlite3
import argparse



# CONFIGURACION DE FRAGMENTOS


PALABRAS_POR_FRAGMENTO = 100
PALABRAS_SUPERPOSICION = 20

from pathlib import Path
from contextlib import closing

from src.database import (
    BASE_DIR,
    obtener_conexion,
    inicializar_bd
)

# OBTENER DOCUMENTOS PARA INDEXAR

def obtener_documentos_pendientes(limite=None):

    consulta = """
        SELECT *
        FROM documentos
        WHERE estado_descarga = 'descargado'
        AND estado_indexacion IN (
            'pendiente',
            'error'
        )
        ORDER BY
            CASE
                WHEN estado_indexacion = 'pendiente'
                THEN 0
                ELSE 1
            END,
            id
    """

    parametros = []

    if limite is not None:

        consulta += " LIMIT ?"

        parametros.append(limite)

    with closing(obtener_conexion()) as conexion:

        documentos = conexion.execute(
            consulta,
            parametros
        ).fetchall()

    return documentos


# OBTENER UN DOCUMENTO ESPECIFICO

def obtener_documento_por_id(documento_id):

    with closing(obtener_conexion()) as conexion:

        documento = conexion.execute("""
            SELECT *
            FROM documentos
            WHERE id = ?
        """, (documento_id,)).fetchone()

    return documento


# EXTRAER TEXTO POR PAGINA

def extraer_texto_pdf(ruta):

    ruta = Path(ruta)

    if not ruta.is_file():

        raise FileNotFoundError(
            f"No se encontro el archivo: {ruta}"
        )

    paginas = []

    with pymupdf.open(ruta) as pdf:

        if not pdf.is_pdf:

            raise ValueError(
                "El archivo no es un PDF valido."
            )

        if pdf.needs_pass:

            raise ValueError(
                "El documento requiere una contrasena."
            )

        for numero, pagina in enumerate(pdf, start=1):

            texto = pagina.get_text("text").strip()

            paginas.append({
                "numero_pagina": numero,
                "texto_original": texto
            })

    return paginas


# NORMALIZAR TEXTO

def normalizar_texto(texto):

    # Convertir a minusculas
    texto = texto.lower()

    # Separar letras y marcas diacriticas
    texto = unicodedata.normalize("NFD", texto)

    # Eliminar acentos, conservando la letra ñ
    caracteres = []

    for caracter in texto:

        if unicodedata.category(caracter) == "Mn":

            if (
                caracter == "\u0303"
                and caracteres
                and caracteres[-1] == "n"
            ):

                caracteres.append(caracter)

        else:

            caracteres.append(caracter)

    texto = "".join(caracteres)

    # Recomponer los caracteres Unicode
    texto = unicodedata.normalize("NFC", texto)

    # Sustituir signos de puntuacion por espacios
    texto = re.sub(r"[^a-z0-9ñ\s]", " ", texto)

    # Eliminar espacios y saltos de linea repetidos
    texto = re.sub(r"\s+", " ", texto)

    # Eliminar espacios al inicio y al final
    texto = texto.strip()

    return texto


# GENERAR FRAGMENTOS DE TEXTO

def generar_fragmentos(
    texto,
    numero_pagina,
    tamano=PALABRAS_POR_FRAGMENTO,
    superposicion=PALABRAS_SUPERPOSICION
):

    # Validar los parametros
    if tamano <= 0:

        raise ValueError(
            "El tamano debe ser mayor a cero."
        )

    if superposicion < 0 or superposicion >= tamano:

        raise ValueError(
            "La superposicion debe ser menor al tamano "
            "y no puede ser negativa."
        )

    # Identificar las palabras y sus posiciones
    palabras = list(re.finditer(r"\S+", texto))

    if not palabras:

        return []

    fragmentos = []

    inicio = 0

    numero_fragmento = 1

    avance = tamano - superposicion

    while inicio < len(palabras):

        fin = min(
            inicio + tamano,
            len(palabras)
        )

        # Obtener las posiciones en el texto original
        posicion_inicio = palabras[inicio].start()

        posicion_fin = palabras[fin - 1].end()

        # Conservar el contenido original
        texto_original = texto[
            posicion_inicio:posicion_fin
        ]

        # Generar la version normalizada
        texto_normalizado = normalizar_texto(
            texto_original
        )

        if texto_normalizado:

            fragmentos.append({
                "numero_pagina": numero_pagina,
                "numero_fragmento": numero_fragmento,
                "texto_original": texto_original,
                "texto_normalizado": texto_normalizado
            })

            numero_fragmento += 1

        # Terminar al alcanzar la ultima palabra
        if fin == len(palabras):

            break

        inicio += avance

    return fragmentos


# GUARDAR FRAGMENTOS EN SQLITE

def guardar_fragmentos(documento_id, fragmentos):

    with closing(obtener_conexion()) as conexion:

        with conexion:

            # Eliminar fragmentos anteriores del documento
            conexion.execute("""
                DELETE FROM fragmentos
                WHERE documento_id = ?
            """, (documento_id,))

            # Insertar los nuevos fragmentos
            conexion.executemany("""
                INSERT INTO fragmentos (
                    documento_id,
                    numero_pagina,
                    numero_fragmento,
                    texto_original,
                    texto_normalizado
                )
                VALUES (?, ?, ?, ?, ?)
            """, [
                (
                    documento_id,
                    fragmento["numero_pagina"],
                    fragmento["numero_fragmento"],
                    fragmento["texto_original"],
                    fragmento["texto_normalizado"]
                )
                for fragmento in fragmentos
            ])

            # Determinar el estado de indexacion
            if fragmentos:

                estado = "indexado"
                mensaje_error = None

            else:

                estado = "sin_texto"
                mensaje_error = (
                    "No se encontro texto extraible "
                    "para indexar."
                )

            # Actualizar el documento
            conexion.execute("""
                UPDATE documentos
                SET estado_indexacion = ?,
                    fecha_indexacion = CURRENT_TIMESTAMP,
                    mensaje_error = ?
                WHERE id = ?
            """, (
                estado,
                mensaje_error,
                documento_id
            ))

    return estado


# REGISTRAR ERRORES DE INDEXACION

def registrar_error_indexacion(documento_id, error):

    with closing(obtener_conexion()) as conexion:

        with conexion:

            conexion.execute("""
                UPDATE documentos
                SET estado_indexacion = 'error',
                    fecha_indexacion = NULL,
                    mensaje_error = ?
                WHERE id = ?
            """, (
                str(error),
                documento_id
            ))

# INDEXAR UN DOCUMENTO

def indexar_documento(documento):

    documento_id = documento["id"]

    titulo = documento["titulo"]

    print("\n" + "-" * 60)
    print(f"ID: {documento_id}")
    print(f"Documento: {titulo}")

    try:

        if not documento["ruta_local"]:

            raise ValueError(
                "El documento no tiene una ruta local."
            )

        ruta = BASE_DIR / documento["ruta_local"]

        # Extraer el texto de todas las paginas
        paginas = extraer_texto_pdf(ruta)

        fragmentos_documento = []

        print(f"Paginas: {len(paginas)}")

        # Generar los fragmentos
        for pagina in paginas:

            fragmentos = generar_fragmentos(
                pagina["texto_original"],
                pagina["numero_pagina"]
            )

            fragmentos_documento.extend(
                fragmentos
            )

            print(
                f"Pagina {pagina['numero_pagina']}: "
                f"{len(fragmentos)} fragmentos"
            )

        # Guardar los fragmentos en SQLite
        estado = guardar_fragmentos(
            documento_id,
            fragmentos_documento
        )

        cantidad = len(fragmentos_documento)

        if estado == "indexado":

            print("Estado: indexado correctamente")

            print(
                f"Fragmentos almacenados: {cantidad}"
            )

        else:

            print(
                "Aviso: documento sin texto indexable."
            )

        return estado, cantidad

    except (
        RuntimeError,
        OSError,
        ValueError,
        sqlite3.Error
    ) as error:

        print(f"Error de indexacion: {error}")

        try:

            registrar_error_indexacion(
                documento_id,
                error
            )

        except sqlite3.Error as error_bd:

            print(
                "No fue posible registrar el error "
                f"en SQLite: {error_bd}"
            )

        return "error", 0


# MOSTRAR ESTADO GENERAL DEL INDICE

def mostrar_estado_indexacion():

    with closing(obtener_conexion()) as conexion:

        total_documentos = conexion.execute("""
            SELECT COUNT(*)
            FROM documentos
        """).fetchone()[0]

        estados = conexion.execute("""
            SELECT estado_indexacion,
                   COUNT(*) AS cantidad
            FROM documentos
            GROUP BY estado_indexacion
        """).fetchall()

        total_fragmentos = conexion.execute("""
            SELECT COUNT(*)
            FROM fragmentos
        """).fetchone()[0]

        fragmentos_indexados = conexion.execute("""
            SELECT COUNT(*)
            FROM fragmentos f
            INNER JOIN documentos d
                ON f.documento_id = d.id
            WHERE d.estado_indexacion = 'indexado'
            AND d.estado_descarga = 'descargado'
        """).fetchone()[0]

        descargados_pendientes = conexion.execute("""
            SELECT COUNT(*)
            FROM documentos
            WHERE estado_descarga = 'descargado'
            AND estado_indexacion IN (
                'pendiente',
                'error'
            )
        """).fetchone()[0]

    cantidades = {
        fila["estado_indexacion"]: fila["cantidad"]
        for fila in estados
    }

    print("\n" + "=" * 60)
    print("ESTADO GENERAL DEL INDICE")
    print("=" * 60)

    print(f"Documentos registrados: {total_documentos}")

    print(
        f"Documentos indexados: "
        f"{cantidades.get('indexado', 0)}"
    )

    print(
        f"Documentos pendientes: "
        f"{cantidades.get('pendiente', 0)}"
    )

    print(
        f"Documentos sin texto: "
        f"{cantidades.get('sin_texto', 0)}"
    )

    print(
        f"Documentos con error: "
        f"{cantidades.get('error', 0)}"
    )

    print(
        f"Descargados pendientes de procesar: "
        f"{descargados_pendientes}"
    )

    print(
        f"Total de fragmentos almacenados: "
        f"{total_fragmentos}"
    )

    print(
        f"Fragmentos disponibles para busqueda: "
        f"{fragmentos_indexados}"
    )


# PROCESO PRINCIPAL DE INDEXACION

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Indexador de documentos PDF "
            "del buscador de actas"
        )
    )

    opciones = parser.add_mutually_exclusive_group()

    opciones.add_argument(
        "--limite",
        type=int,
        help="Cantidad maxima de documentos a indexar"
    )

    opciones.add_argument(
        "--reindexar",
        type=int,
        metavar="ID",
        help="Volver a indexar un documento por su ID"
    )

    opciones.add_argument(
        "--estado",
        action="store_true",
        help="Mostrar el estado general del indice"
    )

    args = parser.parse_args()

    if args.limite is not None and args.limite <= 0:

        parser.error(
            "El limite debe ser mayor a cero."
        )

    if args.reindexar is not None and args.reindexar <= 0:

        parser.error(
            "El ID debe ser mayor a cero."
        )

    inicializar_bd()

    # Consultar el estado sin indexar
    if args.estado:

        mostrar_estado_indexacion()

        return

    # Reindexar un documento especifico
    if args.reindexar is not None:

        documento = obtener_documento_por_id(
            args.reindexar
        )

        if documento is None:

            print(
                "Error: no existe un documento "
                "con ese ID."
            )

            return

        if documento["estado_descarga"] != "descargado":

            print(
                "Error: el documento no se encuentra "
                "descargado."
            )

            return

        print("\nREINDEXACION MANUAL")

        documentos = [documento]

    else:

        # Indexacion incremental
        documentos = obtener_documentos_pendientes(
            args.limite
        )

    print("\n" + "=" * 60)
    print("MODULO DE INDEXACION")
    print("=" * 60)

    print(
        f"Documentos seleccionados para indexar: "
        f"{len(documentos)}"
    )

    if not documentos:

        print("No hay documentos pendientes.")

        return

    resultados = {
        "indexado": 0,
        "sin_texto": 0,
        "error": 0
    }

    total_fragmentos = 0

    for documento in documentos:

        estado, cantidad = indexar_documento(
            documento
        )

        resultados[estado] += 1

        total_fragmentos += cantidad

    print("\n" + "=" * 60)
    print("RESUMEN GENERAL DE INDEXACION")
    print("=" * 60)

    print(
        f"Documentos procesados: "
        f"{len(documentos)}"
    )

    print(
        f"Documentos indexados: "
        f"{resultados['indexado']}"
    )

    print(
        f"Documentos sin texto: "
        f"{resultados['sin_texto']}"
    )

    print(
        f"Documentos con error: "
        f"{resultados['error']}"
    )

    print(
        f"Total de fragmentos almacenados "
        f"en esta ejecucion: {total_fragmentos}"
    )


# EJECUCION PRINCIPAL

if __name__ == "__main__":

    main()
