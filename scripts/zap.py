"""Versão leve para mandar pelo WhatsApp: mesmo 1080x1920, H.264 em 2 passadas com tamanho-alvo.

Uso: python zap.py <video.mp4 | pasta_do_projeto> [MB_alvo=15]
Saída: <nome>-zap.mp4 ao lado do original (o WhatsApp manda como vídeo, sem virar documento).
"""
import sys, subprocess, json, os, tempfile
from pathlib import Path

alvo_mb = float(sys.argv[2]) if len(sys.argv) > 2 else 15.0
ent = Path(sys.argv[1]).resolve()
if ent.is_dir():
    ent = sorted((ent / "renders").glob("*-previa.mp4")) or sorted((ent / "renders").glob("*-final.mp4"))
    ent = ent[0]
sai = ent.with_name(ent.stem + "-zap.mp4")

dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(ent)],
                                      capture_output=True, text=True).stdout)["format"]["duration"])
AUD = 128  # kbps
vk = int(alvo_mb * 8 * 1024 * .96 / dur - AUD)        # 4% de folga para o contêiner
log = Path(tempfile.gettempdir()) / f"zap_{ent.stem}"
base = ["ffmpeg", "-v", "error", "-y", "-i", str(ent), "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vk}k",
        "-maxrate", f"{int(vk * 1.5)}k", "-bufsize", f"{vk * 2}k", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-passlogfile", str(log)]
subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", os.devnull], check=True)
subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{AUD}k", "-movflags", "+faststart", str(sai)], check=True)
for f in log.parent.glob(log.name + "*"): f.unlink(missing_ok=True)
print(f"ok: {sai}  ({sai.stat().st_size / 1e6:.1f} MB, vídeo {vk} kbps)")
