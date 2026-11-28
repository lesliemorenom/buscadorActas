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
Para realizar una carga inicial más amplia de documentos,
se puede ejecutar el siguiente comando:

```bash
python -m src.scraper --paginas 15 --profundidad 2 --descargas 41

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

También es posible registrar fuentes adicionales sin modificar
el código del proyecto. Por ejemplo, para agregar la página
correspondiente a las actas del año 2000:

```bash
python -m src.urls agregar "https://fi-ing.unison.mx/actas-2000/"
```

Las fuentes registradas se almacenan de manera persistente
en la base de datos SQLite.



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
│   ├── pdfs/                       # Documentos PDF descargados
│   └── actas.db                    # Base de datos SQLite
│
├── docs/
│   └── MANUAL_USUARIO.md           # Manual de usuario
│
├── src/
│   ├── __init__.py                 # Inicialización del paquete
│   ├── database.py                 # Configuración de SQLite
│   ├── urls.py                     # Administración de URLs
│   ├── http_client.py              # Control de solicitudes HTTP
│   ├── scraper.py                  # Web scraping de documentos
│   ├── downloader.py               # Descarga incremental de PDF
│   ├── indexer.py                  # Extracción e indexación de texto
│   └── search.py                   # Búsqueda con Levenshtein
│
├── static/
│   ├── css/
│   │   └── style.css               # Estilos personalizados
│   └── js/
│       └── script.js               # Funcionalidades de JavaScript
│
├── templates/
│   └── index.html                  # Interfaz web
│
├── tests/
│   ├── prueba_scraping.py          # Pruebas de scraping
│   ├── prueba_extraccion.py        # Pruebas de extracción
│   ├── prueba_indexacion.py        # Pruebas de indexación incremental
│   ├── prueba_busqueda.py          # Pruebas del motor de búsqueda
│   ├── prueba_web.py               # Pruebas de integración web
│   └── prueba_http.py              # Pruebas HTTP y redirecciones
│
├── app.py                          # Aplicación Flask
├── prueba_levenshtein.py           # Prueba inicial de Levenshtein
├── requirements.txt                # Dependencias
├── .gitignore                      # Archivos excluidos de Git
└── README.md                       # Documentación del proyecto
```



### Consideraciones sobre la estructura

- La carpeta `data/pdfs/` almacena los documentos PDF descargados localmente.
- La base de datos `actas.db` conserva las URLs, los metadatos de los documentos y los fragmentos de texto indexados.
- Los documentos PDF y la base de datos se excluyen del repositorio mediante `.gitignore`, ya que se generan localmente.
- La carpeta `src/` contiene la lógica principal del sistema.
- La carpeta `templates/` contiene la interfaz HTML procesada mediante Jinja2.
- La carpeta `static/` contiene los estilos CSS y las funcionalidades de JavaScript.
- La carpeta `tests/` contiene las pruebas de funcionamiento e integración de los diferentes módulos del sistema.
- El archivo `app.py` permite iniciar la aplicación web mediante Flask.
- El archivo `requirements.txt` contiene las dependencias necesarias para ejecutar el proyecto.
- El archivo `README.md` documenta la instalación, configuración, funcionamiento y ejecución del sistema.
- La carpeta `docs/` contiene el manual de usuario del sistema.



## Descripción de los módulos

| Archivo | Función |
|---|---|
| `src/database.py` | Inicialización y conexión a la base de datos SQLite. |
| `src/urls.py` | Administración persistente de las URLs de origen. |
| `src/scraper.py` | Recorrido de páginas web y descubrimiento de documentos PDF. |
| `src/downloader.py` | Descarga, validación, almacenamiento y recuperación de documentos PDF. |
| `src/indexer.py` | Extracción, normalización, fragmentación e indexación incremental del contenido. |
| `tests/prueba_scraping.py` | Pruebas de conexión y extracción de enlaces web. |
| `tests/prueba_extraccion.py` | Pruebas de extracción de texto de documentos PDF. |
| `tests/prueba_indexacion.py` | Pruebas automatizadas de indexación y manejo de errores. |
| `prueba_levenshtein.py` | Prueba inicial de distancia y similitud de Levenshtein. |
| `requirements.txt` | Dependencias necesarias para ejecutar el proyecto. |
| `.gitignore` | Exclusión de archivos locales y generados automáticamente. |



## Control de versiones

El proyecto utiliza Git y GitHub para gestionar
los cambios y facilitar la colaboración entre
los integrantes del equipo.

Ramas principales:

- main: versión estable del proyecto.
- develop: rama de integración y desarrollo.
- feature: ramas destinadas a funcionalidades específicas.


