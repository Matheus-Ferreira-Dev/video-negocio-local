"""Monta o vídeo "contínuo" (movimento contínuo, 22,5 s) para qualquer nicho.

Uso:
    PYTHONUTF8=1 python continuo.py <pasta_do_projeto>

Lê <projeto>/continuo.json (modelo em references/continuo-exemplo.json) e gera index.html
(marca d'água ligada) + fontes, gsap e grão. Sem música por padrão ("musica" liga; depois trilha.py).

Princípio: a próxima cena nasce de algo que já está na tela.
Cadeia: cartões em profundidade -> cartão gira e entrega a foto -> a foto recua e vira post -> o post vira
celular -> notificação e conversa -> cartãozinho escrito -> miniatura cresce e vira o bastidor (vídeo)
-> círculo abre a pergunta -> abertura horizontal da vitrine (3 produtos passam pelo centro e se reúnem)
-> círculo revela a marca, botão cresce, cursor pressiona, número grande.

Textos: *palavra* = destaque na cor "destaque". "|" quebra linha nos títulos.
Só informação confirmada (bio, site, artes do próprio perfil ou o dono) em mensagens, chips e infos.
"""
import html, json, random, re, shutil, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILL = AQUI.parent
TPL = SKILL / "assets" / "templates" / "continuo.html"
BASE = AQUI / "base"
sys.path.insert(0, str(AQUI))
import marca_dagua  # noqa: E402

P = Path(sys.argv[1]).resolve()
C = json.loads((P / "continuo.json").read_text(encoding="utf-8"))
V = dict(C.get("campos", {}))
nome = C.get("nome", "")
esc = lambda x: html.escape(str(x), quote=True)

cores = {"fundo": "#1C0709", "marca": "#7A1424", "claro": "#FFF6E4", "destaque": "#F4B53F", "acao": "#B70C2C"}
cores.update(C.get("cores", {}))
for k, v in cores.items():
    V["cor_" + k] = v

fotos = V.get("fotos") or []
if len(fotos) < 3:
    sys.exit("campos.fotos precisa de pelo menos 3 fotos de produto")
V.setdefault("titulo", nome + " · contínuo")
V.setdefault("foto_heroi", fotos[0])
V.setdefault("post1_foto", V["foto_heroi"])
V.setdefault("post2_foto", fotos[1])
V.setdefault("avatar", "media/avatar.jpg")
V.setdefault("hora", "9:41")
V.setdefault("notif_titulo", nome)
V.setdefault("bilhete_rotulo", "Cartãozinho")
V.setdefault("bilhete_tamanho", 84)
V.setdefault("botao", "Pedir no WhatsApp")
V.setdefault("assin_nome", nome.upper())
V.setdefault("assin_sub", str(V.get("local", "")).upper())
V["handle_curto"] = str(V.get("handle", "")).lstrip("@")
V.setdefault("rodape", V.get("handle", ""))
for k in ("foco_heroi", "foco_post1", "foco_post2"):
    V.setdefault(k, "50% 50%")


def marca(txt):
    """'Flores pra *obrigado*' -> palavras em .w (o destaque ganha .d)."""
    out = []
    for p in re.split(r"(\*[^*]+\*)", str(txt)):
        if not p.strip():
            continue
        cls = "w d" if p.startswith("*") else "w"
        for w in p.strip("*").split():
            if out and re.fullmatch(r"[.,!?;:…]+", w):  # pontuação gruda na palavra anterior
                out[-1] = out[-1][:-7] + esc(w) + "</span>"
            else:
                out.append(f'<span class="{cls}">{esc(w)}</span>')
    return " ".join(out)


def linhas(txt):
    return "".join(f"<div>{marca(l)}</div>" for l in str(txt).split("|"))


