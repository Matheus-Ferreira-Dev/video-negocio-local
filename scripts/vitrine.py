"""Monta o vídeo "vitrine" para qualquer nicho.

Uso:
    PYTHONUTF8=1 python vitrine.py <pasta_do_projeto>

A pasta precisa ter um vitrine.json (modelo em references/vitrine-exemplo.json) e as mídias que ele cita.
Gera <projeto>/index.html (marca d'água ligada), copia fontes/gsap/iPhone 3D, cria media/grao.png.
Sem música por padrão; "musica" no vitrine.json liga a trilha (depois: python trilha.py <projeto>).

Cenas (30 s): palavra-máscara · vitrine suspensa com 4 produtos · segundo público (vídeo/foto com cortes)
· lupa 3D no detalhe + objeto 3D (alianças | gema | caixa | nenhum) · faixas com informações confirmadas
· celular 3D com a conversa do WhatsApp (~3,7 s em close) + botão e número grandes.

Textos com *palavra* = destaque dourado (com sublinhado à mão em frase_info e frase_cta).
Cores: "cor" gira a família vinho/rubi do template para o matiz da marca (mantendo a luminosidade);
"destaque" (opcional) gira o dourado. Vermelho de Natal, verde do WhatsApp e tela do chat não mudam.
"""
import colorsys, html, json, re, shutil, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILL = AQUI.parent
TPL = SKILL / "assets" / "templates" / "vitrine.html"
BASE = AQUI / "base"
sys.path.insert(0, str(AQUI))
import marca_dagua  # noqa: E402

P = Path(sys.argv[1]).resolve()
C = json.loads((P / "vitrine.json").read_text(encoding="utf-8"))
nome = C.get("nome", "")

PADRAO = {
    "titulo": nome + " · vitrine",
    "local_tamanho": 88, "meio_tamanho": 132, "frase_vitrine_tamanho": 112, "frase_destaque_tamanho": 108,
    "frase_info_tamanho": 128,
    "selo": "Natal", "objeto": "nenhum", "objeto_cor": "#e6e7ea", "objeto_laco": "#D9B26A", "objeto_y": 760,
    "lupa_tamanho": .32, "botao": "Chamar no WhatsApp",
    "msg1": "Oi! Vi o vídeo de vocês", "msg3": "Oi! Tem sim", "msg4": "Vem ver de perto aqui na loja!",
}
V = {**PADRAO, **C.get("campos", {})}
V.setdefault("local_nome", nome.upper())
V.setdefault("assin_nome", nome.upper())
V.setdefault("assin_sub", str(V.get("local_sub", "")).upper())
V.setdefault("chat_nome", nome)
V.setdefault("foto_avatar", "ig/perfil.jpg")

fotos = V.get("fotos") or []
if len(fotos) < 2:
    sys.exit("campos.fotos precisa de pelo menos 2 fotos de produto (usadas nas colunas)")
for i in range(4):  # vitrine: 4 produtos
    V.setdefault(f"vit{i+1}_foto", fotos[i % len(fotos)])
V.setdefault("foto_abertura", fotos[0])
V.setdefault("mascara_foto", fotos[1 % len(fotos)])
V.setdefault("foto_detalhe", fotos[0])
V.setdefault("foto_objeto", fotos[1 % len(fotos)])
V.setdefault("foto_info", fotos[-1])

# palavra-máscara: 178 px cabe ~8 letras; diminui para palavras maiores
pal = str(V.get("mascara_palavra", "")).upper()
V["mascara_palavra"] = pal
V.setdefault("mascara_tamanho", min(178, int(1440 / max(1, len(pal)))))
# frase do CTA tem que caber numa linha (acima do botão): ~0,5 em por letra em 920 px
_cta = re.sub(r"\*", "", str(V.get("frase_cta", "")))
V.setdefault("frase_cta_tamanho", min(104, int(920 / (0.5 * max(1, len(_cta))))))

