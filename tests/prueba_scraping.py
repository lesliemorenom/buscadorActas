
import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlsplit

# CONFIGURACION DE LA PRUEBA

URL = "https://fi-ing.unison.mx/actas/"

HEADERS = {
    "User-Agent": "BuscadorActas/1.0 (Proyecto academico UNISON)"
}


# PRUEBA DE WEB SCRAPING

def probar_scraping():

    print("PRUEBA DE WEB SCRAPING")
    print("=" * 60)
    print(f"Consultando: {URL}")

    try:

        # Realizar solicitud HTTP
        respuesta = requests.get(
            URL,
            headers=HEADERS,
            timeout=30
        )

        print(f"Codigo HTTP: {respuesta.status_code}")

        # Verificar errores HTTP
        respuesta.raise_for_status()

        print("Conexion realizada correctamente.")
        print(f"URL final: {respuesta.url}")
        print(f"Tipo de contenido: {respuesta.headers.get('Content-Type')}")

        # Analizar contenido HTML
        soup = BeautifulSoup(
            respuesta.content,
            "html.parser"
        )

        # Obtener titulo de la pagina
        titulo = (
            soup.title.get_text(strip=True)
            if soup.title
            else "Sin titulo"
        )

        print(f"Titulo de la pagina: {titulo}")

        # Buscar etiquetas de enlaces
        enlaces = soup.find_all("a", href=True)

        print(f"Total de enlaces encontrados: {len(enlaces)}")

        contador_pdf = 0
        contador_web = 0

        print("\nENLACES ENCONTRADOS")
        print("=" * 60)

        for enlace in enlaces:

            href = enlace.get("href", "").strip()

            if not href or href.startswith("#"):
                continue

            # Recuperar texto visible
            texto = enlace.get_text(" ", strip=True)

            if not texto:
                texto = "Sin titulo"

            # Convertir a URL absoluta
            url_absoluta = urljoin(
                respuesta.url,
                href
            )

            partes = urlsplit(url_absoluta)

            # Ignorar protocolos distintos de HTTP y HTTPS
            if partes.scheme not in ("http", "https"):
                continue

            # Identificar posibles documentos PDF
            if partes.path.lower().endswith(".pdf"):

                tipo = "PDF"
                contador_pdf += 1

            else:

                tipo = "WEB"
                contador_web += 1

            print(f"Tipo: {tipo}")
            print(f"Texto: {texto}")
            print(f"URL: {url_absoluta}")
            print("-" * 60)

        # Mostrar resumen
        print("\nRESUMEN DE LA PRUEBA")
        print("=" * 60)
        print(f"Enlaces PDF: {contador_pdf}")
        print(f"Otros enlaces web: {contador_web}")
        print("Prueba finalizada correctamente.")

    except requests.exceptions.Timeout:

        print("Error: tiempo de espera agotado.")

    except requests.exceptions.ConnectionError:

        print("Error: no fue posible conectar con la pagina.")

    except requests.exceptions.HTTPError as error:

        print(f"Error HTTP: {error}")

    except requests.exceptions.RequestException as error:

        print(f"Error durante la solicitud: {error}")


if __name__ == "__main__":

    probar_scraping()