### 11. Extracción, normalización e indexación de documentos PDF

El sistema utiliza PyMuPDF para extraer el contenido textual de los documentos PDF descargados y almacenarlo de manera persistente en SQLite.

El proceso de indexación se realiza de forma independiente al proceso de descarga y al motor de búsqueda.

#### Ejecutar el indexador

```powershell
python -m src.indexer
```

Este comando procesa los documentos descargados que se encuentran pendientes de indexación o que presentaron errores anteriormente.

#### Opciones de ejecución

| Opción | Descripción |
|---|---|
| `--help` | Muestra las opciones disponibles. |
| `--limite` | Establece la cantidad máxima de documentos a procesar. |
| `--reindexar` | Permite volver a indexar un documento mediante su ID. |
| `--estado` | Muestra las estadísticas generales del índice. |

Para indexar un máximo de tres documentos:

```powershell
python -m src.indexer --limite 3
```

Para consultar el estado del índice:

```powershell
python -m src.indexer --estado
```

Para volver a indexar un documento específico:

```powershell
python -m src.indexer --reindexar 1
```

Para consultar la ayuda:

```powershell
python -m src.indexer --help
```

#### Características del proceso de indexación

- Extracción de texto por página mediante PyMuPDF.
- Conservación del texto original.
- Normalización del texto mediante conversión a minúsculas, eliminación de acentos, signos de puntuación y espacios innecesarios.
- División del contenido en fragmentos para facilitar las búsquedas.
- Asociación de cada fragmento con su documento y número de página.
- Almacenamiento persistente en SQLite.
- Indexación incremental de documentos nuevos.
- Prevención de fragmentos duplicados.
- Reindexación manual de documentos.
- Registro de fechas y estados de indexación.
- Identificación de documentos sin texto extraíble.
- Manejo de archivos dañados o inexistentes.

#### Estados de indexación

| Estado | Descripción |
|---|---|
| pendiente | Documento que todavía no ha sido indexado. |
| indexado | Documento procesado y almacenado correctamente. |
| sin_texto | Documento que no contiene texto extraíble. |
| error | Documento que presentó un problema durante la indexación. |

Los documentos correctamente indexados no se procesan nuevamente durante una ejecución incremental.

La reindexación manual sustituye los fragmentos anteriores mediante una transacción de SQLite, evitando registros duplicados.

Actualmente no se utiliza reconocimiento óptico de caracteres (OCR). Los documentos que no contienen texto extraíble se identifican y registran con el estado correspondiente.


### 12. Pruebas de extracción e indexación

El proyecto incluye archivos de prueba para verificar el funcionamiento de los módulos de extracción e indexación.

#### Prueba de extracción de texto

```powershell
python -m tests.prueba_extraccion
```

Esta prueba analiza los documentos descargados y muestra:

- Cantidad de páginas.
- Páginas con texto y sin texto.
- Cantidad de caracteres extraídos.
- Muestra del contenido original.
- Errores encontrados durante la extracción.

#### Pruebas automatizadas de indexación

```powershell
python -m tests.prueba_indexacion
```

Las pruebas utilizan una carpeta y una base de datos temporal para evitar modificar los documentos reales del proyecto.

| Prueba | Resultado |
|---|---|
| Indexación de PDF válido | Superada |
| Identificación de PDF sin texto | Superada |
| Manejo de PDF dañado | Superada |
| Manejo de PDF inexistente | Superada |
| Recuperación de documento | Superada |
| Reindexación sin duplicados | Superada |

Las seis pruebas se ejecutaron correctamente.

#### Resultados de las pruebas de integración

Durante las pruebas de desarrollo se obtuvieron los siguientes resultados:

| Indicador | Resultado |
|---|---:|
| Documentos registrados | 84 |
| Documentos descargados | 9 |
| Documentos indexados | 9 |
| Documentos pendientes de descarga | 75 |
| Fragmentos almacenados | 73 |
| Fragmentos duplicados | 0 |
| Documentos reales con errores de indexación | 0 |
| Errores de claves foráneas | 0 |
| Pruebas automatizadas superadas | 6 de 6 |

También se verificó la integridad de SQLite, la persistencia de los datos después de reiniciar el entorno de trabajo y la conservación de los fragmentos durante ejecuciones repetidas.

Estos resultados corresponden a las pruebas realizadas durante el desarrollo y pueden variar conforme se descarguen e indexen nuevos documentos.


### 13. Motor de búsqueda de documentos

El sistema permite realizar búsquedas exactas y aproximadas
sobre los fragmentos de texto almacenados en SQLite.