esc = lambda x: html.escape(str(x), quote=True)

def kin(txt):
    """'Garanta *o presente*' -> spans .ch / .ch d (o destaque fica num span só)."""
    partes = re.split(r"(\*[^*]+\*)", str(txt))
    out = []
    for p in partes:
        if not p.strip():
            continue
        if p.startswith("*"):
            out.append(f'<span class="ch d">{esc(p.strip("*"))}</span>')
        else:
            out += [f'<span class="ch">{esc(w)}</span>' for w in p.split()]
    return " ".join(out)

for k in ("frase_abertura", "frase_vitrine", "frase_destaque", "frase_info", "frase_cta"):
    V[k] = kin(V.get(k, ""))

# colunas de fotos: 4 imagens girando sobre a lista
for n, cid in enumerate(["s1c1", "s1c2", "s2c1", "s2c2", "col1", "col2"]):
    V["col_" + cid] = "".join(f'<img src="{esc(fotos[(n * 2 + j) % len(fotos)])}"/>' for j in range(4))

V["selo_html"] = f'<div class="selo">● {esc(V["selo"])}</div>' if str(V.get("selo", "")).strip() else ""

meio = V.get("midia_meio", fotos[0])
attrs = 'id="s3v" class="clip cheia" data-start="10.1" data-duration="4.4" data-track-index="30" style="z-index:14"'
if re.search(r"\.(mp4|mov|webm)$", meio, re.I):
    V["midia_meio_html"] = f'<video {attrs} src="{esc(meio)}" muted playsinline></video>'
else:
    V["midia_meio_html"] = f'<img {attrs} src="{esc(meio)}" />'

for i in (1, 2, 3):
    t = esc(str(V.get(f"faixa{i}", "")).upper())
    V[f"faixa{i}_html"] = f"<i>✦</i>{t}<i>✦</i>" if i != 2 else t

V["lupa_alvo_js"] = json.dumps(V.get("lupa_alvo", [[440, 1100], [540, 960]]))
V["esc_op"] = 0 if V["objeto"] == "nenhum" else 1
if V["objeto"] not in ("aliancas", "gema", "caixa", "nenhum"):
    sys.exit("objeto deve ser aliancas | gema | caixa | nenhum")

tpl = TPL.read_text(encoding="utf-8")
faltam = []
def preenche(m):
    tipo, k = m.group(1), m.group(2)
    if k not in V:
        faltam.append(k); return m.group(0)
    v = V[k]
    if tipo == "js:": return json.dumps(str(v), ensure_ascii=False)
    if tipo == "html:": return str(v)
    return esc(v)
doc = re.sub(r"\{\{(js:|html:)?(\w+)\}\}", preenche, tpl)
if faltam:
    sys.exit("faltam campos no vitrine.json: " + ", ".join(sorted(set(faltam))))

# ---------- cores ----------
def hls(rgb): return colorsys.rgb_to_hls(*[c / 255 for c in rgb])
def rgb_hex(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def dist(a, b): d = abs(a - b) % 1; return min(d, 1 - d)
FIXAS = {(200, 16, 46), (37, 211, 102)}  # vermelho de Natal, verde do WhatsApp

def girador(ref, alvo, janela, sat_min):
    h0, _, s0 = hls(rgb_hex(ref)); h1, _, s1 = hls(rgb_hex(alvo)); fs = s1 / s0 if s0 else 1
    def gira(rgb):
        if rgb in FIXAS: return None
        h, l, s = hls(rgb)
        if s < sat_min or dist(h, h0) > janela: return None
        h = (h + h1 - h0) % 1; s = max(0, min(1, s * fs))
        return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, l, s))
    return gira

