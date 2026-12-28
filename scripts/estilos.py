"""Estilos por nicho: fonte do título, fonte da marca, gradação da imagem, cantos dos cards e destaque.
As cores vêm sempre da marca (roteiro "cores"); o estilo dá a personalidade do nicho.
No roteiro: "estilo": "beleza" (ou deixe "nicho": "salão de beleza" e ele escolhe sozinho).
Para ajustar só um ponto: "estilo_extra": {"titulo_px": 90, "maiusculas": true, ...} sobrescreve o preset.
"""

# grade = (contraste, saturação, ganho R, ganho B, soma R) para fotos (PIL) + filtro ffmpeg equivalente para vídeo
ESTILOS = {
    "doce": {  # confeitaria, doceria, padaria, café
        "nichos": ["confeit", "doce", "bolo", "padaria", "cafe", "café", "brigadeiro"],
        "titulo": ("Bricolage", "bricolage-800", 800), "titulo_px": 96, "espaco": "-.035em", "maiusculas": False, "altura": 1,
        "marca": ("Script", "script-700", 700), "marca_px": 128, "marca_maiusc": False,
        "grade": (1.08, 1.14, 1.05, .94, 3), "raio": 1.0, "destaque": "barra",
    },
    "beleza": {  # salão, estética, unhas, maquiagem, sobrancelha, barbearia feminina
        "nichos": ["salão", "salao", "beleza", "estétic", "estetic", "unha", "cabel", "maqui", "sobrancel", "spa", "studio", "stúdio"],
        "titulo": ("Playfair", "playfair-700", 700), "titulo_px": 92, "espaco": "-.01em", "maiusculas": False, "altura": 1.05,
        "marca": ("Vibes", "vibes-400", 400), "marca_px": 150, "marca_maiusc": False,
        "grade": (1.0, 1.0, 1.03, 1.0, 6), "raio": 1.25, "destaque": "fino",
    },
    "festa": {  # artigos de festa, balões, buffet, brinquedos, papelaria
        "nichos": ["festa", "balão", "balao", "buffet", "brinquedo", "papelaria", "decoraç"],
        "titulo": ("Fredoka", "fredoka-700", 700), "titulo_px": 100, "espaco": "-.01em", "maiusculas": False, "altura": 1,
        "marca": ("Script", "script-700", 700), "marca_px": 128, "marca_maiusc": False,
        "grade": (1.1, 1.25, 1.02, .99, 0), "raio": 1.35, "destaque": "bloco",
    },
    "pet": {  # pet shop, banho e tosa, veterinária
        "nichos": ["pet", "cão", "cachorro", "gato", "tosa", "veterin", "ração", "racao"],
        "titulo": ("Nunito", "nunito-900", 900), "titulo_px": 98, "espaco": "-.02em", "maiusculas": False, "altura": 1,
        "marca": ("Script", "script-700", 700), "marca_px": 128, "marca_maiusc": False,
        "grade": (1.05, 1.08, 1.02, .98, 2), "raio": 1.4, "destaque": "barra",
    },
    "barbearia": {  # barbearia, barber shop (lote 18/12: cara bruta, fria, maiúscula)
        "nichos": ["barbear", "barber", "barba"],
        "titulo": ("Anton", "anton-400", 400), "titulo_px": 124, "espaco": ".005em", "maiusculas": True, "altura": .95,
        "marca": ("Bebas", "bebas-400", 400), "marca_px": 130, "marca_maiusc": True,
        "grade": (1.16, .82, .97, 1.05, 0), "raio": .15, "destaque": "barra",
    },
    "luxo": {  # joalheria, ótica, perfumaria, relojoaria (lote 18/12: calmo, elegante, serifa)
        "nichos": ["joia", "jóia", "joalh", "ótica", "otica", "perfum", "relóg", "relog", "semijoia"],
        "titulo": ("Playfair", "playfair-700", 700), "titulo_px": 94, "espaco": "-.015em", "maiusculas": False, "altura": 1.04,
        "marca": ("Playfair", "playfair-700", 700), "marca_px": 96, "marca_maiusc": True,
        "grade": (1.06, .96, 1.02, 1.0, 2), "raio": .5, "destaque": "fino",
    },
    "moda": {  # loja de roupa, calçados, acessórios, óculos
        "nichos": ["moda", "roupa", "look", "boutique", "calçad", "calcad", "acessór", "loja"],
        "titulo": ("Bebas", "bebas-400", 400), "titulo_px": 132, "espaco": ".01em", "maiusculas": True, "altura": .92,
        "marca": ("Bebas", "bebas-400", 400), "marca_px": 120, "marca_maiusc": True,
        "grade": (1.12, .95, .98, 1.04, 0), "raio": .2, "destaque": "barra",
    },
    "comida": {  # pizzaria, hamburgueria, restaurante, açaí, lanchonete
        "nichos": ["pizz", "hamb", "burger", "lanche", "restaur", "açaí", "acai", "comida", "delivery", "marmit"],
        "titulo": ("Anton", "anton-400", 400), "titulo_px": 118, "espaco": "0", "maiusculas": True, "altura": .98,
        "marca": ("Script", "script-700", 700), "marca_px": 128, "marca_maiusc": False,
        "grade": (1.1, 1.22, 1.07, .92, 4), "raio": 1.0, "destaque": "barra",
    },
}


