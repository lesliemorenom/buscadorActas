# buscadorActas
Sistema de recopilación y búsqueda de actas en PDF mediante un buscador web desarrollado con Flask.


# Buscador de Actas UNISON

## Información general

- Universidad: Universidad de Sonora
- Carrera: Ingeniería en Sistemas de Información
- Materia: Desarrollo de Sistemas IV
- Proyecto: Proyecto final
- Alumnos: Moreno Matus Leslie Jackeline y Lopez Velazquez Rodolfo

## Descripción del proyecto

BuscadorActas es un sistema web orientado a la
localización, descarga, indexación y búsqueda de
documentos PDF correspondientes a las actas de la
Universidad de Sonora.

El sistema utilizará técnicas de web scraping,
almacenamiento persistente y búsqueda aproximada
mediante el algoritmo de Levenshtein.

## Objetivo

Desarrollar una aplicación web que facilite la
consulta de información contenida en las actas
de la Universidad de Sonora, permitiendo realizar
búsquedas exactas y aproximadas de manera eficiente.

## Fuente de información

https://fi-ing.unison.mx/actas/

## Funcionalidades previstas

- Configuración de URLs de consulta.
- Localización automática de documentos PDF.
- Descarga y almacenamiento local de documentos.
- Prevención de descargas duplicadas.
- Registro persistente de documentos y metadatos.
- Recuperación de archivos faltantes.
- Extracción de texto de archivos PDF.
- Normalización e indexación de contenido.
- Búsquedas exactas y aproximadas.
- Cálculo de similitud mediante Levenshtein.
- Ordenamiento de resultados por relevancia.
- Visualización de fragmentos de texto.
- Acceso al documento PDF original.
- Manejo de errores durante el procesamiento.
- Interfaz web desarrollada con Flask y Bootstrap.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python | Lenguaje de programación |
| Flask | Desarrollo de la aplicación web |
| Requests | Solicitudes HTTP |
| BeautifulSoup4 | Web scraping |
| PyMuPDF | Extracción de texto de archivos PDF |
| Levenshtein | Búsqueda aproximada |
| SQLite | Almacenamiento persistente |
| HTML | Estructura de la interfaz web |
| CSS | Diseño y presentación |
| Bootstrap | Diseño responsivo |
| Git | Control de versiones |
| GitHub | Colaboración y almacenamiento del código |

## Requisitos

- Python 3.12
- Git
- Anaconda o Miniconda
- Visual Studio Code (recomendado)
- Conexión a Internet para descargar documentos

## Instalación y configuración

### 1. Clonar el repositorio

```bash
git clone https://github.com/lesliemorenom/buscadorActas.git
cd buscadorActas
```

### 2. Cambiar a la rama de desarrollo

```bash
git switch develop
```

### 3. Crear el ambiente de Python

Si no se cuenta con un ambiente previamente creado:

```bash
conda create -n desarrollo4 python=3.12
```

### 4. Activar el ambiente

```bash
conda activate desarrollo4
```

Si el ambiente no se reconoce por su nombre,
consultar su ubicación mediante:

```bash
conda env list
```

Y activarlo utilizando su ruta completa.

### 5. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

### 6. Verificar las dependencias

```bash
python -m pip check
```

### 7. Ejecutar la prueba de Levenshtein

```bash
python prueba_levenshtein.py
```

Resultado esperado:

```text
PRUEBA DE LEVENSHTEIN
----------------------------
Palabra original: feria
Palabra buscada: fiera
Distancia: 2
Similitud: 80.00%
```

### 8. Inicializar la base de datos

El sistema utiliza SQLite para almacenar de manera
persistente las URLs, los documentos PDF y los
fragmentos de texto extraídos.

Para inicializar la base de datos, ejecutar:

```bash
python -m src.database
```

El archivo `data/actas.db` se generará automáticamente.

La base de datos contiene tres tablas principales:

- `urls`: fuentes de información configuradas.
- `documentos`: metadatos de los documentos PDF.
- `fragmentos`: contenido original y normalizado.

La inicialización puede ejecutarse varias veces
sin eliminar los registros existentes.

### 9. Administración de URLs

El sistema permite configurar nuevas fuentes de
información sin modificar el código fuente.

#### Registrar la URL principal

```bash
python -m src.urls agregar "https://fi-ing.unison.mx/actas/"
```

#### Consultar las URLs registradas

```bash
python -m src.urls listar
```

#### Agregar una nueva URL

```bash
python -m src.urls agregar "https://ejemplo.com/"
```

#### Desactivar una URL

```bash
python -m src.urls desactivar 2
```

#### Activar una URL

```bash
python -m src.urls activar 2
```

El número corresponde al ID de la URL registrada.

#### Consultar los comandos disponibles

```bash
python -m src.urls --help
```

El sistema valida el formato de las URLs y evita
registrar direcciones idénticas más de una vez.

Las URLs desactivadas permanecen almacenadas,
pero no serán consultadas por el módulo de
web scraping.

## Almacenamiento persistente

La información se conserva localmente mediante
SQLite, incluso después de cerrar el programa.

Los archivos PDF descargados se almacenarán
en la carpeta `data/pdfs/`.

La base de datos y los documentos descargados
se excluyen del repositorio mediante `.gitignore`.

Cada integrante deberá inicializar su propia
base de datos y registrar las URLs necesarias
para ejecutar el sistema.



## Estructura actual del proyecto

```text
buscadorActas/
├── data/
│   ├── pdfs/
│   └── actas.db
├── src/
│   ├── __init__.py
│   ├── database.py
│   └── urls.py
├── static/
│   ├── css/
│   └── js/
├── templates/
├── tests/
├── .gitignore
├── README.md
├── requirements.txt
└── prueba_levenshtein.py
```

El archivo actas.db se genera automáticamente.
Las carpetas vacías y los archivos locales
ignorados no se incluyen en GitHub.

La estructura se ampliará conforme avance
el desarrollo del sistema.


## Control de versiones

El proyecto utiliza Git y GitHub para gestionar
los cambios y facilitar la colaboración entre
los integrantes del equipo.

Ramas principales:

- main: versión estable del proyecto.
- develop: rama de integración y desarrollo.
- feature: ramas destinadas a funcionalidades específicas.


## Estado del proyecto

Proyecto en desarrollo.

- [x] Creación del repositorio.
- [x] Configuración de ramas.
- [x] Configuración del ambiente de Python.
- [x] Instalación de dependencias.
- [x] Prueba inicial de Levenshtein.
- [x] Configuración del archivo .gitignore.
- [x] Creación de la estructura del proyecto.
- [x] Implementación de la base de datos SQLite.
- [x] Administración de URLs.
- [x] Validación de URLs.
- [x] Prevención de URLs duplicadas.
- [x] Activación y desactivación de URLs.
- [x] Verificación de almacenamiento persistente.
- [ ] Implementación del web scraping.
- [ ] Descarga de documentos PDF.
- [ ] Recuperación de archivos faltantes.
- [ ] Extracción e indexación de texto.
- [ ] Implementación del motor de búsqueda.
- [ ] Desarrollo de la interfaz web.
- [ ] Pruebas finales.
- [ ] Documentación y entrega final.