def aplica(doc, gira):
    def hx(m):
        r = gira(rgb_hex(m.group(0)));  return m.group(0) if r is None else "#%02X%02X%02X" % r
    def hx0(m):
        r = gira(rgb_hex(m.group(1)));  return m.group(0) if r is None else "0x%02x%02x%02x" % r
    def rgba(m):
        r = gira(tuple(int(v) for v in m.group(1, 2, 3))); return m.group(0) if r is None else "rgba(%d,%d,%d" % r
    # a tela do chat (canvas do celular) fica fora: corta o documento no módulo do celular
    i = doc.find("/* Celular 3D com WhatsApp")
    a, b = (doc, "") if i < 0 else (doc[:i], doc[i:])
    a = re.sub(r"#[0-9a-fA-F]{6}\b", hx, a)
    a = re.sub(r"0x([0-9a-fA-F]{6})\b", hx0, a)
    a = re.sub(r"rgba\((\d+),\s*(\d+),\s*(\d+)", rgba, a)
    return a + b

if C.get("cor"):
    doc = aplica(doc, girador("#A3122A", C["cor"], 30 / 360, .12))
if C.get("destaque"):
    doc = aplica(doc, girador("#D8B26A", C["destaque"], 14 / 360, .3))
for de, para in C.get("cores_fixas", {}).items():
    doc = re.sub(re.escape(de), para, doc, flags=re.I)

# ---------- marca d'água ----------
md = C.get("marca_dagua", {})
wm_html = ('<div id="wm" class="clip wm" data-start="0.0" data-duration="30.0" data-track-index="40" style="z-index:98;">'
           + marca_dagua.html(md.get("texto", marca_dagua.TEXTO), md.get("linha", "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM")) + "</div>")
doc = doc.replace("/*WM_CSS*/", marca_dagua.CSS).replace("<!--WM_HTML-->", wm_html)
MUSICA = C.get("musica")
if not MUSICA:
    doc = re.sub(r'\n?<audio id="trilha"[^>]*></audio>', "", doc)
(P / "index.html").write_text(doc, encoding="utf-8")

# ---------- arquivos de apoio ----------
(P / "fonts").mkdir(exist_ok=True)
for f in ("inter-500.woff2", "inter-700.woff2", "inter-800.woff2"):
    shutil.copy2(BASE / "fonts" / f, P / "fonts" / f)
shutil.copy2(BASE / "gsap.min.js", P / "gsap.min.js")
if (BASE / "masterizar.sh").exists(): shutil.copy2(BASE / "masterizar.sh", P / "masterizar.sh")
(P / "models").mkdir(exist_ok=True)
shutil.copy2(TPL.parent / "iphone.glb", P / "models" / "iphone.glb")
(P / "media").mkdir(exist_ok=True)
if not (P / "media" / "grao.png").exists():
    from PIL import Image
    Image.effect_noise((420, 420), 46).convert("RGB").save(P / "media" / "grao.png")
(P / "sons").mkdir(exist_ok=True)
if MUSICA:
    (P / "audio.json").write_text(json.dumps({"dur": 30.0, "tema": "natal", "efeitos": False, "musica": MUSICA, "sfx": []}, indent=1), encoding="utf-8")
if not (P / "hyperframes.json").exists():
    (P / "hyperframes.json").write_text('{"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json"}\n', encoding="utf-8")
if not (P / "package.json").exists():
    (P / "package.json").write_text(json.dumps({"name": P.name, "private": True, "type": "module"}), encoding="utf-8")

usados = [v for k, v in V.items() if isinstance(v, str) and re.search(r"\.(jpe?g|png|webp|mp4|mov|webm)$", v, re.I)] + fotos
falta = sorted({v for v in usados if not (P / v).exists()})
print("index.html ok ->", P / "index.html")
if falta: print("ATENÇÃO, arquivos não encontrados:", ", ".join(falta))
print("sem música (padrão)" if not MUSICA else f"música {MUSICA}: rode python trilha.py {P}")
print("próximo: npx hyperframes lint  ·  storyboard (ajuste lupa_alvo olhando o quadro de 15.5 s)")
