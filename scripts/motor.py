#!/usr/bin/env python3
"""Motor de vídeo para negócio local (9:16, 1080×1920, sem narração).

Lê <projeto>/roteiro.json e gera:
  media/      clipes cortados e fotos convertidas (só o que o roteiro usa)
  index.html  composição HyperFrames (GSAP), com marcadores de cena p/ a prévia
  audio.json  duração + efeitos sonoros (tempo, nome, volume) p/ trilha.py

Uso: python motor.py <pasta_do_projeto>
Tipos de cena: gancho · produto · urgencia · cta  (ver SKILL.md)
"""
import calendar, datetime, json, random, re, shutil, subprocess, sys
from pathlib import Path

FERR = Path(__file__).resolve().parent
P = Path(sys.argv[1]).resolve()
R = json.loads((P / "roteiro.json").read_text(encoding="utf-8"))
C = {"c1": "#7CCFC0", "c2": "#2B1B14", "c3": "#FBF4EC", "ac": "#C0262D", "ouro": "#D9B26A", **R.get("cores", {})}
DUR = float(R.get("dur", 30))
NATAL = R.get("tema") == "natal"

# ------------------------------------------------------------------ base
for sub in ("media", "sons", "renders", "fonts"):
    (P / sub).mkdir(exist_ok=True)
for f in (FERR / "base" / "fonts").iterdir():
    shutil.copy(f, P / "fonts" / f.name)
for f in ("gsap.min.js", "masterizar.sh"):
    shutil.copy(FERR / "base" / f, P / f)
(P / "hyperframes.json").write_text('{ "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json" }')
(P / "package.json").write_text(json.dumps({"name": P.name, "private": True, "type": "module"}))

HTML, JS, SFX, CENAS = [], [], [], []
_trk = [0]; _mid = [0]
def r(x): return round(float(x), 3)
def trk(): _trk[0] += 1; return _trk[0]
def clip(de, dur, conteudo, cid, z=1, cls="", estilo=""):
    HTML.append(f'<div id="{cid}" class="clip {cls}" data-start="{r(de)}" data-duration="{r(dur)}" '
                f'data-track-index="{trk()}" style="z-index:{z};{estilo}">{conteudo}</div>')
def FT(sel, a, b, t):
    b = dict(b); b.setdefault("immediateRender", False)
    JS.append(f'tl.fromTo("{sel}",{json.dumps(a)},{json.dumps(b)},{r(t)});')
def TO(sel, b, t): JS.append(f'tl.to("{sel}",{json.dumps(b)},{r(t)});')
def SET(sel, b, t): JS.append(f'tl.set("{sel}",{json.dumps(b)},{r(t)});')
def sfx(nome, t, vol=.5): SFX.append([nome, r(max(0, t)), vol])
def cena(nome, tipo, t, d, nota): CENAS.append((nome, tipo, t, d, nota))


# ------------------------------------------------------------------ mídia
# gradação quente igual em tudo (vídeo via ffmpeg, foto via PIL)
sys.path.insert(0, str(Path(__file__).resolve().parent)); import estilos as ES
EST = ES.escolhe(R)                       # estilo do nicho (fonte, gradação, cantos, destaque)
GRADE = ES.ffmpeg_grade(EST)
def gradua(im): return ES.gradua(im, EST)
def Image_merge(*ch):
    from PIL import Image
    return Image.merge("RGB", ch)

def prepara(m, dur):
    """Corta vídeo (sem áudio) ou converte foto para media/. Devolve (caminho_rel, é_video)."""
    src = P / m["src"]; _mid[0] += 1
    if src.suffix.lower() in (".mp4", ".mov", ".webm"):
        out = P / "media" / f"v{_mid[0]:02d}.mp4"
        # nunca congelar o último quadro: recua o início; se o clipe for curto demais, desacelera para caber
        tot = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                   capture_output=True, text=True).stdout.strip() or 0)
        precisa = dur + .3; ini = float(m.get("ini", 0)); lento = ""
        if tot and tot - ini < precisa: ini = max(0.0, tot - precisa - .05)
        if tot and tot < precisa: lento = f"setpts=PTS*{precisa / (tot - .05):.3f},"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ini:.2f}", "-i", str(src),
                        "-t", f"{precisa:.2f}", "-an", "-vf", lento + (f"crop={m['recorte'][2]}:{m['recorte'][3]}:{m['recorte'][0]}:{m['recorte'][1]}," if m.get("recorte") else "") + "scale=720:-2,fps=30," + GRADE, "-c:v", "libx264", "-crf", "17",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], check=True)
        return f"media/{out.name}", True
    from PIL import Image
    out = P / "media" / f"f{_mid[0]:02d}.jpg"
    im = Image.open(src).convert("RGB")
    if m.get("recorte"): x, y, w, h = m["recorte"]; im = im.crop((x, y, x + w, y + h))
    im = gradua(im)
    im.save(out, quality=92)
    return f"media/{out.name}", False

MIDIAS, TRANS, CORTES = [], [], []          # (id, início, duração) · tempos de transição

def midia(m, de, dur, cid, z=2, cls="m"):
    rel, vid = prepara(m, dur)
    MIDIAS.append((cid, de, dur))
    foco = m.get("foco", "50% 50%")
    est = f"z-index:{z};object-position:{foco}"
    if vid:
        HTML.append(f'<video id="{cid}" class="clip {cls}" src="{rel}" muted playsinline data-start="{r(de)}" '
                    f'data-duration="{r(dur)}" data-track-index="{trk()}" style="{est}"></video>')
    else:
        HTML.append(f'<img id="{cid}" class="clip {cls}" src="{rel}" data-start="{r(de)}" data-duration="{r(dur)}" '
                    f'data-track-index="{trk()}" style="{est}" />')
    # Ken Burns contínuo (fotos e vídeos) — algo sempre se move
    amp = .04 if "card" in cls else .12
    z0, z1 = (1.0, 1 + amp) if m.get("zoom", "in") == "in" else (1 + amp, 1.0)
    FT(f"#{cid}", {"scale": z0}, {"scale": z1, "duration": r(dur), "ease": "none"}, de)


# ------------------------------------------------------------------ texto
def palavras(txt, cls="w"):
    """'Bolo *festivo* pra ceia' -> spans por palavra; *x* = destaque."""
    out = []
    for parte in re.split(r"(\*[^*]+\*)", txt):
        if not parte: continue
        d = parte.startswith("*")
        for w in parte.strip("*").split():
            out.append(f'<span class="{cls}{" d" if d else ""}">{w}</span>')
    return " ".join(out)

def acende(sel, t, d=1.2):
    """Palavras visíveis (apagadas) desde o 1º quadro e acendendo em sequência."""
    FT(f"{sel} .w", {"opacity": .22}, {"opacity": 1, "duration": .18, "stagger": d / 8, "ease": "power1.out"}, t)

def entra_palavras(sel, t):
    FT(f"{sel} .w", {"opacity": 0, "y": 26, "filter": "blur(10px)"},
       {"opacity": 1, "y": 0, "filter": "blur(0px)", "duration": .42, "stagger": .07, "ease": "power3.out"}, t)

def sai(sel, t):
    TO(sel, {"opacity": 0, "y": -24, "filter": "blur(10px)", "duration": .25, "ease": "power2.in"}, t)


# ------------------------------------------------------------------ transições
XF = .45   # duração da fusão nos cortes internos (s)

