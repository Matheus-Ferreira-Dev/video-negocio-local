"""Marca d'água da prévia: grade diagonal repetida + selo central.

Fica no meio do quadro inteiro (cortar o vídeo não tira) e meio transparente
(dá para assistir). Liga/desliga pelo atributo <html data-marca-dagua="on|off">:
- index.html sai sempre com "on";
- render.py / storyboard.py fazem uma cópia com "off" para a versão final.
"""
import os, re

# nome que aparece na marca d'água: variável MARCA_DAGUA ou "marca_dagua": {"texto": ...} no JSON do projeto
TEXTO = os.environ.get("MARCA_DAGUA", "SUA MARCA")

ATTR_ON = 'data-marca-dagua="on"'
ATTR_OFF = 'data-marca-dagua="off"'

CSS = """
.wm{position:absolute;inset:0;pointer-events:none;overflow:hidden;z-index:98}
html[data-marca-dagua="off"] .wm{display:none}
.wm-grade{position:absolute;left:-520px;width:2120px;top:300px;height:1320px;transform:rotate(-22deg);display:flex;flex-direction:column;justify-content:space-between}
.wm-grade div{white-space:nowrap;font-family:"Inter",sans-serif;font-weight:700;font-size:30px;letter-spacing:.22em;color:rgba(255,255,255,.16);text-shadow:0 1px 3px rgba(0,0,0,.12)}
.wm-grade div:nth-child(even){padding-left:320px}
.wm-selo{position:absolute;left:0;right:0;top:830px;text-align:center;transform:rotate(-22deg)}
.wm-selo b{display:block;font-family:"Inter",sans-serif;font-weight:800;font-size:150px;letter-spacing:.08em;line-height:1;color:rgba(255,255,255,.24);text-shadow:0 2px 10px rgba(0,0,0,.12)}
.wm-selo small{display:block;font-family:"Inter",sans-serif;font-weight:700;font-size:26px;letter-spacing:.25em;color:rgba(255,255,255,.3);margin-top:8px}
"""


def html(texto=TEXTO, linha="PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM", linhas=6):
    faixa = (f"{texto} · {linha} · " * 4).strip()
    grade = "".join(f"<div>{faixa}</div>" for _ in range(linhas))
    return f'<div class="wm-grade">{grade}</div><div class="wm-selo"><b>{texto}</b><small>{linha}</small></div>'


def sem_marca(doc: str) -> str:
    """Mesmo HTML com a marca d'água desligada."""
    return doc.replace(ATTR_ON, ATTR_OFF)
