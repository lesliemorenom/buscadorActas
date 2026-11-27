
import sqlite3
from pathlib import Path
from contextlib import closing


# CONFIGURACION DE RUTAS

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

PDF_DIR = DATA_DIR / "pdfs"

DB_PATH = DATA_DIR / "actas.db"


# CONEXION A LA BASE DE DATOS

def obtener_conexion():

    # Crear las carpetas si no existen
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    # Establecer conexion con SQLite
    conexion = sqlite3.connect(DB_PATH)

    # Permitir acceder a los campos por nombre
    conexion.row_factory = sqlite3.Row

    # Activar las llaves foraneas
    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion


# CREACION DE LA BASE DE DATOS

def inicializar_bd():

    with closing(obtener_conexion()) as conexion:

        with conexion:

            cursor = conexion.cursor()

            # TABLA DE URLS
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS urls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL UNIQUE,
                    activa INTEGER NOT NULL DEFAULT 1
                        CHECK (activa IN (0, 1)),
                    fecha_registro TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # TABLA DE DOCUMENTOS
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documentos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url_id INTEGER NOT NULL,
                    url_original TEXT NOT NULL UNIQUE,
                    titulo TEXT NOT NULL,
                    nombre_archivo TEXT NOT NULL,
                    ruta_local TEXT UNIQUE,

                    estado_descarga TEXT NOT NULL
                        DEFAULT 'pendiente'
                        CHECK (estado_descarga IN (
                            'pendiente',
                            'descargado',
                            'error'
                        )),

                    estado_indexacion TEXT NOT NULL
                        DEFAULT 'pendiente'
                        CHECK (estado_indexacion IN (
                            'pendiente',
                            'indexado',
                            'sin_texto',
                            'error'
                        )),

                    fecha_descarga TEXT,
                    fecha_indexacion TEXT,
                    mensaje_error TEXT,

                    FOREIGN KEY (url_id)
                        REFERENCES urls(id)
                )
            """)

            # TABLA DE FRAGMENTOS
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fragmentos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    documento_id INTEGER NOT NULL,
                    numero_pagina INTEGER NOT NULL,
                    numero_fragmento INTEGER NOT NULL,
                    texto_original TEXT NOT NULL,
                    texto_normalizado TEXT NOT NULL,

                    FOREIGN KEY (documento_id)
                        REFERENCES documentos(id)
                        ON DELETE CASCADE,

                    UNIQUE (
                        documento_id,
                        numero_pagina,
                        numero_fragmento
                    )
                )
            """)

            # INDICES DE LA BASE DE DATOS
            
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_documentos_url
                ON documentos(url_id)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_estado_descarga
                ON documentos(estado_descarga)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_estado_indexacion
                ON documentos(estado_indexacion)
            """)

    print("Base de datos inicializada correctamente.")
    print(f"Ubicacion: {DB_PATH}")


# CONSULTAR TABLAS EXISTENTES
def mostrar_tablas():

    with closing(obtener_conexion()) as conexion:

        cursor = conexion.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tablas = cursor.fetchall()

        print("\nTABLAS DE LA BASE DE DATOS")
        print("------------------------------")

        for tabla in tablas:
            print(f"- {tabla['name']}")


# EJECUCION DIRECTA DEL MODULO

if __name__ == "__main__":

    inicializar_bd()

    mostrar_tablas()