def escolhe(R):
    """Estilo explícito > adivinhado pelo nicho/nome > 'doce'."""
    nome = R.get("estilo")
    if nome not in ESTILOS:
        txt = " ".join(str(R.get(k, "")) for k in ("nicho", "nome", "marca_sub")).lower()
        nome = next((k for k, e in ESTILOS.items() if any(n in txt for n in e["nichos"])), "doce")
    E = dict(ESTILOS[nome]); E.update(R.get("estilo_extra", {})); E["nome"] = nome
    return E


def ffmpeg_grade(E):
    c, s, gr, gb, _ = E["grade"]
    return (f"eq=contrast={c}:saturation={s}:brightness=-0.015,"
            f"colorbalance=rs={round((gr - 1) * 1, 3)}:bs={round((gb - 1) * 1, 3)}:rm={round((gr - 1) * .6, 3)}:bm={round((gb - 1) * .6, 3)}")


def gradua(im, E):
    from PIL import ImageEnhance, Image
    c, s, gr, gb, soma = E["grade"]
    im = ImageEnhance.Contrast(im).enhance(c); im = ImageEnhance.Color(im).enhance(s)
    r_, g_, b_ = im.split()
    return Image.merge("RGB", (r_.point(lambda v: min(255, int(v * gr + soma))), g_, b_.point(lambda v: min(255, int(v * gb)))))


def css(E):
    tf, tarq, tw = E["titulo"]; mf, marq, mw = E["marca"]; k = E["raio"]
    destaque = {"barra": "background-position:0 92%;background-size:100% 26%",
                "fino": "background-position:0 96%;background-size:100% 9%",
                "bloco": "background-position:0 55%;background-size:100% 78%;border-radius:.12em;padding:0 .1em"}[E["destaque"]]
    up = "text-transform:uppercase;" if E["maiusculas"] else ""
    rr = lambda px: f"{max(4, round(px * k))}px"
    return f"""
/* estilo do nicho: {E['nome']} */
@font-face{{font-family:"{tf}";src:url("fonts/{tarq}.woff2") format("woff2");font-weight:{tw}}}
@font-face{{font-family:"{mf}";src:url("fonts/{marq}.woff2") format("woff2");font-weight:{mw}}}
.ed{{font-family:"{tf}",var(--fonte),sans-serif;font-weight:{tw};font-size:{E['titulo_px']}px;letter-spacing:{E['espaco']};line-height:{E['altura']};{up}}}
.ed.gancho{{font-size:{round(E['titulo_px'] * .98)}px}}
.ed.gigante{{font-size:{round(E['titulo_px'] * 1.98)}px}}
.ed.baixo{{font-size:{round(E['titulo_px'] * .875)}px}}
.ed.sob-faixa{{font-size:{round(E['titulo_px'] * .83)}px}}
.ed.cta-t{{font-size:{round(E['titulo_px'] * .92)}px}}
.ed .d{{{destaque}}}
.rl-s b,.rl-p,.sb b{{font-family:"{tf}",var(--fonte),sans-serif;{up}}}
.marca span,.assin span{{font-family:"{mf}",cursive;font-weight:{mw};{'text-transform:uppercase;letter-spacing:.06em;' if E['marca_maiusc'] else ''}}}
.marca span{{font-size:{E['marca_px']}px}}
.cal{{border-radius:{rr(52)}}} .cartao{{border-radius:{rr(56)}}} .m.card{{border-radius:{rr(48)}}}
.m.card.cd0,.m.card.cd1{{border-radius:{rr(40)}}} .ft{{border-radius:{rr(34)}}}
.m.card.vt{{border-radius:{rr(44)}}} .enq{{border-radius:{rr(40)}}} .ckl{{border-radius:{rr(22)}}} .nt{{border-radius:{rr(38)}}} .chat{{border-radius:{rr(44)}}}
"""
