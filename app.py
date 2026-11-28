
from flask import Flask, render_template, request
from contextlib import closing
import sqlite3

from src.database import (
    inicializar_bd,
    obtener_conexion
)

from src.search import (
    buscar,
    preparar_consulta,
    SIMILITUD_MINIMA,
    MAXIMO_RESULTADOS
)


app = Flask(__name__)


# ESTADISTICAS DE LA BASE DE DATOS

def obtener_estadisticas():

    with closing(obtener_conexion()) as conexion:

        registrados = conexion.execute("""
            SELECT COUNT(*)
            FROM documentos
        """).fetchone()[0]

        descargados = conexion.execute("""
            SELECT COUNT(*)
            FROM documentos
            WHERE estado_descarga = 'descargado'
        """).fetchone()[0]

        indexados = conexion.execute("""
            SELECT COUNT(*)
            FROM documentos
            WHERE estado_indexacion = 'indexado'
            AND estado_descarga = 'descargado'
        """).fetchone()[0]

        fragmentos = conexion.execute("""
            SELECT COUNT(*)
            FROM fragmentos f
            INNER JOIN documentos d
                ON f.documento_id = d.id
            WHERE d.estado_indexacion = 'indexado'
            AND d.estado_descarga = 'descargado'
        """).fetchone()[0]

        fuentes = conexion.execute("""
            SELECT COUNT(*)
            FROM urls
            WHERE activa = 1
        """).fetchone()[0]

    return {
        "registrados": registrados,
        "descargados": descargados,
        "indexados": indexados,
        "fragmentos": fragmentos,
        "fuentes": fuentes
    }


# PAGINA PRINCIPAL Y BUSQUEDA

@app.route("/", methods=["GET"])
def inicio():

    consulta = request.args.get("consulta", "")
    modo = request.args.get("modo", "aproximada")

    similitud = SIMILITUD_MINIMA
    limite = MAXIMO_RESULTADOS

    respuesta = None
    error = None

    estadisticas = {
        "registrados": 0,
        "descargados": 0,
        "indexados": 0,
        "fragmentos": 0,
        "fuentes": 0
    }

    try:

        estadisticas = obtener_estadisticas()

        similitud = float(
            request.args.get(
                "similitud",
                SIMILITUD_MINIMA
            )
        )

        limite = int(
            request.args.get(
                "limite",
                MAXIMO_RESULTADOS
            )
        )

        if modo not in ("exacta", "aproximada"):
            raise ValueError(
                "Selecciona un modo de búsqueda válido."
            )

        if not 0 <= similitud <= 100:
            raise ValueError(
                "La similitud debe estar entre 0 y 100."
            )

        if not 1 <= limite <= 100:
            raise ValueError(
                "El límite debe estar entre 1 y 100."
            )

        if "consulta" in request.args:

            if not preparar_consulta(consulta):
                raise ValueError(
                    "Escribe una palabra o frase válida."
                )

            respuesta = buscar(
                consulta,
                modo=modo,
                similitud_minima=similitud,
                limite=limite
            )

    except ValueError as excepcion:

        error = str(excepcion)

    except sqlite3.Error:

        app.logger.exception(
            "Error al consultar SQLite"
        )

        error = (
            "No fue posible consultar la base de datos."
        )

    return render_template(
        "index.html",
        estadisticas=estadisticas,
        consulta=consulta,
        modo=modo,
        similitud=similitud,
        limite=limite,
        respuesta=respuesta,
        error=error
    )


# INICIALIZACION DE LA APLICACION


inicializar_bd()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
