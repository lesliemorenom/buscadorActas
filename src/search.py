
import Levenshtein
import re
import argparse

from contextlib import closing

from src.database import (
    obtener_conexion,
    inicializar_bd
)

from src.indexer import normalizar_texto

# CONFIGURACION DEL MOTOR DE BUSQUEDA

SIMILITUD_MINIMA = 80.0

MAXIMO_RESULTADOS = 20

MAXIMO_CARACTERES_CONSULTA = 200


# PREPARAR CONSULTA DE BUSQUEDA

def preparar_consulta(consulta):

    if not isinstance(consulta, str):

        return ""

    consulta = consulta.strip()

    if not consulta:

        return ""

    if len(consulta) > MAXIMO_CARACTERES_CONSULTA:

        raise ValueError(
            "La consulta supera el limite "
            "de caracteres permitido."
        )

    return normalizar_texto(consulta)

# CONTAR COINCIDENCIAS EXACTAS

def contar_coincidencias_exactas(
    consulta_normalizada,
    texto_normalizado
):

    if not consulta_normalizada:
        return 0

    if not texto_normalizado:
        return 0

    patron = (
        r"\b"
        + re.escape(consulta_normalizada)
        + r"\b"
    )

    coincidencias = re.findall(
        patron,
        texto_normalizado
    )

    return len(coincidencias)


# CALCULAR SIMILITUD CON LEVENSHTEIN

def calcular_similitud(texto1, texto2):

    if not texto1 or not texto2:

        return 0.0

    similitud = Levenshtein.ratio(
        texto1,
        texto2
    ) * 100

    return similitud

# ENCONTRAR LA MEJOR COINCIDENCIA

def encontrar_mejor_coincidencia(
    consulta_normalizada,
    texto_normalizado
):

    mejor_resultado = {
        "texto_coincidente": "",
        "similitud": 0.0,
        "distancia": None,
        "coincidencias": 0
    }

    if not consulta_normalizada:
        return mejor_resultado

    if not texto_normalizado:
        return mejor_resultado

    palabras_consulta = (
        consulta_normalizada.split()
    )

    palabras_texto = (
        texto_normalizado.split()
    )

    cantidad_palabras = len(
        palabras_consulta
    )

    if len(palabras_texto) < cantidad_palabras:

        return mejor_resultado

    total_ventanas = (
        len(palabras_texto)
        - cantidad_palabras
        + 1
    )

    for inicio in range(total_ventanas):

        fin = inicio + cantidad_palabras

        texto_candidato = " ".join(
            palabras_texto[inicio:fin]
        )

        similitud = calcular_similitud(
            consulta_normalizada,
            texto_candidato
        )

        if similitud <= 0:

            continue

        if similitud > mejor_resultado["similitud"]:

            mejor_resultado = {
                "texto_coincidente": texto_candidato,
                "similitud": similitud,
                "distancia": Levenshtein.distance(
                    consulta_normalizada,
                    texto_candidato
                ),
                "coincidencias": 1
            }

        elif similitud == mejor_resultado["similitud"]:

            mejor_resultado["coincidencias"] += 1

    return mejor_resultado


# OBTENER FRAGMENTOS INDEXADOS

def obtener_fragmentos_indexados():

    with closing(obtener_conexion()) as conexion:

        fragmentos = conexion.execute("""
            SELECT
                f.id AS fragmento_id,
                f.documento_id,
                f.numero_pagina,
                f.numero_fragmento,
                f.texto_original,
                f.texto_normalizado,
                d.titulo,
                d.url_original,
                d.ruta_local

            FROM fragmentos f

            INNER JOIN documentos d
                ON f.documento_id = d.id

            WHERE d.estado_indexacion = 'indexado'

            AND d.estado_descarga = 'descargado'

            ORDER BY
                d.id,
                f.numero_pagina,
                f.numero_fragmento
        """).fetchall()

    return fragmentos


# BUSQUEDA EXACTA DE DOCUMENTOS

def buscar_exacto(consulta):

    consulta_normalizada = preparar_consulta(
        consulta
    )

    if not consulta_normalizada:

        return []

    fragmentos = obtener_fragmentos_indexados()

    resultados = []

    for fragmento in fragmentos:

        coincidencias = contar_coincidencias_exactas(
            consulta_normalizada,
            fragmento["texto_normalizado"]
        )

        if coincidencias == 0:

            continue

        resultado = {
            "documento_id": fragmento["documento_id"],
            "fragmento_id": fragmento["fragmento_id"],
            "titulo": fragmento["titulo"],
            "numero_pagina": fragmento["numero_pagina"],
            "numero_fragmento": fragmento["numero_fragmento"],
            "texto_original": fragmento["texto_original"],
            "texto_normalizado": fragmento["texto_normalizado"],
            "url_original": fragmento["url_original"],
            "ruta_local": fragmento["ruta_local"],
            "tipo_coincidencia": "exacta",
            "similitud": 100.0,
            "distancia": 0,
            "texto_coincidente": consulta_normalizada,
            "coincidencias": coincidencias
        }

        resultados.append(resultado)

    return resultados


