
import time
import requests
import re
import argparse

from collections import deque

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlsplit, urldefrag
from urllib.robotparser import RobotFileParser

from src.database import obtener_conexion
from src.urls import obtener_urls


# CONFIGURACION DEL SCRAPER

PROFUNDIDAD_MAXIMA = 2
MAXIMO_PAGINAS = 5
TIEMPO_ESPERA = 2
TIMEOUT = 30
MAXIMO_DESCARGAS = 3

USER_AGENT = "BuscadorActas"

HEADERS = {
    "User-Agent": USER_AGENT + "/1.0 (Proyecto academico UNISON)"
}

EXTENSIONES_IGNORADAS = (
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".svg",
    ".webp",
    ".mp4",
    ".mp3",
    ".zip",
    ".rar",
    ".css",
    ".js",
    ".ico"
)


# NORMALIZACION DE URLS

def normalizar_url(url):

    url = url.strip()

    # Eliminar fragmentos como #new_tab
    url, _ = urldefrag(url)

    return url


# VALIDACION DE ENLACES

def es_url_valida(url):

    partes = urlsplit(url)

    return (
        partes.scheme in ("http", "https")
        and bool(partes.hostname)
    )


def es_pdf(url):

    ruta = urlsplit(url).path.lower()

    return ruta.endswith(".pdf")


def es_archivo_ignorado(url):

    ruta = urlsplit(url).path.lower()

    return ruta.endswith(EXTENSIONES_IGNORADAS)


def mismo_dominio(url_base, url_enlace):

    dominio_base = urlsplit(url_base).hostname
    dominio_enlace = urlsplit(url_enlace).hostname

    return dominio_base == dominio_enlace


# CONSULTAR REGLAS DEL SITIO

def obtener_reglas_robots(url):

    robots_url = urljoin(url, "/robots.txt")

    respuesta = requests.get(
        robots_url,
        headers=HEADERS,
        timeout=TIMEOUT
    )

    robots = RobotFileParser()
    robots.set_url(robots_url)

    if respuesta.status_code == 404:
        robots.parse([])

    else:
        respuesta.raise_for_status()
        robots.parse(respuesta.text.splitlines())

    return robots


# OBTENER CONTENIDO HTML

def obtener_html(url):

    try:

        robots = obtener_reglas_robots(url)

        if not robots.can_fetch(USER_AGENT, url):
            print(f"Acceso no permitido: {url}")
            return None

        pausa = max(
            TIEMPO_ESPERA,
            robots.crawl_delay(USER_AGENT) or 0
        )

        time.sleep(pausa)

        respuesta = requests.get(
            url,
            headers=HEADERS,
            timeout=TIMEOUT
        )

        respuesta.raise_for_status()

        tipo_contenido = respuesta.headers.get(
            "Content-Type", ""
        ).lower()

        if "text/html" not in tipo_contenido:

            print(f"No es una pagina HTML: {url}")
            return None

        print(f"HTTP {respuesta.status_code}: {url}")

        return respuesta

    except requests.exceptions.RequestException as error:

        print(f"Error al consultar {url}: {error}")

        return None


# EXTRAER ENLACES DE UNA PAGINA

def extraer_enlaces(respuesta, solo_contenido=False):

    if solo_contenido:

        contenido = extraer_contenido_principal(
            respuesta
        )

        if contenido is None:
            return {}, {}

    else:

        contenido = BeautifulSoup(
            respuesta.content,
            "html.parser"
        )

    enlaces_pdf = {}
    enlaces_web = {}

    for enlace in contenido.find_all("a", href=True):

        href = enlace["href"].strip()

        if not href or href.startswith("#"):
            continue

        url = urljoin(respuesta.url, href)
        url = normalizar_url(url)

        if not es_url_valida(url):
            continue

        if not mismo_dominio(respuesta.url, url):
            continue

        if es_archivo_ignorado(url):
            continue

        texto = enlace.get_text(" ", strip=True)

        if not texto:
            texto = "Sin titulo"

        if es_pdf(url):

            enlaces_pdf.setdefault(url, texto)

        else:

            enlaces_web.setdefault(url, texto)

    return enlaces_pdf, enlaces_web


# EXTRAER CONTENIDO PRINCIPAL

def extraer_contenido_principal(respuesta):

    soup = BeautifulSoup(
        respuesta.content,
        "html.parser"
    )

    selectores = (
        ".entry-content",
        ".page-content",
        "article",
        "main",
        "#content",
        "#primary"
    )

    for selector in selectores:

        contenido = soup.select_one(selector)

        if contenido and contenido.find("a", href=True):

            print(f"Contenido localizado: {selector}")

            return contenido

    print("Aviso: no se identifico el contenido principal.")

    return None


