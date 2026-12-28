#!/usr/bin/env python3
"""Storyboard sem render, com marca d'água liga/desliga, exportar e renderizar.

Uso: python storyboard.py <pasta_da_campanha> [porta=8793]
Abre http://localhost:<porta>/  -> lista os projetos (pastas com index.html)
     http://localhost:<porta>/sb/<slug>  -> storyboard do projeto

API (POST): /api/quadros/<slug>          tira os quadros-chave COM e SEM marca (hyperframes snapshot)
            /api/render/<slug>?marca=1|0  renderiza prévia (com marca) ou final (sem marca)
     (GET)  /api/status/<slug>            estado dos trabalhos e arquivos prontos
            /api/exportar/<slug>?marca=1|0  baixa o storyboard em PNG
"""
import html as H, json, os, re, subprocess, sys, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FERR = Path(__file__).resolve().parent
sys.path.insert(0, str(FERR)); import marca_dagua as MD
BASE = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
PORTA = int(sys.argv[2]) if len(sys.argv) > 2 else 8793
EDICAO = BASE.parent
def _acha(nome, extras):
    import shutil
    w = shutil.which(nome)
    if w: return w
    for e in extras:
        if Path(e).exists(): return str(e)
    return None
BIN = Path.home() / "bin"
FFMPEG = _acha("ffmpeg", [BIN / "ffmpeg.exe"]); FFPROBE = _acha("ffprobe", [BIN / "ffprobe.exe"])
BASH = next((str(x) for x in (Path(r"C:\Program Files\Git\usr\bin\bash.exe"), Path(r"C:\Program Files\Git\bin\bash.exe"))
             if x.exists()), None) or _acha("bash", [])     # Git Bash antes do bash do WSL
PATHS = [str(Path(x).parent) for x in (FFMPEG, FFPROBE, BASH) if x]
ENV = {**os.environ, "PYTHONUTF8": "1", "HYPERFRAMES_SKIP_SKILLS": "1",
       "PATH": os.pathsep.join(PATHS + [os.environ.get("PATH", "")])}
if FFMPEG: ENV["HYPERFRAMES_FFMPEG_PATH"] = FFMPEG
if FFPROBE: ENV["HYPERFRAMES_FFPROBE_PATH"] = FFPROBE
JOBS = {}      # (slug, tipo) -> {"estado": "rodando|pronto|erro", "inicio", "fim", "log"}
TRAVA = threading.Lock()


def cenas(slug):
    doc = (BASE / slug / "index.html").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'<i hidden data-cena="([^"]*)" data-tipo="([^"]*)" data-at="([^"]*)" data-dur="([^"]*)" data-nota="([^"]*)"', doc):
        out.append({"nome": m[1], "tipo": m[2], "at": float(m[3]), "dur": float(m[4]), "nota": m[5]})
    return out


def tempos(cs):
    ts = []
    for c in cs:
        ts.append(round(c["at"] + min(.9, c["dur"] * .35), 2))
        if c["dur"] >= 3: ts.append(round(c["at"] + c["dur"] * .78, 2))
    return ts


def roda(slug, tipo, cmd, cwd):
    with TRAVA:
        if JOBS.get((slug, tipo), {}).get("estado") == "rodando": return
        JOBS[(slug, tipo)] = {"estado": "rodando", "inicio": time.time(), "log": ""}
    def alvo():
        j = JOBS[(slug, tipo)]
        try:
            for c in cmd:
                p = subprocess.run(c, cwd=cwd, capture_output=True, text=True, shell=isinstance(c, str),
                                   env=ENV)
                j["log"] += (p.stdout + p.stderr)[-1500:]
                if p.returncode: raise RuntimeError(f"saiu com {p.returncode}")
            j["estado"] = "pronto"
        except Exception as e:
            j["estado"] = "erro"; j["log"] += f"\n{e}"
        finally:
            j["fim"] = time.time()
            limpo = BASE / slug / "_sem_marca.html"
            if tipo == "quadros" and limpo.exists(): limpo.unlink()
    threading.Thread(target=alvo, daemon=True).start()