def transicao(t, k):
    """Rodízio suave: luz quente · painel na cor da marca com fio dourado · fusão por escurecimento · íris.
    Tudo com ease sine/power2 e ~0,8–1 s (nada de corte seco nem clarão branco: a pessoa achou abrupto).
    A cena que entra chega com um empurrão leve de zoom (entradas_e_batida)."""
    cid = f"tr{k}"; TRANS.append(t); _tt = R.get("transicoes") or ("leak", "painel", "fusao", "iris"); tipo = _tt[(k - 1) % len(_tt)]
    if tipo == "leak":
        clip(t - .55, 1.4, '<div class="leak"></div>', cid, z=90)
        FT(f"#{cid} .leak", {"xPercent": -100, "opacity": 0}, {"xPercent": -15, "opacity": 1, "duration": .55, "ease": "sine.in"}, t - .55)
        TO(f"#{cid} .leak", {"xPercent": 100, "opacity": 0, "duration": .85, "ease": "sine.out"}, t)
    elif tipo == "painel":
        clip(t - .45, 1.0, '<div class="painel"></div>', cid, z=90)
        FT(f"#{cid} .painel", {"xPercent": 110}, {"xPercent": 0, "duration": .45, "ease": "power2.in"}, t - .45)
        TO(f"#{cid} .painel", {"xPercent": -110, "duration": .55, "ease": "power2.out"}, t)
    elif tipo == "iris":
        clip(t - .45, 1.05, '<div class="iris"></div><i class="iris-anel"></i>', cid, z=90)
        FT(f"#{cid} .iris", {"clipPath": "circle(0% at 50% 50%)"}, {"clipPath": "circle(75% at 50% 50%)", "duration": .45, "ease": "sine.in"}, t - .45)
        TO(f"#{cid} .iris", {"clipPath": "circle(0% at 50% 50%)", "duration": .6, "ease": "sine.out"}, t)
        FT(f"#{cid} .iris-anel", {"scale": .1, "opacity": .9}, {"scale": 2.6, "opacity": 0, "duration": .9, "ease": "sine.out"}, t - .1)
    else:  # fusão: escurece na cor escura da marca e reabre (substitui o clarão branco)
        clip(t - .4, .95, '<div class="fusao"></div>', cid, z=90)
        FT(f"#{cid} .fusao", {"opacity": 0}, {"opacity": .85, "duration": .4, "ease": "sine.in"}, t - .4)
        TO(f"#{cid} .fusao", {"opacity": 0, "duration": .55, "ease": "sine.out"}, t)

def saida(dur=1.1):
    """Fade de saída: a imagem escurece até o preto no último ~1 s (o áudio acompanha em trilha.py)."""
    clip(DUR - dur, dur, '<div class="saida"></div>', "saida", z=97)
    FT("#saida .saida", {"opacity": 0}, {"opacity": 1, "duration": dur, "ease": "sine.inOut"}, DUR - dur)

def batidas():
    """Mesma grade de trilha.py (refrão cabe no vídeo): tempos de cada batida."""
    fim = DUR - .3; B = 60 / (64 / ((fim - .4) / 60))
    return [.4 + i * B for i in range(65)], B

def entradas_e_batida():
    """Mídia que começa numa transição ou num corte entra com soco de zoom; empurrão leve no tempo forte.
    Usa z com perspectiva (não briga com o Ken Burns em scale)."""
    bt, B = batidas()
    for cid, de, dur in MIDIAS:
        if any(abs(de - tt) < .16 for tt in TRANS + CORTES):
            FT(f"#{cid}", {"z": 90, "transformPerspective": 900}, {"z": 0, "transformPerspective": 900, "duration": .9, "ease": "power3.out"}, max(0, de))
        for i, x in enumerate(bt):
            if i % 2 or not (de + .7 <= x <= de + dur - .55) or x < 3.0 or x > DUR - 5.2: continue
            FT(f"#{cid}", {"z": 0, "transformPerspective": 900}, {"z": 45, "transformPerspective": 900, "duration": .08, "ease": "power2.out"}, x)
            TO(f"#{cid}", {"z": 0, "duration": .5, "ease": "power2.out"}, x + .08)

def corte_interno(cid, t):
    """Corte dentro da cena vira fusão: a mídia anterior fica XF s a mais por baixo e a nova aparece por cima."""
    CORTES.append(t)
    FT(f"#{cid}", {"opacity": 0}, {"opacity": 1, "duration": XF, "ease": "sine.inOut"}, t)


# ------------------------------------------------------------------ tipografia editorial
def tokens(txt):
    out = []
    for parte in re.split(r"(\*[^*]+\*)", txt):
        if parte: out += [(w, parte.startswith("*")) for w in parte.strip("*").split()]
    return out

def quebra(txt, maxc=13):
    """'|' força quebra; senão junta palavras até ~maxc caracteres por linha."""
    if "|" in txt: return [tokens(x) for x in txt.split("|")]
    linhas, atual = [], []
    for w, d in tokens(txt):
        if atual and len(" ".join(x for x, _ in atual + [(w, d)])) > maxc: linhas.append(atual); atual = []
        atual.append((w, d))
    linhas += [atual] if atual else []
    if len(linhas) > 1 and len(linhas[-1]) == 1 and len(linhas[-2]) > 1:   # sem viúva
        linhas[-1].insert(0, linhas[-2].pop())
    return linhas

def ed(linhas, cls="ed"):
    """Bloco editorial alinhado à esquerda: cada linha numa máscara; destaque em serifa itálica dourada."""
    h = "".join('<div class="ln"><span class="li">' + " ".join(f'<span class="w{" d" if d else ""}">{w}</span>' for w, d in l) + "</span></div>" for l in linhas)
    return f'<div class="{cls}"><i class="fio"></i>{h}</div>'

def revela(sel, t, passo=.08):
    FT(f"{sel} .fio", {"scaleX": 0}, {"scaleX": 1, "duration": .5, "ease": "expo.out"}, t)
    FT(f"{sel} .li", {"yPercent": 115}, {"yPercent": 0, "duration": .7, "stagger": passo, "ease": "expo.out"}, t + .05)

def esconde(sel, t):
    TO(f"{sel} .li", {"yPercent": -115, "duration": .32, "stagger": .04, "ease": "power3.in"}, t)
    TO(f"{sel} .fio", {"scaleX": 0, "transformOrigin": "100% 50%", "duration": .3, "ease": "power3.in"}, t)

def slam(sel, t, tremer=None, passo=.2):
    """Palavras batendo uma a uma (escala grande -> 1) e a imagem tremendo a cada batida."""
    FT(f"{sel} .w", {"opacity": 0, "scale": 2.4, "filter": "blur(8px)"},
       {"opacity": 1, "scale": 1, "filter": "blur(0px)", "duration": .3, "stagger": passo, "ease": "power4.out"}, t)
    if tremer:
        n = len(re.findall(r'class="w', next(h for h in HTML if f'id="{sel[1:].split()[0]}"' in h)))
        for j in range(n):
            JS.append(f'tl.fromTo("{tremer}",{{x:0,y:0}},{{x:{(-1) ** j * 12},y:{(-1) ** (j + 1) * 8},duration:.05,yoyo:true,repeat:3,ease:"none",immediateRender:false}},{r(t + .2 + j * passo)});')

def contador(t, de_n, ate_n, sel_num):
    JS.append(f'(function(){{var o={{v:{de_n}}};tl.fromTo(o,{{v:{de_n}}},{{v:{ate_n},duration:1.2,ease:"power3.out",immediateRender:false,onUpdate:function(){{var e=document.querySelector("{sel_num}");if(e)e.textContent=Math.round(o.v);}}}},{r(t)});}})();')


# ------------------------------------------------------------------ fundos
def fundo(src, nome, ini=0.0, escuro=.62, desfoque=9):
    """Fundo assado (PIL): foto do produto em cover, desfocada e escurecida na cor da marca. Sem bokeh, sem cor chapada."""
    from PIL import Image, ImageFilter
    s = P / src; out = P / "media" / f"fundo_{nome}.jpg"
    if s.suffix.lower() in (".mp4", ".mov", ".webm"):
        tmp = P / "media" / f"_q_{nome}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ini), "-i", str(s), "-frames:v", "1", str(tmp)], check=True)
        im = Image.open(tmp).convert("RGB"); tmp.unlink()
    else:
        im = Image.open(s).convert("RGB")
    k = max(1080 / im.width, 1920 / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1))
    x0, y0 = (im.width - 1080) // 2, (im.height - 1920) // 2; im = im.crop((x0, y0, x0 + 1080, y0 + 1920))
    if desfoque: im = im.resize((270, 480)).filter(ImageFilter.GaussianBlur(desfoque)).resize((1080, 1920), Image.BICUBIC)
    hexrgb = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    im = gradua(im); im = Image.blend(im, Image.new("RGB", im.size, hexrgb(C["c2"])), escuro)
    im.save(out, quality=90)
    return f"media/{out.name}"

def clip_fundo(src, nome, de, dur, z=10, ini=0.0, **kw):
    rel = fundo(src, nome, ini, **kw)
    MIDIAS.append((f"bg_{nome}", de, dur))
    HTML.append(f'<img id="bg_{nome}" class="clip m" src="{rel}" data-start="{r(de)}" data-duration="{r(dur)}" '
                f'data-track-index="{trk()}" style="z-index:{z}" />')
    FT(f"#bg_{nome}", {"scale": 1.0}, {"scale": 1.1, "duration": r(dur), "ease": "none"}, de)


