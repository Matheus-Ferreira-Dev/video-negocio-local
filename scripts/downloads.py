"""Página só para baixar os vídeos já renderizados da campanha.

Uso: python downloads.py <pasta_da_campanha>
Gera <campanha>/downloads.html. Abra pelo servidor do storyboard: http://localhost:8793/arq/downloads.html
(roda de novo depois de cada render para a lista ficar em dia).
"""
import sys, json, html, datetime
from pathlib import Path

BASE = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

def nome_cliente(slug):
    for nome in ("roteiro.json", "continuo.json", "colagem.json"):
        r = BASE / slug / nome
        try:
            R = json.loads(r.read_text(encoding="utf-8"))
            return R.get("cliente") or R.get("nome") or slug
        except Exception: pass
    return slug

def tipo(arq):
    n = arq.stem
    if n.endswith("-zap"): return ("Final leve · WhatsApp" if "-final" in n else "Prévia leve · WhatsApp"), "zap"
    if n.endswith("-final"): return "Final · sem marca d'água", "final"
    if n.endswith("-previa"): return "Prévia · com marca d'água", "previa"
    return "Versão antiga", "antiga"

itens = []
for f in sorted(BASE.glob("*/renders/*.mp4")):
    st = f.stat(); slug = f.parent.parent.name
    rot, cls = tipo(f)
    itens.append(dict(slug=slug, cliente=nome_cliente(slug), arq=f.name, rel=f"{slug}/renders/{f.name}",
                      mb=st.st_size / 1e6, quando=datetime.datetime.fromtimestamp(st.st_mtime), rot=rot, cls=cls))
itens.sort(key=lambda x: (x["cliente"].lower(), {"zap": 0, "previa": 1, "final": 1, "antiga": 2}[x["cls"]], -x["quando"].timestamp()))

cards = []
for i in itens:
    e = html.escape
    cards.append(f'''<article class="card">
  <video src="{e(i["rel"])}#t=1.5" preload="metadata" muted playsinline controls></video>
  <div class="info">
    <h2>{e(i["cliente"])}</h2>
    <p class="tag {i["cls"]}">{e(i["rot"])}</p>
    <p class="meta">{e(i["arq"])}<br>{i["mb"]:.0f} MB · {i["quando"]:%d/%m %H:%M}</p>
    <div class="acoes"><button class="ver" data-src="{e(i["rel"])}" data-nome="{e(i["cliente"])} · {e(i["rot"])}">▶ Assistir</button>
    <a class="baixar" href="{e(i["rel"])}" download="{e(i["arq"])}">Baixar</a></div>
  </div>
</article>''')

pagina = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vídeos renderizados · {html.escape(BASE.name)}</title>
<style>
:root{{--bg:#f5f5f7;--tx:#1d1d1f;--mut:#6e6e73;--card:#fff;--az:#0071e3}}
*{{box-sizing:border-box;margin:0}}
body{{font:16px/1.45 -apple-system,"Segoe UI",Inter,system-ui,sans-serif;background:var(--bg);color:var(--tx);padding:48px 24px 80px}}
header{{max-width:1180px;margin:0 auto 32px}}
h1{{font-size:34px;font-weight:700;letter-spacing:-.02em}}
header p{{color:var(--mut);margin-top:6px}}
main{{max-width:1180px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px}}
.card{{background:var(--card);border-radius:20px;overflow:hidden;box-shadow:0 1px 2px rgba(0,0,0,.06),0 8px 24px rgba(0,0,0,.05);display:flex;flex-direction:column}}
video{{width:100%;aspect-ratio:9/16;background:#000;display:block;object-fit:cover}}
.info{{padding:16px 18px 18px;display:flex;flex-direction:column;gap:6px;flex:1}}
h2{{font-size:18px;font-weight:650;letter-spacing:-.01em}}
.tag{{font-size:12.5px;font-weight:600;align-self:flex-start;padding:3px 9px;border-radius:99px}}
.tag.previa{{background:#fff4e5;color:#a35a00}} .tag.final{{background:#e8f7ee;color:#137a3a}} .tag.zap{{background:#e8f1ff;color:#0050a8}} .tag.antiga{{background:#eee;color:#666}}
.meta{{font-size:13px;color:var(--mut);word-break:break-all}}
.acoes{{margin-top:auto;display:flex;gap:8px}}
.ver,.baixar{{flex:1;display:block;text-align:center;font:600 15px/1 inherit;font-family:inherit;padding:12px;border-radius:12px;border:0;cursor:pointer;text-decoration:none}}
.ver{{background:var(--az);color:#fff}} .ver:hover{{background:#0077ed}}
.baixar{{background:#e8e8ed;color:var(--tx)}} .baixar:hover{{background:#dcdce1}}
#tela{{position:fixed;inset:0;background:rgba(0,0,0,.88);display:none;align-items:center;justify-content:center;flex-direction:column;gap:14px;z-index:9}}
#tela.on{{display:flex}}
#tela video{{height:min(86vh,1100px);width:auto;aspect-ratio:9/16;border-radius:18px;object-fit:contain}}
#tela p{{color:#fff;font-weight:600}}
#fechar{{position:absolute;top:18px;right:22px;background:#fff2;color:#fff;border:0;border-radius:99px;width:42px;height:42px;font-size:22px;cursor:pointer}}
.vazio{{color:var(--mut)}}
</style></head><body>
<header><h1>Vídeos renderizados</h1>
<p>{len(itens)} arquivo{"s" if len(itens) != 1 else ""} · atualizado em {datetime.datetime.now():%d/%m/%Y %H:%M}</p></header>
<main>{"".join(cards) or '<p class="vazio">Nenhum vídeo renderizado ainda.</p>'}</main>
<div id="tela"><button id="fechar" aria-label="Fechar">×</button><video id="player" controls playsinline></video><p id="titulo"></p></div>
<script>
const tela=document.getElementById("tela"),pl=document.getElementById("player");
document.querySelectorAll(".ver").forEach(b=>b.onclick=()=>{{document.querySelectorAll("main video").forEach(v=>v.pause());pl.src=b.dataset.src;document.getElementById("titulo").textContent=b.dataset.nome;tela.classList.add("on");pl.play()}});
const fecha=()=>{{pl.pause();pl.removeAttribute("src");pl.load();tela.classList.remove("on")}};
document.getElementById("fechar").onclick=fecha;tela.onclick=e=>{{if(e.target===tela)fecha()}};document.onkeydown=e=>{{if(e.key==="Escape")fecha()}};
</script>
</body></html>'''
(BASE / "downloads.html").write_text(pagina, encoding="utf-8")
print(f"ok: {BASE / 'downloads.html'} ({len(itens)} vídeos)")
