
# Manual de usuario - Buscador de Actas

## 1. Introducción

El Buscador de Actas es una aplicación web que permite
consultar el contenido de actas y acuerdos de la
Universidad de Sonora mediante búsquedas exactas y
aproximadas.

## 2. Iniciar la aplicación

Desde la terminal, ubicarse en la carpeta principal
del proyecto y activar el entorno de Python correspondiente.

Ejecutar el siguiente comando:

```bash
python app.py
```

Abrir un navegador web e ingresar a:

http://127.0.0.1:5000

Para una instalación nueva, consultar primero las
instrucciones de configuración, descarga e indexación
incluidas en el archivo README.md.

## 3. Página principal

La página principal presenta las estadísticas de los
documentos registrados, descargados e indexados,
los fragmentos disponibles y las fuentes activas.

También contiene un formulario para realizar búsquedas.

## 4. Búsqueda exacta

1. Escribir una palabra o frase.
2. Seleccionar el modo de búsqueda exacta.
3. Presionar el botón Buscar documentos.
4. Consultar los resultados obtenidos.

Ejemplo: consejo divisional.

La búsqueda exacta encuentra coincidencias sobre el
texto normalizado y presenta una similitud del 100%.

## 5. Búsqueda aproximada

1. Escribir una palabra o frase.
2. Seleccionar el modo de búsqueda aproximada.
3. Establecer el porcentaje mínimo de similitud.
4. Presionar el botón Buscar documentos.

Ejemplo: ingeneria.

El sistema puede encontrar la palabra ingeniería
con una similitud del 94.74%, utilizando Levenshtein.

## 6. Interpretación de resultados

Cada resultado presenta:

- Título del documento.
- Porcentaje de similitud.
- Tipo de coincidencia.
- Número de página.
- Distancia de Levenshtein.
- Texto coincidente.
- Fragmento de contexto.
- Enlace al documento PDF original.

Los resultados se ordenan por relevancia.

## 7. Consultar el documento original

Presionar el botón Ver PDF original para acceder
al documento publicado por la Universidad de Sonora.

También es posible utilizar el botón Ir a la página
para intentar abrir directamente la página donde
se encontró la coincidencia.

## 8. Consultas sin resultados

Cuando no existen coincidencias, el sistema muestra
un mensaje informativo.

Se recomienda revisar la escritura, utilizar otras
palabras o reducir el porcentaje mínimo de similitud.

## 9. Limpiar la búsqueda

Presionar el botón Limpiar para regresar al estado
inicial del formulario y realizar una nueva consulta.

## 10. Ayuda

El botón Ayuda proporciona información sobre los
modos de búsqueda y el funcionamiento del sistema.

## 11. Finalizar la aplicación

Para detener el servidor Flask, regresar a la
terminal y presionar Ctrl + C.
