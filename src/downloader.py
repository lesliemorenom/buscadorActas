
import hashlib
import re
import time
import requests
import pymupdf

from pathlib import Path
from contextlib import closing
from urllib.parse import urlsplit, unquote

from src.database import (
    BASE_DIR,
    PDF_DIR,
    obtener_conexion
)

from src.scraper import (
    HEADERS,
    USER_AGENT,
    TIMEOUT,
    TIEMPO_ESPERA,
    obtener_reglas_robots,
    normalizar_url
)


# CONFIGURACION DE DESCARGAS

MAXIMO_BYTES = 50 * 1024 * 1024


# GENERAR NOMBRE UNICO DEL ARCHIVO

def generar_nombre_archivo(url):

    ruta = urlsplit(url).path

    nombre = Path(unquote(ruta)).stem

    nombre = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        nombre
    )

    nombre = nombre[:80] or "documento"

    identificador = hashlib.sha256(
        url.encode("utf-8")
    ).hexdigest()

    return f"{nombre}_{identificador}.pdf"


# REGISTRAR DOCUMENTO EN SQLITE

def registrar_documento(url_id, url_pdf, titulo):

    nombre = generar_nombre_archivo(url_pdf)

    ruta_local = f"data/pdfs/{nombre}"

    with closing(obtener_conexion()) as conexion:

        with conexion:

            conexion.execute("""
                INSERT INTO documentos (
                    url_id,
                    url_original,
                    titulo,
                    nombre_archivo,
                    ruta_local
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(url_original) DO NOTHING
            """, (
                url_id,
                url_pdf,
                titulo,
                nombre,
                ruta_local
            ))

            documento = conexion.execute("""
                SELECT *
                FROM documentos
                WHERE url_original = ?
            """, (url_pdf,)).fetchone()

    return documento


# VERIFICAR ARCHIVO PDF

def pdf_valido(ruta):

    if not ruta.is_file():
        return False

    try:

        with pymupdf.open(ruta) as pdf:

            return pdf.is_pdf and pdf.page_count > 0

    except (RuntimeError, OSError, ValueError):

        return False

# ACTUALIZAR ESTADO DE DESCARGA

def actualizar_estado(documento_id, estado, error=None):

    with closing(obtener_conexion()) as conexion:

        with conexion:

            conexion.execute("""
                UPDATE documentos
                SET estado_descarga = ?,
                    mensaje_error = ?,
                    fecha_descarga = CASE
                        WHEN ? = 'descargado'
                        THEN CURRENT_TIMESTAMP
                        ELSE fecha_descarga
                    END,
                    estado_indexacion = CASE
                        WHEN ? = 'descargado'
                        THEN 'pendiente'
                        ELSE estado_indexacion
                    END
                WHERE id = ?
            """, (
                estado,
                error,
                estado,
                estado,
                documento_id
            ))


# DESCARGAR DOCUMENTO PDF

def descargar_pdf(url_id, url_pdf, titulo):

    url_pdf = normalizar_url(url_pdf)

    documento = registrar_documento(
        url_id,
        url_pdf,
        titulo
    )

    documento_id = documento["id"]

    ruta = BASE_DIR / documento["ruta_local"]

    ruta_temporal = ruta.with_suffix(".part")

    PDF_DIR.mkdir(parents=True, exist_ok=True)

    # Comprobar si el archivo ya existe
    if pdf_valido(ruta):

        if documento["estado_descarga"] != "descargado":

            actualizar_estado(
                documento_id,
                "descargado"
            )

        print(f"Ya existe: {titulo}")

        return "omitido"

    recuperacion = (
        documento["fecha_descarga"] is not None
    )

    try:

        # Consultar reglas de acceso
        robots = obtener_reglas_robots(url_pdf)

        if not robots.can_fetch(USER_AGENT, url_pdf):

            raise ValueError(
                "Descarga no permitida por robots.txt"
            )

        pausa = max(
            TIEMPO_ESPERA,
            robots.crawl_delay(USER_AGENT) or 0
        )

        time.sleep(pausa)

        # Descargar por bloques
        with requests.get(
            url_pdf,
            headers=HEADERS,
            timeout=TIMEOUT,
            stream=True,
            allow_redirects=False
        ) as respuesta:

            if 300 <= respuesta.status_code < 400:

                raise ValueError(
                    "Redireccion pendiente de verificar"
                )

            respuesta.raise_for_status()

            total_bytes = 0

            with open(ruta_temporal, "wb") as archivo:

                for bloque in respuesta.iter_content(
                    chunk_size=8192
                ):

                    if not bloque:
                        continue

                    total_bytes += len(bloque)

                    if total_bytes > MAXIMO_BYTES:

                        raise ValueError(
                            "El archivo supera los 50 MB"
                        )

                    archivo.write(bloque)

        # Comprobar que el contenido sea un PDF
        if not pdf_valido(ruta_temporal):

            raise ValueError(
                "El archivo recibido no es un PDF valido"
            )

        # Conservar un archivo previo si esta dañado
        if ruta.exists():

            respaldo = ruta.with_name(
                f"{ruta.name}.{time.time_ns()}.bak"
            )

            ruta.rename(respaldo)

        # Guardar archivo definitivo
        ruta_temporal.rename(ruta)

        actualizar_estado(
            documento_id,
            "descargado"
        )

        if recuperacion:

            print(f"Archivo recuperado: {titulo}")

            return "recuperado"

        print(f"Descargado: {titulo}")

        return "descargado"

    except (
        requests.exceptions.RequestException,
        OSError,
        ValueError
    ) as error:

        actualizar_estado(
            documento_id,
            "error",
            str(error)
        )

        print(f"Error al descargar: {titulo}")
        print(f"Detalle: {error}")

        return "error"

    finally:

        ruta_temporal.unlink(missing_ok=True)