# ------------------------------------------------------------------ cenas
def c_gancho(c, t, d):
    ms = c["midia"]; parte = d / len(ms)
    for j, m in enumerate(ms):        # montagem de produtos cortando no tempo atrás da frase
        midia(m, t + j * parte, parte + (.35 if j == len(ms) - 1 else XF + .02), f"g_m{j}", z=2 + j)
        if j: corte_interno(f"g_m{j}", t + j * parte)
    clip(t, d + .3, '<div class="sombra forte"></div>', "g_v", z=20)
    clip(t, d, ed([tokens(l) for l in c["texto"]], "ed gancho"), "g_t", z=50)
    cr = c.get("cronometro", True)
    if cr: cronometro(t, d, **(cr if isinstance(cr, dict) else {}))
    # qualquer componente pode entrar no gancho no lugar do cronômetro
    for an in c.get("anotacoes", []):
        anotacao(t + an.get("de", .4), an.get("dur", 1.8), an["x"], an["y"], an["texto"], an.get("lado", "dir"), an.get("sobe", 150))
    if c.get("notificacoes"): notificacoes(t, d, c["notificacoes"], R["marca"])
    if c.get("checklist"):
        K = c["checklist"]; checklist(t + K.get("de", .2), d - K.get("de", .2), K.get("titulo", "Lista da festa"), K["itens"], K.get("x", 520), K.get("y", 400))
    if c.get("pergunta"):
        Q = c["pergunta"]; pergunta(t + Q.get("de", .1), d - Q.get("de", .1), Q["texto"], Q["resposta"], Q.get("y", 360))
    if c.get("selo"): selo_topo(t, d, c["selo"])
    JS.append(f'tl.fromTo("#g_t .ed",{{scale:1.05}},{{scale:1,duration:{r(d)},ease:"none",immediateRender:false}},{r(t)});')
    FT("#g_t .d", {"x": 40}, {"x": 0, "duration": .9, "ease": "expo.out"}, t + .35)
    esconde("#g_t", t + d - .35)
    cena("Gancho", "texto", t, d, "Frase legível desde o 1º quadro, alinhada à esquerda; produtos cortando no tempo atrás.")

# ------------------------------------------------------------------ motion graphics interativos
WPP_ICO = ('<svg viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="#25D366"/>'
           '<path d="M12 4.6a7.3 7.3 0 0 0-6.3 11l-1 3.8 3.9-1A7.3 7.3 0 1 0 12 4.6z" fill="#fff"/>'
           '<path d="M9.4 8.4c.2-.4.4-.4.6-.4h.4c.1 0 .3 0 .5.4l.6 1.5c.1.2.1.3 0 .5l-.4.5c-.1.1-.1.3 0 .5.6 1 1.4 1.7 2.4 2.1.2.1.3.1.5-.1l.6-.7c.1-.2.3-.2.5-.1l1.4.7c.2.1.3.2.3.3 0 .4-.1 1-.6 1.3-.4.3-1.1.5-1.8.4-1.3-.3-2.8-1.2-3.9-2.5-1-1.2-1.4-2.3-1.4-3.1 0-.7.3-1.1.5-1.4z" fill="#25D366"/></svg>')

_an = [0]
def anotacao(de, dur, x, y, texto, lado="dir", sobe=150):
    """Ponto pulsando em cima do produto + linha que se desenha + rótulo. Só rotular o que se vê na imagem."""
    _an[0] += 1; cid = f"an{_an[0]}"
    dx = 170 if lado == "dir" else -170; x2, y2 = x + dx, y - sobe
    w = 1080
    svg = (f'<svg class="an-l" viewBox="0 0 {w} 1920" width="{w}" height="1920"><path d="M{x} {y} L{x + dx * .35:.0f} {y2} L{x2} {y2}" '
           f'fill="none" stroke="rgba(0,0,0,.6)" stroke-width="13" stroke-linecap="round" stroke-dasharray="600" stroke-dashoffset="600"/>'
           f'<path d="M{x} {y} L{x + dx * .35:.0f} {y2} L{x2} {y2}" '
           f'fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-dasharray="600" stroke-dashoffset="600"/></svg>')
    rot = (f'<div class="an-t {lado}" style="{"left" if lado == "dir" else "right"}:{(x2 + 18) if lado == "dir" else (w - x2 + 18)}px;top:{y2 - 42}px">'
           f'<span>{texto}</span></div>')
    clip(de, dur, f'{svg}<i class="an-p" style="left:{x - 30}px;top:{y - 30}px"></i><i class="an-o" style="left:{x - 30}px;top:{y - 30}px"></i>{rot}', cid, z=48)
    FT(f"#{cid} .an-p", {"scale": 0}, {"scale": 1, "duration": .35, "ease": "back.out(3)"}, de)
    JS.append(f'tl.fromTo("#{cid} .an-o",{{scale:1,opacity:.9}},{{scale:2.6,opacity:0,duration:.9,repeat:{max(0, int(dur / .9) - 1)},ease:"power2.out",immediateRender:false}},{r(de + .1)});')
    FT(f"#{cid} .an-l path", {"strokeDashoffset": 600}, {"strokeDashoffset": 0, "duration": .45, "ease": "power2.inOut"}, de + .2)
    FT(f"#{cid} .an-t span", {"yPercent": 110}, {"yPercent": 0, "duration": .45, "ease": "expo.out"}, de + .55)
    TO(f"#{cid}", {"opacity": 0, "duration": .25}, de + dur - .25)

_nt = [0]
def notificacoes(de, dur, msgs, nome):
    _nt[0] += 1; nid = f"notif{_nt[0]}"
    """Mensagens de cliente chegando em pilha (estilo notificação do celular): mostra a demanda em vez de dizer."""
    cards = "".join(f'<div class="nt nt{j}"><i>{WPP_ICO}</i><div><small><b>WhatsApp</b> · agora</small><p>{m}</p></div></div>'
                    for j, m in enumerate(msgs[:3]))
    clip(de, dur, f'<div class="nts">{cards}</div>', nid, z=46)
    for j in range(len(msgs[:3])):
        FT(f"#{nid} .nt{j}", {"y": -260, "opacity": 0, "scale": .9}, {"y": 0, "opacity": 1, "scale": 1, "duration": .55, "ease": "back.out(1.5)"}, de + .15 + j * .45)
    TO(f"#{nid} .nt", {"y": -120, "opacity": 0, "duration": .3, "stagger": .05, "ease": "power2.in"}, de + dur - .4)

def conversa(t, msg):
    """Chat do WhatsApp: barra com foto do perfil 'online', digitando…, mensagem do cliente e ✓✓ ficando azul."""
    foto = prepara({"src": R.get("perfil", "ig/perfil.jpg")}, 0)[0] if (P / R.get("perfil", "ig/perfil.jpg")).exists() else ""
    av = f'<img src="{foto}"/>' if foto else "<b></b>"
    html = (f'<div class="chat"><div class="chat-h">{av}<div><b>{R["marca"]}</b><small class="on">online</small></div></div>'
            f'<div class="chat-c"><div class="dig"><i></i><i></i><i></i></div>'
            f'<div class="bal"><span>{msg}</span><em>agora <svg viewBox="0 0 18 12"><path d="M1 6l3 3 6-7M7 9l1 1 8-9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></em></div></div></div>')
    clip(t, 999, html, "chat_x", z=61)   # duração ajustada abaixo
    HTML[-1] = HTML[-1].replace('data-duration="999.0"', f'data-duration="{r(DUR - t)}"')
    FT("#chat_x .chat", {"y": -80, "opacity": 0, "scale": .94}, {"y": 0, "opacity": 1, "scale": 1, "duration": .6, "ease": "expo.out"}, t)
    FT("#chat_x .dig", {"opacity": 0, "scale": .6}, {"opacity": 1, "scale": 1, "duration": .25, "ease": "back.out(2)"}, t + .4)
    JS.append(f'tl.fromTo("#chat_x .dig i",{{y:0}},{{y:-10,duration:.18,yoyo:true,repeat:3,stagger:.08,ease:"sine.inOut",immediateRender:false}},{r(t + .5)});')
    TO("#chat_x .dig", {"opacity": 0, "scale": .6, "duration": .15}, t + 1.25)
    FT("#chat_x .bal", {"opacity": 0, "scale": .3, "y": 30}, {"opacity": 1, "scale": 1, "y": 0, "duration": .45, "ease": "back.out(2)"}, t + 1.3)
    FT("#chat_x .bal em", {"color": "#8696a0"}, {"color": "#53bdeb", "duration": .2}, t + 2.0)
    JS.append(f'tl.fromTo("#chat_x .on",{{opacity:1}},{{opacity:.35,duration:.5,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}},{r(t + .6)});')