def tira_quadros(slug):
    P = BASE / slug
    (P / "_sem_marca.html").write_text(MD.sem_marca((P / "index.html").read_text(encoding="utf-8")), encoding="utf-8")
    at = ",".join(str(t) for t in tempos(cenas(slug)))
    base = "npx hyperframes snapshot {arq} -o storyboard/{pasta} --at " + at + " --no-end"
    roda(slug, "quadros", [base.format(arq="index.html", pasta="com"), base.format(arq="_sem_marca.html", pasta="sem")], P)


def renderiza(slug, marca):
    tipo = "previa" if marca else "final"
    cmd = [sys.executable, str(FERR / "render.py"), str(BASE / slug)] + ([] if marca else ["--sem-marca"])
    roda(slug, tipo, [cmd], BASE / slug)


def quadros(slug, pasta):
    d = BASE / slug / "storyboard" / pasta
    fs = sorted(d.glob("frame-*.png")) if d.exists() else []
    return {float(re.search(r"at-([\d.]+)s", f.name)[1]): f for f in fs}


def status(slug):
    P = BASE / slug; out = {"jobs": {}, "arquivos": {}}
    for (s, tipo), j in JOBS.items():
        if s == slug:
            out["jobs"][tipo] = {"estado": j["estado"], "seg": round((j.get("fim") or time.time()) - j["inicio"]), "log": j["log"][-600:]}
    for tipo in ("previa", "final"):
        f = P / "renders" / f"{slug}-{tipo}.mp4"
        if f.exists(): out["arquivos"][tipo] = {"url": f"/arq/{slug}/renders/{f.name}?v={int(f.stat().st_mtime)}",
                                               "quando": time.strftime("%d/%m %H:%M", time.localtime(f.stat().st_mtime)),
                                               "mb": round(f.stat().st_size / 1e6, 1), "caminho": str(f)}
    q = quadros(slug, "com")
    out["quadros"] = {"n": len(q), "quando": time.strftime("%d/%m %H:%M", time.localtime(max(f.stat().st_mtime for f in q.values()))) if q else None}
    return out


