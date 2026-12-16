"""CLI do ARA 237: demo, avaliar, grafico, serve, --version."""
from __future__ import annotations

import json
import sys

from .core import VERSAO, avaliar, demo, grafico_svg
from .server import servir

AJUDA = """ARA 237 · Petições & Causas — mobilização cidadã responsável, local e privada.

Uso:
  ara237 demo                     petição fictícia avaliada (offline)
  ara237 avaliar <arquivo.json>   avalia texto, meta e assinaturas
  ara237 grafico [saida.svg]      gráfico SVG determinístico da demo
  ara237 serve                    página em http://127.0.0.1:2370
  ara237 --version
"""


def _resumo(r: dict) -> str:
    p, t = r["progresso"], r["avaliacao_texto"]
    linhas = [
        f"Petição: {r['titulo']}",
        f"Destinatário: {r['destinatario']}",
        f"Texto: {t['pontos']}/100 ({t['palavras']} palavras)",
    ]
    for a in t["achados"]:
        linhas.append(f"  {'✓' if a['ok'] else '✗'} {a['item']}"
                      + (f" — {a['dica']}" if a["dica"] else ""))
    linhas += [
        f"Assinaturas válidas: {p['validas']} de {p['meta']} ({p['percentual']}%)"
        f" · duplicadas removidas: {r['assinaturas']['duplicadas']}",
        f"Faltam {p['faltam']} em {p['dias_restantes']} dias"
        f" → ritmo de {p['ritmo_por_dia']} assinaturas/dia",
        "Cidades: " + " · ".join(f"{c['cidade']} ({c['assinaturas']})"
                                  for c in r["assinaturas"]["cidades"]),
        f"Veredito: {r['veredito']}",
        f"Ressalva: {r['ressalva']}",
    ]
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "ajuda"):
        print(AJUDA)
        return 0
    comando = args[0]
    if comando == "--version":
        print(f"ara237 {VERSAO}")
    elif comando == "demo":
        print(_resumo(demo()))
    elif comando == "avaliar":
        if len(args) < 2:
            print("uso: ara237 avaliar <arquivo.json>", file=sys.stderr)
            return 2
        with open(args[1], encoding="utf-8") as fh:
            print(_resumo(avaliar(json.load(fh))))
    elif comando == "grafico":
        svg = grafico_svg()
        if len(args) > 1:
            with open(args[1], "w", encoding="utf-8", newline="\n") as fh:
                fh.write(svg)
            print(f"gráfico escrito em {args[1]}")
        else:
            sys.stdout.write(svg)
    elif comando == "serve":
        servir()
    else:
        print(f"comando desconhecido: {comando}\n{AJUDA}", file=sys.stderr)
        return 2
    return 0
