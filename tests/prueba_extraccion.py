
import pymupdf

from contextlib import closing

from src.database import (
    BASE_DIR,
    obtener_conexion
)


# OBTENER DOCUMENTOS DESCARGADOS

def obtener_documentos_descargados():

    with closing(obtener_conexion()) as conexion:

        documentos = conexion.execute("""
            SELECT id, titulo, ruta_local
            FROM documentos
            WHERE estado_descarga = 'descargado'
            ORDER BY id
        """).fetchall()

    return documentos


# ANALIZAR CONTENIDO DE UN PDF

def analizar_pdf(documento):

    ruta = BASE_DIR / documento["ruta_local"]

    print("\n" + "=" * 60)
    print(f"ID: {documento['id']}")
    print(f"DOCUMENTO: {documento['titulo']}")
    print("=" * 60)

    if not ruta.is_file():

        print("Error: el archivo no existe.")

        return "error"

    try:

        with pymupdf.open(ruta) as pdf:

            total_paginas = pdf.page_count

            paginas_con_texto = 0
            paginas_sin_texto = 0
            total_caracteres = 0

            muestra = ""

            print(f"Total de paginas: {total_paginas}")

            # Recorrer cada pagina del documento
            for numero, pagina in enumerate(pdf, start=1):

                texto = pagina.get_text("text").strip()

                cantidad = len(texto)

                total_caracteres += cantidad

                if texto:

                    paginas_con_texto += 1

                    if not muestra:

                        muestra = texto[:500]

                else:

                    paginas_sin_texto += 1

                print(
                    f"Pagina {numero}: "
                    f"{cantidad} caracteres"
                )

            print("\nRESULTADOS DEL DOCUMENTO")
            print("-" * 40)

            print(f"Paginas con texto: {paginas_con_texto}")
            print(f"Paginas sin texto: {paginas_sin_texto}")
            print(f"Total de caracteres: {total_caracteres}")

            if total_caracteres > 0:

                print("\nMUESTRA DEL TEXTO EXTRAIDO:")
                print("-" * 40)
                print(muestra)

                return "con_texto"

            else:

                print(
                    "\nAviso: no se encontro texto "
                    "extraible en el documento."
                )

                return "sin_texto"

    except (RuntimeError, OSError, ValueError) as error:

        print(f"Error al procesar el PDF: {error}")

        return "error"

# EJECUTAR PRUEBAS

def main():

    documentos = obtener_documentos_descargados()

    resultados = {
        "con_texto": 0,
        "sin_texto": 0,
        "error": 0
    }

    print("=" * 60)
    print("PRUEBA DE EXTRACCION DE TEXTO")
    print("=" * 60)

    print(f"Documentos disponibles: {len(documentos)}")

    for documento in documentos:

        resultado = analizar_pdf(documento)

        resultados[resultado] += 1

    print("\n" + "=" * 60)
    print("RESUMEN GENERAL DE EXTRACCION")
    print("=" * 60)

    print(f"Documentos analizados: {len(documentos)}")
    print(f"Documentos con texto: {resultados['con_texto']}")
    print(f"Documentos sin texto: {resultados['sin_texto']}")
    print(f"Documentos con error: {resultados['error']}")


if __name__ == "__main__":

    main()
