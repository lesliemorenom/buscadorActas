
# Revisión técnica del proyecto Buscador de Actas

## 1. Objetivo de la revisión

Revisar la documentación, la estructura del proyecto y las
instrucciones de instalación y uso del sistema Buscador de Actas,
con la finalidad de identificar fortalezas y oportunidades de mejora.

## 2. Elementos revisados

- Instrucciones de instalación y configuración.
- Dependencias del proyecto.
- Estructura y organización del código.
- Configuración de la base de datos SQLite.
- Administración de fuentes URL.
- Descarga e indexación de documentos PDF.
- Motor de búsqueda exacta y aproximada.
- Manual de usuario.
- Instrucciones de ejecución de Flask.
- Documentación de pruebas automatizadas.

## 3. Observaciones

- El proyecto presenta una estructura modular que facilita
  la comprensión y el mantenimiento del código.

- El archivo README.md contiene instrucciones para instalar
  las dependencias, configurar la base de datos y ejecutar
  los diferentes módulos del sistema.

- La administración de fuentes URL permite incorporar nuevas
  páginas sin necesidad de modificar el código fuente.

- El almacenamiento persistente mediante SQLite permite
  conservar la información entre diferentes ejecuciones.

- La implementación de límites de navegación y descarga
  contribuye a realizar consultas controladas al sitio web.

- El motor de búsqueda incorpora coincidencias exactas y
  aproximadas mediante el algoritmo de Levenshtein, lo que
  permite encontrar resultados incluso cuando existen
  errores de escritura.

- La interfaz desarrollada con Flask y Bootstrap facilita
  la consulta y visualización de los documentos.

- El manual de usuario complementa la documentación técnica
  y facilita la utilización del buscador.

- Los resultados documentados reportan 41 documentos
  indexados, 409 fragmentos disponibles para búsqueda
  y 38 pruebas automatizadas satisfactorias.

## 4. Recomendaciones

Como posibles mejoras futuras del sistema, se recomienda:

- Incorporar reconocimiento óptico de caracteres (OCR)
  para procesar documentos PDF escaneados.

- Implementar filtros de búsqueda por año o fecha
  de publicación de las actas.

- Incorporar una interfaz gráfica para administrar
  las fuentes URL registradas.

- Agregar opciones para exportar los resultados
  de búsqueda.

- Mantener actualizada la documentación conforme
  se incorporen nuevas funcionalidades.

## 5. Conclusión

El proyecto presenta una solución organizada para la descarga,
indexación y búsqueda de documentos PDF correspondientes a
las actas de la Universidad de Sonora.

La separación de responsabilidades entre los módulos, el uso
de almacenamiento persistente y la implementación de pruebas
automatizadas favorecen el mantenimiento y la confiabilidad
del sistema.

Las recomendaciones planteadas representan oportunidades
de mejora para futuras versiones del proyecto.