def cronometro(de, dur, cx=540, cy=610, raio=190):
    """Cronômetro: anel vermelho enchendo quase até o fim e ponteiro correndo (gancho de 'última hora')."""
    c = 2 * 3.1416 * raio
    svg = (f'<svg class="crono" viewBox="0 0 {raio * 2 + 60} {raio * 2 + 120}" style="left:{cx - raio - 30}px;top:{cy - raio - 90}px;width:{raio * 2 + 60}px">'
           f'<rect x="{raio + 30 - 26}" y="0" width="52" height="44" rx="10" fill="#fff"/><rect x="{raio + 30 - 60}" y="30" width="120" height="22" rx="8" fill="#fff"/>'
           f'<circle cx="{raio + 30}" cy="{raio + 90}" r="{raio}" fill="rgba(0,0,0,.35)" stroke="#fff" stroke-width="14"/>'
           f'<circle class="crono-a" cx="{raio + 30}" cy="{raio + 90}" r="{raio - 30}" fill="none" stroke="{C["ac"]}" stroke-width="40" '
           f'stroke-dasharray="{c:.0f}" stroke-dashoffset="{c:.0f}" transform="rotate(-90 {raio + 30} {raio + 90})"/>'
           f'<g class="crono-p"><line x1="{raio + 30}" y1="{raio + 90}" x2="{raio + 30}" y2="{110}" stroke="#fff" stroke-width="12" stroke-linecap="round"/></g>'
           f'<circle cx="{raio + 30}" cy="{raio + 90}" r="18" fill="#fff"/></svg>')
    clip(de, dur, svg, "crono", z=45)
    o = f"{raio + 30}px {raio + 90}px"
    FT("#crono .crono", {"scale": 0, "rotation": -30}, {"scale": 1, "rotation": 0, "duration": .5, "ease": "back.out(1.8)"}, de)
    FT("#crono .crono-a", {"strokeDashoffset": round(c * 2 * 3.1416 * (raio - 30) / c)}, {"strokeDashoffset": round(2 * 3.1416 * (raio - 30) * .06), "duration": dur - .6, "ease": "power1.in"}, de + .2)
    JS.append(f'tl.fromTo("#crono .crono-p",{{rotation:0,svgOrigin:"{raio + 30} {raio + 90}"}},{{rotation:{360 * 3 - 22},svgOrigin:"{raio + 30} {raio + 90}",duration:{r(dur - .6)},ease:"power1.in",immediateRender:false}},{r(de + .2)});')
    TO("#crono .crono", {"scale": .6, "opacity": 0, "duration": .3, "ease": "power2.in"}, de + dur - .35)

def selo_topo(de, dur, texto):
    clip(de, dur, f'<div class="chip"><i></i>{texto}</div>', "chip", z=56)
    FT("#chip .chip", {"x": -60, "opacity": 0}, {"x": 0, "opacity": 1, "duration": .5, "ease": "expo.out"}, de + .1)
    JS.append(f'tl.fromTo("#chip .chip i",{{scale:1,opacity:1}},{{scale:.5,opacity:.3,duration:.4,yoyo:true,repeat:{int(dur / .4)},ease:"sine.inOut",immediateRender:false}},{r(de)});')
    TO("#chip .chip", {"opacity": 0, "duration": .25}, de + dur - .3)

_lp = [0]
def lupa(src, de, dur, x, y, raio=190, zoom=2.2, ini=0.0):
    """Lupa: círculo que abre sobre o produto mostrando o detalhe ampliado."""
    _lp[0] += 1; cid = f"lp{_lp[0]}"
    img = fundo(src, f"lupa{_lp[0]}", ini, escuro=0, desfoque=0)
    html = (f'<div class="lupa" style="clip-path:circle(0px at {x}px {y}px)"><img src="{img}" style="transform-origin:{x}px {y}px;transform:scale({zoom})"/></div>'
            f'<i class="lupa-a" style="left:{x - raio}px;top:{y - raio}px;width:{raio * 2}px;height:{raio * 2}px"></i>')
    clip(de, dur, html, cid, z=47)
    FT(f"#{cid} .lupa", {"clipPath": f"circle(0px at {x}px {y}px)"}, {"clipPath": f"circle({raio - 6}px at {x}px {y}px)", "duration": .5, "ease": "back.out(1.6)"}, de)
    FT(f"#{cid} .lupa-a", {"scale": 0}, {"scale": 1, "duration": .5, "ease": "back.out(1.6)"}, de)
    JS.append(f'tl.fromTo("#{cid} .lupa img",{{scale:{zoom}}},{{scale:{zoom + .4},duration:{r(dur)},ease:"none",immediateRender:false}},{r(de)});')
    TO(f"#{cid} .lupa-a, #{cid} .lupa", {"opacity": 0, "duration": .25}, de + dur - .25)

_ct = [0]
def curtida(de, x, y):
    """Toque duplo com coração (como curtir no Instagram)."""
    _ct[0] += 1; cid = f"ct{_ct[0]}"
    heart = '<svg viewBox="0 0 24 22"><path d="M12 21.6 10.3 20C4.2 14.6.3 11 .3 6.6.3 3 3.1.3 6.6.3c2 0 3.9.9 5.4 2.4C13.5 1.2 15.4.3 17.4.3 20.9.3 23.7 3 23.7 6.6c0 4.4-3.9 8-10 13.4z" fill="#fff"/></svg>'
    raios = "".join(f'<b style="transform:rotate({a}deg)"></b>' for a in range(0, 360, 45))
    clip(de, 1.4, f'<div class="cor" style="left:{x - 130}px;top:{y - 120}px">{heart}<div class="cor-r">{raios}</div></div>'
                  f'<i class="tq2" style="left:{x - 50}px;top:{y - 50}px"></i>', cid, z=49)
    for k in range(2):
        FT(f"#{cid} .tq2", {"scale": .3, "opacity": .9}, {"scale": 1.5, "opacity": 0, "duration": .3, "ease": "power2.out"}, de + k * .18)
    FT(f"#{cid} .cor svg", {"scale": 0, "rotation": -15}, {"scale": 1, "rotation": 0, "duration": .45, "ease": "back.out(3)"}, de + .3)
    FT(f"#{cid} .cor-r b", {"scaleY": 0, "opacity": 1}, {"scaleY": 1, "opacity": 0, "duration": .5, "ease": "power2.out"}, de + .35)
    TO(f"#{cid} .cor svg", {"y": -120, "opacity": 0, "scale": .7, "duration": .5, "ease": "power2.in"}, de + .9)

def enquete(de, dur, pergunta, opcoes, escolha=0):
    """Enquete estilo story: pergunta + 2 opções; um toque escolhe e a opção enche na cor da marca."""
    ops = "".join(f'<div class="op" id="op{j}"><i class="op-f"></i><span>{o}</span><em>✓</em></div>' for j, o in enumerate(opcoes[:2]))
    clip(de, dur, f'<div class="enq"><p>{pergunta}</p>{ops}</div><i class="tq3"></i>', "enq", z=49)
    FT("#enq .enq", {"scale": .6, "opacity": 0, "rotation": -4}, {"scale": 1, "opacity": 1, "rotation": 0, "duration": .5, "ease": "back.out(1.8)"}, de)
    FT("#enq .op", {"x": -40, "opacity": 0}, {"x": 0, "opacity": 1, "duration": .35, "stagger": .1, "ease": "expo.out"}, de + .25)
    tq = de + 1.1
    FT("#enq .tq3", {"scale": .3, "opacity": .9}, {"scale": 1.6, "opacity": 0, "duration": .45, "ease": "power2.out"}, tq)
    FT(f"#op{escolha} .op-f", {"scaleX": 0}, {"scaleX": 1, "duration": .45, "ease": "expo.out"}, tq + .05)
    FT(f"#op{escolha} span, #op{escolha} em", {"color": "#111"}, {"color": "#fff", "duration": .2}, tq + .15)
    FT(f"#op{escolha} em", {"scale": 0}, {"scale": 1, "duration": .3, "ease": "back.out(3)"}, tq + .3)
    TO("#enq .enq", {"scale": .8, "opacity": 0, "duration": .3, "ease": "power2.in"}, de + dur - .35)