#### Búsqueda exacta

```bash
python -m src.search "consejo divisional"
```

#### Búsqueda aproximada mediante Levenshtein

```bash
python -m src.search "ingeneria" --modo aproximada
```

#### Configurar el porcentaje mínimo de similitud

```bash
python -m src.search "ingeneria" --modo aproximada --similitud 90
```

#### Limitar la cantidad de resultados

```bash
python -m src.search "ingenieria" --modo aproximada --limite 3
```

#### Consultar las opciones disponibles

```bash
python -m src.search --help
```

#### Características del motor de búsqueda

- Normalización de consultas.
- Búsqueda exacta de palabras y frases.
- Búsqueda aproximada mediante Levenshtein.
- Cálculo de distancia de edición y porcentaje de similitud.
- Umbral de similitud configurable.
- Ordenamiento de resultados por relevancia.
- Agrupación de coincidencias por documento.
- Recuperación del título original del PDF.
- Presentación del contexto de la coincidencia.
- Identificación de páginas coincidentes.
- Enlaces al documento original.
- Validación de consultas vacías o demasiado largas.
- Manejo de búsquedas sin resultados.
- Consulta independiente del proceso de scraping e indexación.

La búsqueda aproximada compara ventanas consecutivas
de palabras mediante Levenshtein.ratio(), utilizando
un umbral predeterminado del 80 %.

Los resultados se ordenan por similitud, distancia de
edición y cantidad de coincidencias en el mejor fragmento.

La búsqueda no realiza nuevas descargas ni modifica
el contenido del índice almacenado en SQLite.

#### Limitaciones

La comparación utiliza ventanas con la misma cantidad
de palabras que la consulta. Las frases que atraviesan
páginas o fragmentos pueden no ser recuperadas.

Los fragmentos coincidentes no representan necesariamente
apariciones únicas, debido a la superposición de texto.

### 14. Pruebas del motor de búsqueda

```bash
python -m tests.prueba_busqueda
```

Las pruebas automatizadas verifican la normalización,
búsqueda exacta, búsqueda aproximada, similitud,
ordenamiento, agrupación, límites, validaciones,
contexto y recuperación de enlaces originales.

Las pruebas utilizan datos simulados para evitar
modificar la base de datos real del proyecto.


## Estado del proyecto

### Fase 1. Configuración del entorno y repositorio

- [x] Creación del repositorio en GitHub.
- [x] Creación de la rama develop.
- [x] Configuración del entorno de Python.
- [x] Instalación de dependencias.
- [x] Prueba inicial de Levenshtein.
- [x] Configuración del archivo .gitignore.

### Fase 2. Base de datos y administración de URLs

- [x] Creación de la base de datos SQLite.
- [x] Creación de las tablas urls, documentos y fragmentos.
- [x] Registro persistente de URLs.
- [x] Validación de URLs.
- [x] Prevención de URLs duplicadas.
- [x] Activación y desactivación de fuentes.
- [x] Pruebas de persistencia.

### Fase 3. Web scraping y descarga de documentos

- [x] Extracción de enlaces mediante BeautifulSoup.
- [x] Navegación por páginas intermedias.
- [x] Identificación de documentos PDF relevantes.
- [x] Límites de navegación y descarga.
- [x] Registro persistente de documentos.
- [x] Descarga incremental.
- [x] Prevención de documentos duplicados.
- [x] Generación de nombres únicos.
- [x] Recuperación de archivos faltantes.
- [x] Manejo de errores de descarga.
- [ ] Ampliación de las pruebas a años más recientes.
- [ ] Revisión del manejo de redirecciones.

### Fase 4. Extracción, normalización e indexación

- [x] Extracción de texto mediante PyMuPDF.
- [x] Normalización de texto.
- [x] Generación de fragmentos por página.
- [x] Almacenamiento del texto original y normalizado.
- [x] Indexación persistente en SQLite.
- [x] Indexación incremental.
- [x] Prevención de fragmentos duplicados.
- [x] Reindexación manual.
- [x] Identificación de documentos sin texto.
- [x] Manejo de archivos dañados e inexistentes.
- [x] Pruebas automatizadas.
- [x] Verificación de integridad de SQLite.

### Fase 5. Motor de búsqueda

- [x] Implementación del módulo de búsqueda.
- [x] Búsqueda exacta.
- [x] Búsqueda aproximada mediante Levenshtein.
- [x] Cálculo de similitud.
- [x] Ordenamiento por relevancia.
- [x] Recuperación de fragmentos de contexto.
- [x] Pruebas del motor de búsqueda.

