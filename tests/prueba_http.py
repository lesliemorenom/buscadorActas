
import unittest

from unittest.mock import patch, Mock

from src.http_client import solicitar_http


def crear_respuesta(codigo, destino=None):

    respuesta = Mock()

    respuesta.status_code = codigo
    respuesta.headers = {}

    if destino is not None:

        respuesta.headers["Location"] = destino

    return respuesta


class PruebasHTTP(unittest.TestCase):

    def setUp(self):

        pausa = patch("src.http_client.time.sleep")

        pausa.start()

        self.addCleanup(pausa.stop)

    @patch("src.http_client.requests.get")
    def test_solicitud_correcta(self, get):

        get.return_value = crear_respuesta(200)

        respuesta = solicitar_http(
            "https://example.com/actas/",
            verificar_robots=False
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(get.call_count, 1)

    @patch("src.http_client.requests.get")
    def test_redireccion_mismo_dominio(self, get):

        get.side_effect = [
            crear_respuesta(302, "/documento.pdf"),
            crear_respuesta(200)
        ]

        respuesta = solicitar_http(
            "https://example.com/actas/",
            verificar_robots=False
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(get.call_count, 2)

        self.assertEqual(
            get.call_args.args[0],
            "https://example.com/documento.pdf"
        )

    @patch("src.http_client.requests.get")
    def test_redireccion_otro_dominio(self, get):

        get.return_value = crear_respuesta(
            302,
            "https://otro-dominio.com/documento.pdf"
        )

        with self.assertRaisesRegex(
            ValueError,
            "otro dominio"
        ):

            solicitar_http(
                "https://example.com/actas/",
                verificar_robots=False
            )

        self.assertEqual(get.call_count, 1)

    @patch("src.http_client.requests.get")
    def test_redireccion_https_a_http(self, get):

        get.return_value = crear_respuesta(
            302,
            "http://example.com/documento.pdf"
        )

        with self.assertRaisesRegex(
            ValueError,
            "HTTPS a HTTP"
        ):

            solicitar_http(
                "https://example.com/actas/",
                verificar_robots=False
            )

        self.assertEqual(get.call_count, 1)

    @patch("src.http_client.requests.get")
    def test_ciclo_redirecciones(self, get):

        get.side_effect = [
            crear_respuesta(302, "/pagina2"),
            crear_respuesta(302, "/pagina1")
        ]

        with self.assertRaisesRegex(
            ValueError,
            "Ciclo"
        ):

            solicitar_http(
                "https://example.com/pagina1",
                verificar_robots=False
            )

        self.assertEqual(get.call_count, 2)

    @patch("src.http_client.requests.get")
    def test_limite_redirecciones(self, get):

        get.side_effect = [
            crear_respuesta(302, f"/pagina{i}")
            for i in range(1, 7)
        ]

        with self.assertRaisesRegex(
            ValueError,
            "Limite"
        ):

            solicitar_http(
                "https://example.com/inicio",
                verificar_robots=False
            )

        self.assertEqual(get.call_count, 6)

    @patch("src.http_client.requests.get")
    def test_redireccion_sin_destino(self, get):

        get.return_value = crear_respuesta(302)

        with self.assertRaisesRegex(
            ValueError,
            "sin URL de destino"
        ):

            solicitar_http(
                "https://example.com/actas/",
                verificar_robots=False
            )

    @patch("src.http_client.requests.get")
    @patch("src.http_client.obtener_reglas_robots")
    def test_acceso_no_permitido(self, robots, get):

        robots.return_value.can_fetch.return_value = False

        with self.assertRaisesRegex(
            ValueError,
            "Acceso no permitido"
        ):

            solicitar_http(
                "https://example.com/actas/"
            )

        get.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
