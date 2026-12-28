"""Template "colagem" (colagem 2.5D em stop-motion, 30 s em loop).

    PYTHONUTF8=1 python colagem.py <pasta_do_projeto>

Lê <projeto>/colagem.json (modelo: references/colagem-exemplo.json) e gera index.html (marca d'água ligada),
cena.js, assets/kit, fontes e gsap. Sem música.

Imagens: PNG recortado (fundo transparente) ou foto comum com "recortar": true (usa rembg).
Produto-herói: {"foto": png, "cortes": [.3,.5,.7]} fatia o produto em camadas de cima para baixo (sem "cortes" = inteiro),
ou {"camadas": [png de cima, ..., png de baixo]} já alinhadas na mesma tela.
"""
import colorsys, json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import distance_transform_edt as edt

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import marca_dagua as MD  # noqa: E402
TPL = AQUI.parent / "assets" / "templates" / "colagem"
P = Path(sys.argv[1]).resolve()
V = json.loads((P / "colagem.json").read_text(encoding="utf-8-sig"))
K = P / "assets" / "kit"; K.mkdir(parents=True, exist_ok=True)

obrig = ["nome", "handle", "local", "whatsapp", "logo", "heroi", "gancho", "desfile", "combo"]
falta = [k for k in obrig if not V.get(k)]
if falta: sys.exit("faltam campos no colagem.json: " + ", ".join(falta))
if len(V["desfile"]) != 3: sys.exit("desfile precisa de exatamente 3 produtos")
if not 1 <= len(V["combo"]) <= 3: sys.exit("combo aceita de 1 a 3 peças")

PAD = {"marca": "#e2180f", "destaque": "#ffb21c", "escuro": "#1c0f22", "claro": "#fff2d2"}
cor = {**PAD, **V.get("cores", {})}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
mix = lambda a, b, p: tuple(round(x + (y - x) * p) for x, y in zip(a, b))
hx = lambda c: "#%02x%02x%02x" % tuple(c)
marca, dest = rgb(cor["marca"]), rgb(cor["destaque"])
cores = {"rd": cor["marca"], "am": cor["destaque"], "ink": cor["escuro"], "cr": cor["claro"],
         "multi": "#8d1011" if cor["marca"] == PAD["marca"] else hx(mix(marca, (0, 0, 0), .4)),
         "raio2": "rgba(%d,%d,%d,.22)" % marca}
if V.get("ceu"): ceu = V["ceu"]
elif cor["destaque"] == PAD["destaque"]: ceu = ["#fff5d6", "#fbdf9b", "#eda335", "rgba(233,130,24,.30)"]
else: ceu = [hx(mix(dest, (255, 255, 255), .86)), hx(mix(dest, (255, 255, 255), .6)), hx(mix(dest, (0, 0, 0), .05)), "rgba(%d,%d,%d,.30)" % mix(dest, (0, 0, 0), .1)]

# ---------- recortes ----------
_s = None
def abre(e, rec=False):
    global _s
    e = {"foto": e} if isinstance(e, str) else e
    im = Image.open(P / e["foto"])
    if e.get("caixa"): im = im.crop(e["caixa"])
    if e.get("recortar") or rec:
        from rembg import remove, new_session
        _s = _s or new_session("isnet-general-use"); im = remove(im.convert("RGB"), session=_s)
    im = im.convert("RGBA")
    if np.asarray(im)[..., 3].min() > 250: print("ATENÇÃO: sem transparência, vai aparecer como retângulo ->", e["foto"])
    return im