# BUSQUEDA APROXIMADA CON LEVENSHTEIN

def buscar_aproximado(
    consulta,
    similitud_minima=SIMILITUD_MINIMA
):

    if not 0 <= similitud_minima <= 100:

        raise ValueError(
            "La similitud minima debe estar "
            "entre 0 y 100."
        )

    consulta_normalizada = preparar_consulta(
        consulta
    )

    if not consulta_normalizada:

        return []

    fragmentos = obtener_fragmentos_indexados()

    resultados = []

    for fragmento in fragmentos:

        coincidencia = encontrar_mejor_coincidencia(
            consulta_normalizada,
            fragmento["texto_normalizado"]
        )

        similitud = coincidencia["similitud"]

        if not coincidencia["texto_coincidente"]:

            continue

        if similitud < similitud_minima:

            continue

        if similitud == 100.0:

            tipo = "exacta"

        else:

            tipo = "aproximada"

        resultado = {
            "documento_id": fragmento["documento_id"],
            "fragmento_id": fragmento["fragmento_id"],
            "titulo": fragmento["titulo"],
            "numero_pagina": fragmento["numero_pagina"],
            "numero_fragmento": fragmento["numero_fragmento"],
            "texto_original": fragmento["texto_original"],
            "texto_normalizado": fragmento["texto_normalizado"],
            "url_original": fragmento["url_original"],
            "ruta_local": fragmento["ruta_local"],
            "tipo_coincidencia": tipo,
            "similitud": similitud,
            "distancia": coincidencia["distancia"],
            "texto_coincidente": coincidencia["texto_coincidente"],
            "coincidencias": coincidencia["coincidencias"]
        }

        resultados.append(resultado)

    return resultados


# ORDENAR RESULTADOS POR RELEVANCIA

def ordenar_resultados(resultados):

    return sorted(
        resultados,
        key=lambda resultado: (
            -resultado["similitud"],
            resultado["distancia"],
            -resultado["coincidencias"],
            resultado["documento_id"],
            resultado["numero_pagina"],
            resultado["numero_fragmento"]
        )
    )


# AGRUPAR RESULTADOS POR DOCUMENTO

def agrupar_resultados_por_documento(resultados):

    resultados_ordenados = ordenar_resultados(
        resultados
    )

    documentos = {}

    for resultado in resultados_ordenados:

        documento_id = resultado["documento_id"]

        if documento_id not in documentos:

            documentos[documento_id] = {
                **resultado,
                "fragmentos_coincidentes": 0,
                "paginas_coincidentes": set()
            }

        documentos[documento_id][
            "fragmentos_coincidentes"
        ] += 1

        documentos[documento_id][
            "paginas_coincidentes"
        ].add(
            resultado["numero_pagina"]
        )

    resultados_agrupados = []

    for documento in documentos.values():

        documento["paginas_coincidentes"] = sorted(
            documento["paginas_coincidentes"]
        )

        resultados_agrupados.append(documento)

    return resultados_agrupados


# GENERAR CONTEXTO DE LA COINCIDENCIA

def generar_contexto(
    texto_original,
    texto_coincidente,
    palabras_alrededor=25
):

    palabras = texto_original.split()

    if not palabras:
        return ""

    objetivo = normalizar_texto(
        texto_coincidente
    ).split()

    if not objetivo:
        return " ".join(palabras[:50])

    palabras_normalizadas = []
    posiciones_originales = []

    for posicion, palabra in enumerate(palabras):

        partes = normalizar_texto(palabra).split()

        for parte in partes:
            palabras_normalizadas.append(parte)
            posiciones_originales.append(posicion)

    cantidad = len(objetivo)

    for inicio in range(
        len(palabras_normalizadas) - cantidad + 1
    ):

        candidato = palabras_normalizadas[
            inicio:inicio + cantidad
        ]

        if candidato == objetivo:

            inicio_original = posiciones_originales[
                inicio
            ]

            fin_original = posiciones_originales[
                inicio + cantidad - 1
            ] + 1

            desde = max(
                0,
                inicio_original - palabras_alrededor
            )

            hasta = min(
                len(palabras),
                fin_original + palabras_alrededor
            )

            contexto = " ".join(
                palabras[desde:hasta]
            )

            if desde > 0:
                contexto = "... " + contexto

            if hasta < len(palabras):
                contexto += " ..."

            return contexto

    return " ".join(palabras)


# MOTOR GENERAL DE BUSQUEDA