### Fase 6. Interfaz web

- [ ] Implementación de la aplicación Flask.
- [ ] Diseño de interfaz con HTML, CSS y Bootstrap.
- [ ] Formulario de búsqueda.
- [ ] Visualización de resultados.
- [ ] Presentación de puntuaciones de similitud.
- [ ] Enlaces a los documentos originales.
- [ ] Manejo de consultas vacías y sin resultados.

### Fase 7. Pruebas finales y entrega

- [ ] Pruebas integrales del sistema.
- [ ] Verificación de colaboración en GitHub.
- [ ] Revisión de ramas y protección de main.
- [ ] Documentación final.
- [ ] Preparación de evidencias.
- [ ] Preparación de la demostración.
- [ ] Entrega del proyecto.


### 15. Ejecución de la aplicación web

Para iniciar el servidor Flask, ejecutar desde
la carpeta principal del proyecto:

```bash
python app.py
```

Abrir en el navegador:

http://127.0.0.1:5000

Para detener el servidor, presionar Ctrl + C
en la terminal.

#### Funcionalidades de la interfaz web

- Visualización de estadísticas de SQLite.
- Búsqueda exacta de palabras y frases.
- Búsqueda aproximada mediante Levenshtein.
- Configuración del porcentaje mínimo de similitud.
- Configuración del límite de resultados.
- Ordenamiento por relevancia.
- Agrupación de resultados por documento.
- Presentación del título, contexto y página.
- Visualización del porcentaje de similitud.
- Enlaces a los documentos PDF originales.
- Validación de consultas.
- Manejo de búsquedas sin coincidencias.
- Búsquedas sugeridas.
- Ventana de ayuda.
- Diseño responsivo con Bootstrap.

La aplicación consulta el índice persistente de SQLite
sin ejecutar nuevamente el scraper ni el indexador.

Bootstrap y Bootstrap Icons se cargan mediante CDN,
por lo que se requiere conexión a internet para
visualizar todos sus estilos y componentes.

El servidor Flask está configurado para ejecución
local con fines académicos.


### 16. Pruebas integrales del sistema

Para verificar el funcionamiento de los módulos,
ejecutar los siguientes comandos:

```bash
python -m tests.prueba_indexacion
python -m tests.prueba_busqueda
python -m tests.prueba_web
python -m pip check
```

Las pruebas verifican:

- Extracción e indexación de documentos PDF.
- Manejo de documentos dañados o sin texto.
- Recuperación y reindexación de documentos.
- Búsqueda exacta y aproximada con Levenshtein.
- Ordenamiento y agrupación de resultados.
- Validación de consultas y parámetros.
- Integración del motor de búsqueda con Flask.
- Presentación de resultados mediante HTML.
- Recuperación de enlaces originales.
- Disponibilidad de archivos CSS y JavaScript.



#### Pruebas de solicitudes HTTP y redirecciones

Para verificar el funcionamiento del módulo de solicitudes HTTP,
ejecutar:

```bash
python -m tests.prueba_http
```

Se realizaron ocho pruebas automatizadas utilizando respuestas
HTTP simuladas para comprobar:

- Solicitudes HTTP satisfactorias.
- Redirecciones dentro del mismo dominio.
- Bloqueo de redirecciones hacia otros dominios.
- Bloqueo de redirecciones de HTTPS a HTTP.
- Detección de ciclos de redirección.
- Límite máximo de redirecciones.
- Manejo de redirecciones sin destino.
- Restricciones de acceso mediante robots.txt.

Las ocho pruebas fueron satisfactorias.

#### Resumen de pruebas automatizadas

| Módulo | Pruebas realizadas | Pruebas satisfactorias |
|---|---:|---:|
| Extracción e indexación | 6 | 6 |
| Motor de búsqueda | 15 | 15 |
| Integración web | 9 | 9 |
| Solicitudes HTTP y redirecciones | 8 | 8 |
| **Total** | **38** | **38** |



### 17. Resultados obtenidos

Durante el desarrollo y las pruebas del sistema se
obtuvieron los siguientes resultados:


| Indicador | Resultado |
|---|---:|
| URLs registradas | 3 |
| Fuentes activas | 2 |
| Fuentes inactivas | 1 |
| Documentos PDF registrados | 149 |
| Documentos PDF descargados | 41 |
| Documentos indexados | 41 |
| Documentos pendientes de descarga | 108 |
| Documentos sin texto | 0 |
| Documentos con errores de indexación | 0 |
| Documentos descargados pendientes de indexar | 0 |
| Fragmentos de texto almacenados | 409 |
| Fragmentos disponibles para búsqueda | 409 |
| Pruebas automatizadas satisfactorias | 38 |