def exporta(slug, marca):
    from PIL import Image, ImageDraw, ImageFont
    q = quadros(slug, "com" if marca else "sem"); cs = cenas(slug)
    if not q: return None
    W, Hh, COL = 360, 640, 6; ts = sorted(q); lin = (len(ts) + COL - 1) // COL
    folha = Image.new("RGB", (COL * W + 20, lin * (Hh + 70) + 90), "#f2f2f4"); dr = ImageDraw.Draw(folha)
    try: f1, f2 = ImageFont.truetype("arialbd.ttf", 30), ImageFont.truetype("arial.ttf", 20)
    except Exception: f1 = f2 = ImageFont.load_default()
    dr.text((14, 24), f"{slug} · storyboard {'(prévia com marca d’água)' if marca else '(sem marca d’água)'}", fill="#111", font=f1)
    for k, t in enumerate(ts):
        im = Image.open(q[t]).convert("RGB").resize((W - 10, Hh - 10))
        x, y = 10 + (k % COL) * W, 90 + (k // COL) * (Hh + 70)
        folha.paste(im, (x, y))
        nome = next((c["nome"] for c in cs if c["at"] <= t < c["at"] + c["dur"]), "")
        dr.text((x, y + Hh - 4), f"{t:.1f}s  {nome}"[:34], fill="#333", font=f2)
    out = BASE / slug / "storyboard" / f"storyboard-{'com' if marca else 'sem'}-marca.png"
    folha.save(out); return out


def pagina(slug):
    cs = cenas(slug); qc, qs = quadros(slug, "com"), quadros(slug, "sem")
    v = int(time.time())
    cards = []
    for c in cs:
        ims = "".join(f'<figure><img class="q" data-com="/arq/{slug}/storyboard/com/{qc[t].name}?v={v}" data-sem="/arq/{slug}/storyboard/sem/{qs[t].name}?v={v}" '
                      f'src="/arq/{slug}/storyboard/com/{qc[t].name}?v={v}"/><figcaption>{t:.1f}s</figcaption></figure>'
                      for t in sorted(qc) if c["at"] <= t < c["at"] + c["dur"] and t in qs)
        if not ims: ims = '<p class="vazio">sem quadros ainda — clique em “Atualizar quadros”</p>'
        cards.append(f'<section class="cena"><header><b>{H.escape(c["nome"])}</b><span>{c["at"]:.1f}–{c["at"] + c["dur"]:.1f}s</span></header>'
                     f'<p>{H.escape(c["nota"])}</p><div class="ims">{ims}</div></section>')
    dur = re.search(r'data-composition-id="main"[^>]*data-duration="([\d.]+)"', (BASE / slug / "index.html").read_text(encoding="utf-8"))
    dur = float(dur[1]) if dur else 30.0
    caps = "".join(f'<button data-t="{c["at"]}">{H.escape(c["nome"])}</button>' for c in cs)
    try: rel = (BASE / slug).relative_to(EDICAO).as_posix(); previa = f"http://localhost:8790/previa/player.html?p=../{rel}/"
    except ValueError: previa = ""
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Storyboard · {slug}</title>
<style>
:root{{--ink:#1d1d1f;--sub:#6e6e73;--sep:#e5e5ea;--bg:#f5f5f7;--ac:#0a84ff}}
*{{box-sizing:border-box}}body{{margin:0;font:16px -apple-system,"Segoe UI",Inter,sans-serif;background:var(--bg);color:var(--ink)}}
.top{{position:sticky;top:0;z-index:5;background:rgba(245,245,247,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--sep);padding:14px 28px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}}
.top h1{{font-size:20px;margin:0 12px 0 0}}
button,.bt{{font:600 14px inherit;border:1px solid var(--sep);background:#fff;border-radius:10px;padding:9px 14px;cursor:pointer;color:var(--ink);text-decoration:none}}
button.pri{{background:var(--ink);color:#fff;border-color:var(--ink)}}
button:disabled{{opacity:.45;cursor:default}}
.chave{{display:flex;align-items:center;gap:10px;font-weight:600}}
.sw{{width:50px;height:30px;border-radius:15px;background:#34c759;position:relative;cursor:pointer;transition:.2s}}
.sw i{{position:absolute;top:3px;left:23px;width:24px;height:24px;border-radius:50%;background:#fff;transition:.2s;box-shadow:0 1px 3px rgba(0,0,0,.3)}}
.sw.off{{background:#d1d1d6}}.sw.off i{{left:3px}}
main{{padding:24px 28px 80px;display:grid;gap:18px}}
.cena{{background:#fff;border-radius:16px;padding:16px 18px}}
.cena header{{display:flex;justify-content:space-between}}.cena header span{{color:var(--sub)}}
.cena p{{color:var(--sub);margin:6px 0 12px}}
.ims{{display:flex;gap:12px;flex-wrap:wrap}}figure{{margin:0}}figure img{{width:200px;border-radius:10px;display:block}}
figcaption{{font-size:12px;color:var(--sub);margin-top:4px}}
.render{{background:#fff;border-radius:16px;padding:16px 18px;display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.render h3{{margin:0 0 6px}}.render video{{width:240px;border-radius:12px;margin-top:10px;display:block}}
.live{{background:#fff;border-radius:16px;padding:16px 18px;display:flex;gap:24px}}
.tela{{width:324px;height:576px;border-radius:18px;overflow:hidden;background:#000;flex:none;position:relative}}
.tela iframe{{width:1080px;height:1920px;border:0;transform:scale(.3);transform-origin:0 0;pointer-events:none}}
.lado{{flex:1;display:flex;flex-direction:column;gap:12px}}.lado h3{{margin:0}}
.ctl{{display:flex;align-items:center;gap:14px;font-variant-numeric:tabular-nums}}#sc{{width:100%}}
.caps{{display:flex;flex-wrap:wrap;gap:8px}}.caps button{{font-weight:500}}.caps button.on{{background:var(--ink);color:#fff}}
.st{{color:var(--sub);font-size:14px;margin-top:6px;white-space:pre-wrap}}.vazio{{color:var(--sub)}}
</style></head><body>
<div class="top"><h1>Storyboard · {slug}</h1>
<div class="chave"><div class="sw" id="sw"><i></i></div><span id="swl">Marca d’água ligada</span></div>
<button id="bq">Atualizar quadros</button>
<button id="bx">Exportar storyboard (PNG)</button>
{f'<a class="bt" href="{previa}" target="_blank">Tocar prévia ao vivo</a>' if previa else ''}
<span class="st" id="sq"></span></div>
<main>
<div class="live">
 <div class="tela"><iframe id="fr" src="/live/{slug}?marca=1"></iframe></div>
 <div class="lado"><h3>Assistir sem renderizar</h3>
  <div class="st">Toca a composição ao vivo no navegador, com a trilha. A chave lá em cima liga/desliga a marca d’água aqui também.</div>
  <div class="ctl"><button class="pri" id="pp">▶ Tocar</button><span id="tm">0,0 s</span></div>
  <input type="range" id="sc" min="0" max="{dur}" step="0.01" value="0">
  <div class="caps">{caps}</div>
  <audio id="au" {f'src="/arq/{slug}/sons/mix.wav"' if (BASE / slug / "sons" / "mix.wav").exists() else ""} preload="auto"></audio></div>
</div>
<div class="render">
 <div><h3>Prévia para o cliente</h3><div class="st">Com marca d’água no meio — dá pra assistir, não dá pra postar.</div>
  <p><button class="pri" id="rp">Renderizar com marca d’água</button></p><div class="st" id="sp"></div><div id="vp"></div></div>
 <div><h3>Versão final</h3><div class="st">Sem marca d’água — entregar depois que o cliente fechar.</div>
  <p><button class="pri" id="rf">Renderizar sem marca d’água</button></p><div class="st" id="sf"></div><div id="vf"></div></div>
</div>
{''.join(cards)}
</main>
<script>
const slug={json.dumps(slug)}; let marca=true;
const sw=document.getElementById('sw');
sw.onclick=()=>{{marca=!marca;sw.classList.toggle('off',!marca);recarrega();document.getElementById('swl').textContent=marca?'Marca d’água ligada':'Marca d’água desligada';
 document.querySelectorAll('img.q').forEach(i=>i.src=marca?i.dataset.com:i.dataset.sem);}};
const post=u=>fetch(u,{{method:'POST'}}).then(()=>tick());
document.getElementById('bq').onclick=()=>post('/api/quadros/'+slug);
document.getElementById('rp').onclick=()=>post('/api/render/'+slug+'?marca=1');
document.getElementById('rf').onclick=()=>post('/api/render/'+slug+'?marca=0');
document.getElementById('bx').onclick=()=>location.href='/api/exportar/'+slug+'?marca='+(marca?1:0);
let quadrosAntes=null;
function linha(j,a){{ if(j&&j.estado==='rodando') return 'Renderizando… '+j.seg+' s';
  if(j&&j.estado==='erro') return 'Erro: '+j.log; return a?('Pronto em '+a.quando+' · '+a.mb+' MB\\n'+a.caminho):'Ainda não renderizado'; }}
async function tick(){{
  const s=await (await fetch('/api/status/'+slug)).json();
  const q=s.jobs.quadros; document.getElementById('bq').disabled=q&&q.estado==='rodando';
  document.getElementById('sq').textContent=q&&q.estado==='rodando'?'Tirando quadros… '+q.seg+' s':(q&&q.estado==='erro'?'Erro nos quadros':(s.quadros.n?s.quadros.n+' quadros · '+s.quadros.quando:''));
  if(quadrosAntes==='rodando'&&q&&q.estado==='pronto') location.reload(); quadrosAntes=q&&q.estado;
  for(const [k,b,st,vd] of [['previa','rp','sp','vp'],['final','rf','sf','vf']]){{
    const j=s.jobs[k],a=s.arquivos[k]; document.getElementById(b).disabled=j&&j.estado==='rodando';
    document.getElementById(st).textContent=linha(j,a);
    const el=document.getElementById(vd); if(a&&(!j||j.estado!=='rodando')){{ if(el.dataset.u!==a.url){{el.dataset.u=a.url;el.innerHTML='<video controls src="'+a.url+'"></video><p><a class="bt" download href="'+a.url+'">Baixar MP4</a></p>';}} }}
  }}
}}
const vivo=()=>tick().catch(()=>{{}}); vivo(); setInterval(vivo,2000);  // servidor reiniciando não é erro
// ---------- player ao vivo (sem render): GSAP da composição + vídeos + trilha
const D={dur}, fr=document.getElementById('fr'), au=document.getElementById('au'), sc=document.getElementById('sc'),
      pp=document.getElementById('pp'), tm=document.getElementById('tm');
let W=null, clips=[], tocando=false, t=0, t0=0, p0=0;
// sem trilha (template sem música) o relógio do navegador conduz; com trilha, o áudio conduz
const comSom=()=>!au.error&&au.readyState>=2&&!au.paused;
function prepara(){{ W=fr.contentWindow; const root=W.document.getElementById('root');
  clips=[...W.document.querySelectorAll('[data-start]')].filter(e=>e!==root).map(e=>({{e,s:+e.dataset.start,d:+e.dataset.duration,v:e.tagName==='VIDEO'}}));
  clips.filter(c=>c.v).forEach(c=>{{c.e.muted=true;c.e.preload='auto';}}); desenha(t,true); }}
fr.addEventListener('load',()=>{{ const espera=()=>fr.contentWindow.__timelines&&fr.contentWindow.__timelines.main?prepara():setTimeout(espera,50); espera(); }});
function desenha(tt,pulo){{ if(!W) return; W.__timelines.main.seek(tt,false);
  for(const c of clips){{ const on=tt>=c.s&&tt<c.s+c.d; c.e.style.visibility=on?'':'hidden';
    if(c.v){{ const lt=tt-c.s; if(on){{ if(pulo||Math.abs(c.e.currentTime-lt)>.25) c.e.currentTime=Math.max(0,lt);
        if(tocando&&c.e.paused) c.e.play().catch(()=>{{}}); if(!tocando&&!c.e.paused) c.e.pause(); }} else if(!c.e.paused) c.e.pause(); }} }}
  sc.value=tt; tm.textContent=tt.toFixed(1).replace('.',',')+' s';
  document.querySelectorAll('.caps button').forEach(b=>b.classList.toggle('on',+b.dataset.t<=tt&&tt<(+b.nextElementSibling?.dataset.t||D))); }}
function laco(){{ if(!tocando) return; t=comSom()?au.currentTime:t0+(performance.now()-p0)/1000; if(t>=D-.03){{ para(); t=0; desenha(0,true); return; }} desenha(t,false); requestAnimationFrame(laco); }}
function toca(){{ if(t>=D-.05) t=0; try{{au.currentTime=t;}}catch(e){{}} t0=t; p0=performance.now(); tocando=true; pp.textContent='❚❚ Pausar'; au.play().catch(()=>{{}}); desenha(t,true); requestAnimationFrame(laco); }}
function para(){{ tocando=false; au.pause(); pp.textContent='▶ Tocar'; desenha(t,true); }}
pp.onclick=()=>tocando?para():toca();
sc.oninput=()=>{{ t=+sc.value; t0=t; p0=performance.now(); try{{au.currentTime=t;}}catch(e){{}} desenha(t,true); }};
document.querySelectorAll('.caps button').forEach(b=>b.onclick=()=>{{ t=+b.dataset.t; t0=t; p0=performance.now(); try{{au.currentTime=t;}}catch(e){{}} desenha(t,true); }});
function recarrega(){{ const era=tocando; para(); W=null; fr.src='/live/'+slug+'?marca='+(marca?1:0)+'&t='+Date.now();
  if(era) fr.addEventListener('load',()=>setTimeout(toca,400),{{once:true}}); }}
document.addEventListener('keydown',e=>{{ if(e.code==='Space'&&e.target.tagName!=='INPUT'){{ e.preventDefault(); tocando?para():toca(); }} }});
</script></body></html>"""


def indice():
    ps = sorted(p.parent.name for p in BASE.glob("*/index.html"))
    li = "".join(f'<li><a href="/sb/{p}">{p}</a></li>' for p in ps)
    return f'<!doctype html><meta charset=utf-8><title>Storyboards</title><body style="font:18px system-ui;padding:40px"><h1>Storyboards</h1><p><a href="/videos">▶ Vídeos renderizados (assistir ou baixar)</a></p><ul>{li}</ul>'


class Hd(BaseHTTPRequestHandler):
    def _env(self, corpo, tipo="text/html; charset=utf-8", cod=200, extra=None):
        self.send_response(cod); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(len(corpo)))
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(corpo)

    def _slug(self, prefixo):
        s = urllib.parse.unquote(self.path.split("?")[0][len(prefixo):]).strip("/")
        if not s or "/" in s or ".." in s or not (BASE / s / "index.html").exists(): return None
        return s

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(u.query)
        if u.path == "/": return self._env(indice().encode())
        if u.path in ("/videos", "/videos/"):          # página dos vídeos renderizados (assistir ou baixar)
            f = BASE / "downloads.html"
            if not f.exists(): return self._env("Nenhum vídeo ainda: rode downloads.py.".encode(), "text/plain; charset=utf-8", 404)
            doc = f.read_text(encoding="utf-8").replace("<head>", '<head><base href="/arq/">', 1)
            return self._env(doc.encode(), extra={"Cache-Control": "no-store"})
        if u.path.startswith("/sb/"):
            s = self._slug("/sb/"); return self._env(pagina(s).encode()) if s else self._env(b"projeto?", cod=404)
        if u.path.startswith("/live/"):
            s = self._slug("/live/")
            if not s: return self._env(b"404", cod=404)
            doc = (BASE / s / "index.html").read_text(encoding="utf-8")
            if qs.get("marca", ["1"])[0] == "0": doc = MD.sem_marca(doc)
            doc = doc.replace("<head>", f'<head><base href="/arq/{s}/">', 1)
            return self._env(doc.encode(), extra={"Cache-Control": "no-store"})
        if u.path.startswith("/api/status/"):
            s = self._slug("/api/status/"); return self._env(json.dumps(status(s)).encode(), "application/json")
        if u.path.startswith("/api/exportar/"):
            s = self._slug("/api/exportar/"); f = exporta(s, qs.get("marca", ["1"])[0] == "1") if s else None
            if not f: return self._env("Tire os quadros primeiro.".encode(), "text/plain; charset=utf-8", 404)
            return self._env(f.read_bytes(), "image/png", extra={"Content-Disposition": f'attachment; filename="{f.name}"'})
        if u.path.startswith("/arq/"):
            alvo = (BASE / urllib.parse.unquote(u.path[5:])).resolve()
            if BASE not in alvo.parents or not alvo.is_file(): return self._env(b"404", cod=404)
            return self._arquivo(alvo)
        self._env(b"404", cod=404)

    def _arquivo(self, f):
        tipo = {".png": "image/png", ".jpg": "image/jpeg", ".mp4": "video/mp4", ".wav": "audio/wav", ".js": "text/javascript",
                ".woff2": "font/woff2", ".css": "text/css", ".webp": "image/webp",
                ".html": "text/html; charset=utf-8", ".json": "application/json"}.get(f.suffix, "application/octet-stream")
        tam = f.stat().st_size; rg = self.headers.get("Range")
        if rg and tipo in ("video/mp4", "audio/wav"):
            a, b = rg.replace("bytes=", "").split("-"); a = int(a); b = int(b) if b else tam - 1
            with open(f, "rb") as fh: fh.seek(a); corpo = fh.read(b - a + 1)
            return self._env(corpo, tipo, 206, {"Content-Range": f"bytes {a}-{b}/{tam}", "Accept-Ranges": "bytes"})
        self._env(f.read_bytes(), tipo, extra={"Accept-Ranges": "bytes"})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(u.query)
        if u.path.startswith("/api/quadros/"):
            s = self._slug("/api/quadros/")
            if s: tira_quadros(s); return self._env(b'{"ok":true}', "application/json")
        if u.path.startswith("/api/render/"):
            s = self._slug("/api/render/")
            if s: renderiza(s, qs.get("marca", ["1"])[0] == "1"); return self._env(b'{"ok":true}', "application/json")
        self._env(b"404", cod=404)

    def log_message(self, *a): pass


print(f"storyboard em http://localhost:{PORTA}/  ->  {BASE}")
ThreadingHTTPServer.request_queue_size = 128  # padrão é 5: com ~40 imagens de uma vez o Windows recusa conexões
ThreadingHTTPServer(("127.0.0.1", PORTA), Hd).serve_forever()
