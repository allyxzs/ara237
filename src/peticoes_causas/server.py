"""Servidor local do ARA 237 — só 127.0.0.1:2370, biblioteca padrão."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import AGENTE, PORTA, avaliar, demo
from .web import pagina


def criar_servidor(porta: int = PORTA) -> ThreadingHTTPServer:
    class Manipulador(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silêncio no terminal
            pass

        def _enviar(self, corpo: bytes, tipo: str, status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _json(self, dados: dict, status: int = 200) -> None:
            self._enviar(json.dumps(dados, ensure_ascii=False).encode(),
                         "application/json; charset=utf-8", status)

        def do_GET(self) -> None:
            if self.path == "/api/health":
                self._json({"ok": True, "agente": AGENTE, "porta": PORTA})
            elif self.path == "/api/demo":
                self._json(demo())
            elif self.path in ("/", "/index.html"):
                self._enviar(pagina().encode(), "text/html; charset=utf-8")
            else:
                self._json({"erro": "rota não encontrada"}, 404)

        def do_POST(self) -> None:
            if self.path != "/api/avaliar":
                self._json({"erro": "rota não encontrada"}, 404)
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tamanho) or b"{}")
                self._json(avaliar(dados))
            except (ValueError, TypeError) as exc:
                self._json({"erro": f"JSON inválido: {exc}"}, 400)

    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta: int = PORTA) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 237 Petições & Causas em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
