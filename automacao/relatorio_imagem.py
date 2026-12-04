# -*- coding: utf-8 -*-
"""Monta o relatório D-1 como imagem (HTML com a marca GLP Gás, fotografado pelo navegador)."""
import html as _h

from relatorio_diario import brl, nome_curto

LOGO = "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNzAxIiBoZWlnaHQ9IjIxMSIgdmlld0JveD0iMCAwIDcwMSAyMTEiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxnIGNsaXAtcGF0aD0idXJsKCNjbGlwMF84MDAyXzUwMDMpIj4KPHBhdGggZD0iTTYuMzg5NjUgMTY0LjQ0MVY3OS42MjA4QzYuMzg5NjUgNTMuODAwOCAxOS4yOTk3IDM5LjA1MDggNDQuMTg5NyAzOS4wNTA4QzY5LjA3OTcgMzkuMDUwOCA4MS45ODk2IDUzLjgwMDggODEuOTg5NiA3OS42MjA4VjkzLjQ1MDhINTguMDE5NlY3OC4wMTA4QzU4LjAxOTYgNjYuNDkwOCA1Mi45NDk2IDYyLjExMDggNDQuODc5NiA2Mi4xMTA4QzM2LjgwOTYgNjIuMTEwOCAzMS43Mzk2IDY2LjQ5MDggMzEuNzM5NiA3OC4wMTA4VjE2Ni4yOTFDMzEuNzM5NiAxNzcuODIxIDM2LjgwOTYgMTgxLjk2MSA0NC44Nzk2IDE4MS45NjFDNTIuOTQ5NiAxODEuOTYxIDU4LjAxOTYgMTc3LjgxMSA1OC4wMTk2IDE2Ni4yOTFWMTM0LjcxMUg0NS4zMzk2VjExMS42NjFIODEuOTg5NlYxNjQuNDQxQzgxLjk4OTYgMTkwLjI2MSA2OS4wNzk3IDIwNS4wMTEgNDQuMTg5NyAyMDUuMDExQzE5LjI5OTcgMjA1LjAxMSA2LjM4OTY1IDE5MC4yNjEgNi4zODk2NSAxNjQuNDQxWiIgZmlsbD0iIzFGMkE1QSIvPgo8cGF0aCBkPSJNMTAwLjQzIDQzLjY2MDJIMTI1Ljc5VjE4MS45NkgxNjcuNTFWMjA1LjAxSDEwMC40M1Y0My42NjAyWiIgZmlsbD0iIzFGMkE1QSIvPgo8cGF0aCBkPSJNMTg1Ljk0IDQzLjY2MDJIMjIzLjI4QzI0OC42NCA0My42NjAyIDI2MS4wOCA1Ny43MjAyIDI2MS4wOCA4My41NDAyVjk5LjQ0MDJDMjYxLjA4IDEyNS4yNiAyNDguNjMgMTM5LjMyIDIyMy4yOCAxMzkuMzJIMjExLjI5VjIwNS4wMUgxODUuOTNWNDMuNjYwMkgxODUuOTRaTTIyMy4yOCAxMTYuMjZDMjMxLjM1IDExNi4yNiAyMzUuNzMgMTEyLjU3IDIzNS43MyAxMDEuMDVWODEuOTIwMkMyMzUuNzMgNzAuNDAwMiAyMzEuMzUgNjYuNzEwMiAyMjMuMjggNjYuNzEwMkgyMTEuMjlWMTE2LjI3SDIyMy4yOFYxMTYuMjZaIiBmaWxsPSIjMUYyQTVBIi8+CjxwYXRoIGQ9Ik00MzkuNzM5IDE2NC41MjFWNzkuNzAwOUM0MzkuNzM5IDUzLjg4MDkgNDUyLjY0OSAzOS4xMzA5IDQ3Ny41MzkgMzkuMTMwOUM1MDIuNDI5IDM5LjEzMDkgNTE1LjMzOSA1My44ODA5IDUxNS4zMzkgNzkuNzAwOVY5My41MzA5SDQ5MS4zNjlWNzguMDkwOUM0OTEuMzY5IDY2LjU3MDkgNDg2LjI5OSA2Mi4xOTA5IDQ3OC4yMjkgNjIuMTkwOUM0NzAuMTU5IDYyLjE5MDkgNDY1LjA4OSA2Ni41NzA5IDQ2NS4wODkgNzguMDkwOVYxNjYuMzcxQzQ2NS4wODkgMTc3LjkwMSA0NzAuMTU5IDE4Mi4wNDEgNDc4LjIyOSAxODIuMDQxQzQ4Ni4yOTkgMTgyLjA0MSA0OTEuMzY5IDE3Ny44OTEgNDkxLjM2OSAxNjYuMzcxVjEzNC43OTFINDc4LjY4OVYxMTEuNzQxSDUxNS4zMzlWMTY0LjUyMUM1MTUuMzM5IDE5MC4zNDEgNTAyLjQyOSAyMDUuMDkxIDQ3Ny41MzkgMjA1LjA5MUM0NTIuNjQ5IDIwNS4wOTEgNDM5LjczOSAxOTAuMzQxIDQzOS43MzkgMTY0LjUyMVoiIGZpbGw9IiMxRjJBNUEiLz4KPHBhdGggZD0iTTU1MS4yOTkgNDMuNzMwNkg1ODUuNjM5TDYxMS45MTkgMjA1LjA4MUg1ODYuNTY5TDU4MS45NTkgMTczLjA0MVYxNzMuNTAxSDU1My4xNDlMNTQ4LjUzOSAyMDUuMDgxSDUyNS4wMjlMNTUxLjMwOSA0My43MzA2SDU1MS4yOTlaTTU3MC44ODkgNi4zOTA2Mkg1OTguNTQ5TDU3My44ODkgMzIuOTAwNkg1NTQuNzU5TDU3MC44OTkgNi4zOTA2Mkg1NzAuODg5Wk01NzguOTU5IDE1MS42MTFMNTY3LjY2OSA3MS44NjA2SDU2Ny4yMDlMNTU2LjE0OSAxNTEuNjExSDU3OC45NjlINTc4Ljk1OVoiIGZpbGw9IiMxRjJBNUEiLz4KPHBhdGggZD0iTTYxOS4wNjkgMTY0LjUyMVYxNTUuMzAxSDY0My4wMzlWMTY2LjM2MUM2NDMuMDM5IDE3Ny44OTEgNjQ4LjEwOSAxODIuMDMxIDY1Ni4xNzkgMTgyLjAzMUM2NjQuMjQ5IDE4Mi4wMzEgNjY5LjMxOSAxNzcuODgxIDY2OS4zMTkgMTY1LjkwMUM2NjkuMzE5IDE1Mi41MzEgNjY0LjI0OSAxNDQuMDAxIDY0Ny42NDkgMTI5LjQ4MUM2MjYuNDM5IDExMC44MTEgNjE5LjUyOSA5Ny42NzExIDYxOS41MjkgNzkuMjMxMUM2MTkuNTI5IDUzLjg4MTEgNjMyLjY2OSAzOS4xMjExIDY1Ny4zMjkgMzkuMTIxMUM2ODEuOTg5IDM5LjEyMTEgNjk0LjIwOSA1My44NzExIDY5NC4yMDkgNzkuNjkxMVY4Ni4zNzExSDY3MC4yMzlWNzguMDcxMUM2NzAuMjM5IDY2LjU1MTEgNjY1LjYyOSA2Mi4xNzExIDY1Ny41NTkgNjIuMTcxMUM2NDkuNDg5IDYyLjE3MTEgNjQ0Ljg3OSA2Ni41NTExIDY0NC44NzkgNzcuNjExMUM2NDQuODc5IDg5LjM3MTEgNjUwLjE3OSA5Ny44OTExIDY2Ni43NzkgMTEyLjQyMUM2ODcuOTg5IDEzMS4wOTEgNjk0LjY2OSAxNDQuMDAxIDY5NC42NjkgMTY0LjA1MUM2OTQuNjY5IDE5MC4zMzEgNjgxLjI5OSAyMDUuMDgxIDY1Ni40MDkgMjA1LjA4MUM2MzEuNTE5IDIwNS4wODEgNjE5LjA2OSAxOTAuMzMxIDYxOS4wNjkgMTY0LjUxMVYxNjQuNTIxWiIgZmlsbD0iIzFGMkE1QSIvPgo8cGF0aCBkPSJNMzg5LjQ4OSA5My42NzAzQzM4Ni4xMDkgMTAyLjE3IDM3OS45ODkgMTEwLjAxIDM3Mi4xNDkgMTE1LjFDMzczLjg3OSAxMTIuNzMgMzc1LjQ5OSAxMTAuMjkgMzc2Ljk2OSAxMDcuNzVDMzg1LjQ0OSA5My4wNzAzIDM4NS43MzkgNzYuMzUwMyAzODEuMzg5IDYwLjM2MDNDMzgwLjc3OSA1OC40OTAzIDM4MC4xMDkgNTYuNjQwMyAzNzkuMzY5IDU0LjgyMDNDMzgzLjAyOSA1OS41NjAzIDM4Ni42OTkgNjQuMzYwMyAzOTAuMjQ5IDY5LjI1MDNDMzkyLjAzOSA3Ny4zNTAzIDM5Mi41OTkgODUuODUwMyAzODkuNDk5IDkzLjY3MDNIMzg5LjQ4OVoiIGZpbGw9IiM5RUM1NDEiLz4KPHBhdGggZD0iTTM2Mi42NjkgNjEuNTIwNUMzNjEuMzU5IDY0LjQ3MDUgMzU5LjgzOSA2Ny4yNjA1IDM1OC4xNzkgNjkuOTEwNUMzNjEuMzE5IDU2LjI0MDUgMzYwLjI1OSA0MS40NjA1IDM1NS44NTkgMjguMDIwNUMzNTMuNDQ5IDIwLjY2MDUgMzUwLjE0OSAxMy42NTA1IDM0Ni4xODkgNi45ODA0N0MzNDcuNzI5IDguMjcwNDcgMzQ5LjM1OSA5Ljc3MDQ3IDM0OS42MTkgMTAuMDMwNUMzNjEuNTQ5IDIxLjk2MDUgMzcxLjAwOSA0Mi43NTA1IDM2Mi42NzkgNjEuNTEwNUwzNjIuNjY5IDYxLjUyMDVaIiBmaWxsPSIjOUVDNTQxIi8+CjxwYXRoIGQ9Ik0zODAuMTc5IDE3Ny41NzFDMzgwLjE3OSAxODUuMzkxIDM3Ni4zODkgMTkyLjg2MSAzNjkuNzg5IDE5Ny4wNTFDMzY4LjIzOSAxOTguMDMxIDM2Ni42MDkgMTk4LjgwMSAzNjQuOTU5IDE5OS4yNjFDMzM4LjM2OSAyMDYuNjUxIDMxMS4yMDkgMTgzLjQ0MSAzMDYuODg5IDE1OC4wMDFDMjk5LjIyOSAxMTIuOTAxIDMzOC45ODkgMTAwLjM3MSAzNTguMTc5IDY5LjkxMDhDMzYxLjMxOSA1Ni4yNDA4IDM2MC4yNTkgNDEuNDYwOCAzNTUuODU5IDI4LjAyMDhDMzUzLjQ0OSAyMC42NjA4IDM1MC4xNDkgMTMuNjUwOCAzNDYuMTg5IDYuOTgwNzhDMzQ1Ljg5OSA2Ljc0MDc4IDM0NS42MTkgNi41MTA3OCAzNDUuMzU5IDYuMzAwNzhDMzQ1LjAzOSAxMy40NjA4IDM0My41NzkgMjAuNzIwOCAzNDEuNjA5IDI3LjYwMDhDMzM5LjUyOSAzNC44NDA4IDMzNi40MjkgNDEuMjMwOCAzMzIuNTA5IDQ3LjI4MDhDMzEyLjgzOSA4MC42MjA4IDI4MC45MDkgOTkuNzQwOCAyODQuMjk5IDE0NS4zOTFDMjg3LjYzOSAxOTAuNDUxIDMzNC41MDkgMjE3LjcwMSAzNzcuMzE5IDE5OS4yNjFDMzc5LjEzOSAxOTguNDgxIDM3OS45NTkgMTk4LjA2MSAzODEuNjc5IDE5Ny4xNTFDNDAzLjQyOSAxODUuNTUxIDQxNi4wMDkgMTYzLjQ5MSA0MTcuMjE5IDEzOS42NDFDNDE3LjM4OSAxMzYuMzcxIDQxNy4zMzkgMTMzLjA4MSA0MTcuMDc5IDEyOS44MjFDNDE2Ljg5OSAxMjcuNTUxIDQxNi42MTkgMTI1LjI5MSA0MTYuMjI5IDEyMy4wNTFDNDEyLjg1OSAxMDMuMzkxIDQwMi4yNzkgODUuODMwOCAzOTAuMjM5IDY5LjI1MDhDMzkyLjAyOSA3Ny4zNTA4IDM5Mi41ODkgODUuODUwOCAzODkuNDg5IDkzLjY3MDhDMzg2LjEwOSAxMDIuMTcxIDM3OS45ODkgMTEwLjAxMSAzNzIuMTQ5IDExNS4xMDFDMzcxLjI0OSAxMTYuMzQxIDM3MC4zMTkgMTE3LjU2MSAzNjkuMzc5IDExOC43NjFDMzY2LjgzOSAxMjEuOTgxIDM2My43OTkgMTI0LjkyMSAzNjEuNzQ5IDEyOC40NzFDMzU4LjQzOSAxMzQuMjAxIDM1OC41NzkgMTQxLjQ3MSAzNjIuNTQ5IDE0Ni44NjFDMzY3LjA0OSAxNTIuOTgxIDM3My40ODkgMTU0LjAwMSAzODAuNzA5IDE1NC4yMDFDMzcxLjE0OSAxNzEuODcxIDM0NC44MjkgMTY5Ljc1MSAzNDEuODk5IDE0OC43NDFDMzM5Ljg5OSAxMzQuNDIxIDM1MC4yMjkgMTIzLjM5MSAzNTcuOTg5IDExMi40MjFDMzU5LjU3OSAxMTAuMTcxIDM2MS4xNjkgMTA3LjkzMSAzNjIuNzY5IDEwNS42OTFDMzY2LjE0OSAxMDEuMDAxIDM2Ni42MDkgOTYuNzMwOCAzNjguMDA5IDkwLjc0MDhDMzY0LjM5OSA5Ny42MzA4IDM1NC43MDkgMTA1LjAyMSAzNTQuNzA5IDEwNS4wMjFDMzQyLjcyOSAxMTUuNDYxIDMzMC4wMjkgMTI1LjE5MSAzMjYuMDc5IDE0MS41MTFDMzIxLjI1OSAxNjEuNDExIDMzMS40ODkgMTg2LjUwMSAzNTIuODA5IDE4OS44NjFDMzU4LjEyOSAxOTAuNzAxIDM2My41NjkgMTg5LjkyMSAzNjguNTk5IDE4OC4wMDFDMzc0LjA2OSAxODUuOTExIDM3OC4xOTkgMTgyLjY3MSAzODAuMTg5IDE3Ny41NjFMMzgwLjE3OSAxNzcuNTcxWiIgZmlsbD0iIzRGN0ZCMyIvPgo8L2c+CjxkZWZzPgo8Y2xpcFBhdGggaWQ9ImNsaXAwXzgwMDJfNTAwMyI+CjxyZWN0IHdpZHRoPSI3MDEiIGhlaWdodD0iMjExIiBmaWxsPSJ3aGl0ZSIvPgo8L2NsaXBQYXRoPgo8L2RlZnM+Cjwvc3ZnPgo="

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Montserrat:wght@400;600;700&display=swap');
*{box-sizing:border-box;margin:0;padding:0}
body{background:#FCFCFD;font-family:Gotham,Montserrat,Arial,sans-serif;color:#1F2A5A;width:760px}
#card{width:760px;padding:28px 30px 26px;background:#FCFCFD}
.top{display:flex;justify-content:space-between;align-items:center;border-bottom:4px solid #9EC541;padding-bottom:14px}
.top img{height:46px}
.tt{text-align:right}
.tt h1{font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:40px;line-height:1;letter-spacing:.5px}
.tt p{font-size:15px;font-weight:600;color:#4F7FB3;margin-top:4px}
h2{font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:27px;letter-spacing:.4px;margin:22px 0 10px}
.kp{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.k{background:#1F2A5A;color:#fff;border-radius:12px;padding:12px 14px}
.k.l{background:#EEF2F8;color:#1F2A5A}
.k b{display:block;font-family:'Bebas Neue',Impact,sans-serif;font-weight:400;font-size:34px;line-height:1.05}
.k span{font-size:12.5px;font-weight:600;opacity:.85}
.sub{font-size:13.5px;margin-top:8px;color:#44507A}
table{width:100%;border-collapse:collapse;font-size:14.5px;margin-top:6px}
th{background:#1F2A5A;color:#fff;font-weight:600;text-align:right;padding:8px 10px;font-size:13px}
th:first-child,td:first-child{text-align:left}
td{padding:7px 10px;text-align:right;border-bottom:1px solid #E3E7EF}
tr:nth-child(even) td{background:#F4F6FA}
td.p{font-weight:700;color:#B83D51}
tr.t td{background:#9EC541!important;color:#1F2A5A;font-weight:700;border:0}
.ok{background:#EEF6DF;border-left:6px solid #9EC541;padding:14px 16px;border-radius:8px;font-weight:600}
.al{background:#FBEEF0;border-left:6px solid #B83D51;padding:10px 14px;border-radius:8px;font-size:14px;margin-bottom:8px}
.pj{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.bar{position:relative;height:22px;background:#E3E7EF;border-radius:11px;margin:12px 0 4px;overflow:visible}
.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:11px}
.bar u{position:absolute;top:-5px;bottom:-5px;width:3px;background:#1F2A5A;text-decoration:none}
.leg{font-size:12.5px;color:#44507A;display:flex;justify-content:space-between}
.k.g{background:#9EC541;color:#1F2A5A}.k.r{background:#B83D51;color:#fff}
td.g{font-weight:700;color:#5E8A12}
.ft{margin-top:16px;font-size:11.5px;color:#8A93AE;text-align:right}
"""


def e(t):
    return _h.escape(str(t))


def pagina(corpo):
    return "<!doctype html><html><head><meta charset='utf-8'><style>%s</style></head><body><div id='card'>%s</div></body></html>" % (CSS, corpo)


def topo(titulo, sub):
    return "<div class='top'><img src='%s'><div class='tt'><h1>%s</h1><p>%s</p></div></div>" % (LOGO, e(titulo), e(sub))


def kpis(t, escuro=True):
    c = "k" if escuro else "k l"
    if not t["kg"]:
        return "<div class='sub'>Sem venda.</div>"
    return ("<div class='kp'>"
            "<div class='%s'><b>%s</b><span>kg</span></div>"
            "<div class='%s'><b>R$ %s</b><span>faturado</span></div>"
            "<div class='%s'><b>R$ %s</b><span>preço médio / kg</span></div></div>"
            "<div class='sub'>%d notas · %d clientes</div>") % (
        c, brl(t["kg"], 0), c, brl(t["valor"], 0), c, brl(t["valor"] / t["kg"]), t["notas"], t["clientes"])


def tabela_baixos(p, nomes, limite):
    lim = brl(limite)
    if not p["baixos"]:
        return "<div class='ok'>Nenhum cliente abasteceu abaixo de R$ %s/kg. ✅</div>" % lim
    itens = sorted(p["baixos"].items(), key=lambda kv: kv[1]["valor"] / kv[1]["kg"])
    rep = [nome_curto(nomes.get(c, c), 44) for c, _ in itens]
    linhas, tkg, tval = [], 0.0, 0.0
    for cli, b in itens:
        nm = nome_curto(nomes.get(cli, cli), 44)
        if rep.count(nm) > 1:
            nm += " (cód. %s)" % cli
        if b["notas"] > 1:
            nm += " · %d notas" % b["notas"]
        linhas.append("<tr><td>%s</td><td>%s</td><td class='p'>%s</td><td>%s</td></tr>" % (e(nm), brl(b["kg"]), brl(b["valor"] / b["kg"]), brl(b["valor"])))
        tkg += b["kg"]
        tval += b["valor"]
    cab = "<div class='al'><b>%d de %d clientes</b> que abasteceram ficaram abaixo de R$ %s/kg.</div>" % (len(p["baixos"]), len(p["clientes"]), lim)
    tot = "<tr class='t'><td>Total</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (brl(tkg), brl(tval / tkg), brl(tval))
    return cab + "<table><tr><th>Cliente</th><th>kg</th><th>R$/kg</th><th>Valor R$</th></tr>%s%s</table>" % ("".join(linhas), tot)


def pct(v):
    return brl(v * 100, 0) + "%"


def bateu(t):
    return round(t * 100) >= 100  # mesmo arredondamento do número mostrado


def bloco_projetado(tm, pj, ritmo):
    """Projetado (carteira) x realizado no mês até o D-1. ritmo = (peso dos dias de venda até D-1, peso do mês)."""
    if not pj or not pj.get("kg"):
        return ""
    feito, total = ritmo
    esp = feito / total if total else 0
    ating = tm["kg"] / pj["kg"]
    tend = ating / esp if esp else 0  # mesmo ritmo até o fim do mês
    cor = "g" if bateu(tend) else "r"
    cor_bar = "#9EC541" if bateu(tend) else "#B83D51"
    falta = max(pj["kg"] - tm["kg"], 0)
    dias_rest = total - feito
    por_dia = falta / dias_rest if dias_rest > 0 else 0
    rs = ""
    if pj.get("valor"):
        rs = "<div class='sub'>Em R$: realizado R$ %s de R$ %s projetado (%s).</div>" % (
            brl(tm["valor"], 0), brl(pj["valor"], 0), pct(tm["valor"] / pj["valor"]))
    return ("<h2>Projetado x Realizado (mês)</h2><div class='pj'>"
            "<div class='k l'><b>%s</b><span>kg projetado</span></div>"
            "<div class='k l'><b>%s</b><span>kg realizado</span></div>"
            "<div class='k'><b>%s</b><span>atingido</span></div>"
            "<div class='k %s'><b>%s</b><span>tendência no fim do mês</span></div></div>"
            "<div class='bar'><i style='width:%.1f%%;background:%s'></i><u style='left:%.1f%%'></u></div>"
            "<div class='leg'><span>Atingido: %s</span><span>Esperado até hoje: %s</span></div>"
            "<div class='sub'>No ritmo atual fecha o mês com %s kg. %s</div>%s") % (
        brl(pj["kg"], 0), brl(tm["kg"], 0), pct(ating), cor, pct(tend),
        min(ating, 1) * 100, cor_bar, min(esp, 1) * 100, pct(ating), pct(esp),
        brl(tend * pj["kg"], 0),
        ("Faltam %s kg: %s kg por dia útil." % (brl(falta, 0), brl(por_dia, 0))) if falta and por_dia else "Projetado do mês já atingido. ✅",
        rs)


def tabela_projetado(d1, proj, ritmo):
    feito, total = ritmo
    esp = feito / total if total else 0
    lin, tp, tr = [], 0.0, 0.0
    for c, (td, tm) in d1.items():
        pj = proj.get(c)
        if not pj or not pj.get("kg"):
            continue
        a = tm["kg"] / pj["kg"]
        t = a / esp if esp else 0
        tp += pj["kg"]
        tr += tm["kg"]
        lin.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class='%s'>%s</td></tr>" % (
            e(c.title()), brl(pj["kg"], 0), brl(tm["kg"], 0), pct(a), "g" if bateu(t) else "p", pct(t)))
    if not lin:
        return ""
    a = tr / tp
    lin.append("<tr class='t'><td>Total</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        brl(tp, 0), brl(tr, 0), pct(a), pct(a / esp if esp else 0)))
    return ("<h2>Projetado x Realizado (mês)</h2>"
            "<div class='sub' style='margin:0 0 6px'>Esperado até hoje pelo calendário de vendas: %s do mês.</div>"
            "<table><tr><th>Consultor</th><th>kg projetado</th><th>kg realizado</th><th>Atingido</th><th>Tendência</th></tr>%s</table>") % (
        pct(esp), "".join(lin))


def html_consultor(cons, td, tm, p, nomes, dia_br, periodo, limite, pj=None, ritmo=(0, 0)):
    corpo = (topo("Venda D-1 · %s" % cons.title(), dia_br)
             + "<h2>Dia %s</h2>" % e(dia_br[:5]) + kpis(td)
             + "<h2>Mês (%s)</h2>" % e(periodo) + kpis(tm, False)
             + bloco_projetado(tm, pj, ritmo)
             + "<h2>Clientes abaixo de R$ %s/kg</h2>" % brl(limite) + tabela_baixos(p, nomes, limite)
             + "<div class='ft'>Gerado automaticamente pelo robô da venda diária</div>")
    return pagina(corpo)


def html_gestor(d1, tot_d, tot_m, por_cons, dia_br, periodo, limite, ordem, proj=None, ritmo=(0, 0)):
    lin = []
    for c, (td, tm) in d1.items():
        p = por_cons.get(c) or {"clientes": set(), "baixos": {}}
        kgb = sum(b["kg"] for b in p["baixos"].values())
        lin.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class='p'>%d de %d</td><td>%s</td></tr>" % (
            e(c.title()), brl(td["kg"], 0), brl(td["valor"] / td["kg"]) if td["kg"] else "-",
            brl(tm["kg"], 0), brl(tm["valor"] / tm["kg"]) if tm["kg"] else "-",
            len(p["baixos"]), len(p["clientes"]), brl(kgb, 0)))
    tb = sum(len(p["baixos"]) for p in por_cons.values())
    tc = sum(len(p["clientes"]) for p in por_cons.values())
    tkb = sum(b["kg"] for p in por_cons.values() for b in p["baixos"].values())
    lin.append("<tr class='t'><td>Total</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%d de %d</td><td>%s</td></tr>" % (
        brl(tot_d["kg"], 0), brl(tot_d["valor"] / tot_d["kg"]) if tot_d["kg"] else "-",
        brl(tot_m["kg"], 0), brl(tot_m["valor"] / tot_m["kg"]) if tot_m["kg"] else "-", tb, tc, brl(tkb, 0)))
    corpo = (topo("Venda D-1 · Equipe", dia_br)
             + "<h2>Dia %s</h2>" % e(dia_br[:5]) + kpis(tot_d)
             + "<h2>Mês (%s)</h2>" % e(periodo) + kpis(tot_m, False)
             + tabela_projetado(d1, proj or {}, ritmo)
             + "<h2>Por consultor</h2><table><tr><th>Consultor</th><th>kg dia</th><th>R$/kg dia</th><th>kg mês</th><th>R$/kg mês</th><th>&lt; R$ %s</th><th>kg &lt; R$ %s</th></tr>%s</table>" % (brl(limite), brl(limite), "".join(lin))
             + "<div class='ft'>Gerado automaticamente pelo robô da venda diária</div>")
    return pagina(corpo)


def fotografar(ctx, html, arquivo):
    """Abre o HTML numa aba e salva o PNG do cartão."""
    pg = ctx.new_page()
    try:
        pg.set_viewport_size({"width": 760, "height": 900})
        try:
            pg.set_content(html, wait_until="load", timeout=15000)
        except Exception:
            pass  # sem internet as fontes não carregam; segue com a fonte reserva
        try:
            pg.evaluate("document.fonts.ready")
        except Exception:
            pass
        pg.locator("#card").screenshot(path=arquivo, scale="device")
    finally:
        pg.close()
    return arquivo