def buscar(
    consulta,
    modo="exacta",
    similitud_minima=SIMILITUD_MINIMA,
    limite=MAXIMO_RESULTADOS
):

    if modo not in ("exacta", "aproximada"):
        raise ValueError(
            "El modo de busqueda no es valido."
        )

    if not 0 <= similitud_minima <= 100:
        raise ValueError(
            "La similitud minima debe estar entre 0 y 100."
        )

    if not isinstance(limite, int) or limite <= 0:
        raise ValueError(
            "El limite debe ser un entero mayor a cero."
        )

    consulta_normalizada = preparar_consulta(consulta)

    if modo == "exacta":
        resultados = buscar_exacto(consulta)

    else:
        resultados = buscar_aproximado(
            consulta,
            similitud_minima
        )

    resultados_agrupados = (
        agrupar_resultados_por_documento(resultados)
    )

    resultados_visibles = resultados_agrupados[:limite]

    for resultado in resultados_visibles:

        resultado["contexto"] = generar_contexto(
            resultado["texto_original"],
            resultado["texto_coincidente"]
        )

        resultado["url_pagina"] = (
            resultado["url_original"].split("#", 1)[0]
            + f"#page={resultado['numero_pagina']}"
        )

    return {
        "consulta_original": consulta,
        "consulta_normalizada": consulta_normalizada,
        "modo": modo,
        "similitud_minima": similitud_minima,
        "total_fragmentos": len(resultados),
        "total_documentos": len(resultados_agrupados),
        "resultados_mostrados": len(resultados_visibles),
        "resultados": resultados_visibles
    }



# MOSTRAR RESULTADOS EN TERMINAL

def mostrar_resultados(respuesta):

    resultados = respuesta["resultados"]

    if not resultados:

        print("\nNo se encontraron coincidencias.")

        return

    print("\n" + "=" * 60)
    print("RESULTADOS DE BUSQUEDA")
    print("=" * 60)

    print(
        f"Documentos encontrados: "
        f"{respuesta['total_documentos']}"
    )

    print(
        f"Fragmentos encontrados: "
        f"{respuesta['total_fragmentos']}"
    )

    print(
        f"Documentos mostrados: "
        f"{respuesta['resultados_mostrados']}"
    )

    for numero, resultado in enumerate(
        resultados,
        start=1
    ):

        print("\n" + "-" * 60)

        print(f"Resultado {numero}")

        print(
            f"Documento: "
            f"{resultado['titulo']}"
        )

        print(
            f"Tipo de coincidencia: "
            f"{resultado['tipo_coincidencia']}"
        )

        print(
            f"Similitud: "
            f"{resultado['similitud']:.2f}%"
        )

        print(
            f"Distancia de Levenshtein: "
            f"{resultado['distancia']}"
        )

        print(
            f"Texto coincidente: "
            f"{resultado['texto_coincidente']}"
        )

        print(
            f"Pagina de la mejor coincidencia: "
            f"{resultado['numero_pagina']}"
        )

        print(
            f"Fragmento de la mejor coincidencia: "
            f"{resultado['numero_fragmento']}"
        )

        print(
            f"Fragmentos coincidentes: "
            f"{resultado['fragmentos_coincidentes']}"
        )

        paginas = ", ".join(
            str(pagina)
            for pagina in resultado[
                "paginas_coincidentes"
            ]
        )

        print(
            f"Paginas coincidentes: {paginas}"
        )

        print("\nCONTEXTO:")
        print(resultado["contexto"])

        print("\nDOCUMENTO ORIGINAL:")
        print(resultado["url_original"])

        print("\nIR A LA PAGINA:")
        print(resultado["url_pagina"])


# PROCESO PRINCIPAL DE BUSQUEDA

def main():

    parser = argparse.ArgumentParser(
        description="Motor de busqueda de actas"
    )

    parser.add_argument(
        "consulta",
        nargs="?",
        help="Palabra o frase que se desea buscar"
    )

    parser.add_argument(
        "--modo",
        choices=["exacta", "aproximada"],
        default="exacta",
        help="Tipo de busqueda que se desea realizar"
    )

    parser.add_argument(
        "--similitud",
        type=float,
        default=SIMILITUD_MINIMA,
        help="Porcentaje minimo de similitud"
    )

    parser.add_argument(
        "--limite",
        type=int,
        default=MAXIMO_RESULTADOS,
        help="Cantidad maxima de documentos mostrados"
    )

    args = parser.parse_args()

    if not 0 <= args.similitud <= 100:

        parser.error(
            "La similitud debe estar entre 0 y 100."
        )

    if args.limite <= 0:

        parser.error(
            "El limite debe ser mayor a cero."
        )

    inicializar_bd()

    print("\n" + "=" * 60)
    print("MOTOR DE BUSQUEDA DE ACTAS")
    print("=" * 60)

    print(
        f"Modo de busqueda: {args.modo}"
    )

    if args.modo == "aproximada":

        print(
            f"Similitud minima: "
            f"{args.similitud}%"
        )

    if args.consulta is None:

        consulta = input(
            "\nEscribe una palabra o frase: "
        )

    else:

        consulta = args.consulta

    try:

        consulta_normalizada = preparar_consulta(
            consulta
        )

        if not consulta_normalizada:

            print(
                "\nAviso: debes ingresar "
                "una consulta valida."
            )

            return

        print(
            f"\nConsulta original: "
            f"{consulta}"
        )

        print(
            f"Consulta normalizada: "
            f"{consulta_normalizada}"
        )

        respuesta = buscar(
            consulta,
            modo=args.modo,
            similitud_minima=args.similitud,
            limite=args.limite
        )

        mostrar_resultados(respuesta)

    except ValueError as error:

        print(f"\nError: {error}")


# EJECUCION PRINCIPAL

if __name__ == "__main__":

    main()