# IDENTIFICAR ENLACES RELACIONADOS CON ACTAS
def relacionado_con_actas(url, texto):

    ruta = urlsplit(url).path.lower()
    texto = texto.lower().strip()

    # Ignorar paginas administrativas
    rutas_excluidas = (
        "wp-login.php",
        "wp-admin",
        "wp-json",
        "/feed/",
        "/category/",
        "/tag/"
    )

    if any(elemento in ruta for elemento in rutas_excluidas):
        return False

    # Identificar paginas de actas por año
    if re.search(r"\bactas?\s+\d{4}\b", texto):
        return True

    if re.search(r"/actas?-\d{4}/?$", ruta):
        return True

    # Identificar paginas de acuerdos
    if "acuerdos de sesiones" in texto:
        return True

    if "acuerdos-de-sesiones" in ruta:
        return True

    # Identificar historiales
    if "historial de acuerdos" in texto:
        return True

    return False


# IDENTIFICAR DOCUMENTOS DE ACTAS Y ACUERDOS

def es_documento_relevante(url, titulo):

    ruta = urlsplit(url).path.lower()
    titulo = titulo.lower().strip()

    contenido = f"{ruta} {titulo}"

    patrones = (
        r"\bactas?\b",
        r"\bactas?[_\-\s]*\d+",
        r"\bacuerdos?\b",
        r"\bsesi[oó]n\b",
        r"\bsesiones\b"
    )

    return any(
        re.search(patron, contenido)
        for patron in patrones
    )


# RECORRER PAGINAS INTERMEDIAS

def recorrer_fuente(
    url_inicial,
    maximo_paginas=MAXIMO_PAGINAS,
    profundidad_maxima=PROFUNDIDAD_MAXIMA
):

    url_inicial = normalizar_url(url_inicial)

    pendientes = deque()
    pendientes.append((url_inicial, 0))

    visitadas = set()
    programadas = {url_inicial}

    documentos = {}

    paginas_correctas = 0
    paginas_con_error = 0

    while pendientes and len(visitadas) < maximo_paginas:

        url_actual, nivel = pendientes.popleft()

        if url_actual in visitadas:
            continue

        if nivel > profundidad_maxima:
            continue

        visitadas.add(url_actual)

        print("\n" + "=" * 60)
        print(f"Pagina: {len(visitadas)}")
        print(f"Nivel: {nivel}")
        print(f"URL: {url_actual}")
        print("=" * 60)

        respuesta = obtener_html(url_actual)

        if respuesta is None:

            paginas_con_error += 1
            continue

        if not mismo_dominio(url_inicial, respuesta.url):

            print("Redireccion a otro dominio ignorada.")
            paginas_con_error += 1
            continue

        paginas_correctas += 1

        # Buscar documentos en el contenido principal
        enlaces_pdf, enlaces_web = extraer_enlaces(
            respuesta,
            solo_contenido=True
        )

        # En la pagina inicial tambien revisar
        # los enlaces de navegacion
        if nivel == 0:

            _, enlaces_navegacion = extraer_enlaces(
                respuesta
            )

            enlaces_web.update(enlaces_navegacion)

        # Contador de documentos relevantes
        pdf_relevantes = 0

        # Registrar documentos encontrados
        for url_pdf, titulo in enlaces_pdf.items():

            if not es_documento_relevante(url_pdf, titulo):
                continue

            pdf_relevantes += 1

            if url_pdf not in documentos:

                documentos[url_pdf] = {
                    "titulo": titulo,
                    "pagina_origen": respuesta.url
                }

                print(f"PDF encontrado: {titulo}")
                print(f"URL PDF: {url_pdf}")

        # Agregar paginas intermedias a la cola
        if nivel < profundidad_maxima:

            for enlace, titulo in enlaces_web.items():

                if enlace in programadas:
                    continue

                if not mismo_dominio(url_inicial, enlace):
                    continue

                if relacionado_con_actas(enlace, titulo):

                    pendientes.append(
                        (enlace, nivel + 1)
                    )

                    programadas.add(enlace)

        print(f"PDF totales en esta pagina: {len(enlaces_pdf)}")
        print(f"PDF relevantes en esta pagina: {pdf_relevantes}")
        print(f"PDF unicos acumulados: {len(documentos)}")
        print(f"Paginas pendientes: {len(pendientes)}")

    print("\n" + "=" * 60)
    print("RESUMEN DEL RECORRIDO")
    print("=" * 60)

    print(f"Paginas procesadas: {len(visitadas)}")
    print(f"Paginas correctas: {paginas_correctas}")
    print(f"Paginas con error: {paginas_con_error}")
    print(f"Paginas pendientes: {len(pendientes)}")
    print(f"Documentos PDF unicos: {len(documentos)}")

    if pendientes:

        print("Aviso: se alcanzo el limite de paginas.")

    return documentos

