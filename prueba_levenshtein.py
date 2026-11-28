
import Levenshtein

# Palabras que vamos a comparar
palabra_original = "feria"
palabra_buscada = "fiera"

# Calcular la distancia de Levenshtein
distancia = Levenshtein.distance(
    palabra_original,
    palabra_buscada
)

# Calcular la similitud entre las palabras
similitud = Levenshtein.ratio(
    palabra_original,
    palabra_buscada
)

# Mostrar los resultados
print("PRUEBA DE LEVENSHTEIN")
print("----------------------------")
print(f"Palabra original: {palabra_original}")
print(f"Palabra buscada: {palabra_buscada}")
print(f"Distancia: {distancia}")
print(f"Similitud: {similitud * 100:.2f}%")
