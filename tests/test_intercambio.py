import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from intercambio_cultural import core  # noqa: E402
from intercambio_cultural.cli import main  # noqa: E402
from intercambio_cultural.server import fazer_handler  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertEqual((d["total_pessoas"], d["total_paises"],
                          d["total_conexoes"]), (8, 8, 27))
        self.assertEqual(d["sem_conexao"], [])

    def test_conexao_mais_forte(self):
        topo = core.demo()["conexoes"][0]
        self.assertEqual((topo["de"], topo["para"], topo["pontos"]),
                         ("Marina", "Yuki", 95))
        self.assertEqual(topo["idioma_ponte"], ["inglês"])
        self.assertEqual(len(topo["troca"]), 2)

    def test_mesmo_pais_nao_conecta(self):
        r = core.conectar({"pessoas": [
            {"nome": "A", "pais": "Brasil", "interesses": ["cinema"]},
            {"nome": "B", "pais": "Brasil", "interesses": ["cinema"]}]})
        self.assertEqual(r["total_conexoes"], 0)
        self.assertEqual(r["sem_conexao"], ["A", "B"])

    def test_horario_respeita_fusos(self):
        a = {"nome": "A", "fuso": -3}
        b = {"nome": "B", "fuso": 9}
        h = core.horario_encontro(a, b)
        self.assertEqual(h, {"utc": "00:00", "A": "21:00", "B": "09:00"})

    def test_validacao(self):
        with self.assertRaises(core.ErroIntercambio):
            core.conectar({"pessoas": [{"nome": "A", "pais": "Brasil"}]})
        with self.assertRaises(core.ErroIntercambio):
            core.conectar({"pessoas": [
                {"nome": "A", "pais": "Brasil", "fuso": 99},
                {"nome": "B", "pais": "Japão"}]})
        with self.assertRaises(core.ErroIntercambio):
            core.conectar({"pessoas": [
                {"nome": "A", "pais": "Brasil"}, {"nome": "a", "pais": "Japão"}]})

    def test_mascaramento(self):
        r = core.conectar({"pessoas": [
            {"nome": "A", "pais": "Brasil", "interesses": ["cinema"],
             "nota": "falar comigo token=segredo123 depois"},
            {"nome": "B", "pais": "Japão", "interesses": ["cinema"]}]})
        self.assertNotIn("segredo123", json.dumps(r, ensure_ascii=False))
        self.assertIn("••••", r["notas_mascaradas"]["A"])

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("Marina (Brasil) × Yuki (Japão)", core.grafico_svg())

    def test_cli_versao_e_erro(self):
        self.assertEqual(main(["--version"]), 0)
        self.assertEqual(main(["inexistente"]), 2)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health_demo_pagina(self):
        _, corpo = self._get("/api/health")
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara273", "porta": 2730})
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["total_conexoes"], 27)
        _, pagina = self._get("/")
        self.assertIn("Intercâmbio", pagina)
        self.assertIn('id="mapa"', pagina)

    def test_post_conectar_e_erro(self):
        dados = json.dumps({"pessoas": [
            {"nome": "A", "pais": "Brasil", "interesses": ["cinema"]},
            {"nome": "B", "pais": "Japão", "interesses": ["cinema"]}]}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/conectar", data=dados,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(json.loads(r.read())["total_conexoes"], 1)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/conectar", data=b"{}",
            headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
