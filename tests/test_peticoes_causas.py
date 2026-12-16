import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from peticoes_causas.core import (analisar_assinaturas, avaliar, avaliar_texto,
                                  demo, grafico_svg, mascarar, progresso)
from peticoes_causas.server import criar_servidor
from peticoes_causas.web import pagina


class TestTexto(unittest.TestCase):
    def test_texto_bom_pontua_alto(self):
        r = demo()["avaliacao_texto"]
        self.assertGreaterEqual(r["pontos"], 80)

    def test_ofensa_e_grito_penalizam(self):
        r = avaliar_texto("TÍTULO", "ESSE PREFEITO IDIOTA TEM QUE SAIR!!! " * 5,
                          "Prefeitura")
        self.assertIn("idiota", r["ofensas"])
        self.assertLess(r["pontos"], 50)

    def test_sem_pedido_explicito(self):
        r = avaliar_texto("Uma praça melhor para todos nós",
                          "A praça está escura e perigosa para todos.", "Prefeitura")
        item = next(a for a in r["achados"] if a["item"] == "Pedido explícito")
        self.assertFalse(item["ok"])


class TestAssinaturas(unittest.TestCase):
    def test_duplicadas_removidas(self):
        r = analisar_assinaturas([
            {"nome": "Ana", "cidade": "Vila"}, {"nome": "ana", "cidade": "vila"},
            {"nome": "Beto", "cidade": "Vila"}, {"nome": "", "cidade": "Vila"}])
        self.assertEqual((r["validas"], r["duplicadas"]), (2, 1))

    def test_demo_contagem(self):
        r = demo()
        self.assertEqual(r["assinaturas"]["validas"], 648)
        self.assertEqual(r["assinaturas"]["duplicadas"], 2)

    def test_progresso_e_ritmo(self):
        p = progresso(1000, 648, 30)
        self.assertEqual(p["percentual"], 64.8)
        self.assertEqual(p["faltam"], 352)
        self.assertAlmostEqual(p["ritmo_por_dia"], 11.7)
        self.assertEqual(p["proximo_marco"]["marco"], 75)

    def test_meta_atingida(self):
        p = progresso(100, 120, 10)
        self.assertEqual(p["faltam"], 0)
        self.assertIsNone(p["proximo_marco"])


class TestMascaramento(unittest.TestCase):
    def test_email_telefone_cpf_token(self):
        s = mascarar("fale com ana@exemplo.org, (11) 98765-4321, "
                     "CPF 123.456.789-00, token=abc123secreto")
        self.assertNotIn("ana@exemplo.org", s)
        self.assertNotIn("98765", s)
        self.assertNotIn("123.456.789-00", s)
        self.assertNotIn("abc123secreto", s)

    def test_demo_mascara_contato(self):
        self.assertNotIn("comissao@exemplo.org", demo()["texto_mascarado"])


class TestDemoGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(json.dumps(demo(), sort_keys=True),
                         json.dumps(demo(), sort_keys=True))

    def test_grafico_deterministico_e_conteudo(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("648", grafico_svg())
        self.assertIn("marco 75%", grafico_svg())

    def test_pagina_tem_heroi(self):
        html = pagina()
        self.assertIn("2370", html)
        self.assertIn("Texto avaliado", html)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode()

    def test_health(self):
        _, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(dados, {"ok": True, "agente": "ara237", "porta": 2370})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["progresso"]["validas"], 648)
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Petições", html)

    def test_post_avaliar(self):
        corpo = json.dumps({"titulo": "Mais ônibus no bairro Jardim Aurora",
                            "destinatario": "Secretaria de Transportes",
                            "texto": "Pedimos à Secretaria de Transportes mais "
                                     "ônibus para 2000 moradores em 60 dias.",
                            "meta": 500, "assinaturas": []}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/avaliar", data=corpo,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            dados = json.loads(r.read())
        self.assertEqual(dados["progresso"]["meta"], 500)


if __name__ == "__main__":
    unittest.main()
