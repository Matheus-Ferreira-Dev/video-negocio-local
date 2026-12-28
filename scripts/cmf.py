"""Monta o vídeo "começo · meio · fim" para outra empresa.

Uso:
    PYTHONUTF8=1 python cmf.py <pasta_do_projeto>

A pasta precisa ter um cmf.json (modelo em references/cmf-exemplo.json) e as fotos que ele cita.
Gera <projeto>/index.html (com marca d'água ligada), copia fontes/gsap/iPhone 3D,
cria media/grao.png. Sem música por padrão; "musica": "pop" no cmf.json liga a trilha (118 bpm, o ritmo do template).
Depois: python trilha.py <projeto>  ·  npx hyperframes lint  ·  storyboard.

Cores: "cor" é a cor principal da marca. O vídeo inteiro (creme, escuro, dourado, destaques)
é girado para o matiz dela mantendo a luminosidade de cada tom, então a hierarquia
claro/escuro do template continua igual. Verde do WhatsApp, vermelho do Natal e as cores
da tela do chat não mudam. "cores_fixas" troca um hex específico do template por outro.
"""
import colorsys, json, re, shutil, sys, datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILL = AQUI.parent
TPL = SKILL / "assets" / "templates" / "comeco-meio-fim.html"
BASE = AQUI / "base"
sys.path.insert(0, str(AQUI))
import marca_dagua  # noqa: E402

P = Path(sys.argv[1]).resolve()
C = json.loads((P / "cmf.json").read_text(encoding="utf-8"))

hoje = datetime.date.today()
PADRAO = {
    "titulo": C.get("nome", "Vídeo") + " · começo meio fim",
    "nome_tamanho": 196, "lente_tamanho": 360, "dif_tamanho": 156, "ad_tamanho": 150,
    "dif_x": 150, "dif_y": 690, "dif_w": 520, "dif_h": 1188,
    "iris_x": 758, "iris_y": 560,
    "natal_frase": "o Natal tá", "natal_palavra": "chegando", "natal_chip": "Natal · 24/12",
    "ano": hoje.year, "hoje": hoje.day if hoje.month == 12 and hoje.day < 24 else 19,
    "servicos_frase": "o que a gente faz",
    "ad_rot_antes": "ANTES", "ad_rot_depois": "DEPOIS",
    "vant_titulo": "SUA VANTAGEM", "botao": "Agendar no WhatsApp",
    "msg1": "Oi! Vi o vídeo de vocês",
    "msg3": "Oi! Que bom que gostou",
}
V = {**PADRAO, **C.get("campos", {})}
V.setdefault("chat_nome", C.get("nome", ""))
V.setdefault("assin_nome", C.get("nome", "").upper())
V.setdefault("foto_avatar", V.get("foto_abertura", ""))

def esc_html(x):
    return str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

tpl = TPL.read_text(encoding="utf-8")
faltam = []
def preenche(m):
    tipo, k = m.group(1), m.group(2)
    if k not in V:
        faltam.append(k); return m.group(0)
    v = V[k]
    if tipo == "js:": return json.dumps(str(v), ensure_ascii=False)
    if tipo == "html:": return str(v)                       # aceita <br>
    return esc_html(v)
doc = re.sub(r"\{\{(js:|html:)?(\w+)\}\}", preenche, tpl)
if faltam:
    sys.exit("faltam campos no cmf.json: " + ", ".join(sorted(set(faltam))))

# ---------- cores ----------
REF = "#C49A6C"                       # cor de referência do template
FIXAS = {c.lower() for c in ["#25D366", "#C8322A", "#b3261e", "#7a140e", "#ff8a7a", "#EFE7DE", "#D9FDD3",
         "#8696a0", "#667781", "#54656f", "#53BDEB", "#008069", "#00A884", "#111b21", "#ffffff", "#fff", "#000"]}