# "|" na frase do post força quebra (evita palavra sozinha na 2ª linha)
V["frase_post1"] = "<br/>".join(marca(l) for l in str(V.get("frase_post1", "")).split("|"))
V["frase_post2"] = "<br/>".join(marca(l) for l in str(V.get("frase_post2", "")).split("|"))
V["vitrine_titulo"] = linhas(V.get("vitrine_titulo", ""))
V["cta_titulo"] = linhas(V.get("cta_titulo", ""))
n_cta = len(str(C["campos"].get("cta_titulo", "")).split("|"))
V["pergunta_html"] = linhas(V.get("pergunta", ""))
V["frase_mk_html"] = linhas(V.get("frase_mk", ""))
n_perg = len(str(V.get("pergunta", "")).split("|"))
V["traco_top"] = 620 + n_perg * 196 + 10

# bilhete: letra a letra; *trecho* ganha o traço que se desenha depois da escrita
def bilhete(txt):
    out = []
    for p in re.split(r"(\*[^*]+\*)", str(txt)):
        ls = "".join('<span class="t">' + ("&nbsp;" if c == " " else esc(c)) + "</span>" if c != "\n" else "<br/>" for c in p.strip("*"))
        if p.startswith("*"):
            ls = ('<span class="tr">' + ls + '<svg id="nt-tr" viewBox="0 0 400 40" preserveAspectRatio="none"><path d="M4 26 C 120 8, 260 6, 396 20" fill="none" '
                  'stroke="currentColor" style="color:var(--acao)" stroke-width="8" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></span>')
        out.append(ls)
    return "".join(out)
V["bilhete_html"] = bilhete(V.get("bilhete", ""))

# cartões em profundidade (flight): posição do centro, escala, giro, profundidade (0 longe .. 1 perto)
POS = [(150, 470, .55, -8, .2), (930, 420, .5, 7, .2), (120, 1520, .62, 6, .55), (960, 1540, .6, -9, .55),
       (-40, 990, .7, -4, .8), (1120, 1000, .7, 5, .8), (540, 160, .42, 3, .1)]
deps, dhtml = [], []
for i, (x, y, s, r, pr) in enumerate(POS):
    deps.append({"x": x, "y": y, "s": s, "r": r, "prof": pr})
    blur = f"filter:blur({round((1 - pr) * 4)}px)" if pr < .5 else ""
    dhtml.append(f'<div class="dep" id="dep{i}" style="{blur}"><img src="{esc(fotos[(i + 1) % len(fotos)])}"/></div>')
V["deps_html"] = "".join(dhtml)

# frente do cartão: logo (ou nome), local, selo, categorias
logo = V.get("logo")
fr = f'<img src="{esc(logo)}"/>' if logo else f'<div class="nm">{esc(nome)}</div>'
fr += f'<i class="fio"></i><div class="lc">{esc(V.get("local", ""))}</div>'
if V.get("selo"): fr += f'<div class="sl">{esc(V["selo"])}</div>'
if V.get("categorias"): fr += f'<div class="ct">{esc(V["categorias"])}</div>'
V["frente_html"] = fr
# sem logo: nome em Anton numa linha só, encolhido para caber em ~980 px e centrado na altura do logo (230 px)
_fs = min(140, int(980 / (0.52 * max(len(nome), 1))))
V["logo_close"] = f'<img src="{esc(logo)}"/>' if logo else f'<b style="font-size:{_fs}px;line-height:1;white-space:nowrap;margin-top:{(230 - _fs) // 2}px">{esc(nome)}</b>'

random.seed(7)
po = [{"x": random.randint(40, 1040), "y": random.randint(300, 1800), "t": random.randint(6, 22),
       "v": random.randint(60, 220), "o": round(random.uniform(.35, .85), 2)} for _ in range(16)]
V["poeira_html"] = "".join(f'<i class="po po{i}" style="left:{p["x"]}px;top:{p["y"]}px;width:{p["t"]}px;height:{p["t"]}px;opacity:0"></i>' for i, p in enumerate(po))

# bastidor: vídeo (recortado com ffmpeg) ou foto
mk = V.get("mk_video")
(P / "media").mkdir(exist_ok=True)
if mk:
    ini = float(mk.get("ini", 0))
    dst, capa = P / "media" / "_mk.mp4", P / "media" / "_mk.jpg"
    if not dst.exists() or mk.get("refaz"):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ini), "-i", str(P / mk["src"]), "-t", "3.2", "-an",
                        "-vf", "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(dst)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(dst), "-frames:v", "1", "-q:v", "2", str(capa)], check=True)
    V["mk_capa"] = "media/_mk.jpg"
    V["mk_midia_html"] = '<video id="mkv" class="clip cheia" src="media/_mk.mp4" data-start="11.0" data-duration="3.0" data-track-index="4" style="z-index:15" muted playsinline></video>'