def ticket(de, dur, titulo, linhas, carimbo="CONFIRMADO", x=560, y=820):
    """Etiqueta de pedido saindo como impressão + carimbo batendo. Sem preço, prazo ou número inventado."""
    li = "".join(f"<p>{l}</p>" for l in linhas)
    clip(de, dur, f'<div class="tk" style="left:{x}px;top:{y}px"><div class="tk-in"><h4>{titulo}</h4>{li}<i class="tk-c">{carimbo}</i></div></div>', "ticket", z=49)
    FT("#ticket .tk-in", {"yPercent": 100}, {"yPercent": 0, "duration": .9, "ease": "steps(9)"}, de)
    FT("#ticket .tk", {"rotation": 0}, {"rotation": 4, "duration": .4, "ease": "back.out(2)"}, de + .9)
    FT("#ticket .tk-c", {"scale": 2.6, "opacity": 0, "rotation": -30}, {"scale": 1, "opacity": .95, "rotation": -14, "duration": .3, "ease": "power4.in"}, de + 1.35)
    JS.append(f'tl.fromTo("#ticket .tk",{{scale:1}},{{scale:.96,duration:.08,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{r(de + 1.65)});')
    TO("#ticket .tk", {"y": 80, "opacity": 0, "duration": .3, "ease": "power2.in"}, de + dur - .3)

_ck = [0]
def checklist(de, dur, titulo, itens, x=520, y=700):
    """Lista que se marca item por item (ex.: lista da festa). Só itens que aparecem nas imagens."""
    _ck[0] += 1; cid = f"checklist{_ck[0]}"
    li = "".join(f'<li class="ck{i}"><b><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></b><span>{t}</span></li>' for i, t in enumerate(itens))
    clip(de, dur, f'<div class="ckl" style="left:{x}px;top:{y}px"><h4>{titulo}</h4><ul>{li}</ul></div>', cid, z=49)
    FT(f"#{cid} .ckl", {"y": 120, "opacity": 0, "rotation": 6}, {"y": 0, "opacity": 1, "rotation": -3, "duration": .5, "ease": "back.out(1.6)"}, de)
    passo = min(.42, (dur - 1.2) / max(1, len(itens)))
    for i in range(len(itens)):
        q = de + .55 + i * passo
        FT(f"#{cid} .ck{i}", {"opacity": .35}, {"opacity": 1, "duration": .15}, q)
        FT(f"#{cid} .ck{i} b", {"backgroundColor": "rgba(0,0,0,0)"}, {"backgroundColor": "var(--ac)", "duration": .12}, q)
        FT(f"#{cid} .ck{i} path", {"strokeDashoffset": 30}, {"strokeDashoffset": 0, "duration": .22, "ease": "power2.out"}, q + .05)
        FT(f"#{cid} .ck{i} b", {"scale": 1.35}, {"scale": 1, "duration": .25, "ease": "back.out(3)"}, q)
    TO(f"#{cid} .ckl", {"y": 80, "opacity": 0, "duration": .3, "ease": "power2.in"}, de + dur - .3)

_pg = [0]
def pergunta(de, dur, texto, resposta, y=360):
    """Caixa de pergunta de story: o card cai, a resposta é digitada letra a letra."""
    _pg[0] += 1; cid = f"pg{_pg[0]}"
    clip(de, dur, f'<div class="pg" style="top:{y}px"><div class="pg-h">{texto}</div><div class="pg-r"><span>{resposta}</span><i class="pg-c"></i></div></div>', cid, z=48)
    FT(f"#{cid} .pg", {"y": -320, "rotation": -8, "opacity": 0}, {"y": 0, "rotation": -2, "opacity": 1, "duration": .6, "ease": "back.out(1.6)"}, de)
    n = len(resposta); dig = min(1.4, n * .055)
    FT(f"#{cid} .pg-r span", {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0% 0 0)", "duration": dig, "ease": f"steps({n})"}, de + .6)
    JS.append(f'tl.fromTo("#{cid} .pg-c",{{opacity:1}},{{opacity:0,duration:.3,repeat:{int(dur / .6)},yoyo:true,ease:"steps(1)",immediateRender:false}},{r(de + .6)});')
    TO(f"#{cid} .pg", {"y": -160, "opacity": 0, "duration": .3, "ease": "power2.in"}, de + dur - .3)

_rl = [0]
def roleta(de, dur, prefixo, itens):
    """Palavras girando como caça-níquel (serviços/categorias reais do negócio), para na última."""
    _rl[0] += 1; cid = f"rl{_rl[0]}"
    lista = itens + [itens[0]]
    ws = "".join(f"<b>{w}</b>" for w in lista)
    clip(de, dur, f'<div class="rl"><p class="rl-p">{prefixo}</p><div class="rl-j"><div class="rl-s">{ws}</div></div></div>', cid, z=50)
    FT(f"#{cid} .rl", {"y": 80, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .45, "ease": "expo.out"}, de)
    passo = (dur - 1.1) / len(itens)
    for i in range(1, len(itens)):
        TO(f"#{cid} .rl-s", {"yPercent": -100 * i / len(lista), "duration": .35, "ease": "back.inOut(1.4)"}, de + .45 + i * passo)
    TO(f"#{cid} .rl", {"y": -80, "opacity": 0, "duration": .3, "ease": "power2.in"}, de + dur - .3)

def c_produto(c, t, d, k):
    """Rodízio de layouts (motion de card) com a tipografia editorial: cheio · cartões · dividido."""
    ms = c["midia"]; parte = d / len(ms)
    lay = c.get("layout") or ("cheio", "cartoes", "dividido")[(k - 1) % 3]
    if lay == "cartoes" and len(ms) >= 2:
        clip_fundo(ms[0]["src"], f"p{k}", t, d + .35, z=2, ini=ms[0].get("ini", 0))
        for j, m in enumerate(ms[:2]):
            de = t + j * parte * .7
            midia(m, de, t + d + .02 - de, f"p{k}_{j}", z=4 + j, cls=f"m card cd{j}")
            FT(f"#p{k}_{j}", {"x": 760 if j else -760, "rotation": 16 if j else -16, "opacity": 0},
               {"x": 0, "rotation": 4 if j else -3, "opacity": 1, "duration": .65, "ease": "back.out(1.3)"}, de)
            JS.append(f'tl.fromTo("#p{k}_{j}",{{y:0}},{{y:{-18 if j else 14},duration:1.6,yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false}},{r(de + .7)});')
    elif lay == "vitrine" and len(ms) >= 2:
        # vitrine de resultados: pilha de cards passando como story, barra de progresso e etiqueta do que se vê
        n = min(4, len(ms)); passo = d / n
        clip_fundo(ms[0]["src"], f"p{k}", t, d + .35, z=2, ini=ms[0].get("ini", 0))
        barras = "".join(f'<i><b class="vb{j}"></b></i>' for j in range(n))
        clip(t, d + .02, f'<div class="vt-bar">{barras}</div>', f"p{k}_vb", z=12)
        for j, m in enumerate(ms[:n]):
            cid = f"p{k}_{j}"
            midia(m, t, d + .02, cid, z=10 - j, cls="m card vt")
            FT(f"#{cid}", {"y": 260 + j * 30, "rotation": (-1) ** j * 4, "opacity": 0}, {"y": j * 18, "rotation": (-1) ** j * 2.5, "opacity": 1, "duration": .6, "ease": "back.out(1.3)"}, t + j * .06)
            FT(f"#p{k}_vb .vb{j}", {"scaleX": 0}, {"scaleX": 1, "duration": passo, "ease": "none"}, t + j * passo)
            if j < n - 1:
                sai = t + (j + 1) * passo - .28
                TO(f"#{cid}", {"x": -1150, "rotation": -18, "duration": .42, "ease": "power3.in"}, sai)
                for q in range(j + 1, n):
                    TO(f"#p{k}_{q}", {"y": (q - j - 1) * 18, "rotation": (-1) ** q * 2.5 if q > j + 1 else 0, "duration": .4, "ease": "power2.out"}, sai + .2)
            if m.get("rotulo"):
                ini = t + j * passo + (.5 if j == 0 else .2)
                clip(ini, passo - (.55 if j == 0 else .25), f'<div class="vt-tag"><span>{m["rotulo"]}</span></div>', f"p{k}_r{j}", z=13)
                FT(f"#p{k}_r{j} span", {"y": 70}, {"y": 0, "duration": .35, "ease": "back.out(2)"}, ini)
    elif lay == "sabores":
        # cardápio: um item por corte rápido, nome grande no topo + contador 01/04 (lote 18/12: estrutura diferente)
        n = len(ms); passo = d / n
        for j, m in enumerate(ms):
            cid = f"p{k}_{j}"
            midia(m, t + j * passo, passo + (.35 if j == n - 1 else .14), cid, z=2 + j)
            if j: FT(f"#{cid}", {"clipPath": "inset(0% 0% 100% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)", "duration": .32, "ease": "power3.out"}, t + j * passo)
            if m.get("rotulo"):
                clip(t + j * passo, passo - .02, f'<div class="sb"><small>{j + 1:02d}<i>/{n:02d}</i></small><div class="sb-l"><b>{m["rotulo"]}</b></div></div>', f"p{k}_s{j}", z=55)
                FT(f"#p{k}_s{j} b", {"yPercent": 110}, {"yPercent": 0, "duration": .38, "ease": "expo.out"}, t + j * passo + .06)
                FT(f"#p{k}_s{j} small", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0, "duration": .3, "ease": "power2.out"}, t + j * passo + .04)
    elif lay == "dividido" and len(ms) >= 2:
        for j, m in enumerate(ms[:2]):
            midia(m, t, d + .02, f"p{k}_{j}", z=2 + j, cls=f"m meia mh{j}")
            FT(f"#p{k}_{j}", {"xPercent": -100 if j == 0 else 100}, {"xPercent": 0, "duration": .6, "ease": "expo.out"}, t + j * .15)
        clip(t, d, '<i class="costura"></i>', f"p{k}_c", z=8)
        FT(f"#p{k}_c .costura", {"scaleX": 0}, {"scaleX": 1, "duration": .6, "ease": "expo.out"}, t + .35)
    else:
        for j, m in enumerate(ms):
            cid = f"p{k}_{j}"
            midia(m, t + j * parte, parte + (.35 if j == len(ms) - 1 else XF + .02), cid, z=2 + j)
            if j: corte_interno(cid, t + j * parte)
    clip(t, d + .3, '<div class="sombra"></div>', f"p{k}_v", z=20)
    clip(t, d, ed(quebra(c["texto"], 17)), f"p{k}_t", z=50)
    if c.get("lupa"):
        L = c["lupa"]; m0 = ms[L.get("midia", 0)]
        lupa(m0["src"], t + L.get("de", .6), L.get("dur", 1.5), L["x"], L["y"], L.get("raio", 190), L.get("zoom", 2.2), m0.get("ini", 0))
    if c.get("curtida"):
        curtida(t + c["curtida"].get("de", 1.2), c["curtida"]["x"], c["curtida"]["y"])
    if c.get("enquete"):
        E = c["enquete"]; enquete(t + E.get("de", .6), E.get("dur", 2.6), E["pergunta"], E["opcoes"], E.get("escolha", 0))
    for an in c.get("anotacoes", []):
        anotacao(t + an.get("de", .7), an.get("dur", 1.6), an["x"], an["y"], an["texto"], an.get("lado", "dir"), an.get("sobe", 150))
    revela(f"#p{k}_t", t + .25); esconde(f"#p{k}_t", t + d - .35)
    cena(f"Produto {k} · {lay}", "broll", t, d, c["texto"].replace("*", ""))

