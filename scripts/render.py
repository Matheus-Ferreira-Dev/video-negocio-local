#!/usr/bin/env python3
"""Render final: vídeo (HyperFrames) + sons/mix.wav + master -14 LUFS.

Uso: python render.py <pasta_do_projeto> [--sem-marca] [saida.mp4]
  padrão       -> renders/<slug>-previa.mp4  (COM marca d'água, para o cliente aprovar)
  --sem-marca  -> renders/<slug>-final.mp4   (limpo, para postar depois de pago)
O index.html nunca é alterado: a versão sem marca sai de uma cópia temporária.
"""
import os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import marca_dagua as MD

args = [a for a in sys.argv[1:] if not a.startswith("--")]
SEM = "--sem-marca" in sys.argv
P = Path(args[0]).resolve(); os.chdir(P)
saida = args[1] if len(args) > 1 else f"renders/{P.name}-{'final' if SEM else 'previa'}.mp4"
tag = "final" if SEM else "previa"
comp = "index.html"
if SEM:
    comp = "_sem_marca.html"
    Path(comp).write_text(MD.sem_marca(Path("index.html").read_text(encoding="utf-8")), encoding="utf-8")
try:
    subprocess.run(["npx", "-y", "hyperframes", "render", "-c", comp, "-o", f"renders/_video_{tag}.mp4",
                    "--fps", "30", "--quality", "high", "--workers", "3", "--quiet"],
                   check=True, shell=True, env={**os.environ, "HYPERFRAMES_SKIP_SKILLS": "1"})
finally:
    if SEM: Path(comp).unlink(missing_ok=True)
if Path("sons/mix.wav").exists():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"renders/_video_{tag}.mp4", "-i", "sons/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", f"renders/_bruto_{tag}.mp4"], check=True)
    master = "masterizar.sh" if Path("masterizar.sh").exists() else str(Path(__file__).resolve().parent / "base" / "masterizar.sh")
    subprocess.run(["bash", master, f"renders/_bruto_{tag}.mp4", saida], check=True)
else:
    # template sem música (padrão do cmf/vitrine/forno): faixa de áudio muda, sem masterização
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"renders/_video_{tag}.mp4", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", saida], check=True)
for f in (f"renders/_video_{tag}.mp4", f"renders/_bruto_{tag}.mp4"):
    Path(f).unlink(missing_ok=True)
print("OK", P / saida)
# padrão: sempre gera também a versão leve para WhatsApp (<nome>-zap.mp4, ~15 MB). --sem-zap desliga.
if "--sem-zap" not in sys.argv:
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "zap.py"), str(P / saida)], check=True)
# padrão: atualiza a pasta de entrega (<campanha>/_entrega) com o vídeo nomeado pelo cliente + ficha para outro agente enviar.
subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "entrega.py"), str(P.parent)], check=True)
# atualiza a página /videos (downloads.html) para o vídeo novo aparecer
subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "downloads.py"), str(P.parent)])