else:
    f = V.get("mk_foto", fotos[-1])
    V["mk_capa"] = f
    V["mk_midia_html"] = f'<img id="mkv" class="clip cheia" src="{esc(f)}" data-start="11.0" data-duration="3.0" data-track-index="4" style="z-index:15"/>'

# pergunta repetida ao fundo (11 linhas)
rep = re.sub(r"[*|]", " ", str(V.get("pergunta", ""))).upper()
rep = re.sub(r"\s+", " ", rep).strip()
V["rep_html"] = "".join(f'<div class="rep an" style="top:{60 + i * 170}px">{esc((rep + " · ") * 3)}</div>' for i in range(11))

# vitrine: 3 produtos
prods = V.get("produtos") or [{"foto": f, "nome": ""} for f in fotos[:3]]
V["prods_html"] = "".join(f'<div class="prod"><img src="{esc(p["foto"])}" style="object-position:{esc(p.get("foco", "50% 50%"))}"/><b>{esc(p.get("nome", ""))}</b></div>' for p in prods[:3])

# CTA: infos confirmadas com check
CHK = '<svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="24" fill="currentColor"/><path d="M15 27 L23 35 L38 18" fill="none" stroke="#1C0709" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
infos = V.get("infos", [])[:3]
V["infos_html"] = "".join(f'<div class="info"><i class="chk" style="color:var(--dest)">{CHK}</i><span>{esc(t)}</span></div>' for t in infos)
V["infos_top"] = 580 + n_cta * 132 + 40
V["cta_tempos"] = [19.8 + i * .3 for i in range(n_cta)]
volta = [{"x": -60, "y": 1560, "r": -9}, {"x": 390, "y": 1600, "r": 3}, {"x": 840, "y": 1560, "r": 10}]
V["volta_html"] = "".join(f'<div class="volta"><img src="{esc(fotos[i % len(fotos)])}"/></div>' for i in range(3))

V["js_params"] = json.dumps({"deps": deps, "poeira": po, "volta": volta, "cta_tempos": V["cta_tempos"],
                             "luz": [[1.0, .45], [3.3, .3], [6.1, .35], [16.2, .4], [19.9, .35]]})

# ícones
V["svg_coracao_linha"] = '<svg viewBox="0 0 24 24"><path d="M12 20.5s-7.5-4.6-9.3-9.2C1.4 8 3.6 4.5 7 4.5c2 0 3.3 1.1 5 3 1.7-1.9 3-3 5-3 3.4 0 5.6 3.5 4.3 6.8-1.8 4.6-9.3 9.2-9.3 9.2z" fill="none" stroke="#111" stroke-width="1.8"/></svg>'
V["svg_coracao_cheio"] = '<svg viewBox="0 0 24 24"><path d="M12 20.5s-7.5-4.6-9.3-9.2C1.4 8 3.6 4.5 7 4.5c2 0 3.3 1.1 5 3 1.7-1.9 3-3 5-3 3.4 0 5.6 3.5 4.3 6.8-1.8 4.6-9.3 9.2-9.3 9.2z" fill="#fff" stroke="rgba(0,0,0,.15)" stroke-width=".6"/></svg>'
V["svg_balao"] = '<svg viewBox="0 0 24 24"><path d="M20.5 11.5a8.5 8.5 0 1 1-3.6-6.9A8.5 8.5 0 0 1 20.5 11.5zM20.5 20.5l-2.6-2.2" fill="none" stroke="#111" stroke-width="1.8" stroke-linecap="round"/></svg>'
V["svg_aviao"] = '<svg viewBox="0 0 24 24"><path d="M21.5 3.5 10 13M21.5 3.5l-7 17-4.5-7.5L2.5 8.5z" fill="none" stroke="#111" stroke-width="1.8" stroke-linejoin="round"/></svg>'
ZAP = '<svg viewBox="0 0 24 24"><path d="M12 2.2a9.7 9.7 0 0 0-8.4 14.6L2.3 21.8l5.1-1.3A9.7 9.7 0 1 0 12 2.2z" fill="#fff"/><path d="M8.6 7.3c.3-.6.6-.6.9-.6h.6c.2 0 .5.1.7.6l.9 2.2c.1.2.1.5-.1.7l-.6.8c-.2.2-.2.4 0 .7.9 1.4 2 2.4 3.5 3.1.3.1.5.1.7-.1l.9-1c.2-.3.5-.3.8-.2l2.1 1c.3.2.5.3.5.5 0 .6-.2 1.4-.9 1.9-.6.5-1.6.8-2.6.6-1.9-.4-4.1-1.7-5.7-3.7-1.4-1.7-2-3.3-2-4.5 0-1 .4-1.6.8-2z" fill="#25D366"/></svg>'
V["svg_zap"] = ZAP
V["svg_zap_branco"] = ZAP