def calendario(t, d, hoje, alvo=24):
    ano, mes = hoje.year, 12
    ini, ndias = calendar.monthrange(ano, mes)
    off = (ini + 1) % 7
    cel = ['<b class="vz"></b>'] * off
    for dia in range(1, ndias + 1):
        cls = ("pas" if dia < hoje.day else "") + (" alvo" if dia == alvo else "")
        cel.append(f'<b class="dia {cls}" id="cd{dia}">{dia}</b>')
    cab = "".join(f"<u>{x}</u>" for x in "DSTQQSS")
    pos = lambda dia: ((off + dia - 1) % 7, (off + dia - 1) // 7)
    x0, y0 = pos(min(hoje.day, alvo))
    html = (f'<div class="cal"><div class="cal-h"><span>Dezembro</span><em class="ceia">Ceia · {alvo}/12</em></div>'
            f'<div class="cal-g">{cab}{"".join(cel)}<i class="anel"></i></div></div>')
    clip(t, d, html, "u_cal", z=30)
    FT("#u_cal .cal", {"y": 220, "rotation": -6, "opacity": 0}, {"y": 0, "rotation": 0, "opacity": 1, "duration": .6, "ease": "back.out(1.4)"}, t)
    FT("#u_cal .dia", {"opacity": 0, "scale": .5}, {"opacity": 1, "scale": 1, "duration": .25, "stagger": .012, "ease": "back.out(2)"}, t + .15)
    FT("#u_cal .anel", {"x": x0 * 100, "y": y0 * 92, "scale": 0, "opacity": 1}, {"x": x0 * 100, "y": y0 * 92, "scale": 1, "opacity": 1, "duration": .3, "ease": "back.out(2)"}, t + .7)
    tt = t + 1.0
    for dia in range(hoje.day + 1, alvo + 1):
        x, y = pos(dia)
        TO("#u_cal .anel", {"x": x * 100, "y": y * 92, "duration": .16, "ease": "power2.inOut"}, tt); tt += .2
    TO("#u_cal .anel", {"scale": 1.3, "opacity": 0, "duration": .3, "ease": "power2.out"}, tt)
    FT(f"#cd{alvo}", {"backgroundColor": "rgba(0,0,0,0)", "color": C["c2"]}, {"backgroundColor": C["ac"], "color": "#fff", "duration": .25}, tt)
    JS.append(f'tl.fromTo("#cd{alvo}",{{scale:1}},{{scale:1.3,duration:.15,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{r(tt)});')
    FT("#u_cal .ceia", {"opacity": 0, "scale": .4}, {"opacity": 1, "scale": 1, "duration": .35, "ease": "back.out(2.5)"}, tt + .05)
    return tt

def c_urgencia(c, t, d):
    hoje = datetime.date.fromisoformat(R["hoje"]) if R.get("hoje") else datetime.date.today()
    a, b = t + d * .28, t + d * .62
    # 1 · movimento: palavras gigantes batendo, uma por linha
    midia(c["midia1"], t, a - t + .35, "u_m1", z=2)
    clip(t, a - t + .3, '<div class="sombra forte"></div>', "u_v1", z=20)
    clip(t, a - t, ed([[x] for x in tokens(c["texto1"])], "ed gigante"), "u_t1", z=50)
    slam("#u_t1", t + .25); esconde("#u_t1", a - .35)
    if c.get("notificacoes"): notificacoes(t, a - t, c["notificacoes"], R["marca"])
    cena("Urgência · movimento", "texto", t, a - t, c["texto1"].replace("*", ""))
    # 2 · meio: calendário até o 24 (Natal) ou roleta de serviços (vídeo normal / "meio")
    clip_fundo(c.get("fundo") or c["midia3"]["src"], "urg", a, t + d - a + .3, z=10, ini=c["midia3"].get("ini", 0) + 1)
    if c.get("roleta") or not NATAL:
        RL = c.get("roleta") or {"prefixo": "Aqui tem", "itens": ["qualidade"]}
        if RL.get("midia"):  # foto nítida atrás da roleta (sem fundo vazio)
            midia(RL["midia"], a, b - a + .3, "u_rlf", z=11)
            clip(a, b - a + .3, '<div class="sombra forte"></div>', "u_rlv", z=12)
        roleta(a, b - a, RL.get("prefixo", "Aqui tem"), RL["itens"])
        cena("Urgência · roleta", "texto", a, b - a, RL.get("prefixo", "") + " " + " / ".join(RL["itens"]))
    else:
        alvo = 24; faltam = alvo - hoje.day if hoje.month == 12 else 0
        fim = calendario(a, b - a, hoje, alvo)
        rod = f'<div class="falta">faltam <b class="cnum">{faltam}</b> dias</div>' if 1 < faltam < 24 else ""
        clip(a, b - a, f'{rod}{ed(quebra(c["texto2"], 16), "ed baixo")}', "u_dia", z=50)
        revela("#u_dia .baixo", a + .5)
        if rod:
            FT("#u_dia .falta", {"y": 40, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .5, "ease": "expo.out"}, a + .9)
            contador(a + .95, 30, faltam, "#u_dia .cnum")
        TO("#u_cal .cal", {"y": -80, "opacity": 0, "rotation": 4, "duration": .32, "ease": "power2.in"}, b - .32)
        TO("#u_dia .falta", {"opacity": 0, "duration": .3}, b - .32)
        esconde("#u_dia .baixo", b - .35)
        cena("Urgência · calendário", "metade", a, b - a, f"Card do calendário: anel anda de hoje até o {alvo} (Ceia)" + (f"; faltam {faltam} dias" if rod else ""))
    # 3 · mãos no produto em card + chamada
    clip(b, t + d - b + .3, '<div class="cartao"></div>', "u_card", z=25)
    midia(c["midia3"], b, t + d - b + .3, "u_m3", z=26, cls="m card")
    FT("#u_card .cartao, #u_m3", {"y": 260, "rotation": 5, "opacity": 0}, {"y": 0, "rotation": 0, "opacity": 1, "duration": .6, "ease": "back.out(1.3)"}, b)
    clip(b, t + d - b, ed(quebra(c["texto3"], 16), "ed sob-faixa"), "u_t3", z=50)
    revela("#u_t3", b + .45); esconde("#u_t3", t + d - .35)
    for an in c.get("anotacoes3", []):
        anotacao(b + an.get("de", .7), an.get("dur", 1.6), an["x"], an["y"], an["texto"], an.get("lado", "dir"), an.get("sobe", 150))
    if c.get("checklist"):
        K = c["checklist"]; checklist(b + K.get("de", .9), t + d - b - K.get("de", .9), K.get("titulo", "Lista da festa"), K["itens"], K.get("x", 520), K.get("y", 700))
    if c.get("ticket"):
        T = c["ticket"]; ticket(b + T.get("de", 1.0), t + d - b - T.get("de", 1.0), T["titulo"], T["linhas"], T.get("carimbo", "CONFIRMADO"), T.get("x", 560), T.get("y", 820))
    cena("Urgência · chamada", "metade", b, t + d - b, c["texto3"].replace("*", ""))

def lente(de, dur, linhas, cy=760):
    """Teste de vista (ótica): quadro de letras desfocado; uma lente redonda passa e deixa nítido o que está embaixo."""
    tam = [150, 118, 96, 80, 66, 56][:len(linhas)]
    corpo = "".join(f'<p style="font-size:{tam[min(j, len(tam)-1)]}px">{l}</p>' for j, l in enumerate(linhas))
    html = (f'<div class="lt" style="top:{cy - 380}px"><div class="lt-c lt-b">{corpo}</div><div class="lt-c lt-n">{corpo}</div>'
            f'<i class="lt-aro"></i></div>')
    cid = f"lt{int(de*100)}"; clip(de, dur, html, cid, z=40)
    pts = [(400, 150), (560, 330), (250, 470), (400, 640)]
    x0, y0 = pts[0]
    FT(f"#{cid} .lt", {"opacity": 0}, {"opacity": 1, "duration": .4, "ease": "power2.out"}, de)
    FT(f"#{cid} .lt-n", {"clipPath": f"circle(0px at {x0}px {y0}px)"}, {"clipPath": f"circle(175px at {x0}px {y0}px)", "duration": .45, "ease": "back.out(1.6)"}, de + .3)
    FT(f"#{cid} .lt-aro", {"x": x0 - 185, "y": y0 - 185, "scale": 0}, {"x": x0 - 185, "y": y0 - 185, "scale": 1, "duration": .45, "ease": "back.out(1.6)"}, de + .3)
    passo = (dur - 1.4) / (len(pts) - 1)
    for j, (x, y) in enumerate(pts[1:]):
        tt = de + .8 + j * passo
        TO(f"#{cid} .lt-n", {"clipPath": f"circle(175px at {x}px {y}px)", "duration": passo * .85, "ease": "power2.inOut"}, tt)
        TO(f"#{cid} .lt-aro", {"x": x - 185, "y": y - 185, "duration": passo * .85, "ease": "power2.inOut"}, tt)
    TO(f"#{cid} .lt-n", {"clipPath": f"circle(1100px at {pts[-1][0]}px {pts[-1][1]}px)", "duration": .5, "ease": "power2.in"}, de + dur - .55)
    TO(f"#{cid} .lt-aro", {"scale": 3, "opacity": 0, "duration": .5, "ease": "power2.in"}, de + dur - .55)

def c_batida(c, t, d, k):
    """Cena livre (lote 18/12): mídia(s) + frase grande + componentes à escolha. Deixa montar estruturas diferentes
    do gancho→produto→urgência→CTA. efeito: "slam" (palavras gigantes) | "revela" (editorial)."""
    ms = c.get("midia") or []; ms = ms if isinstance(ms, list) else [ms]
    parte = d / max(1, len(ms))
    for j, m in enumerate(ms):
        cid = f"bt{k}_{j}"
        midia(m, t + j * parte, parte + (.35 if j == len(ms) - 1 else XF + .02), cid, z=2 + j)
        if j: corte_interno(cid, t + j * parte)
    clip(t, d + .3, f'<div class="sombra{" forte" if c.get("efeito") == "slam" else ""}"></div>', f"bt{k}_v", z=20)
    if c.get("texto"):
        if c.get("efeito") == "slam":
            clip(t, d, ed([[x] for x in tokens(c["texto"])], "ed gigante"), f"bt{k}_t", z=50); slam(f"#bt{k}_t", t + .25)
        else:
            clip(t, d, ed(quebra(c["texto"], c.get("largura", 17))), f"bt{k}_t", z=50); revela(f"#bt{k}_t", t + .25)
        esconde(f"#bt{k}_t", t + d - .35)
    if c.get("lente"):
        LT = c["lente"]; lente(t + LT.get("de", .1), d - LT.get("de", .1) - .2, LT["linhas"], LT.get("cy", 760))
    if c.get("notificacoes"): notificacoes(t, d, c["notificacoes"], R["marca"])
    if c.get("roleta"):
        RL = c["roleta"]; roleta(t + RL.get("de", 0), d - RL.get("de", 0), RL.get("prefixo", "Aqui tem"), RL["itens"])
    if c.get("checklist"):
        K = c["checklist"]; checklist(t + K.get("de", .6), d - K.get("de", .6), K.get("titulo", "Lista"), K["itens"], K.get("x", 520), K.get("y", 700))
    if c.get("ticket"):
        T = c["ticket"]; ticket(t + T.get("de", .8), d - T.get("de", .8), T["titulo"], T["linhas"], T.get("carimbo", "CONFIRMADO"), T.get("x", 560), T.get("y", 820))
    if c.get("lupa"):
        L = c["lupa"]; m0 = ms[L.get("midia", 0)]
        lupa(m0["src"], t + L.get("de", .6), L.get("dur", 1.5), L["x"], L["y"], L.get("raio", 190), L.get("zoom", 2.2), m0.get("ini", 0))
    if c.get("curtida"): curtida(t + c["curtida"].get("de", 1.2), c["curtida"]["x"], c["curtida"]["y"])
    for an in c.get("anotacoes", []):
        anotacao(t + an.get("de", .7), an.get("dur", 1.6), an["x"], an["y"], an["texto"], an.get("lado", "dir"), an.get("sobe", 150))
    cena(f"Batida {k}", "texto", t, d, (c.get("texto") or "").replace("*", ""))

def c_antesdepois(c, t, d, k):
    """Antes/depois com divisória arrastando (salão, barbearia, estética). midia: [antes, depois], ambos reais do perfil."""
    a, b = c["midia"][:2]; ida = f"ad{k}"
    midia(b, t, d + .35, f"{ida}_d", z=2)
    midia(a, t, d + .35, f"{ida}_a", z=3)
    clip(t, d + .3, '<div class="sombra"></div>', f"{ida}_v", z=20)
    clip(t, d, '<div class="ad-bar"><i></i><b>‹ ›</b></div><span class="ad-chip a">ANTES</span><span class="ad-chip d">DEPOIS</span>', f"{ida}_h", z=30)
    pts = [(0, .0), (.55, .5), (.85, 1.3), (.5, 2.0), (.5, d)]      # (fração do "depois" à mostra, tempo)
    prev = None
    for fr, tt in pts:
        if tt >= d: break
        st = {"clipPath": f"inset(0% {fr*100:.0f}% 0% 0%)"}; sx = {"x": (1 - fr) * 1080}
        if prev is None:
            FT(f"#{ida}_a", {"clipPath": "inset(0% 0% 0% 0%)"}, st, t); FT(f"#{ida}_h .ad-bar", {"x": 1080}, sx, t)
        else:
            dt = tt - prev[1]
            TO(f"#{ida}_a", {**st, "duration": dt * .9, "ease": "power2.inOut"}, t + prev[1])
            TO(f"#{ida}_h .ad-bar", {**sx, "duration": dt * .9, "ease": "power2.inOut"}, t + prev[1])
        prev = (fr, tt)
    FT(f"#{ida}_h .ad-chip", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0, "duration": .4, "stagger": .1, "ease": "back.out(2)"}, t + .4)
    if c.get("texto"):
        clip(t, d, ed(quebra(c["texto"], 17)), f"{ida}_t", z=50); revela(f"#{ida}_t", t + .35); esconde(f"#{ida}_t", t + d - .35)
    cena(f"Antes/depois {k}", "broll", t, d, (c.get("texto") or "").replace("*", ""))

