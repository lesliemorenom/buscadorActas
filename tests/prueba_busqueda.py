
import unittest

from unittest.mock import patch

from src.search import (
    preparar_consulta,
    contar_coincidencias_exactas,
    calcular_similitud,
    encontrar_mejor_coincidencia,
    generar_contexto,
    buscar
)


# Datos simulados para pruebas independientes
# de los documentos descargados.

def crear_fragmento(
    fragmento_id,
    documento_id,
    titulo,
    pagina,
    texto
):

    return {
        "fragmento_id": fragmento_id,
        "documento_id": documento_id,
        "titulo": titulo,
        "numero_pagina": pagina,
        "numero_fragmento": fragmento_id,
        "texto_original": texto,
        "texto_normalizado": preparar_consulta(texto),
        "url_original": (
            f"https://example.com/acta{documento_id}.pdf"
        ),
        "ruta_local": (
            f"data/pdfs/acta{documento_id}.pdf"
        )
    }


FRAGMENTOS = [
    crear_fragmento(
        1, 1, "ACTA 1", 1,
        "Consejo Divisional de Ingeniería."
    ),
    crear_fragmento(
        2, 1, "ACTA 1", 2,
        "Facultad de Ingeniería."
    ),
    crear_fragmento(
        3, 2, "ACTA 2", 1,
        "Departamento de Ingeniería Civil."
    ),
    crear_fragmento(
        4, 3, "ACTA 3", 1,
        "Aprobación de proyectos académicos."
    )
]


class PruebasBusqueda(unittest.TestCase):

    def test_normalizacion(self):

        self.assertEqual(
            preparar_consulta("  INGENIERÍA. "),
            "ingenieria"
        )

        self.assertEqual(
            preparar_consulta("Año"),
            "año"
        )

    def test_coincidencia_exacta(self):

        self.assertEqual(
            contar_coincidencias_exactas(
                "acta",
                "acta del consejo acta ordinaria"
            ),
            2
        )

        self.assertEqual(
            contar_coincidencias_exactas(
                "acta",
                "actas del consejo"
            ),
            0
        )

    def test_levenshtein(self):

        self.assertAlmostEqual(
            calcular_similitud(
                "ingeneria",
                "ingenieria"
            ),
            94.736842,
            places=5
        )

    def test_frase_aproximada(self):

        resultado = encontrar_mejor_coincidencia(
            "consejo divicional",
            "sesion del consejo divisional"
        )

        self.assertEqual(
            resultado["texto_coincidente"],
            "consejo divisional"
        )

        self.assertEqual(
            resultado["distancia"],
            1
        )

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=FRAGMENTOS
    )
    def test_busqueda_exacta(self, mock):

        respuesta = buscar("ingeniería")

        self.assertEqual(
            respuesta["total_documentos"],
            2
        )

        self.assertEqual(
            respuesta["total_fragmentos"],
            3
        )

        self.assertTrue(
            all(
                r["similitud"] == 100
                for r in respuesta["resultados"]
            )
        )

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=FRAGMENTOS
    )
    def test_busqueda_aproximada(self, mock):

        exacta = buscar("ingeneria")

        aproximada = buscar(
            "ingeneria",
            modo="aproximada"
        )

        self.assertEqual(
            exacta["total_documentos"],
            0
        )

        self.assertEqual(
            aproximada["total_documentos"],
            2
        )

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=FRAGMENTOS
    )
    def test_umbral(self, mock):

        respuesta = buscar(
            "ingeneria",
            modo="aproximada",
            similitud_minima=95
        )

        self.assertEqual(
            respuesta["total_documentos"],
            0
        )

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=FRAGMENTOS
    )
    def test_agrupacion(self, mock):

        respuesta = buscar("ingenieria")

        resultados = respuesta["resultados"]

        ids = [
            r["documento_id"]
            for r in resultados
        ]

        self.assertEqual(
            len(ids),
            len(set(ids))
        )

        self.assertEqual(
            sum(
                r["fragmentos_coincidentes"]
                for r in resultados
            ),
            respuesta["total_fragmentos"]
        )

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=[
            crear_fragmento(
                5, 3, "ACTA 3", 1,
                "Departamento de ingenieria."
            ),
            crear_fragmento(
                6, 4, "ACTA 4", 1,
                "Departamento de ingeneria."
            )
        ]
    )
    def test_ordenamiento(self, mock):

        respuesta = buscar(
            "ingenieria",
            modo="aproximada"
        )

        resultados = respuesta["resultados"]

        self.assertEqual(
            len(resultados),
            2
        )

        self.assertEqual(
            resultados[0]["similitud"],
            100
        )

        self.assertGreater(
            resultados[0]["similitud"],
            resultados[1]["similitud"]
        )

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=FRAGMENTOS
    )
    def test_limite(self, mock):

        respuesta = buscar(
            "ingenieria",
            limite=1
        )

        self.assertEqual(
            respuesta["total_documentos"],
            2
        )

        self.assertEqual(
            len(respuesta["resultados"]),
            1
        )

    def test_consulta_vacia(self):

        respuesta = buscar("   ")

        self.assertEqual(
            respuesta["resultados"],
            []
        )

    def test_validaciones(self):

        with self.assertRaises(ValueError):
            buscar("a" * 201)

        with self.assertRaises(ValueError):
            buscar("acta", limite=0)

        with self.assertRaises(ValueError):
            buscar("acta", modo="incorrecto")

        with self.assertRaises(ValueError):
            buscar("acta", similitud_minima=110)

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=FRAGMENTOS
    )
    def test_sin_resultados(self, mock):

        respuesta = buscar(
            "xyzabc123456",
            modo="aproximada"
        )

        self.assertEqual(
            respuesta["total_documentos"],
            0
        )

    def test_contexto(self):

        contexto = generar_contexto(
            "Facultad de Ingeniería de la Universidad",
            "ingenieria",
            palabras_alrededor=1
        )

        self.assertIn(
            "Ingeniería",
            contexto
        )

    @patch(
        "src.search.obtener_fragmentos_indexados",
        return_value=FRAGMENTOS
    )
    def test_enlaces_originales(self, mock):

        respuesta = buscar("ingenieria")

        for resultado in respuesta["resultados"]:

            self.assertTrue(
                resultado["url_original"].endswith(".pdf")
            )

            self.assertTrue(
                resultado["url_pagina"].endswith(
                    f"#page={resultado['numero_pagina']}"
                )
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
