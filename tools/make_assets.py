"""Gera print.png e demo.gif do ARA 237 com PIL (azul escuro/branco/vermelho)."""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
os.makedirs(ASSETS, exist_ok=True)
W, H = 1200, 750
FUNDO, CARTAO, TEXTO, SUAVE, VERMELHO, AZUL = (
    (7, 22, 51), (16, 42, 84), (244, 248, 255), (157, 185, 232),
    (255, 71, 87), (77, 163, 255))


def fonte(tamanho, negrito=False):
    nomes = ["DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        for nome in nomes:
            caminho = base + nome
            if os.path.exists(caminho):
                return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def quadro(assinaturas, pct):
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img)
    d.ellipse([880, -260, 1420, 280], fill=(20, 64, 126))
    for i, rotulo in enumerate(["Petição", "Assinaturas", "Texto avaliado", "local · 2370"]):
        x = 48 + i * 190
        cor = TEXTO if i == 0 else CARTAO
        d.rounded_rectangle([x, 36, x + 172, 78], 21, fill=cor)
        d.text((x + 86, 57), rotulo, font=fonte(17, i == 0),
               fill=FUNDO if i == 0 else SUAVE, anchor="mm")
    d.text((48, 104), "Iluminação segura na praça central", font=fonte(34, True), fill=TEXTO)
    d.text((48, 150), "Para: Prefeitura de Vila Esperança · revisar: contato exposto no texto",
           font=fonte(19), fill=SUAVE)
    d.rounded_rectangle([48, 196, 720, 560], 26, fill=CARTAO)
    d.text((84, 226), str(assinaturas), font=fonte(110, True), fill=TEXTO)
    d.text((400, 292), "de 1000 assinaturas", font=fonte(24), fill=SUAVE)
    d.rounded_rectangle([84, 372, 684, 398], 13, fill=(18, 41, 77))
    d.rounded_rectangle([84, 372, 84 + int(600 * pct / 100), 398], 13, fill=VERMELHO)
    for i, marco in enumerate([10, 25, 50, 75, 90, 100]):
        x = 84 + i * 108
        d.text((x, 416), f"{marco}%", font=fonte(17, pct >= marco),
               fill=(255, 139, 150) if pct >= marco else SUAVE)
    for i, (valor, rotulo) in enumerate([(f"{pct:.1f}%", "da meta"), ("352", "faltam"),
                                         ("11.7", "por dia"), ("100", "nota do texto")]):
        x = 84 + i * 152
        d.rounded_rectangle([x, 458, x + 138, 528], 16, fill=(24, 56, 105))
        d.text((x + 16, 468), valor, font=fonte(30, True), fill=TEXTO)
        d.text((x + 16, 502), rotulo, font=fonte(15), fill=SUAVE)
    d.rounded_rectangle([748, 196, 1152, 560], 26, fill=CARTAO)
    d.text((784, 226), "Texto avaliado", font=fonte(24, True), fill=TEXTO)
    itens = [("✓", "Pedido explícito", True), ("✓", "Destinatário citado", True),
             ("✓", "Dados concretos", True), ("✓", "Prazo definido", True),
             ("✓", "Tom respeitoso", True), ("✗", "Contato exposto no texto", False)]
    for i, (sinal, rotulo, ok) in enumerate(itens):
        y = 282 + i * 44
        d.text((784, y), sinal, font=fonte(22, True),
               fill=(61, 220, 132) if ok else VERMELHO)
        d.text((822, y + 2), rotulo, font=fonte(19), fill=TEXTO)
    d.text((48, 600), "ARA 237 · Petições & Causas — mobilização cidadã responsável, "
           "100% local", font=fonte(20, True), fill=TEXTO)
    d.text((48, 640), "duplicadas removidas · ritmo até o prazo · dados pessoais mascarados",
           font=fonte(18), fill=SUAVE)
    return img


def main():
    quadro(648, 64.8).save(os.path.join(ASSETS, "print.png"))
    quadros = [quadro(int(648 * (i + 1) / 12), 64.8 * (i + 1) / 12) for i in range(12)]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