Los documentos pendientes corresponden a archivos que
todavía no se han descargado debido a los límites
configurados para controlar las solicitudes al servidor.

#### Resultados de las pruebas automatizadas

| Módulo | Pruebas realizadas | Pruebas exitosas |
|---|---:|---:|
| Extracción e indexación | 6 | 6 |
| Motor de búsqueda | 15 | 15 |
| Integración web con Flask | 9 | 9 |
| Total | 30 | 30 |

Se obtuvo un porcentaje de éxito del 100% en las
30 pruebas automatizadas realizadas.

#### Validación de la persistencia

Se realizaron múltiples ejecuciones del scraper y del
indexador para comprobar que la información permanece
almacenada en SQLite y que los documentos existentes
no se descargan ni se indexan innecesariamente.

También se comprobó la recuperación de archivos PDF
faltantes y la reindexación de documentos sin generar
fragmentos duplicados.

#### Validación de fuentes adicionales

Se registró una fuente adicional mediante el módulo
de administración de URLs:

https://fi-ing.unison.mx/actas-2000/

La fuente fue almacenada en SQLite y posteriormente
consultada por el scraper sin modificar el código
fuente del proyecto.

Durante esta comprobación se detectaron 15 enlaces
PDF relevantes y se omitieron 39 documentos existentes,
sin presentar errores ni realizar nuevas descargas.

#### Validación del motor de búsqueda

El sistema permite realizar búsquedas exactas y
aproximadas sobre los fragmentos de texto indexados.

Por ejemplo, la consulta "ingeneria" permite encontrar
la palabra "ingeniería" con una similitud del 94.74%,
mediante el algoritmo de Levenshtein.

Los resultados se ordenan por relevancia y presentan
el título del documento, porcentaje de similitud,
contexto, página y enlace al PDF original.

### 18. Limitaciones y mejoras futuras

- La cantidad de páginas exploradas y documentos
  descargados está limitada mediante parámetros
  configurables.
- El filtrado de enlaces está orientado a la estructura
  del sitio de actas de la Universidad de Sonora.
- Los documentos escaneados que no contienen texto
  extraíble requieren tecnologías OCR.
- La búsqueda aproximada compara secuencias con la
  misma cantidad de palabras que la consulta.
- Las frases que atraviesan páginas o límites de
  fragmentos pueden no recuperarse completamente.
- La administración de fuentes se realiza mediante
  la terminal.
- La aplicación Flask está configurada para su
  ejecución local con fines académicos.

Como mejoras futuras se propone incorporar OCR,
administración de fuentes desde la interfaz web,
optimización de las búsquedas y ampliación de la
colección de documentos indexados.

### 19. Conclusión

El proyecto Buscador de Actas integra técnicas de
web scraping, descarga automatizada de documentos PDF,
almacenamiento persistente mediante SQLite, extracción
e indexación de texto y búsqueda aproximada mediante
Levenshtein.

La integración de estas tecnologías permite consultar
el contenido de documentos institucionales mediante
una interfaz web desarrollada con Flask, Bootstrap,
HTML, CSS y JavaScript.

Las pruebas realizadas permitieron comprobar el
funcionamiento de los principales módulos, el manejo
de errores, la persistencia de la información y la
recuperación de resultados relevantes.

El sistema constituye una herramienta que facilita
la consulta de actas y acuerdos de la Universidad
de Sonora, reduciendo la necesidad de revisar
manualmente cada documento PDF.


### 20. Manual de usuario

Para conocer el funcionamiento de la aplicación web,
los modos de búsqueda y la interpretación de los
resultados, consultar el siguiente documento:

[Manual de usuario](docs/MANUAL_USUARIO.md)


### 21. Control de solicitudes HTTP y redirecciones

El sistema cuenta con un módulo compartido llamado
`http_client.py`, encargado de gestionar las solicitudes
HTTP realizadas por el scraper y el descargador.

Este módulo incorpora las siguientes medidas:

- Validación de URLs.
- Consulta de las reglas de robots.txt.
- Pausas entre solicitudes.
- Tiempo de espera máximo de 30 segundos por solicitud.
- Límite de cinco redirecciones.
- Detección de ciclos de redirección.
- Bloqueo de redirecciones hacia otros dominios.
- Bloqueo de redirecciones de HTTPS a HTTP.

Estas medidas permiten realizar un recorrido controlado
y reducir las solicitudes innecesarias al servidor.
