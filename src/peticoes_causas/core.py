"""Núcleo do ARA 237 — Petições & Causas.

Mobilização cidadã responsável, 100% local: avalia o texto da petição
(pedido concreto, destinatário, prazo, tom), acompanha a meta de
assinaturas com ritmo necessário, detecta duplicadas e mascara dados
pessoais/segredos antes de qualquer compartilhamento. Nada é enviado
para fora: publicar a petição é decisão e ação do usuário, na
plataforma que ele escolher.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from datetime import date

VERSAO = "1.0.0"
AGENTE = "ara237"
PORTA = 2370
DATA_REFERENCIA = "2026-12-16"

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_TELEFONE = re.compile(r"(?:\+?55\s?)?(?:\(?\d{2}\)?\s?)?9?\d{4}[-.\s]?\d{4}")
_SEGREDO = re.compile(r"(?i)\b(?:token|senha|api[_-]?key|segredo)\s*[:=]\s*\S+")
_CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")

_VERBOS_PEDIDO = ("pedimos", "solicitamos", "requeremos", "exigimos",
                  "propomos", "queremos", "demandamos", "reivindicamos")
_OFENSAS = ("idiota", "burro", "corrupto", "ladrao", "vagabundo",
            "incompetente", "vergonha nacional", "canalha")
_MARCOS = (10, 25, 50, 75, 90, 100)


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c)).lower()


def mascarar(texto: str) -> str:
    """Mascara e-mail, telefone, CPF e segredos; nunca ecoa por inteiro."""
    texto = _SEGREDO.sub(lambda m: m.group(0).split("=")[0].split(":")[0] + "=•••", texto)
    texto = _EMAIL.sub(lambda m: m.group(0)[0] + "•••@" + m.group(0).split("@", 1)[1], texto)
    texto = _CPF.sub("•••.•••.•••-••", texto)
    texto = _TELEFONE.sub(lambda m: "•••" + m.group(0)[-2:], texto)
    return texto


def avaliar_texto(titulo: str, texto: str, destinatario: str) -> dict:
    """Pontua clareza e responsabilidade do texto (0–100) com achados."""
    plano = _sem_acento(texto)
    achados: list[dict] = []
    pontos = 0

    def item(ok: bool, peso: int, rotulo: str, dica: str) -> None:
        nonlocal pontos
        if ok:
            pontos += peso
        achados.append({"item": rotulo, "ok": ok, "dica": "" if ok else dica})

    item(any(v in plano for v in _VERBOS_PEDIDO), 20, "Pedido explícito",
         "Use um verbo de pedido claro: 'pedimos', 'solicitamos'…")
    item(bool(destinatario.strip()) and _sem_acento(destinatario).split()[0] in plano
         if destinatario.strip() else False, 15, "Destinatário citado no texto",
         "Cite no texto quem pode atender ao pedido (órgão, cargo, empresa).")
    item(bool(re.search(r"\b\d+\s*(dias|meses|anos|%|reais|pessoas|moradores|alunos)\b", plano))
         or bool(re.search(r"\b(19|20)\d{2}\b", plano)), 15, "Dados concretos",
         "Inclua números verificáveis: quantas pessoas, desde quando, quanto custa.")
    item(bool(re.search(r"(prazo|ate o dia|ate \d|em \d+ dias|neste ano|neste semestre)", plano)),
         10, "Prazo ou horizonte", "Diga quando espera resposta ou execução.")
    palavras = len(texto.split())
    item(60 <= palavras <= 450, 10, "Extensão legível (60–450 palavras)",
         f"Texto com {palavras} palavras; petições curtas e diretas assinam mais.")
    item(len(titulo.split()) >= 4 and not titulo.isupper(), 10, "Título claro",
         "Título com o pedido em poucas palavras, sem CAIXA ALTA.")
    ofensas = [o for o in _OFENSAS if o in plano]
    item(not ofensas, 10, "Tom respeitoso",
         "Retire ofensas (" + ", ".join(ofensas) + "); ataque pessoal enfraquece a causa.")
    gritos = len(re.findall(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{4,}\b", texto))
    item(gritos <= 2 and texto.count("!") <= 3, 10, "Sem gritos tipográficos",
         "Menos CAIXA ALTA e exclamações: firmeza não precisa de grito.")
    return {"pontos": pontos, "palavras": palavras, "achados": achados,
            "ofensas": ofensas}


def analisar_assinaturas(assinaturas: list[dict]) -> dict:
    """Conta válidas, duplicadas (nome+cidade) e cidades mais presentes."""
    vistas: set[tuple[str, str]] = set()
    validas, duplicadas = 0, 0
    cidades: Counter[str] = Counter()
    por_dia: Counter[str] = Counter()
    for a in assinaturas:
        chave = (_sem_acento(str(a.get("nome", "")).strip()),
                 _sem_acento(str(a.get("cidade", "")).strip()))
        if not chave[0]:
            continue
        if chave in vistas:
            duplicadas += 1
            continue
        vistas.add(chave)
        validas += 1
        if a.get("cidade"):
            cidades[str(a["cidade"])] += 1
        if a.get("data"):
            por_dia[str(a["data"])] += 1
    return {"validas": validas, "duplicadas": duplicadas,
            "cidades": [{"cidade": c, "assinaturas": n}
                        for c, n in cidades.most_common(5)],
            "por_dia": [{"data": d, "assinaturas": por_dia[d]}
                        for d in sorted(por_dia)]}


def progresso(meta: int, validas: int, dias_restantes: int) -> dict:
    meta = max(int(meta), 1)
    pct = round(100.0 * validas / meta, 1)
    faltam = max(meta - validas, 0)
    ritmo = round(faltam / dias_restantes, 1) if dias_restantes > 0 and faltam else 0.0
    marcos = [{"marco": m, "atingido": pct >= m,
               "assinaturas": -(-meta * m // 100)} for m in _MARCOS]
    proximo = next((m for m in marcos if not m["atingido"]), None)
    return {"meta": meta, "validas": validas, "faltam": faltam,
            "percentual": pct, "dias_restantes": dias_restantes,
            "ritmo_por_dia": ritmo, "marcos": marcos, "proximo_marco": proximo}


def avaliar(peticao: dict) -> dict:
    """Avaliação completa e determinística de uma petição (dict JSON)."""
    titulo = str(peticao.get("titulo", "")).strip()
    texto = str(peticao.get("texto", ""))
    destinatario = str(peticao.get("destinatario", ""))
    hoje = date.fromisoformat(str(peticao.get("hoje", DATA_REFERENCIA)))
    prazo = peticao.get("prazo")
    dias = (date.fromisoformat(str(prazo)) - hoje).days if prazo else 30
    texto_av = avaliar_texto(titulo, texto, destinatario)
    assin = analisar_assinaturas(list(peticao.get("assinaturas", [])))
    prog = progresso(int(peticao.get("meta", 1000)), assin["validas"], dias)
    prontidao = []
    prontidao.append({"item": "Texto avaliado acima de 70", "ok": texto_av["pontos"] >= 70})
    prontidao.append({"item": "Destinatário definido", "ok": bool(destinatario.strip())})
    prontidao.append({"item": "Meta definida", "ok": int(peticao.get("meta", 0)) > 0})
    prontidao.append({"item": "Sem dados pessoais no texto",
                      "ok": mascarar(texto) == texto})
    prontidao.append({"item": "Prazo no futuro", "ok": dias > 0})
    pronta = all(p["ok"] for p in prontidao)
    return {
        "agente": AGENTE, "titulo": mascarar(titulo),
        "destinatario": mascarar(destinatario),
        "texto_mascarado": mascarar(texto),
        "avaliacao_texto": texto_av, "assinaturas": assin,
        "progresso": prog, "prontidao": prontidao,
        "pronta_para_publicar": pronta,
        "veredito": ("pronta para publicar" if pronta else "revisar antes de publicar"),
        "ressalva": ("Mobilização cidadã responsável: confira os fatos citados, "
                     "não exponha dados pessoais de terceiros e lembre que "
                     "assinatura em petição não substitui canais oficiais "
                     "(ouvidoria, Câmara, Ministério Público) nem é voto."),
    }


def demo() -> dict:
    """Petição fictícia fixa (bairro inventado) — determinística offline."""
    cidades = ["Vila Esperança", "Jardim Aurora", "Alto da Serra", "Vila Esperança"]
    assinaturas = []
    for i in range(1, 649):
        assinaturas.append({
            "nome": f"Moradora fictícia {i:03d}" if i % 2 else f"Morador fictício {i:03d}",
            "cidade": cidades[i % len(cidades)],
            "data": f"2026-12-{1 + i % 15:02d}",
        })
    assinaturas += [dict(assinaturas[0]), dict(assinaturas[1])]  # 2 duplicadas
    return avaliar({
        "titulo": "Iluminação segura na praça central da Vila Esperança",
        "destinatario": "Prefeitura de Vila Esperança",
        "texto": (
            "Nós, moradores da Vila Esperança, pedimos à Prefeitura de Vila "
            "Esperança a troca das 14 luminárias queimadas da praça central e "
            "a poda das árvores que cobrem os postes. Desde 2025 a praça fica "
            "escura depois das 19h, e cerca de 800 pessoas usam o local para "
            "caminhar, esperar ônibus e levar as crianças ao parquinho. "
            "Solicitamos resposta em 30 dias e a execução neste semestre, com "
            "cronograma público afixado na praça. Contato da comissão: "
            "comissao@exemplo.org ou (11) 98765-4321."
        ),
        "meta": 1000, "prazo": "2027-01-15", "hoje": DATA_REFERENCIA,
        "assinaturas": assinaturas,
    })


def grafico_svg(resultado: dict | None = None) -> str:
    r = resultado or demo()
    p = r["progresso"]
    largura_barra = 640
    preenchido = min(largura_barra, round(largura_barra * p["percentual"] / 100))
    linhas = []
    for i, m in enumerate(p["marcos"]):
        y = 210 + i * 34
        cor = "#ff4757" if m["atingido"] else "#33507e"
        linhas.append(
            f'<text x="60" y="{y + 5}" fill="#dbe7ff" font-size="15">'
            f'marco {m["marco"]}% · {m["assinaturas"]} assinaturas</text>'
            f'<rect x="430" y="{y - 12}" width="270" height="16" rx="8" fill="#12294d"/>'
            f'<rect x="430" y="{y - 12}" width="{round(270 * m["marco"] / 100)}" '
            f'height="16" rx="8" fill="{cor}"/>'
            f'<text x="712" y="{y + 5}" fill="{"#ff8b96" if m["atingido"] else "#7d97bd"}" '
            f'font-size="15">{"atingido" if m["atingido"] else "pendente"}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="460" viewBox="0 0 800 460">
<rect width="800" height="460" fill="#071633"/>
<text x="60" y="58" fill="#ffffff" font-size="26" font-family="sans-serif" font-weight="bold">ARA 237 · Petições &amp; Causas</text>
<text x="60" y="88" fill="#9db9e8" font-size="15" font-family="sans-serif">{r["titulo"]}</text>
<text x="60" y="150" fill="#ffffff" font-size="54" font-family="sans-serif" font-weight="bold">{p["validas"]}</text>
<text x="230" y="150" fill="#9db9e8" font-size="17" font-family="sans-serif">de {p["meta"]} assinaturas · {p["percentual"]}% · faltam {p["faltam"]} ({p["ritmo_por_dia"]}/dia)</text>
<rect x="60" y="168" width="{largura_barra}" height="18" rx="9" fill="#12294d"/>
<rect x="60" y="168" width="{preenchido}" height="18" rx="9" fill="#ff4757"/>
{chr(10).join(linhas)}
<text x="60" y="438" fill="#7d97bd" font-size="13" font-family="sans-serif">texto avaliado: {r["avaliacao_texto"]["pontos"]}/100 · duplicadas removidas: {r["assinaturas"]["duplicadas"]} · demo fictícia local</text>
</svg>
'''
