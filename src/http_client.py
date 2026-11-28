
import time
import requests

from urllib.parse import urljoin, urlsplit, urldefrag
from urllib.robotparser import RobotFileParser


# CONFIGURACION DE SOLICITUDES HTTP

TIEMPO_ESPERA = 2
TIMEOUT = 30
MAXIMO_REDIRECCIONES = 5

USER_AGENT = "BuscadorActas"

HEADERS = {
    "User-Agent": USER_AGENT + "/1.0 (Proyecto academico UNISON)"
}

CODIGOS_REDIRECCION = (301, 302, 303, 307, 308)


# NORMALIZAR URL

def normalizar_url(url):

    url, _ = urldefrag(url.strip())

    return url


# VALIDAR URL

def es_url_valida(url):

    try:

        partes = urlsplit(url)

        return (
            partes.scheme in ("http", "https")
            and bool(partes.hostname)
            and partes.username is None
            and partes.password is None
        )

    except ValueError:

        return False


# COMPARAR DOMINIOS

def mismo_dominio(url_base, url_enlace):

    return (
        urlsplit(url_base).hostname
        == urlsplit(url_enlace).hostname
    )


# SOLICITUD HTTP CON REDIRECCIONES CONTROLADAS

def solicitar_http(
    url,
    stream=False,
    verificar_robots=True
):

    url_original = normalizar_url(url)
    url_actual = url_original

    visitadas = set()

    for intento in range(MAXIMO_REDIRECCIONES + 1):

        if not es_url_valida(url_actual):

            raise ValueError("URL no valida")

        if not mismo_dominio(url_original, url_actual):

            raise ValueError(
                "Redireccion a otro dominio bloqueada"
            )

        if url_actual in visitadas:

            raise ValueError(
                "Ciclo de redirecciones detectado"
            )

        visitadas.add(url_actual)

        pausa = TIEMPO_ESPERA

        if verificar_robots:

            robots = obtener_reglas_robots(url_actual)

            if not robots.can_fetch(USER_AGENT, url_actual):

                raise ValueError(
                    "Acceso no permitido por robots.txt"
                )

            pausa = max(
                TIEMPO_ESPERA,
                robots.crawl_delay(USER_AGENT) or 0
            )

        time.sleep(pausa)

        respuesta = requests.get(
            url_actual,
            headers=HEADERS,
            timeout=TIMEOUT,
            stream=stream,
            allow_redirects=False
        )

        if respuesta.status_code not in CODIGOS_REDIRECCION:

            return respuesta

        destino = respuesta.headers.get("Location")

        respuesta.close()

        if not destino:

            raise ValueError(
                "Redireccion sin URL de destino"
            )

        if intento >= MAXIMO_REDIRECCIONES:

            raise ValueError(
                "Limite de redirecciones alcanzado"
            )

        nueva_url = normalizar_url(
            urljoin(url_actual, destino)
        )

        if not es_url_valida(nueva_url):

            raise ValueError(
                "Destino de redireccion no valido"
            )

        if not mismo_dominio(url_original, nueva_url):

            raise ValueError(
                "Redireccion a otro dominio bloqueada"
            )

        if (
            urlsplit(url_actual).scheme == "https"
            and urlsplit(nueva_url).scheme == "http"
        ):

            raise ValueError(
                "Redireccion de HTTPS a HTTP bloqueada"
            )

        print(f"Redireccion permitida: {nueva_url}")

        url_actual = nueva_url

    raise ValueError("No fue posible completar la solicitud")


# CONSULTAR REGLAS DE ROBOTS.TXT

def obtener_reglas_robots(url):

    robots_url = urljoin(url, "/robots.txt")

    robots = RobotFileParser()

    robots.set_url(robots_url)

    with solicitar_http(
        robots_url,
        verificar_robots=False
    ) as respuesta:

        if respuesta.status_code == 404:

            robots.parse([])

        else:

            respuesta.raise_for_status()

            if respuesta.status_code != 200:

                raise ValueError(
                    "No fue posible consultar robots.txt"
                )

            robots.parse(
                respuesta.text.splitlines()
            )

    return robots