FIXAS_RGB = {(37, 211, 102), (200, 50, 42), (160, 140, 110), (134, 150, 160), (255, 255, 255), (0, 0, 0)}
def hsl(rgb): h, l, s = colorsys.rgb_to_hls(*[c / 255 for c in rgb]); return h, s, l
def rgb_hex(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
cor = C.get("cor")
if cor:
    h0, s0, _ = hsl(rgb_hex(REF)); h1, s1, _ = hsl(rgb_hex(cor))
    fs = s1 / s0 if s0 else 1
    def gira(rgb):
        h, s, l = hsl(rgb)
        if s < .04: return rgb
        h = (h + h1 - h0) % 1; s = max(0, min(1, s * fs))
        r, g, b = colorsys.hls_to_rgb(h, l, s); return tuple(round(c * 255) for c in (r, g, b))
    def troca_hex(m):
        x = m.group(0)
        if x.lower() in FIXAS: return x
        return "#%02X%02X%02X" % gira(rgb_hex(x))
    def troca_rgba(m):
        rgb = tuple(int(v) for v in m.group(1, 2, 3))
        if rgb in FIXAS_RGB: return m.group(0)
        r, g, b = gira(rgb); return f"rgba({r},{g},{b}"
    def troca_rgb_esp(m):  # rgb(255 241 197/92%) do vazamento de luz
        rgb = tuple(int(v) for v in m.group(1, 2, 3)); r, g, b = gira(rgb); return f"rgb({r} {g} {b}"
    doc = re.sub(r"#[0-9a-fA-F]{6}\b", troca_hex, doc)
    doc = re.sub(r"rgba\((\d+),\s*(\d+),\s*(\d+)", troca_rgba, doc)
    doc = re.sub(r"rgb\((\d+) (\d+) (\d+)", troca_rgb_esp, doc)
if V.get("botao_icone") is False:   # CTA que não é WhatsApp (ex.: link de pedido): sem o ícone
    doc = re.sub(r'(<div class="botao" id="s13bt"[^>]*>)<i>.*?</i>', r'\1', doc, count=1, flags=re.S)
if V.get("num_tamanho"):   # número/linha do CTA mais longa que um telefone
    doc = doc.replace(".num{position:absolute;left:0;right:0;top:1235px;text-align:center;font-size:112px",
                      ".num{position:absolute;left:0;right:0;top:1235px;text-align:center;font-size:%spx" % V["num_tamanho"])
for de, para in C.get("cores_fixas", {}).items():
    doc = re.sub(re.escape(de), para, doc, flags=re.I)

# ---------- marca d'água ----------
md = C.get("marca_dagua", {})
wm_html = ('<div id="wm" class="clip wm" data-start="0.0" data-duration="30.0" data-track-index="40" style="z-index:98;">'
           + marca_dagua.html(md.get("texto", marca_dagua.TEXTO), md.get("linha", "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM")) + "</div>")
doc = doc.replace("/*WM_CSS*/", marca_dagua.CSS).replace("<!--WM_HTML-->", wm_html)
# música: desligada por padrão. Com "musica" no cmf.json ("pop", "lofi", "elegante", "jingle" ou arquivo),
# grava audio.json e mantém a faixa; o ritmo das cenas continua em 118 bpm de qualquer jeito.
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
    (P / "audio.json").write_text(json.dumps({"dur": 30.0, "tema": "normal", "efeitos": False, "musica": MUSICA, "sfx": []}, indent=1), encoding="utf-8")
if not (P / "hyperframes.json").exists():
    (P / "hyperframes.json").write_text('{"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json"}\n', encoding="utf-8")
if not (P / "package.json").exists():
    (P / "package.json").write_text(json.dumps({"name": P.name, "private": True, "type": "module"}), encoding="utf-8")

# fotos citadas que não existem
falta_foto = [v for k, v in V.items() if isinstance(v, str) and re.search(r"\.(jpe?g|png|webp)$", v, re.I) and not (P / v).exists()]
print("index.html ok ->", P / "index.html")
if falta_foto: print("ATENÇÃO, arquivos não encontrados:", ", ".join(falta_foto))
print("sem música (padrão)" if not MUSICA else f"música {MUSICA}: rode python trilha.py {P}")
print("próximo: npx hyperframes lint  ·  storyboard")
