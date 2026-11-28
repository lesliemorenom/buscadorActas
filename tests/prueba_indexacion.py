
import pymupdf
import tempfile

from pathlib import Path
from contextlib import closing
from unittest.mock import patch

from src import database
from src import indexer


# CREAR DOCUMENTOS PDF DE PRUEBA

def crear_pdf(ruta, texto=None):

    with pymupdf.open() as pdf:

        pagina = pdf.new_page()

        if texto:

            pagina.insert_text(
                (72, 72),
                texto,
                fontsize=12
            )

        pdf.save(str(ruta))


# REGISTRAR DOCUMENTOS DE PRUEBA

def registrar_documento_prueba(nombre):

    with closing(database.obtener_conexion()) as conexion:

        with conexion:

            cursor = conexion.execute("""
                INSERT INTO documentos (
                    url_id,
                    url_original,
                    titulo,
                    nombre_archivo,
                    ruta_local,
                    estado_descarga
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                1,
                f"https://example.com/{nombre}",
                nombre,
                nombre,
                f"data/pdfs/{nombre}",
                "descargado"
            ))

            documento_id = cursor.lastrowid

    return documento_id


# CONSULTAR RESULTADOS DE INDEXACION

def consultar_resultado(documento_id):

    with closing(database.obtener_conexion()) as conexion:

        documento = conexion.execute("""
            SELECT estado_indexacion,
                   mensaje_error
            FROM documentos
            WHERE id = ?
        """, (documento_id,)).fetchone()

        cantidad = conexion.execute("""
            SELECT COUNT(*)
            FROM fragmentos
            WHERE documento_id = ?
        """, (documento_id,)).fetchone()[0]

    return (
        documento["estado_indexacion"],
        cantidad,
        documento["mensaje_error"]
    )

# EJECUTAR UNA PRUEBA

def ejecutar_prueba(documento_id, estado_esperado):

    documento = indexer.obtener_documento_por_id(
        documento_id
    )

    indexer.indexar_documento(documento)

    estado, cantidad, error = consultar_resultado(
        documento_id
    )

    assert estado == estado_esperado, (
        f"Se esperaba {estado_esperado}, "
        f"pero se obtuvo {estado}"
    )

    if estado_esperado == "indexado":

        assert cantidad > 0

    else:

        assert cantidad == 0

    if estado_esperado == "error":

        assert error, "No se registro el mensaje de error"

    print(f"Estado esperado: {estado_esperado}")
    print(f"Estado obtenido: {estado}")
    print(f"Fragmentos almacenados: {cantidad}")
    print("PRUEBA SUPERADA")

    return cantidad

# PROCESO PRINCIPAL DE PRUEBAS

def main():

    print("=" * 60)
    print("PRUEBAS DE INDEXACION Y MANEJO DE ERRORES")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as carpeta:

        base = Path(carpeta)
        datos = base / "data"
        pdfs = datos / "pdfs"
        bd = datos / "actas.db"

        # Utilizar una base de datos temporal.
        # No modificar la base de datos real.

        with patch.multiple(
            database,
            BASE_DIR=base,
            DATA_DIR=datos,
            PDF_DIR=pdfs,
            DB_PATH=bd
        ), patch.object(
            indexer,
            "BASE_DIR",
            base
        ):

            database.inicializar_bd()

            with closing(
                database.obtener_conexion()
            ) as conexion:

                with conexion:

                    conexion.execute("""
                        INSERT INTO urls (url)
                        VALUES (?)
                    """, ("https://example.com/",))

            # PRUEBA 1: PDF valido con texto

            print("\nPRUEBA 1: PDF VALIDO")

            crear_pdf(
                pdfs / "valido.pdf",
                "Acta del Consejo de Ingenieria. "
                "Aprobacion de becas y proyectos."
            )

            id_valido = registrar_documento_prueba(
                "valido.pdf"
            )

            fragmentos_iniciales = ejecutar_prueba(
                id_valido,
                "indexado"
            )

            # PRUEBA 2: PDF sin texto

            print("\nPRUEBA 2: PDF SIN TEXTO")

            crear_pdf(pdfs / "sin_texto.pdf")

            id_sin_texto = registrar_documento_prueba(
                "sin_texto.pdf"
            )

            ejecutar_prueba(
                id_sin_texto,
                "sin_texto"
            )

            # PRUEBA 3: PDF danado

            print("\nPRUEBA 3: PDF DANADO")

            (pdfs / "danado.pdf").write_bytes(
                b"Este archivo no es un PDF valido."
            )

            id_danado = registrar_documento_prueba(
                "danado.pdf"
            )

            ejecutar_prueba(
                id_danado,
                "error"
            )

            # PRUEBA 4: PDF inexistente

            print("\nPRUEBA 4: PDF INEXISTENTE")

            id_inexistente = registrar_documento_prueba(
                "inexistente.pdf"
            )

            ejecutar_prueba(
                id_inexistente,
                "error"
            )

            # PRUEBA 5: Recuperacion de un documento

            print("\nPRUEBA 5: RECUPERACION")

            crear_pdf(
                pdfs / "inexistente.pdf",
                "Documento recuperado correctamente."
            )

            ejecutar_prueba(
                id_inexistente,
                "indexado"
            )

            # PRUEBA 6: Reindexacion sin duplicados

            print("\nPRUEBA 6: REINDEXACION")

            fragmentos_finales = ejecutar_prueba(
                id_valido,
                "indexado"
            )

            assert (
                fragmentos_iniciales
                == fragmentos_finales
            ), "Se modifico la cantidad de fragmentos"

            print("\n" + "=" * 60)
            print("TODAS LAS PRUEBAS SUPERADAS")
            print("Pruebas exitosas: 6")
            print("=" * 60)

    print("\nBase de datos temporal eliminada.")
    print("Los documentos reales no fueron modificados.")


if __name__ == "__main__":

    main()