def c_cta(c, t, d):
    fotos_src = c.get("fotos") or [R["cenas"][1]["midia"][0]["src"]]
    midia({"src": fotos_src[0], "zoom": "in"}, t - .1, d + .1, "cta_m", z=56)
    fotos = "" if c.get("conversa") else "".join(f'<div class="ft f{j}"><img src="{prepara({"src": s}, 0)[0]}"/></div>' for j, s in enumerate(fotos_src[:3]))
    wpp = ('<svg viewBox="0 0 24 24"><path d="M12 2.2a9.7 9.7 0 0 0-8.4 14.6L2.3 21.8l5.1-1.3A9.7 9.7 0 1 0 12 2.2z" fill="#fff"/>'
           '<path d="M8.6 7.3c.3-.6.6-.6.9-.6h.6c.2 0 .5.1.7.6l.9 2.2c.1.2.1.5-.1.7l-.6.8c-.2.2-.2.4 0 .7.9 1.4 2 2.4 3.5 3.1.3.1.5.1.7-.1l.9-1c.2-.3.5-.3.8-.2l2.1 1c.3.2.5.3.5.5 0 .6-.2 1.4-.9 1.9-.6.5-1.6.8-2.6.6-1.9-.4-4.1-1.7-5.7-3.7-1.4-1.7-2-3.3-2-4.5 0-1 .4-1.6.8-2z" fill="#25D366"/></svg>')
    html = (f'<div class="sombra cta-s"></div><div class="cta"><div class="fotos">{fotos}</div>'
            f'<div class="marca"><span>{R["marca"]}</span><small>{R.get("marca_sub", "")}</small></div>'
            f'{ed(quebra(c["texto"], 14), "ed cta-t")}'
            f'<div class="botao"><i>{wpp}</i><span>{c.get("botao", "Chamar no WhatsApp")}</span><b class="shine"></b></div>'
            f'<div class="num">{R["whatsapp"]}<small>{R.get("handle", "")}</small></div><i class="toque"></i></div>')
    clip(t, d, html, "cta", z=60)
    if c.get("conversa"): conversa(t + .15, c["conversa"])
    FT("#cta .cta-s", {"opacity": 0}, {"opacity": 1, "duration": .6, "ease": "power2.out"}, t)
    for j, rot in enumerate((-9, 0, 9) if fotos else ()):
        FT(f"#cta .f{j}", {"y": 300, "opacity": 0, "rotation": 0}, {"y": 0, "opacity": 1, "rotation": rot, "duration": .6, "ease": "back.out(1.6)"}, t + .1 + j * .09)
        JS.append(f'tl.fromTo("#cta .f{j} img",{{y:0}},{{y:{-14 + j * 6},duration:{1.1 + j * .2:.2f},yoyo:true,repeat:{int((d - .9) / (1.1 + j * .2))},ease:"sine.inOut",immediateRender:false}},{r(t + .8)});')
    FT("#cta .marca", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0, "duration": .7, "ease": "expo.out"}, t + .35)
    revela("#cta .cta-t", t + .55)
    FT("#cta .botao", {"clipPath": "inset(0% 100% 0% 0% round 70px)"}, {"clipPath": "inset(0% 0% 0% 0% round 70px)", "duration": .7, "ease": "expo.inOut"}, t + 1.0)
    FT("#cta .num", {"y": 30, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .5, "ease": "expo.out"}, t + 1.35)
    JS.append(f'tl.fromTo("#cta .shine",{{xPercent:-150}},{{xPercent:750,duration:1,ease:"power2.inOut",repeat:{max(0, int((d - 2.8) / 1.6))},repeatDelay:.6,immediateRender:false}},{r(t + 1.7)});')
    for tq in (t + 2.1, t + 3.4):
        FT("#cta .toque", {"scale": .3, "opacity": .8}, {"scale": 1.6, "opacity": 0, "duration": .6, "ease": "power2.out"}, tq)
        JS.append(f'tl.fromTo("#cta .botao",{{scale:1}},{{scale:.95,duration:.1,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{r(tq)});')
    cena("CTA", "texto", t, d, f'{c["texto"].replace("*", "")} · WhatsApp {R["whatsapp"]}')


