#!/usr/bin/env python3
"""Gera index.html e o bloco "Últimas edições" do README.md a partir das pastas do repositório.

Roda a cada publicação da Síntese (depois de copiar o PDF e o mp3), para a página nunca envelhecer:

    python3 scripts/gera_indice.py            # grava index.html e README.md
    python3 scripts/gera_indice.py --checa    # só confere: sai com 1 se algum link apontar para arquivo inexistente

Só lê o que já está no repositório (digests/, podcasts/, sintese/ultima.json) e o arquivo
scripts/estudos.json (os Estudos Especiais moram no site, não aqui). Biblioteca padrão, sem dependência.
Não apaga nem renomeia nenhum arquivo publicado: há links externos apontando para eles.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parents[1]
BASE = "https://vitorwilher.github.io/boletim-am-assets/"
UTM = "utm_source=github&utm_medium=boletim-am-assets&utm_campaign=sintese"

SITE = f"https://analisemacro.com.br/?{UTM}"
CADASTRO_BOLETIM = f"https://analisemacro.com.br/boletim-am/?{UTM}"
CADASTRO_SINTESE = f"https://analisemacro.com.br/conteudo/sintese-das-newsletters/?{UTM}"
ESTUDOS_PAGINA = f"https://analisemacro.com.br/conteudo/estudos-especiais/?{UTM}"

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]

# Podcasts antigos com nome por número da edição semanal (antes de 06/2026 o arquivo era boletim-<N>).
# A data é a do resumo daquela edição, para o par PDF + áudio ficar no mesmo dia.
PODCAST_LEGADO = {
    "boletim-193.m4a": "2026-06-06",
    "boletim-194.mp3": "2026-06-14",
    "boletim-195.mp3": "2026-06-21",
    "boletim-197.mp3": "2026-07-05",
}

# Títulos revisados dos aprofundamentos antigos (o slug perdeu os acentos). Novos caem no slug.
TITULO_APROF = {
    "avano-e-custos-da-fronteira-em-modelos-de-ia": "Avanço e custos da fronteira em modelos de IA",
    "anthropic-mythosfable-e-a-tese-da-auto-melhoria-da": "Anthropic, Mythos/Fable e a tese da auto-melhoria da IA",
    "infraestrutura-fsica-da-ia-chips-energia-e-bateria": "Infraestrutura física da IA: chips, energia e baterias",
    "economia-dos-tokens-gastos-explodem-roi-cobrado": "Economia dos tokens: gastos explodem, ROI é cobrado",
    "governo-ia-e-a-nova-era-do-controle-estatal-sobre-": "Governo, IA e o controle estatal sobre modelos de fronteira",
    "coding-agents-e-o-novo-workflow-de-engenharia-de-s": "Coding agents e o novo workflow de engenharia de software",
    "modelos-de-fundao-para-dados-tabulares": "Modelos de fundação para dados tabulares",
}

# Folga para casar PDF e áudio publicados em dias vizinhos (ex.: resumo 18/07, podcast 19/07).
FOLGA_DIAS = 1


def data_br(d: dt.date, com_dia: bool = True) -> str:
    texto = f"{d.day} de {MESES[d.month - 1]} de {d.year}"
    return f"{DIAS[d.weekday()]}, {texto}" if com_dia else texto


def ler_arquivos() -> dict[dt.date, dict]:
    """Agrupa resumo, aprofundamentos e podcast por data de publicação."""
    edicoes: dict[dt.date, dict] = {}

    def ed(d: dt.date) -> dict:
        return edicoes.setdefault(d, {"resumo": None, "aprof": [], "podcast": None, "extras": []})

    for p in sorted((RAIZ / "digests").glob("resumo-*.pdf")):
        m = re.fullmatch(r"resumo-(\d{4}-\d{2}-\d{2})\.pdf", p.name)
        if m:
            ed(dt.date.fromisoformat(m.group(1)))["resumo"] = f"digests/{p.name}"

    aprofs = []
    for p in sorted((RAIZ / "digests").glob("aprofundamento-*.pdf")):
        m = re.fullmatch(r"aprofundamento-(\d{4}-\d{2}-\d{2})-(.+)\.pdf", p.name)
        if m:
            slug = m.group(2)
            titulo = TITULO_APROF.get(slug) or slug.replace("-", " ").strip().capitalize()
            aprofs.append((dt.date.fromisoformat(m.group(1)), titulo, f"digests/{p.name}"))

    podcasts = []
    for p in sorted((RAIZ / "podcasts").iterdir()):
        if p.name in PODCAST_LEGADO:
            podcasts.append((dt.date.fromisoformat(PODCAST_LEGADO[p.name]), f"podcasts/{p.name}"))
            continue
        m = re.fullmatch(r"podcast-(\d{4}-\d{2}-\d{2})\.(mp3|m4a)", p.name)
        if m:
            podcasts.append((dt.date.fromisoformat(m.group(1)), f"podcasts/{p.name}"))

    datas_resumo = sorted(d for d, e in edicoes.items() if e["resumo"])

    def resumo_vizinho(d: dt.date, ocupado) -> dt.date:
        """Data do resumo do mesmo dia ou do dia anterior/seguinte; senão a própria data."""
        if d in edicoes and edicoes[d]["resumo"] and not ocupado(d):
            return d
        for k in range(1, FOLGA_DIAS + 1):
            for alvo in (d - dt.timedelta(days=k), d + dt.timedelta(days=k)):
                if alvo in datas_resumo and not ocupado(alvo):
                    return alvo
        return d

    # Podcast: um por edição. Primeiro casam os do mesmo dia; depois os de dia vizinho; o que sobra vira
    # edição só de áudio.
    tem_pod = lambda x: bool(edicoes.get(x, {}).get("podcast"))  # noqa: E731
    sobra = []
    for d, caminho in podcasts:
        if d in datas_resumo and not tem_pod(d):
            ed(d)["podcast"] = caminho
        else:
            sobra.append((d, caminho))
    for d, caminho in sobra:
        alvo = resumo_vizinho(d, tem_pod)
        if not tem_pod(alvo):
            ed(alvo)["podcast"] = caminho
        else:  # dois áudios do mesmo dia (ex.: 14/06): o segundo fica como áudio extra da edição
            ed(alvo)["extras"].append(caminho)

    for d, titulo, caminho in aprofs:
        alvo = resumo_vizinho(d, lambda x: False)
        ed(alvo)["aprof"].append((titulo, caminho))

    return edicoes


def ler_ultima() -> dict:
    p = RAIZ / "sintese" / "ultima.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def ler_estudos() -> list[dict]:
    p = RAIZ / "scripts" / "estudos.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def e(t: str) -> str:
    return html.escape(t, quote=True)


CSS = """
:root{--paper:#FFFFFF;--paper2:#F7F9FC;--navy:#0A1A3C;--ink:#16202E;--ink-soft:#3A4757;--muted:#8894A5;
--line:#E6EAF0;--blue:#1CA0D8;--blue-deep:#1D6FA8;--blue-soft:#E7F4FB;color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",
Roboto,Helvetica,Arial,sans-serif;line-height:1.55;font-size:16px}
.wrap{max-width:780px;margin:0 auto;padding:0 20px}
header.topo{border-bottom:1px solid var(--line);padding:22px 0}
.marca{font-weight:800;color:var(--navy);letter-spacing:.3px}
.marca span{color:var(--blue)}
.hero{background:var(--paper2);border-bottom:1px solid var(--line);padding:40px 0 32px}
.kicker{font-size:13px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;color:var(--blue-deep)}
h1{font-size:32px;line-height:1.2;color:var(--navy);margin:8px 0 12px}
.hero p{color:var(--ink-soft);margin:0 0 18px;max-width:640px}
.ritmo{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px;padding:0;list-style:none}
.ritmo li{background:var(--paper);border:1px solid var(--line);border-radius:999px;padding:6px 12px;font-size:14px;color:var(--ink-soft)}
.botoes{display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-block;padding:12px 18px;border-radius:8px;font-weight:700;text-decoration:none;font-size:15px}
.btn.cheio{background:var(--navy);color:#FFFFFF}
.btn.borda{border:1.5px solid var(--navy);color:var(--navy);background:var(--paper)}
h2{font-size:22px;color:var(--navy);margin:40px 0 6px}
.nota{color:var(--muted);font-size:14px;margin:0 0 16px}
.cartao{border:1px solid var(--line);border-radius:12px;padding:20px;background:var(--paper)}
.cartao.destaque{border-color:var(--blue);box-shadow:0 0 0 3px var(--blue-soft)}
.cartao h3{margin:0 0 4px;font-size:18px;color:var(--navy)}
.data{color:var(--muted);font-size:14px}
.temas{margin:14px 0 4px;padding-left:20px;color:var(--ink-soft)}
.temas li{margin:4px 0}
.links{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.links a{display:inline-block;padding:8px 12px;border-radius:8px;background:var(--blue-soft);color:var(--navy);
text-decoration:none;font-weight:600;font-size:14px}
.links a:hover,.lista a:hover,footer a:hover{text-decoration:underline}
audio{width:100%;margin-top:14px}
.grade{display:grid;grid-template-columns:1fr;gap:12px}
@media(min-width:640px){.grade{grid-template-columns:1fr 1fr}}
details{border-top:1px solid var(--line);padding:10px 0}
summary{cursor:pointer;font-weight:700;color:var(--navy);padding:4px 0}
.lista{list-style:none;padding:0;margin:8px 0 0}
.lista li{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:baseline;padding:8px 0;border-bottom:1px dashed var(--line)}
.lista li:last-child{border-bottom:0}
.lista .d{min-width:150px;color:var(--ink-soft);font-size:14px}
.lista a{color:var(--blue-deep);font-weight:600;text-decoration:none;font-size:14px}
footer{border-top:1px solid var(--line);margin-top:48px;padding:22px 0 40px;color:var(--muted);font-size:14px}
footer a{color:var(--ink-soft)}
"""


def bloco_links(ed: dict) -> str:
    itens = []
    if ed["resumo"]:
        itens.append(f'<a href="{e(ed["resumo"])}">Síntese em PDF</a>')
    if ed["podcast"]:
        itens.append(f'<a href="{e(ed["podcast"])}">Podcast</a>')
    for i, caminho in enumerate(ed["extras"], start=2):
        itens.append(f'<a href="{e(caminho)}">Podcast (versão {i})</a>')
    for titulo, caminho in ed["aprof"]:
        itens.append(f'<a href="{e(caminho)}">Aprofundamento: {e(titulo)}</a>')
    return "".join(itens)


def gerar_html(edicoes: dict[dt.date, dict], ultima: dict, estudos: list[dict]) -> str:
    datas = sorted(edicoes, reverse=True)
    if not datas:
        raise SystemExit("nenhuma edição encontrada em digests/ ou podcasts/")
    mais_recente = datas[0]
    ed0 = edicoes[mais_recente]

    temas = ""
    if ultima.get("data") == mais_recente.isoformat() and ultima.get("temas"):
        temas = '<ul class="temas">' + "".join(f"<li>{e(t)}</li>" for t in ultima["temas"]) + "</ul>"
    duracao = ""
    if ultima.get("data") == mais_recente.isoformat() and ultima.get("duracao_min"):
        duracao = f" · podcast de {int(ultima['duracao_min'])} min"
    audio = f'<audio controls preload="none" src="{e(ed0["podcast"])}"></audio>' if ed0["podcast"] else ""

    est_html = ""
    if estudos:
        cards = []
        for s in estudos:
            cards.append(
                f'<div class="cartao"><div class="kicker">Estudos Especiais Nº {e(s["numero"])}</div>'
                f'<h3>{e(s["titulo"])}</h3><div class="data">{e(s.get("data_br", ""))}</div>'
                f'<div class="links"><a href="{e(s["url"])}?{UTM}">Baixar o estudo</a></div></div>'
            )
        est_html = (
            '<h2>Estudos Especiais</h2><p class="nota">Pesquisa própria da Análise Macro, com dado brasileiro e '
            'método aberto. O PDF é enviado por e-mail.</p>'
            f'<div class="grade">{"".join(cards)}</div>'
            f'<p class="nota" style="margin-top:12px"><a href="{e(ESTUDOS_PAGINA)}">Ver todos os Estudos Especiais</a></p>'
        )

    # Acervo por mês (a edição mais recente fica fora: já está em destaque).
    meses: dict[tuple[int, int], list[dt.date]] = {}
    for d in datas[1:]:
        meses.setdefault((d.year, d.month), []).append(d)
    acervo = []
    for i, ((ano, mes), ds) in enumerate(meses.items()):
        linhas = []
        for d in ds:
            linhas.append(f'<li><span class="d">{e(data_br(d))}</span>{bloco_links(edicoes[d])}</li>')
        aberto = " open" if i == 0 else ""
        acervo.append(
            f'<details{aberto}><summary>{MESES[mes - 1].capitalize()} de {ano} · {len(ds)} '
            f'{"edição" if len(ds) == 1 else "edições"}</summary><ul class="lista">{"".join(linhas)}</ul></details>'
        )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Boletim AM · Síntese das Newsletters, podcast e Estudos Especiais | Análise Macro</title>
<meta name="description" content="A Síntese das Newsletters da Análise Macro, de segunda a sexta: o PDF e o podcast do dia, o acervo das edições e os Estudos Especiais.">
<link rel="canonical" href="{BASE}">
<!-- Gerado por scripts/gera_indice.py: não edite à mão, rode o script. -->
<style>{CSS}</style>
</head>
<body>
<header class="topo"><div class="wrap"><div class="marca">Análise <span>Macro</span> · Boletim AM</div></div></header>

<section class="hero"><div class="wrap">
  <div class="kicker">Síntese das Newsletters</div>
  <h1>O que importa em economia, mercado e IA, todo dia útil.</h1>
  <p>Lemos as newsletters que contam e entregamos a síntese do dia em PDF e em podcast. Aqui ficam a edição mais
  recente e todo o acervo, com acesso livre.</p>
  <ul class="ritmo">
    <li>Síntese e podcast de segunda a sexta</li>
    <li>E-mail com o consolidado da semana aos sábados</li>
  </ul>
  <div class="botoes">
    <a class="btn cheio" href="{e(CADASTRO_SINTESE)}">Receber a Síntese por e-mail</a>
    <a class="btn borda" href="{e(CADASTRO_BOLETIM)}">Assinar o Boletim AM</a>
  </div>
</div></section>

<main class="wrap">
  <h2>Edição mais recente</h2>
  <p class="nota">{e(data_br(mais_recente))}{e(duracao)}</p>
  <div class="cartao destaque">
    <h3>Síntese de {e(data_br(mais_recente, com_dia=False))}</h3>
    {temas}
    <div class="links">{bloco_links(ed0)}</div>
    {audio}
  </div>

  {est_html}

  <h2>Acervo</h2>
  <p class="nota">{len(datas)} edições publicadas desde {e(data_br(datas[-1], com_dia=False))}.</p>
  {"".join(acervo)}
</main>

<footer><div class="wrap">
  A verdade está nos dados. ·
  <a href="{e(SITE)}">analisemacro.com.br</a> ·
  <a href="{e(CADASTRO_BOLETIM)}">Boletim AM</a> ·
  <a href="{e(CADASTRO_SINTESE)}">Síntese das Newsletters</a> ·
  <a href="{e(ESTUDOS_PAGINA)}">Estudos Especiais</a>
  <div style="margin-top:6px">Página atualizada em {e(dt.datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y"))} a partir das pastas deste repositório.</div>
</div></footer>
</body>
</html>
"""


MARCA_INI = "<!-- ultimas-edicoes:inicio -->"
MARCA_FIM = "<!-- ultimas-edicoes:fim -->"


def bloco_readme(edicoes: dict[dt.date, dict], n: int = 10) -> str:
    linhas = [MARCA_INI, "", "| Data | Síntese (PDF) | Podcast | Aprofundamento |", "|---|---|---|---|"]
    for d in sorted(edicoes, reverse=True)[:n]:
        ed = edicoes[d]
        pdf = f"[PDF]({BASE}{ed['resumo']})" if ed["resumo"] else "—"
        pod = f"[áudio]({BASE}{ed['podcast']})" if ed["podcast"] else "—"
        apr = "; ".join(f"[{t}]({BASE}{c})" for t, c in ed["aprof"]) or "—"
        linhas.append(f"| {d.strftime('%d/%m/%Y')} | {pdf} | {pod} | {apr} |")
    linhas += ["", f"Acervo completo: {BASE}", "", MARCA_FIM]
    return "\n".join(linhas)


def atualizar_readme(bloco: str) -> str:
    p = RAIZ / "README.md"
    texto = p.read_text(encoding="utf-8")
    if MARCA_INI in texto and MARCA_FIM in texto:
        ini = texto.index(MARCA_INI)
        fim = texto.index(MARCA_FIM) + len(MARCA_FIM)
        return texto[:ini] + bloco + texto[fim:]
    return texto.rstrip() + "\n\n## Últimas edições\n\n" + bloco + "\n"


def links_quebrados(pagina: str) -> list[str]:
    faltando = []
    for href in re.findall(r'(?:href|src)="([^"]+)"', pagina):
        href = html.unescape(href)
        if href.startswith(("http", "#", "mailto:")):
            continue
        if not (RAIZ / href).exists():
            faltando.append(href)
    return faltando


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--checa", action="store_true", help="não grava; só confere os links locais")
    args = ap.parse_args()

    edicoes = ler_arquivos()
    pagina = gerar_html(edicoes, ler_ultima(), ler_estudos())
    faltando = links_quebrados(pagina)
    total_pdf = sum(1 for x in edicoes.values() if x["resumo"])
    total_pod = sum(1 for x in edicoes.values() if x["podcast"])
    print(f"{len(edicoes)} edições · {total_pdf} PDFs · {total_pod} podcasts · mais recente {max(edicoes)}")
    if faltando:
        print("links para arquivo inexistente:", *faltando, sep="\n  ")
        return 1
    if args.checa:
        print("conferido, nada gravado")
        return 0
    (RAIZ / "index.html").write_text(pagina, encoding="utf-8")
    (RAIZ / "README.md").write_text(atualizar_readme(bloco_readme(edicoes)), encoding="utf-8")
    print("index.html e README.md gravados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
