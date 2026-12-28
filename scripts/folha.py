#!/usr/bin/env python3
"""Folha de contato: extrai quadros dos vídeos (a cada N s) e junta com as fotos
numa grade numerada, para escolher as cenas e ler as cores.

Uso: python folha.py <pasta_ig> [intervalo_s]
Saída: <pasta_ig>/quadros/*.jpg  e  <pasta_ig>/folha.jpg (+ folha_cores.txt)
"""
import subprocess, sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

IG = Path(sys.argv[1]).resolve()
PASSO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
Q = IG / "quadros"; Q.mkdir(exist_ok=True)


def dur(v):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(v)],
                         capture_output=True, text=True).stdout
    try: return float(json.loads(out)["format"]["duration"])
    except Exception: return 0


for v in sorted(IG.glob("*.mp4")):
    d = dur(v); t = 0.3
    while t < d:
        alvo = Q / f"{v.stem}_t{t:05.1f}.jpg"
        if not alvo.exists():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(v), "-frames:v", "1", "-q:v", "3", str(alvo)])
        t += PASSO
for f in sorted(list(IG.glob("*.jpg")) + list(IG.glob("*.webp"))):
    if f.name.startswith(("folha", "perfil")): continue
    alvo = Q / (f.stem + ".jpg")
    if not alvo.exists(): Image.open(f).convert("RGB").save(alvo, quality=90)

fotos = sorted(Q.glob("*.jpg"))
W, H, COL = 240, 320, 8
lin = (len(fotos) + COL - 1) // COL
folha = Image.new("RGB", (COL * W, lin * H), "#111")
dr = ImageDraw.Draw(folha)
try: fonte = ImageFont.truetype("arial.ttf", 18)
except Exception: fonte = ImageFont.load_default()
indice = []
for k, f in enumerate(fotos):
    im = Image.open(f).convert("RGB"); im.thumbnail((W - 6, H - 30))
    x, y = (k % COL) * W, (k // COL) * H
    folha.paste(im, (x + 3 + (W - 6 - im.width) // 2, y + 3))
    dr.rectangle([x, y + H - 26, x + W, y + H], fill="#000")
    dr.text((x + 6, y + H - 24), f"{k:02d} {f.stem[:22]}", fill="#ff0", font=fonte)
    indice.append(f"{k:02d} {f.name}")
folha.save(IG / "folha.jpg", quality=85)
(IG / "folha_indice.txt").write_text("\n".join(indice), encoding="utf-8")

# paleta dominante (k-means simples por quantização)
amostra = Image.new("RGB", (len(fotos) * 64, 64))
for k, f in enumerate(fotos):
    amostra.paste(Image.open(f).convert("RGB").resize((64, 64)), (k * 64, 0))
pal = amostra.quantize(colors=10, method=Image.Quantize.MEDIANCUT)
cores = sorted(pal.getcolors(), reverse=True)
p = pal.getpalette()
txt = [f"#{p[i*3]:02x}{p[i*3+1]:02x}{p[i*3+2]:02x}  {n}" for n, i in cores]
(IG / "folha_cores.txt").write_text("\n".join(txt), encoding="utf-8")
print(f"{len(fotos)} quadros -> {IG/'folha.jpg'}"); print("\n".join(txt))
