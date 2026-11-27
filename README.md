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


### 10. Web scraping y descarga de documentos PDF

El sistema permite recorrer las URLs activas registradas en
SQLite, identificar documentos PDF relevantes y descargarlos
automáticamente.

Para ejecutar el scraper con la configuración predeterminada:

```bash
python -m src.scraper
```

#### Configuración personalizada

Es posible establecer los límites de navegación y descarga
mediante argumentos de línea de comandos:

```bash
python -m src.scraper --paginas 10 --profundidad 2 --descargas 3
```

| Argumento | Descripción | Valor predeterminado |
|---|---|---|
| --paginas | Máximo de páginas por fuente | 5 |
| --profundidad | Profundidad máxima de navegación | 2 |
| --descargas | Máximo de intentos de descarga | 3 |

Para identificar y registrar documentos sin descargar archivos:

```bash
python -m src.scraper --paginas 10 --profundidad 2 --descargas 0
```

Para consultar los argumentos disponibles:

```bash
python -m src.scraper --help
```

#### Características del módulo de descarga

- Identificación de documentos PDF relevantes.
- Navegación controlada por páginas y profundidad.
- Consulta de las reglas de robots.txt.
- Pausas entre las consultas de contenido.
- Generación de nombres únicos mediante SHA-256.
- Prevención de registros duplicados por URL.
- Descarga progresiva de documentos pendientes.
- Recuperación de archivos faltantes.
- Validación de los archivos PDF descargados.
- Manejo de errores durante las descargas.
- Almacenamiento persistente de metadatos en SQLite.
- Límite de 50 MB por archivo.

Los documentos se almacenan en `data/pdfs/` y sus
metadatos en `data/actas.db`.

#### Resultados de las pruebas

Durante las pruebas de desarrollo se obtuvieron los
siguientes resultados:

- 10 páginas procesadas correctamente.
- 84 documentos PDF únicos identificados.
- 6 documentos descargados.
- 78 documentos pendientes de descarga.
- Recuperación exitosa de un documento faltante.
- Prevención de descargas repetidas.
- 0 errores en la última ejecución.

#### Limitaciones actuales

- Los resultados dependen de la estructura de las páginas web.
- El filtro de documentos está orientado a las actas de la UNISON.
- Las redirecciones de descarga se reportan como errores.
- La cobertura depende de los límites de navegación establecidos.
- Está pendiente validar la cobertura de los años más recientes.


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


## Estructura del proyecto

```text
buscadorActas/
│
├── data/
│   ├── pdfs/
│   └── actas.db
│
├── src/
│   ├── __init__.py
│   ├── database.py
│   ├── urls.py
│   ├── scraper.py
│   └── downloader.py
│
├── static/
│   ├── css/
│   └── js/
│
├── templates/
│
├── tests/
│   └── prueba_scraping.py
│
├── .gitignore
├── README.md
├── requirements.txt
└── prueba_levenshtein.py
```

### Descripción de los módulos

| Archivo | Función |
|---|---|
| database.py | Inicialización y conexión con SQLite |
| urls.py | Administración de las fuentes de información |
| scraper.py | Navegación e identificación de documentos PDF |
| downloader.py | Descarga, validación y recuperación de PDF |
| prueba_scraping.py | Pruebas iniciales de web scraping |
| prueba_levenshtein.py | Pruebas del algoritmo de similitud |

La base de datos y los documentos descargados se generan
localmente y están excluidos del repositorio mediante
el archivo .gitignore.



## Control de versiones

El proyecto utiliza Git y GitHub para gestionar
los cambios y facilitar la colaboración entre
los integrantes del equipo.

Ramas principales:

- main: versión estable del proyecto.
- develop: rama de integración y desarrollo.
- feature: ramas destinadas a funcionalidades específicas.

## Estado del proyecto

### Fase 1. Configuración inicial

- [x] Creación del repositorio GitHub.
- [x] Creación de la rama develop.
- [x] Configuración del ambiente de desarrollo.
- [x] Instalación de dependencias.
- [x] Prueba inicial de Levenshtein.

### Fase 2. Base de datos y fuentes

- [x] Creación de la base de datos SQLite.
- [x] Creación de las tablas.
- [x] Administración de URLs.
- [x] Activación y desactivación de fuentes.
- [x] Persistencia de la información.

### Fase 3. Web scraping y descarga

- [x] Identificación de enlaces PDF.
- [x] Navegación por páginas intermedias.
- [x] Filtrado de documentos relevantes.
- [x] Descarga automática de PDF.
- [x] Registro de metadatos.
- [x] Generación de nombres únicos.
- [x] Prevención de descargas duplicadas.
- [x] Recuperación de archivos faltantes.
- [x] Descargas progresivas.
- [x] Límites configurables de navegación y descarga.
- [x] Pruebas de persistencia.
- [ ] Validación de documentos de años recientes.
- [ ] Mejoras adicionales del manejo de redirecciones.

### Fase 4. Extracción e indexación

- [ ] Extracción de texto de los PDF.
- [ ] Normalización de texto.
- [ ] Generación de fragmentos.
- [ ] Almacenamiento del contenido en SQLite.
- [ ] Indexación incremental.
- [ ] Manejo de documentos sin texto.

### Fase 5. Motor de búsqueda

- [ ] Búsqueda exacta.
- [ ] Búsqueda aproximada con Levenshtein.
- [ ] Ordenamiento por relevancia.
- [ ] Presentación de fragmentos de contexto.

### Fase 6. Interfaz web

- [ ] Configuración de Flask.
- [ ] Diseño de la interfaz con Bootstrap.
- [ ] Formulario de búsqueda.
- [ ] Visualización de resultados.
- [ ] Enlaces a los documentos originales.

### Fase 7. Entrega final

- [ ] Pruebas integrales.
- [ ] Verificación de colaboración en GitHub.
- [ ] Documentación final.
- [ ] Preparación de evidencias.
- [ ] Presentación y entrega del proyecto.

