#!/usr/bin/env python3
"""Receptor local da coleta de Instagram.

O navegador (aberto no perfil público) faz POST do JSON da coleta para
http://localhost:8791/<slug>; este servidor salva coleta.json e baixa as
mídias (fotos e vídeos dos posts, foto de perfil) para <base>/<slug>/ig/.

Uso: python receptor.py <pasta_base> [porta]
"""
import json, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
PORTA = int(sys.argv[2]) if len(sys.argv) > 2 else 8791
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
HOSTS_OK = ("cdninstagram.com", "fbcdn.net")


def baixa(url, destino):
    host = url.split("/")[2]
    if not host.endswith(HOSTS_OK):
        print("  ignorado (host)", host); return False
    if destino.exists() and destino.stat().st_size > 0:
        return True
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r, open(destino, "wb") as f:
        f.write(r.read())
    return True


def processa(slug, dados):
    pasta = BASE / slug / "ig"; pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "coleta.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    if dados.get("pfp"):
        try: baixa(dados["pfp"], pasta / "perfil.jpg")
        except Exception as e: print("  perfil falhou:", e)
    for k, p in enumerate(dados.get("posts", [])):
        cod = p["c"].strip("/").split("/")[-1]
        if p.get("v"):
            try: baixa(p["v"], pasta / f"{k:02d}_{cod}.mp4")
            except Exception as e: print("  video falhou", cod, e)
        for j, u in enumerate(p.get("imgs", [])):
            ext = ".webp" if ".webp" in u.split("?")[0] else ".jpg"
            try: baixa(u, pasta / f"{k:02d}_{cod}_{j}{ext}")
            except Exception as e: print("  img falhou", cod, e)
    print(f"[{slug}] pronto: {len(list(pasta.iterdir()))} arquivos em {pasta}")


class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        # O Instagram bloqueia fetch para localhost (CSP). Então o navegador navega para
        # /r/<slug>#<json> e esta página repassa o JSON do fragmento para o POST.
        pagina = ("<!doctype html><meta charset=utf-8><body style='font:20px system-ui;padding:40px'>"
                  "<p id=s>enviando…</p><script>"
                  "const slug=location.pathname.split('/')[2];"
                  "fetch('/'+slug,{method:'POST',headers:{'Content-Type':'application/json'},"
                  "body:decodeURIComponent(location.hash.slice(1))}).then(r=>r.text())"
                  ".then(t=>{document.getElementById('s').textContent='recebido: '+slug+' — baixando as mídias';document.title='ok '+slug})"
                  ".catch(e=>{document.getElementById('s').textContent='erro: '+e;document.title='erro'})"
                  "</script>").encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(pagina)

    def do_POST(self):
        slug = self.path.strip("/").split("?")[0] or "perfil"
        n = int(self.headers.get("Content-Length", 0))
        dados = json.loads(self.rfile.read(n))
        self.send_response(200); self._cors(); self.end_headers()
        self.wfile.write(b'{"ok":true}')
        threading.Thread(target=processa, args=(slug, dados)).start()

    def log_message(self, *a): pass


print(f"receptor em http://localhost:{PORTA}  ->  {BASE}")
ThreadingHTTPServer(("127.0.0.1", PORTA), H).serve_forever()
