"""Página web do ARA 237 — azul escuro, branco e vermelho pontual.

Herói: número gigante de assinaturas + barra da meta com marcos.
Abaixo, o texto da petição avaliado item a item e as cidades.
"""
from __future__ import annotations

import json

from .core import demo

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 237 · Petições &amp; Causas</title>
<style>
:root{--fundo:#071633;--vidro:rgba(255,255,255,.06);--borda:rgba(255,255,255,.14);
--texto:#f4f8ff;--suave:#9db9e8;--vermelho:#ff4757;--azul:#4da3ff}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--texto);
background:radial-gradient(900px 500px at 85% -10%,#14407e 0,transparent 60%),
linear-gradient(160deg,#071633,#050f24);min-height:100vh;padding:28px}
.wrap{max-width:1080px;margin:auto}
nav{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px}
nav span{padding:7px 16px;border:1px solid var(--borda);border-radius:999px;
background:var(--vidro);font-size:14px;color:var(--suave)}
nav span.ativo{background:#fff;color:#071633;font-weight:700}
h1{font-size:30px;margin:0 0 4px}.sub{color:var(--suave);margin:0 0 24px}
.grade{display:grid;grid-template-columns:1.5fr 1fr;gap:18px}
@media(max-width:820px){.grade{grid-template-columns:1fr}}
.cartao{background:var(--vidro);border:1px solid var(--borda);border-radius:22px;
padding:24px;backdrop-filter:blur(8px)}
.numero{font-size:92px;font-weight:800;line-height:1;letter-spacing:-2px}
.numero small{font-size:22px;color:var(--suave);letter-spacing:0}
.barra{height:20px;background:#12294d;border-radius:999px;overflow:hidden;margin:18px 0 8px}
.barra i{display:block;height:100%;background:linear-gradient(90deg,var(--azul),var(--vermelho));
border-radius:999px;transition:width .8s}
.marcos{display:flex;justify-content:space-between;color:var(--suave);font-size:13px}
.marcos b{color:#ff8b96}
.pilulas{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
.pilula{background:rgba(255,255,255,.08);border-radius:14px;padding:10px 14px}
.pilula b{display:block;font-size:22px}.pilula span{color:var(--suave);font-size:12px}
h2{font-size:17px;margin:0 0 14px}
.item{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid rgba(255,255,255,.07);font-size:15px}
.item .ok{color:#3ddc84}.item .falta{color:var(--vermelho)}
.item small{display:block;color:var(--suave)}
.texto{line-height:1.65;color:#dbe7ff;font-size:15px}
.nota{margin-top:18px;color:var(--suave);font-size:13px;line-height:1.6}
textarea{width:100%;min-height:110px;background:rgba(0,0,0,.25);color:var(--texto);
border:1px solid var(--borda);border-radius:14px;padding:12px;font:inherit}
button{background:var(--vermelho);color:#fff;border:0;border-radius:999px;
padding:11px 22px;font-weight:700;cursor:pointer;margin-top:10px}
</style></head><body><div class="wrap">
<nav><span class="ativo">Petição</span><span>Assinaturas</span><span>Texto avaliado</span><span>127.0.0.1:2370 · local</span></nav>
<h1 id="titulo">…</h1><p class="sub" id="destino"></p>
<div class="grade">
<section class="cartao">
<div class="numero"><span id="validas">0</span> <small id="meta"></small></div>
<div class="barra"><i id="preenchido" style="width:0%"></i></div>
<div class="marcos" id="marcos"></div>
<div class="pilulas">
<div class="pilula"><b id="pct">–</b><span>da meta</span></div>
<div class="pilula"><b id="faltam">–</b><span>faltam</span></div>
<div class="pilula"><b id="ritmo">–</b><span>assinaturas/dia até o prazo</span></div>
<div class="pilula"><b id="dup">–</b><span>duplicadas removidas</span></div>
<div class="pilula"><b id="nota">–</b><span>nota do texto /100</span></div>
</div>
<p class="nota" id="cidades"></p>
</section>
<section class="cartao"><h2>Texto avaliado, item a item</h2><div id="achados"></div>
<p class="texto" id="texto"></p></section>
</div>
<section class="cartao" style="margin-top:18px"><h2>Avaliar outra petição (JSON)</h2>
<textarea id="entrada" aria-label="JSON da petição"></textarea>
<button id="avaliar">Avaliar localmente</button>
<p class="nota" id="ressalva"></p></section>
</div>
<script>
const $=id=>document.getElementById(id);
function mostrar(r){
  $("titulo").textContent=r.titulo;
  $("destino").textContent="Para: "+r.destinatario+" · "+r.veredito;
  $("validas").textContent=r.progresso.validas;
  $("meta").textContent="de "+r.progresso.meta+" assinaturas";
  $("preenchido").style.width=Math.min(100,r.progresso.percentual)+"%";
  $("marcos").innerHTML=r.progresso.marcos.map(m=>
    (m.atingido?"<b>":"<span>")+m.marco+"%"+(m.atingido?"</b>":"</span>")).join("");
  $("pct").textContent=r.progresso.percentual+"%";
  $("faltam").textContent=r.progresso.faltam;
  $("ritmo").textContent=r.progresso.ritmo_por_dia;
  $("dup").textContent=r.assinaturas.duplicadas;
  $("nota").textContent=r.avaliacao_texto.pontos;
  $("cidades").textContent="Cidades: "+r.assinaturas.cidades.map(
    c=>c.cidade+" ("+c.assinaturas+")").join(" · ");
  $("achados").innerHTML=r.avaliacao_texto.achados.map(a=>
    '<div class="item"><span class="'+(a.ok?"ok":"falta")+'">'+(a.ok?"✓":"✗")+
    "</span><div>"+a.item+(a.dica?"<small>"+a.dica+"</small>":"")+"</div></div>").join("");
  $("texto").textContent=r.texto_mascarado;
  $("ressalva").textContent=r.ressalva;
}
fetch("/api/demo").then(r=>r.json()).then(mostrar);
$("avaliar").onclick=async()=>{
  try{const r=await fetch("/api/avaliar",{method:"POST",
    headers:{"Content-Type":"application/json"},body:$("entrada").value});
    mostrar(await r.json());}catch(e){$("ressalva").textContent="JSON inválido: "+e;}
};
</script></body></html>
"""


def pagina() -> str:
    return PAGINA


def demo_json() -> str:
    return json.dumps(demo(), ensure_ascii=False)
