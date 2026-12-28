"""Pasta de entrega para outro agente enviar os vídeos aos clientes.

    python entrega.py <campanha>

Gera <campanha>/_entrega/:
  <Cliente> - Prévia.mp4 / <Cliente> - Final.mp4   (versão leve -zap, cabe no WhatsApp)
  entrega.json   ficha que a outra IA lê: cliente, whatsapp, arquivo, tipo, mensagem, enviado
  LEIA-ME.md     instruções em português para quem for enviar

Nome do cliente: campo "cliente" do roteiro.json (o nome que a pessoa passar);
se não tiver, usa "nome". Mensagem opcional: campo "mensagem_envio".
O campo "enviado" que a outra IA marcar é preservado entre execuções.
"""
import json, re, shutil, sys, datetime
from pathlib import Path

C = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
E = C / "_entrega"; E.mkdir(exist_ok=True)
J = E / "entrega.json"
antigo = {}
if J.exists():
    for i in json.loads(J.read_text(encoding="utf-8")).get("videos", []):
        antigo[(i["slug"], i["tipo"])] = i

def projetos():
    """roteiro.json (motor) ou continuo.json (template contínuo), um por pasta."""
    vistos = {}
    for nome in ("colagem.json", "continuo.json", "roteiro.json"):
        for r in C.glob(f"*/{nome}"):
            vistos[r.parent] = r
    return [vistos[k] for k in sorted(vistos)]

def limpo(s):
    return re.sub(r'[<>:"/\\|?*]', "", s).strip()

MSG = ("Oi! Fizemos uma prévia de vídeo para o Instagram/Status da {c}. "
       "Ela está com marca d'água só para você ver como ficou. Se gostar, a gente libera a versão final.")

itens, nomes_validos = [], set()
for r in projetos():
    d = r.parent
    R = json.loads(r.read_text(encoding="utf-8"))
    cli = limpo(R.get("cliente") or R.get("nome") or d.name)
    for tipo, rot in (("final", "Final"), ("previa", "Prévia")):
        src = next((f for f in (d / f"renders/{d.name}-{tipo}-zap.mp4", d / f"renders/{d.name}-{tipo}.mp4") if f.exists()), None)
        if not src:
            continue
        nome = f"{cli} - {rot}.mp4"
        dst = E / nome; nomes_validos.add(nome)
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
        velho = antigo.get((d.name, tipo), {})
        itens.append({
            "cliente": cli,
            "slug": d.name,
            "tipo": tipo,
            "arquivo": nome,
            "caminho": str(dst),
            "mb": round(dst.stat().st_size / 1e6, 1),
            "whatsapp": R.get("whatsapp", ""),
            "instagram": R.get("handle", ""),
            "mensagem": R.get("mensagem_envio") or (MSG.format(c=cli) if tipo == "previa" else ""),
            "gerado_em": datetime.datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
            "enviado": velho.get("enviado", False) if velho.get("gerado_em") == datetime.datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y-%m-%d %H:%M") else False,
        })

# tira da pasta vídeos que não existem mais (ex.: cliente renomeado)
for f in E.glob("*.mp4"):
    if f.name not in nomes_validos:
        f.unlink()

J.write_text(json.dumps({"campanha": C.name, "atualizado": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                         "videos": itens}, ensure_ascii=False, indent=2), encoding="utf-8")

linhas = [f"# Entrega de vídeos · {C.name}", "",
          "Pasta para o agente que envia os vídeos aos clientes. Tudo o que precisa está aqui.", "",
          "## Como enviar", "",
          "1. Leia `entrega.json`. Cada item é um vídeo pronto: `arquivo` (nesta pasta), `cliente`, `whatsapp`, `tipo`, `mensagem`.",
          "2. Envie só os itens com `\"enviado\": false`.",
          "3. Mande o arquivo para o `whatsapp` do item, com a `mensagem` (se estiver vazia, mande só o vídeo).",
          "4. Depois de enviar, mude `enviado` para `true` naquele item.", "",
          "## Regras", "",
          "- `tipo: previa` tem marca d'água: é para o cliente ver, não para postar.",
          "- `tipo: final` (sem marca) só existe quando o cliente fechou. Se existir final e prévia do mesmo cliente, a final é a que vale.",
          "- Os arquivos já são a versão leve (~15 MB), cabem no WhatsApp sem compactar de novo.",
          "- Não envie para outro número que não seja o do item. Na dúvida, pergunte a quem te pediu.", "",
          "## Vídeos", "",
          "| Cliente | Tipo | Arquivo | WhatsApp | Enviado |", "|---|---|---|---|---|"]
for i in itens:
    linhas.append(f"| {i['cliente']} | {i['tipo']} | {i['arquivo']} | {i['whatsapp']} | {'sim' if i['enviado'] else 'não'} |")
(E / "LEIA-ME.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
print("OK", E, len(itens), "vídeos")

# prompt pronto para colar no agente que envia (criado uma vez por campanha; se já existir, não mexe)
PA = E / "PROMPT-AGENTE.md"
if not PA.exists():
    PA.write_text((Path(__file__).resolve().parent / "base" / "prompt_agente.md").read_text(encoding="utf-8").replace("{CAMPANHA}", str(C) + "\\"), encoding="utf-8")

# planilha de leads da campanha (<campanha>/leads.csv, ;): preenche slug, status_video e video de quem tem vídeo
import csv, io
LC = C / "leads.csv"
if LC.exists():
    raw = LC.read_bytes(); bom = raw.startswith(b"\xef\xbb\xbf")
    rd = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";")
    cols = list(rd.fieldnames); linhas_l = list(rd)
    for c in ("slug", "status_video", "video"):
        if c not in cols: cols.append(c)
    por_slug = {}
    for i in itens:  # final ganha da prévia
        if i["slug"] not in por_slug or i["tipo"] == "final": por_slug[i["slug"]] = i
    for r in projetos():
        R = json.loads(r.read_text(encoding="utf-8")); s = r.parent.name
        alvo = next((l for l in linhas_l if l.get("slug") == s), None) or next(
            (l for l in linhas_l if l.get("empresa", "").strip().lower() in {str(R.get(k, "")).strip().lower() for k in ("cliente", "nome")}), None)
        if not alvo: continue
        alvo["slug"] = s
        i = por_slug.get(s)
        if i:
            alvo["status_video"] = "final pronta" if i["tipo"] == "final" else "prévia pronta"
            alvo["video"] = f"_entrega/{i['arquivo']}"
        elif alvo.get("status_video") in ("", "sem vídeo", None):
            alvo["status_video"] = "em produção"
    for l in linhas_l:
        if not l.get("status_video"): l["status_video"] = "sem vídeo"
    out = io.StringIO(); w = csv.DictWriter(out, cols, delimiter=";", lineterminator="\n"); w.writeheader(); w.writerows(linhas_l)
    LC.write_text(out.getvalue(), encoding="utf-8-sig" if bom else "utf-8")
    print("leads.csv atualizado")