tpl = TPL.read_text(encoding="utf-8")
faltam = []
def preenche(m):
    tipo, k = m.group(1), m.group(2)
    if k not in V:
        faltam.append(k); return m.group(0)
    v = V[k]
    if tipo == "js:": return json.dumps(v, ensure_ascii=False)
    if tipo == "html:": return str(v)
    return str(v) if k == "js_params" else esc(v)
doc = re.sub(r"\{\{(js:|html:)?(\w+)\}\}", preenche, tpl)
if faltam:
    sys.exit("faltam campos no continuo.json: " + ", ".join(sorted(set(faltam))))

md = C.get("marca_dagua", {})
wm_html = ('<div id="wm" class="clip wm" data-start="0.0" data-duration="22.5" data-track-index="41" style="z-index:98;">'
           + marca_dagua.html(md.get("texto", marca_dagua.TEXTO), md.get("linha", "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM")) + "</div>")
doc = doc.replace("/*WM_CSS*/", marca_dagua.CSS).replace("<!--WM_HTML-->", wm_html)
MUSICA = C.get("musica")
if not MUSICA:
    doc = re.sub(r'\n?<audio id="trilha"[^>]*></audio>', "", doc)
(P / "index.html").write_text(doc, encoding="utf-8")

(P / "fonts").mkdir(exist_ok=True)
for f in ("anton-400.woff2", "inter-500.woff2", "inter-700.woff2", "inter-800.woff2", "caveat-600.woff2"):
    shutil.copy2(BASE / "fonts" / f, P / "fonts" / f)
shutil.copy2(BASE / "gsap.min.js", P / "gsap.min.js")
if (BASE / "masterizar.sh").exists(): shutil.copy2(BASE / "masterizar.sh", P / "masterizar.sh")
if not (P / "media" / "grao.png").exists():
    from PIL import Image
    Image.effect_noise((420, 420), 46).convert("RGB").save(P / "media" / "grao.png")
(P / "sons").mkdir(exist_ok=True)
if MUSICA:
    (P / "audio.json").write_text(json.dumps({"dur": 22.5, "tema": C.get("tema", "normal"), "efeitos": False, "musica": MUSICA, "sfx": []}, indent=1), encoding="utf-8")
if not (P / "hyperframes.json").exists():
    (P / "hyperframes.json").write_text('{"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json"}\n', encoding="utf-8")
if not (P / "package.json").exists():
    (P / "package.json").write_text(json.dumps({"name": P.name, "private": True, "type": "module"}), encoding="utf-8")

usados = re.findall(r'src="([^"]+\.(?:jpe?g|png|webp|mp4))"', doc)
falta = sorted({u for u in usados if not (P / u).exists()})
print("index.html ok ->", P / "index.html")
if falta: print("ATENÇÃO, arquivos não encontrados:", ", ".join(falta))
print("sem música (padrão)" if not MUSICA else f"música {MUSICA}: rode python trilha.py {P}")
print("próximo: npx hyperframes lint  ·  storyboard (confira 0.1 · 2.4 · 3.6 · 6.6 · 7.9 · 9.9 · 12.4 · 14.8 · 17.0 · 19.0 · 21.4 s)")
