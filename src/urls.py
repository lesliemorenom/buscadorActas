
import sqlite3
import argparse

from urllib.parse import urlsplit
from contextlib import closing

from src.database import obtener_conexion, inicializar_bd


# VALIDAR URL

def validar_url(url):

    try:
        resultado = urlsplit(url)

        return (
            resultado.scheme in ("http", "https")
            and bool(resultado.hostname)
            and not any(c.isspace() for c in url)
        )

    except ValueError:
        return False


# REGISTRAR UNA NUEVA URL

def agregar_url(url):

    url = url.strip()

    if not validar_url(url):
        print("Error: la URL no es valida.")
        return False

    try:

        with closing(obtener_conexion()) as conexion:

            with conexion:

                conexion.execute("""
                    INSERT INTO urls (url)
                    VALUES (?)
                """, (url,))

        print("URL registrada correctamente.")
        print(f"URL: {url}")

        return True

    except sqlite3.IntegrityError:

        print("La URL ya se encuentra registrada.")

        return False


# CONSULTAR URLS REGISTRADAS

def obtener_urls(solo_activas=False):

    with closing(obtener_conexion()) as conexion:

        consulta = """
            SELECT id, url, activa, fecha_registro
            FROM urls
        """

        if solo_activas:
            consulta += " WHERE activa = 1"

        consulta += " ORDER BY id"

        cursor = conexion.execute(consulta)

        return cursor.fetchall()


# MOSTRAR URLS REGISTRADAS

def listar_urls():

    urls = obtener_urls()

    print("\nURLS REGISTRADAS")
    print("----------------------------------------")

    if not urls:

        print("No hay URLs registradas.")

        return

    for registro in urls:

        estado = (
            "Activa" if registro["activa"]
            else "Inactiva"
        )

        print(f"ID: {registro['id']}")
        print(f"URL: {registro['url']}")
        print(f"Estado: {estado}")
        print(f"Fecha: {registro['fecha_registro']}")
        print("----------------------------------------")


# ACTIVAR O DESACTIVAR UNA URL

def cambiar_estado_url(url_id, activa):

    with closing(obtener_conexion()) as conexion:

        with conexion:

            cursor = conexion.execute("""
                UPDATE urls
                SET activa = ?
                WHERE id = ?
            """, (int(activa), url_id))

            if cursor.rowcount == 0:

                print("No existe una URL con ese ID.")

                return False

    estado = "activada" if activa else "desactivada"

    print(f"URL {estado} correctamente.")

    return True


# COMANDOS DE TERMINAL

def main():

    parser = argparse.ArgumentParser(
        description="Administracion de URLs del buscador"
    )

    comandos = parser.add_subparsers(
        dest="comando",
        required=True
    )

    agregar = comandos.add_parser(
        "agregar",
        help="Registrar una nueva URL"
    )

    agregar.add_argument("url")

    comandos.add_parser(
        "listar",
        help="Mostrar las URLs registradas"
    )

    activar = comandos.add_parser(
        "activar",
        help="Activar una URL"
    )

    activar.add_argument("id", type=int)

    desactivar = comandos.add_parser(
        "desactivar",
        help="Desactivar una URL"
    )

    desactivar.add_argument("id", type=int)

    args = parser.parse_args()

    inicializar_bd()

    if args.comando == "agregar":

        agregar_url(args.url)

    elif args.comando == "listar":

        listar_urls()

    elif args.comando == "activar":

        cambiar_estado_url(args.id, True)

    elif args.comando == "desactivar":

        cambiar_estado_url(args.id, False)


if __name__ == "__main__":

    main()