# ANALIZAR FUENTES Y DESCARGAR DOCUMENTOS

def analizar_fuentes(
    maximo_paginas=MAXIMO_PAGINAS,
    profundidad_maxima=PROFUNDIDAD_MAXIMA,
    maximo_descargas=MAXIMO_DESCARGAS
):

    from contextlib import closing

    from src.database import (
        inicializar_bd,
        obtener_conexion,
        BASE_DIR
    )

    from src.downloader import (
        descargar_pdf,
        registrar_documento,
        pdf_valido
    )

    inicializar_bd()

    fuentes = obtener_urls(solo_activas=True)

    if not fuentes:

        print("No existen URLs activas.")
        return

    total_documentos = {}

    resultados = {
        "descargado": 0,
        "omitido": 0,
        "recuperado": 0,
        "error": 0
    }

    # Recorrer las fuentes activas
    for fuente in fuentes:

        url = fuente["url"]
        url_id = fuente["id"]

        print("\n" + "=" * 60)
        print(f"ANALIZANDO FUENTE: {url}")
        print("=" * 60)

        documentos = recorrer_fuente(
            url,
            maximo_paginas,
            profundidad_maxima
        )

        for enlace, datos in documentos.items():

            total_documentos.setdefault(
                enlace,
                {
                    "url_id": url_id,
                    "titulo": datos["titulo"]
                }
            )

    # Registrar todos los documentos encontrados
    for enlace, datos in total_documentos.items():

        registrar_documento(
            datos["url_id"],
            enlace,
            datos["titulo"]
        )

    # Consultar documentos almacenados en SQLite
    with closing(obtener_conexion()) as conexion:

        documentos_registrados = conexion.execute("""
            SELECT documentos.*
            FROM documentos
            INNER JOIN urls
                ON documentos.url_id = urls.id
            WHERE urls.activa = 1
            ORDER BY
                CASE
                    WHEN documentos.fecha_descarga
                        IS NOT NULL THEN 0
                    ELSE 1
                END,
                documentos.id
        """).fetchall()

    print("\n" + "=" * 60)
    print("PROCESANDO DOCUMENTOS REGISTRADOS")
    print("=" * 60)

    intentos = 0
    pendientes = 0

    for documento in documentos_registrados:

        ruta = BASE_DIR / documento["ruta_local"]

        # Si el PDF existe, no consumir un intento
        if pdf_valido(ruta):

            resultado = descargar_pdf(
                documento["url_id"],
                documento["url_original"],
                documento["titulo"]
            )

            resultados[resultado] += 1

            continue

        # Respetar el limite de intentos
        if intentos >= maximo_descargas:

            pendientes += 1
            continue

        intentos += 1

        resultado = descargar_pdf(
            documento["url_id"],
            documento["url_original"],
            documento["titulo"]
        )

        resultados[resultado] += 1

    # Mostrar resumen general
    print("\n" + "=" * 60)
    print("RESUMEN GENERAL DEL SCRAPER")
    print("=" * 60)

    print(f"Fuentes activas: {len(fuentes)}")
    print(f"PDF relevantes encontrados: {len(total_documentos)}")
    print(f"Documentos registrados: {len(documentos_registrados)}")
    print(f"Intentos de descarga: {intentos}")

    print(f"Descargados: {resultados['descargado']}")
    print(f"Omitidos: {resultados['omitido']}")
    print(f"Recuperados: {resultados['recuperado']}")
    print(f"Errores: {resultados['error']}")
    print(f"Pendientes por limite: {pendientes}")

    return total_documentos


# ARGUMENTOS DE LINEA DE COMANDOS

def main():

    parser = argparse.ArgumentParser(
        description="Scraper de actas y documentos PDF"
    )

    parser.add_argument(
        "--paginas",
        type=int,
        default=MAXIMO_PAGINAS,
        help="Cantidad maxima de paginas por fuente"
    )

    parser.add_argument(
        "--profundidad",
        type=int,
        default=PROFUNDIDAD_MAXIMA,
        help="Profundidad maxima de navegacion"
    )

    parser.add_argument(
        "--descargas",
        type=int,
        default=MAXIMO_DESCARGAS,
        help="Cantidad maxima de intentos de descarga"
    )

    args = parser.parse_args()

    if args.paginas < 1:

        parser.error(
            "La cantidad de paginas debe ser mayor a cero"
        )

    if args.profundidad < 0:

        parser.error(
            "La profundidad no puede ser negativa"
        )

    if args.descargas < 0:

        parser.error(
            "La cantidad de descargas no puede ser negativa"
        )

    analizar_fuentes(
        maximo_paginas=args.paginas,
        profundidad_maxima=args.profundidad,
        maximo_descargas=args.descargas
    )


# EJECUCION PRINCIPAL

if __name__ == "__main__":

    main()
