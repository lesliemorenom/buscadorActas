
import unittest

from unittest.mock import patch

from app import app


ESTADISTICAS = {
    "registrados": 1,
    "descargados": 1,
    "indexados": 1,
    "fragmentos": 1,
    "fuentes": 1
}


FRAGMENTOS = [
    {
        "fragmento_id": 1,
        "documento_id": 1,
        "titulo": "ACTA DE PRUEBA",
        "numero_pagina": 1,
        "numero_fragmento": 1,
        "texto_original": "Consejo Divisional de Ingeniería.",
        "texto_normalizado": "consejo divisional de ingenieria",
        "url_original": "https://example.com/acta.pdf",
        "ruta_local": "data/pdfs/acta.pdf"
    }
]


class PruebasWeb(unittest.TestCase):

    def setUp(self):

        app.config["TESTING"] = True

        self.cliente = app.test_client()

        estadisticas = patch(
            "app.obtener_estadisticas",
            return_value=ESTADISTICAS
        )

        fragmentos = patch(
            "src.search.obtener_fragmentos_indexados",
            return_value=FRAGMENTOS
        )

        estadisticas.start()
        fragmentos.start()

        self.addCleanup(estadisticas.stop)
        self.addCleanup(fragmentos.stop)

    def test_pagina_principal(self):

        respuesta = self.cliente.get("/")

        self.assertEqual(respuesta.status_code, 200)

        self.assertIn(
            "Buscador de Actas",
            respuesta.get_data(as_text=True)
        )

    def test_busqueda_exacta(self):

        respuesta = self.cliente.get(
            "/",
            query_string={
                "consulta": "ingenieria",
                "modo": "exacta"
            }
        )

        contenido = respuesta.get_data(as_text=True)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("ACTA DE PRUEBA", contenido)
        self.assertIn("100.00%", contenido)

    def test_busqueda_aproximada(self):

        respuesta = self.cliente.get(
            "/",
            query_string={
                "consulta": "ingeneria",
                "modo": "aproximada",
                "similitud": 80
            }
        )

        contenido = respuesta.get_data(as_text=True)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("ACTA DE PRUEBA", contenido)
        self.assertIn("94.74%", contenido)

    def test_consulta_vacia(self):

        respuesta = self.cliente.get(
            "/",
            query_string={"consulta": "   "}
        )

        self.assertIn(
            "Escribe una palabra o frase válida.",
            respuesta.get_data(as_text=True)
        )

    def test_sin_resultados(self):

        respuesta = self.cliente.get(
            "/",
            query_string={"consulta": "xyzabc123456"}
        )

        self.assertIn(
            "No se encontraron coincidencias",
            respuesta.get_data(as_text=True)
        )

    def test_similitud_invalida(self):

        respuesta = self.cliente.get(
            "/",
            query_string={
                "consulta": "acta",
                "similitud": 110
            }
        )

        self.assertIn(
            "La similitud debe estar entre 0 y 100.",
            respuesta.get_data(as_text=True)
        )

    def test_limite_invalido(self):

        respuesta = self.cliente.get(
            "/",
            query_string={
                "consulta": "acta",
                "limite": 0
            }
        )

        self.assertIn(
            "El límite debe estar entre 1 y 100.",
            respuesta.get_data(as_text=True)
        )

    def test_enlace_original(self):

        respuesta = self.cliente.get(
            "/",
            query_string={"consulta": "ingenieria"}
        )

        contenido = respuesta.get_data(as_text=True)

        self.assertIn(
            "https://example.com/acta.pdf",
            contenido
        )

        self.assertIn(
            "https://example.com/acta.pdf#page=1",
            contenido
        )

    def test_archivos_estaticos(self):

        with self.cliente.get("/static/css/style.css") as css:
            self.assertEqual(css.status_code, 200)

        with self.cliente.get("/static/js/script.js") as js:
            self.assertEqual(js.status_code, 200)


if __name__ == "__main__":

    unittest.main(verbosity=2)
