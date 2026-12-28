#!/usr/bin/env python3
"""Trilha sintetizada (livre de direitos) + efeitos, num único sons/mix.wav.

tema "natal": Jingle Bells (melodia de 1857, domínio público) em celesta + guizo + baixo + pad.
outros temas: mesma base sem a melodia natalina (pad + guizo trocado por chimbal).
Uso: python trilha.py <pasta_do_projeto>
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

P = Path(sys.argv[1]).resolve()
A = json.loads((P / "audio.json").read_text(encoding="utf-8"))
DUR = A["dur"]
# música: "jingle" (padrão: Jingle Bells, domínio público) · "base" (só ritmo/harmonia) · caminho de um arquivo (mp3/wav/m4a)
MUSICA = A.get("musica", "jingle")
ARQ = (P / MUSICA) if MUSICA not in ("jingle", "base", "lofi", "urbano", "elegante", "pop", "pulso") else None
NATAL = MUSICA == "jingle"
SR = 48000; N = int((DUR + .5) * SR)
mix = np.zeros((N, 2)); fx = np.zeros((N, 2)); rng = np.random.default_rng(3)
def f(n): return 440 * 2 ** ((n - 69) / 12)
def lp(x, fc): return sosfilt(butter(2, fc, "low", fs=SR, output="sos"), x)
def hp(x, fc): return sosfilt(butter(2, fc, "high", fs=SR, output="sos"), x)
def add(buf, sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or j <= 0: return
    buf[i:j, 0] += sig[:j - i] * g * (1 - max(0, pan)); buf[i:j, 1] += sig[:j - i] * g * (1 + min(0, pan))
def env(d, a=.004, k=6.0):
    t = np.arange(int(d * SR)) / SR; return t, np.minimum(1, t / a) * np.exp(-t * k)

def celesta(n, d=.9):
    t, e = env(d, .002, 4.5); fr = f(n)
    s = np.sin(2*np.pi*fr*t) + .35*np.sin(2*np.pi*fr*2*t)*np.exp(-t*7) + .12*np.sin(2*np.pi*fr*4.01*t)*np.exp(-t*12)
    return s * e
def guizo(d=.09):
    t, e = env(d, .001, 40); return hp(rng.standard_normal(len(t)), 6500) * e
def baixo(n, d=.4):
    t, e = env(d, .006, 5); return lp(np.sin(2*np.pi*f(n)*t) + .3*np.sin(2*np.pi*f(n)*2*t), 600) * e
def pad(notas, d):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2*np.pi*f(n)*(1+dt)*t) for n in notas for dt in (-.003, .003))
    return lp(s * np.minimum(1, t/.3) * np.minimum(1, (d - t)/.3), 1500) / 6
def bumbo():
    t = np.arange(int(.25 * SR)) / SR; fr = 50 + 90*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(fr)/SR) * np.exp(-t*10)

# Jingle Bells — refrão (dó maior). (nota MIDI, batidas)
E, F, G, C, D = 76, 77, 79, 72, 74
A1 = [(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(D,.5),(E,4),
      (F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5)]
FIM1 = [(E,1),(D,1),(D,1),(E,1),(D,2),(G,2)]
FIM2 = [(G,1),(G,1),(F,1),(D,1),(C,4)]
MEL = A1 + FIM1 + A1 + FIM2                      # 64 batidas
ACORDES = [[60,64,67]]*4 + [[65,69,72],[60,64,67],[62,66,69],[67,71,74]] + [[60,64,67]]*4 + [[65,69,72],[60,64,67],[67,71,74],[60,64,67]]
RAIZ = [48]*4 + [53,48,50,43] + [48]*4 + [53,48,43,48]

fim_musica = DUR - .3
BPM = 64 / ((fim_musica - .4) / 60)                 # cabe o refrão inteiro no vídeo
B = 60 / BPM; t0 = .4
# melodia
tt = t0
for n, b in (MEL if NATAL and not ARQ else []):
    add(mix, celesta(n, max(.5, b * B * 1.4)), tt, pan=.1, g=.32); tt += b * B
# harmonia, baixo, guizo, bumbo (16 compassos de 4)
for k in range(16):
    tb = t0 + k * 4 * B
    if tb >= fim_musica: break
    add(mix, pad(ACORDES[k], 4 * B + .2), tb, g=.5)
    for i in range(4):
        add(mix, baixo(RAIZ[k] + (7 if i % 2 else 0)), tb + i * B, g=.38)
        add(mix, bumbo(), tb + i * B, g=.28 if k > 0 else 0)
    for i in range(8):
        add(mix, guizo(.07 if i % 2 else .12), tb + i * B / 2, pan=-.3, g=.10 if i % 2 else .16)
# final: acorde aberto
add(mix, pad([60, 64, 67, 72], 2.2), fim_musica - 1.6, g=.55)
for n in (72, 76, 79, 84): add(mix, celesta(n, 1.8), fim_musica - 1.6, g=.15)

# ---------------- estilos por nicho (lote 18/12: "a música incomodou" -> cada nicho com cara própria)
# "lofi" (confeitaria, cestas, flores) · "urbano" (barbearia, moda jovem) · "elegante" (joias, ótica, estética, perfume) · "pop" (festa, loja)
def clap():
    t, e = env(.18, .001, 22); return hp(rng.standard_normal(len(t)), 1200) * e
def caixa():
    t, e = env(.2, .001, 18); return (hp(rng.standard_normal(len(t)), 900) * .8 + np.sin(2*np.pi*190*t) * .5) * e
def chimbal(d=.05, k=60):
    t, e = env(d, .0005, k); return hp(rng.standard_normal(len(t)), 8000) * e
def b808(n, d):
    t = np.arange(int(d * SR)) / SR; fr = f(n) * (1 + .5*np.exp(-t*40))
    return np.tanh(1.6*np.sin(2*np.pi*np.cumsum(fr)/SR)) * np.minimum(1, t/.004) * np.exp(-t*1.8)
def rhodes(n, d):
    t = np.arange(int(d * SR)) / SR; fr = f(n)
    s = np.sin(2*np.pi*fr*t + .8*np.sin(2*np.pi*fr*t)*np.exp(-t*3)) * (1 + .15*np.sin(2*np.pi*5*t))
    return s * np.minimum(1, t/.006) * np.exp(-t*1.6)
def piano(n, d):
    t = np.arange(int(d * SR)) / SR; fr = f(n)
    s = sum(np.sin(2*np.pi*fr*h*t) * a * np.exp(-t*(2+h)) for h, a in ((1, 1), (2, .4), (3, .15), (4, .08)))
    return s * np.minimum(1, t/.003)
def pluck(n, d):
    t = np.arange(int(d * SR)) / SR; fr = f(n); ph = (fr * t) % 1
    return lp(2*ph - 1, 2600) * np.minimum(1, t/.002) * np.exp(-t*9)
def cordas(notas, d):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2*np.pi*f(n)*(1+dt)*t + .3*np.sin(2*np.pi*5.5*t)) for n in notas for dt in (-.004, 0, .004))
    return lp(s * np.minimum(1, t/.8) * np.minimum(1, np.maximum(0, d - t)/.6), 2200) / 9

ESTILOS = {
    # bpm, acordes (4 por ciclo), raízes
    "lofi":     (82,  [[62,65,69,72],[67,71,74,77],[60,64,67,71],[57,60,64,67]], [38,43,36,45]),
    "urbano":   (140, [[57,60,64],[53,57,60],[60,64,67],[55,59,62]], [33,29,36,31]),
    "elegante": (72,  [[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]], [45,41,36,43]),
    "pop":      (118, [[60,64,67],[67,71,74],[57,60,64],[65,69,72]], [36,43,45,41]),
    # pulso: 120 BPM travado na grade dos vídeos (tempo 1 em t=0, compasso = 2 s). Ver references/sincronia.md
    "pulso":    (120, [[60,64,67,71],[57,60,64,67],[65,69,72,76],[67,71,74,77]], [36,33,41,43]),
}
if MUSICA in ESTILOS and not ARQ:
    mix[:] = 0
    BPM, ACS, RZ = ESTILOS[MUSICA]; B = 60 / BPM; t0 = float(A.get("t0", 0 if MUSICA == "pulso" else .25))
    DROP = A.get("drop")  # compasso do drop: a batida antes fica em silêncio
    ncomp = int((fim_musica - t0) / (4 * B)) + 1
    for k in range(ncomp):
        tb = t0 + k * 4 * B
        if tb >= fim_musica: break
        ac, rz = ACS[k % 4], RZ[k % 4]; intro = k == 0
        if MUSICA == "lofi":
            for n in ac: add(mix, rhodes(n, 4*B), tb + rng.uniform(0, .02), g=.16)
            add(mix, baixo(rz, 2*B), tb, g=.35); add(mix, baixo(rz, B), tb + 2.5*B, g=.3)
            if not intro:
                for i in (0, 2.5): add(mix, bumbo(), tb + i*B, g=.32)
                for i in (1, 3): add(mix, caixa(), tb + i*B, g=.14)
                for i in range(8): add(mix, chimbal(), tb + i*B/2 + (B*.12 if i % 2 else 0), pan=-.2, g=.06)
        elif MUSICA == "urbano":
            add(mix, pad(ac, 4*B + .1), tb, g=.35)
            add(mix, b808(rz + 12, 2.2*B), tb, g=.42); add(mix, b808(rz + 12, 1.5*B), tb + 2.5*B, g=.36)
            if not intro:
                add(mix, bumbo(), tb, g=.34); add(mix, bumbo(), tb + 2.5*B, g=.3)
                add(mix, clap(), tb + 2*B, g=.22)
                for i in range(8): add(mix, chimbal(), tb + i*B/2, pan=.2, g=.07)
                if k % 2: 
                    for i in range(6): add(mix, chimbal(.03, 90), tb + 3*B + i*B/6, pan=.2, g=.06)
        elif MUSICA == "elegante":
            add(mix, cordas(ac, 4*B + .3), tb, g=.5)
            for i, n in enumerate(ac + ac[1:3]):
                add(mix, piano(n + 12, 1.6), tb + i*B*4/6, pan=(-.3 + .12*i), g=.12)
            add(mix, baixo(rz, 3*B), tb, g=.3)
            if k >= 2: add(mix, bumbo(), tb, g=.2); add(mix, bumbo(), tb + 2*B, g=.16)
        elif MUSICA == "pulso":
            pre = DROP is not None and k == DROP - 1
            add(mix, pad(ac, 4*B + .1), tb, g=.22)
            for i in range(4):
                if pre and i == 3: continue
                add(mix, baixo(rz + (12 if i % 2 else 0), B*.9), tb + i*B, g=.34)
                for n in ac[:3]: add(mix, pluck(n + 12, .28), tb + i*B + B/2, g=.06)
                if not intro: add(mix, bumbo(), tb + i*B, g=.34)
            if not intro:
                for i in (1, 3):
                    if not (pre and i == 3): add(mix, clap(), tb + i*B, g=.17)
                for i in range(8):
                    if not (pre and i >= 6): add(mix, chimbal(), tb + i*B/2 + B/4, g=.05)
                if k % 4 == 3 and not pre: add(mix, clap(), tb + 3.5*B, g=.1)   # quebra a cada 4 compassos
            if DROP is not None and k == DROP:
                add(mix, bumbo(), tb, g=.42); add(mix, clap(), tb, g=.2)   # golpe do drop
        elif MUSICA == "pop":
            add(mix, pad(ac, 4*B + .1), tb, g=.25)
            for i in range(4):
                add(mix, baixo(rz + (12 if i % 2 else 0), B*.9), tb + i*B, g=.34)
                for n in ac: add(mix, pluck(n + 12, .3), tb + i*B + B/2, g=.07)
                if not intro: add(mix, bumbo(), tb + i*B, g=.32)
            if not intro:
                for i in (1, 3): add(mix, clap(), tb + i*B, g=.18)
                for i in range(8): add(mix, chimbal(), tb + i*B/2 + B/4, g=.05)
    for n in ACS[0]: add(mix, (piano if MUSICA == "elegante" else rhodes if MUSICA == "lofi" else pluck)(n + 12, 2.0), fim_musica - 1.6, g=.12)

if ARQ:
    import subprocess, tempfile
    assert ARQ.exists(), f"música não encontrada: {ARQ}"
    tmp = Path(tempfile.gettempdir()) / "_musica_video.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ARQ), "-t", f"{DUR + .5:.2f}", "-ar", str(SR), "-ac", "2",
                    "-af", f"afade=t=in:d=.3,afade=t=out:st={DUR - 1.6:.2f}:d=1.6", str(tmp)], check=True)
    _, dados = wavfile.read(tmp); dados = dados.astype("float32") / (32768 if dados.dtype.kind == "i" else 1)
    mix[:] = 0; n = min(N, len(dados)); mix[:n] = dados[:n]

# ---------------- efeitos
def whoosh(d=.5):
    t = np.arange(int(d * SR)) / SR; nz = rng.standard_normal(len(t)); out = np.zeros_like(nz); seg = 10
    for k in range(seg):
        a, b = k * len(t) // seg, (k + 1) * len(t) // seg
        out[a:b] = sosfilt(butter(2, [300 + 500*k, 900 + 700*k], "band", fs=SR, output="sos"), nz[a:b])
    return out * np.sin(np.pi * t / d) ** 2
def swish(): return whoosh(.3) * .7
def sino():
    return sum(celesta(n, 1.4) * g for n, g in ((88, .6), (95, .35), (100, .2)))
def tick():
    t, e = env(.03, .0005, 120); return np.sin(2*np.pi*2400*t) * e
def pop():
    t, e = env(.12, .001, 30); return np.sin(2*np.pi*(500 + 900*np.exp(-t*40))*t) * e
SONS = {"whoosh": whoosh, "swish": swish, "sino": sino, "tick": tick, "pop": pop}
# Efeitos sonoros DESLIGADOS por padrão (a pessoa achou ruim): só a música.
# Para religar num projeto: "efeitos": true no roteiro.json (vai para audio.json).
if A.get("efeitos"):
    for nome, t, v in A["sfx"]:
        add(fx, SONS[nome](), t, g=v)

def norm(x, pico): m = np.abs(x).max(); return x / m * pico if m else x
out = norm(mix, .7) + norm(fx, .5) * .8
out = norm(out, .89)[: int(DUR * SR)]
# fade de saída junto com a imagem (último 1,6 s até o silêncio)
out *= np.clip((DUR - np.arange(len(out)) / SR) / 1.6, 0, 1)[:, None]
wavfile.write(P / "sons" / "mix.wav", SR, out.astype("float32"))
print(f"mix ok (música: {MUSICA}, {BPM:.0f} bpm, efeitos {'ligados' if A.get('efeitos') else 'desligados'}) -> {P/'sons'/'mix.wav'}")
