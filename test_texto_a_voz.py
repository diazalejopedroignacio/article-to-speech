"""Pruebas locales. No descargan páginas ni envían peticiones a Google."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError

import main


class TestURL(unittest.TestCase):
    def test_anade_https(self):
        self.assertEqual(main.normalizar_url(" example.com "), "https://example.com")

    def test_conserva_http(self):
        self.assertEqual(
            main.normalizar_url("http://example.com"), "http://example.com"
        )

    def test_puerto_sin_esquema(self):
        self.assertEqual(
            main.normalizar_url("example.com:8080/a"), "https://example.com:8080/a"
        )

    def test_dominio_y_ruta(self):
        self.assertIsNone(main.validar_url("https://es.wikipedia.org/wiki/Python"))

    def test_formato_incorrecto(self):
        for url in (
            "",
            "hola",
            "https://",
            "ftp://example.com",
            "https://[",
            "https://a..com",
            "https://example.com:70000",
            "a b.com",
            "https://example.com:abc",
            "https://usuario@example.com",
        ):
            with self.subTest(url=url):
                self.assertIsNotNone(main.validar_url(main.normalizar_url(url)))


class TestTexto(unittest.TestCase):
    def test_referencias(self):
        self.assertEqual(main.limpiar_texto("Python [1][2] ."), "Python.")

    def test_puntuacion(self):
        self.assertEqual(main.limpiar_texto("¿ Hola ,   Pedro ?"), "¿Hola, Pedro?")

    def test_conserva_parrafos(self):
        self.assertEqual(main.limpiar_texto(" Uno.\n\n Dos. "), "Uno.\nDos.")

    def test_texto_valido(self):
        self.assertIsNone(main.validar_texto("Python 3.14"))

    def test_texto_invalido(self):
        for texto in ("", "    ", "123", "!!!", "😂"):
            with self.subTest(texto=texto):
                self.assertIsNotNone(main.validar_texto(texto))


class TestExtraccion(unittest.TestCase):
    def extraer(self, html):
        # Simula los bytes que leeríamos dentro de with urlopen(...).
        with patch("main.urlopen") as abrir:
            respuesta = abrir.return_value.__enter__.return_value
            respuesta.read.return_value = html.encode("utf-8")
            return main.extraer_articulo("https://example.com")

    def test_prioriza_article(self):
        html = "<h1>Python</h1><p>Fuera</p><article><p>Uno</p><p>Dos</p></article>"
        self.assertEqual(self.extraer(html), ("Python", "Uno\nDos"))

    def test_usa_main(self):
        html = "<title>Curso</title><p>Fuera</p><main><p>Dentro</p></main>"
        self.assertEqual(self.extraer(html), ("Curso", "Dentro"))

    def test_sin_titulo(self):
        self.assertEqual(
            self.extraer("<p>Hola</p>"), (main.TITULO_PREDETERMINADO, "Hola")
        )

    def test_descarta_referencia_y_menu(self):
        html = '<nav><p>Menu</p></nav><p>Hola<sup class="reference">[a]</sup>.</p>'
        self.assertEqual(self.extraer(html)[1], "Hola.")

    def test_sin_parrafos(self):
        self.assertEqual(self.extraer("<h1>Hola</h1>"), ("Hola", ""))


class TestNombre(unittest.TestCase):
    def test_titulo_con_acentos(self):
        nombre = main.generar_nombre_archivo("¿Qué es Python?")
        self.assertRegex(nombre, r"^que_es_python_\d{8}_\d{6}\.mp3$")

    def test_titulo_sin_letras(self):
        self.assertTrue(main.generar_nombre_archivo("!!!").startswith("articulo_"))

    def test_limite(self):
        nombre = main.generar_nombre_archivo("a" * 250)
        self.assertEqual(len(nombre.split("_")[0]), 100)


class TestAudio(unittest.TestCase):
    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name) / "audios"
        parche = patch("main.CARPETA_AUDIOS", self.carpeta)
        parche.start()
        self.addCleanup(parche.stop)

    @patch("main.gTTS")
    def test_crea_carpeta_y_guarda(self, voz):
        voz.return_value.write_to_fp.side_effect = lambda archivo: archivo.write(
            b"prueba"
        )
        ruta = main.convertir_a_audio("Hola", "prueba.mp3")
        self.assertEqual(ruta, self.carpeta / "prueba.mp3")
        self.assertEqual(ruta.read_bytes(), b"prueba")
        voz.assert_called_once_with(text="Hola", lang="es", slow=False)

    @patch("main.gTTS")
    def test_no_sobrescribe(self, voz):
        self.carpeta.mkdir()
        original = self.carpeta / "audio.mp3"
        original.write_bytes(b"original")
        ruta = main.convertir_a_audio("Hola", "audio.mp3")
        self.assertEqual(ruta.name, "audio_2.mp3")
        self.assertEqual(original.read_bytes(), b"original")

    @patch("main.gTTS")
    def test_elimina_archivo_incompleto(self, voz):
        voz.return_value.write_to_fp.side_effect = main.gTTSError("Error simulado")
        with self.assertRaises(main.gTTSError):
            main.convertir_a_audio("Hola", "fallo.mp3")
        self.assertFalse((self.carpeta / "fallo.mp3").exists())


class TestConsola(unittest.TestCase):
    @patch("builtins.print")
    @patch("builtins.input", return_value="example.com")
    @patch("main.gTTS")
    @patch("main.urlopen")
    def test_error_http(self, abrir, voz, pedir, mostrar):
        abrir.side_effect = HTTPError("https://example.com", 403, "Forbidden", {}, None)
        main.main()
        voz.assert_not_called()
        mostrar.assert_any_call("Error HTTP: 403 - Forbidden")

    @patch("builtins.print")
    @patch("builtins.input", return_value="example.com")
    @patch("main.convertir_a_audio")
    @patch("main.extraer_articulo", return_value=("Curso", ""))
    def test_sin_contenido(self, extraer, convertir, pedir, mostrar):
        main.main()
        convertir.assert_not_called()


if __name__ == "__main__":
    unittest.main()