# ------------------------------------------------------------------ monta
t = 0.0; kp = 0
for i, c in enumerate(R["cenas"]):
    d = float(c["dur"])
    if i: transicao(t, i)
    if c["tipo"] == "gancho": c_gancho(c, t, d)
    elif c["tipo"] == "produto": kp += 1; c_produto(c, t, d, kp)
    elif c["tipo"] == "urgencia": c_urgencia(c, t, d)
    elif c["tipo"] == "cta": c_cta(c, t, d)
    elif c["tipo"] == "batida": kp += 1; c_batida(c, t, d, kp)
    elif c["tipo"] == "antesdepois": kp += 1; c_antesdepois(c, t, d, kp)
    t += d
assert abs(t - DUR) < .01, f"cenas somam {t}s, roteiro diz {DUR}s"

entradas_e_batida()
_sd = R.get("saida", True)          # true = 1,1 s · número = duração · false = sem fade
if _sd: saida(1.1 if _sd is True else float(_sd))
# assinatura da marca (topo) nas cenas de produto/urgência
fim_marca = DUR - float(R["cenas"][-1]["dur"])
clip(3.0, fim_marca - 3.0, f'<div class="assin"><span>{R["marca"]}</span></div>', "assin", z=55)
FT("#assin .assin", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0, "duration": .5, "ease": "power3.out"}, 3.1)

# acabamento de cinema: vinheta + grão de filme animado (por cima de tudo, abaixo da marca d'água)
from PIL import Image as _Im
_Im.effect_noise((420, 420), 46).convert("RGB").save(P / "media" / "grao.png")
clip(0, DUR, '<div class="vinheta"></div><div class="grao"></div>', "acab", z=95)
JS.append(f'tl.fromTo("#acab .grao",{{backgroundPosition:"0px 0px"}},{{backgroundPosition:"-4177px 2311px",ease:"steps(97)",duration:8,repeat:{int(DUR / 8)},immediateRender:false}},0);')

# marca d'água da prévia (liga/desliga sem rebuild: <html data-marca-dagua="on|off">)
sys.path.insert(0, str(FERR)); import marca_dagua as MD
wm = R.get("marca_dagua", {})
clip(0, DUR, MD.html(wm.get("texto", MD.TEXTO), wm.get("linha", "PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM")), "wm", z=98, cls="wm")

marcas = "\n".join(f'<i hidden data-cena="{n}" data-tipo="{tp}" data-at="{r(a)}" data-dur="{r(d)}" data-nota="{nt}"></i>'
                   for n, tp, a, d, nt in CENAS)
css = (FERR / "base" / "estilo.css").read_text(encoding="utf-8")
for k, v in C.items(): css = css.replace(f"__{k}__", v)
FONTES = {"bricolage": '"Bricolage"', "inter": '"Inter"'}          # padrão: bricolage
css = css.replace("__fonte__", FONTES.get(R.get("fonte", "bricolage"), '"Bricolage"')) + ES.css(EST)
html = f"""<!doctype html>
<html lang="pt-BR" data-resolution="portrait" {MD.ATTR_ON}>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>{R["nome"]}</title>
<script src="gsap.min.js"></script>
<style>
{css}
{MD.CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{r(DUR)}" data-width="1080" data-height="1920">
{marcas}
{chr(10).join(HTML)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
tl.to({{}}, {{duration: 0}}, {r(DUR)});
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
(P / "index.html").write_text(html, encoding="utf-8")
(P / "audio.json").write_text(json.dumps({"dur": DUR, "tema": R.get("tema", ""), "efeitos": bool(R.get("efeitos")), "musica": R.get("musica", "jingle"), "sfx": SFX}, indent=1), encoding="utf-8")
print(f"ok: {P/'index.html'}  ({len(CENAS)} cenas, estilo {EST['nome']})")