def borda(o, e=9):
    B = Image.new("RGBA", (o.width + 40, o.height + 40)); B.paste(o, (20, 20)); a = np.asarray(B.split()[3])
    R = Image.new("RGBA", B.size, (255, 245, 220, 0))
    R.putalpha(Image.fromarray((np.clip(e - edt(a < 128), 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)))
    R.alpha_composite(B); return R
def peca(e, n, maior=1200):
    o = abre(e); o = o.crop(o.getbbox()); k = min(maior / max(o.size), 2)
    o = o.resize((round(o.width * k), round(o.height * k)), Image.LANCZOS)
    (o if isinstance(e, dict) and e.get("borda") is False else borda(o)).save(K / f"{n}.png")

h = V["heroi"]; h = {"foto": h} if isinstance(h, str) else h
for f in K.glob("c?.png"): f.unlink()
fatias = []
if h.get("camadas"):
    n = len(h["camadas"]); inteiro = None
    for i, f in enumerate(h["camadas"]):
        c = Image.open(P / f).convert("RGBA")
        if h.get("borda", True): c = borda(c)
        c.save(K / f"c{i}.png")
        inteiro = c if inteiro is None else Image.alpha_composite(c, inteiro)
else:  # centraliza na tela do herói (base do produto em y 999, centro x 540) e fatia
    o = abre(h); o = o.crop(o.getbbox()); k = min(1040 / o.width, 908 / o.height)
    o = o.resize((round(o.width * k), round(o.height * k)), Image.LANCZOS)
    inteiro = Image.new("RGBA", (1080, 1090)); inteiro.paste(o, (540 - o.width // 2, 999 - o.height))
    a = np.asarray(inteiro); y, x = np.mgrid[:1090, :1080]
    FT2 = h.get("fatias")
    if FT2:  # produto redondo visto de cima: {"centro": [fx, fy], "cortes": [[fx, fy], ...]} em fração da imagem recortada, no sentido horário
        ox, oy = 540 - o.width // 2, 999 - o.height; cx, cy = ox + FT2["centro"][0] * o.width, oy + FT2["centro"][1] * o.height
        g = [float(np.arctan2(oy + v * o.height - cy, ox + u * o.width - cx)) for u, v in FT2["cortes"]]
        if not 3 <= len(g) <= 9: sys.exit("fatias: de 3 a 9 cortes")
        an = np.arctan2(y - cy, x - cx)
        for i, g0 in enumerate(g):
            d = (g[(i + 1) % len(g)] - g0) % (2 * np.pi); q = a.copy(); q[..., 3] = q[..., 3] * (((an - g0) % (2 * np.pi)) < d)
            borda(Image.fromarray(q), 10).save(K / f"c{i}.png"); fatias.append([round(float(np.cos(g0 + d / 2)), 3), round(float(np.sin(g0 + d / 2)), 3)])
    lim = [-1e4] + [999 - o.height + c * o.height for c in h.get("cortes", [])] + [1e4]; n = len(lim) - 1
    if n > 5: sys.exit("no máximo 4 cortes (5 camadas)")
    for i in range(0 if FT2 else n):  # corte levemente ondulado, para parecer papel rasgado à mão
        on = lambda j: lim[j] + (np.sin(x / 95 + j * 2) * 9 + np.sin(x / 37 + j) * 3 if 0 < j < n else 0)
        q = a.copy(); q[..., 3] = q[..., 3] * ((y >= on(i)) & (y < on(i + 1)))
        borda(Image.fromarray(q), 12).save(K / f"c{i}.png")
    if FT2: n = len(fatias)
if V.get("monumento"): m = abre(V["monumento"])
else:  # o próprio herói em tom de papel, sem cor
    a = np.asarray(inteiro).astype(float); l = np.clip(a[..., :3] @ [.3, .59, .11] / 255 * 1.15, 0, 1)[..., None]
    es, me, cl = (np.array(c, float) for c in ((52, 34, 46), (176, 150, 128), (255, 242, 214)))
    m = Image.fromarray(np.dstack([np.where(l < .5, es + (me - es) * l * 2, me + (cl - me) * (l - .5) * 2), a[..., 3]]).astype("uint8"))
m = m.crop(m.getbbox())
if not (isinstance(V.get("monumento"), dict) and V["monumento"].get("borda") is False): m = m.resize((1350, round(m.height * 1350 / m.width)), Image.LANCZOS)
m.save(K / "mono.png")
for i, e in enumerate(V["desfile"]): peca(e, f"d{i}")
for i, e in enumerate(V["combo"]): peca(e, f"cb{i}", 1450)
lg = Image.open(P / V["logo"]).convert("RGBA"); lado = max(lg.size); q = Image.new("RGBA", (lado, lado)); q.paste(lg, ((lado - lg.width) // 2, (lado - lg.height) // 2)); q.save(K / "logo.png")

# ---------- kit ilustrado, no matiz da marca ----------
giro = colorsys.rgb_to_hsv(*[c / 255 for c in marca])[0] - colorsys.rgb_to_hsv(*[c / 255 for c in rgb(PAD["marca"])])[0]
def tinge(src, dst):
    if abs(giro) < .004: return shutil.copy2(src, dst)
    im = Image.open(src).convert("RGBA"); a = im.split()[3]; H, S, B = im.convert("RGB").convert("HSV").split()
    hh, s = np.asarray(H).astype(int), np.asarray(S)
    verm = ((hh < 32) | (hh > 235)) & (s > 120)  # só o vermelho gira; pele de papel, roxo e madeira ficam
    H = Image.fromarray(np.where(verm, (hh + round(giro * 255)) % 256, hh).astype("uint8"))
    v = min(1, max(.55, (max(marca) / 226) ** .6)); B = Image.fromarray(np.where(verm, np.asarray(B) * v, np.asarray(B)).astype("uint8"))  # marca escura = multidão mais escura
    S = Image.fromarray(np.where(verm, s * .88, s).astype("uint8"))  # sem isso o verde/azul fica neon
    r = Image.merge("HSV", (H, S, B)).convert("RGB"); r.putalpha(a); r.save(dst)
kit = [f"p{i}" for i in range(11)] + ["s0", "s1", "arvore"] + (["moto"] if V.get("veiculo", "moto") == "moto" else [])
for f in kit: tinge(TPL / "kit" / f"{f}.png", K / f"{f}.png")
frente = V.get("frente", ["f0", "f1", "tomate"])  # nomes do kit ou PNG do projeto; [] desliga
for i, f in enumerate(frente):
    if (TPL / "kit" / f"{f}.png").exists(): shutil.copy2(TPL / "kit" / f"{f}.png", K / f"fr{i}.png")
    else:
        o = abre(f); o = o.crop(o.getbbox()); o.thumbnail((800, 800)); B = Image.new("RGBA", (o.width + 80, o.height + 80)); B.paste(o, (40, 40))
        B.filter(ImageFilter.GaussianBlur(12)).save(K / f"fr{i}.png")

# ---------- textos ----------
PC = [{"x": 318, "y": 860, "w": 590, "r": -.07}, {"x": 265, "y": 1385, "w": 560, "r": -.05}, {"x": 850, "y": 1130, "w": 430, "r": .05}]
D = {"cores": cores, "ceu": ceu, "veiculo": V.get("veiculo", "moto"), "camadas": n, "fatias": fatias or None, "handle": V["handle"], "local": V["local"], "whatsapp": V["whatsapp"],
     "gancho": V["gancho"], "cartazes": V.get("cartazes", [["BORA?"], ["EU QUERO", "UM!"], ["EU QUERO", "DOIS!"], ["É HOJE!"], ["CADÊ O", "MEU?"]]),
     "faixa_aviao": V.get("faixa_aviao", V["nome"].upper()), "etiquetas": h.get("etiquetas", []), "frente": frente,
     "desfile_selo": V.get("desfile_selo", "TEM"), "desfile": [{"p": e["palavra"], "w": e.get("w", 800)} for e in V["desfile"]],
     "entrega": V.get("entrega", ["SAIU", "DA LOJA,", "TÁ INDO", "AÍ."]), "torcida": V.get("torcida", ["É O MEU!", "VEM LOGO!", "CHEGOU!"]),
     "combo": [{**PC[i], **{k: e[k] for k in "xywr" if isinstance(e, dict) and k in e}} for i, e in enumerate(V["combo"])],
     "combo_etiquetas": V.get("combo_etiquetas", []), "combo_titulo": V.get("combo_titulo", "CHAMA A TURMA"),
     "cta": V.get("cta", "PEDE O TEU!"), "botao": V.get("botao", "Chama no WhatsApp"), "loop": V.get("loop", [V["local"].upper() + ",", "BORA?"])}
for k, q in (("cartazes", 5), ("entrega", 4), ("torcida", 3), ("gancho", 2)):
    if len(D[k]) != q: sys.exit(f"{k} precisa de exatamente {q} itens")
if not D["etiquetas"]: print("aviso: heroi.etiquetas vazio, a cena das camadas fica sem rótulos")

(P / "fonts").mkdir(exist_ok=True)
FT = [("An", "anton-400", 400), ("Ca", "caveat-600", 600), ("Be", "bebas-400", 400), ("In", "inter-700", 700), ("In", "inter-800", 800), ("Inter", "inter-700", 700), ("Inter", "inter-800", 800)]
for _, f, _w in FT: shutil.copy2(AQUI / "base" / "fonts" / f"{f}.woff2", P / "fonts" / f"{f}.woff2")
shutil.copy2(AQUI / "base" / "gsap.min.js", P / "gsap.min.js"); shutil.copy2(TPL / "cena.js", P / "cena.js")
F = "".join(f'@font-face{{font-family:"{a}";src:url(fonts/{f}.woff2) format("woff2");font-weight:{w}}}' for a, f, w in FT)
CENAS = [("Gancho", 0, 1.95, "Placas se cruzam na frente do produto-monumento"), ("Recuo", 1.95, 2.75, "A câmera recua e a multidão sobe"), ("Avião e produto", 4.7, 2.3, "Faixa cruza o céu, o produto real entra"),
         ("Camadas", 7, 2.7, "O produto abre e ganha etiquetas"), ("Mergulho", 9.7, .8, "A câmera entra no produto"), ("Desfile", 10.5, 5.1, "Três produtos, três cores"), ("Na caixa", 15.6, 1.4, "O produto cai na caixa com a logo"),
         ("Entrega", 17, 4, "A caixa atravessa a cidade"), ("Combo", 21, 3.05, "A câmera entra na caixa e saem as peças"), ("WhatsApp", 24.05, 4.85, "Logo, chamada, botão e número"), ("Emenda do loop", 28.9, 1.1, "Cartaz passa e revela o primeiro quadro")]
cenas = "".join(f'<i hidden data-cena="{a}" data-tipo="broll" data-at="{b}" data-dur="{c}" data-nota="{d}"></i>\n' for a, b, c, d in CENAS)
nomes = kit + [f"fr{i}" for i in range(len(frente))] + [f"c{i}" for i in range(n)] + ["mono", "logo", "d0", "d1", "d2"] + [f"cb{i}" for i in range(len(V["combo"]))]
imgs = "".join(f'<img src="assets/kit/{x}.png" data-kit="{x}" alt="">' for x in nomes)  # precisa estar no HTML: o HyperFrames só serve o que é citado
md = V.get("marca_dagua", {}); wm = MD.html(md.get("texto", MD.TEXTO), md.get("linha", "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM"))
(P / "index.html").write_text(f'''<!doctype html>
<html lang="pt-BR" data-resolution="portrait" data-marca-dagua="on"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><title>{V["nome"].replace("&", "&amp;").replace("<", "&lt;")}</title>
<script src="gsap.min.js"></script><style>{F}
*{{box-sizing:border-box}}body{{margin:0;background:#000}}#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:{ceu[1]}}}
#gl{{position:absolute;left:0;top:0;width:1080px;height:1920px;display:block}}{MD.CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="30" data-width="1080" data-height="1920">
<canvas id="gl" width="1080" height="1920"></canvas>
<div class="wm">{wm}</div>
<div id="kit" style="position:absolute;left:-9999px;top:0;width:10px;height:10px;overflow:hidden">{imgs}</div>
{cenas}</div><script>window.COLAGEM={json.dumps(D, ensure_ascii=False).replace("</", "<\\/")}</script><script src="cena.js"></script></body></html>''', encoding="utf-8")
(P / "hyperframes.json").write_text('{ "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json" }\n', encoding="utf-8")
if not (P / "package.json").exists(): (P / "package.json").write_text(json.dumps({"name": P.name, "private": True, "type": "module"}), encoding="utf-8")
print("OK", P / "index.html", f"| {n} camada(s) | próximo: npx hyperframes lint, depois storyboard (nada de render antes da aprovação)")
