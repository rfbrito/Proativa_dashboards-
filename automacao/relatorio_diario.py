# -*- coding: utf-8 -*-
"""
Relatório diário (D-1): venda do dia anterior e do mês, mais os clientes que abasteceram
com preço abaixo do limite (padrão R$ 8,00/kg).

Lê a mesma planilha de venda diária do robô (config_robo.json, chave "arquivo") e monta,
para o último dia com venda (ou o dia pedido), uma mensagem por consultor com só os clientes
dele, e uma mensagem geral para os gestores.

Uso:
  python relatorio_diario.py                    gera as mensagens do último dia com venda
  python relatorio_diario.py --data 2026-12-02  gera as mensagens de um dia específico
  python relatorio_diario.py --limite 7.5       usa outro preço-limite

As mensagens ficam na pasta "relatorios" (um .txt por destinatário). O envio pelo WhatsApp
é feito por outro passo, depois de escolhido o canal.
"""
import datetime as dt
import json
import os
import sys

from importar_venda_diaria import CONFIG, PASTA, ler_planilha, log


def caminho(cfg, chave):
    v = (cfg.get(chave) or "").strip()
    arq = os.path.expandvars(os.path.expanduser(v)) if v else ""
    if not arq or not os.path.exists(arq):
        raise SystemExit("Não achei o arquivo de '%s' em: %s" % (chave, arq))
    return arq

SAIDA = os.path.join(PASTA, "relatorios")
CONS_ORDEM = ["FABIO", "FRANK", "FRANKLIN", "MAURO", "PEDRA", "VINICIUS"]


def brl(v, casas=2):
    s = ("{:,.%df}" % casas).format(v)
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def nome_curto(n, tam=40):
    n = " ".join((n or "").split()).title()
    for suf in (" Ltda Epp", " Ltda Me", " Ltda - Epp", " Ltda", " Eireli", " Epp", " Me", " S/A", " S.A."):
        if n.endswith(suf):
            n = n[: -len(suf)]
    return n if len(n) <= tam else n[: tam - 1].rstrip() + "…"


def soma(vs):
    kg = sum(v["kg"] for v in vs)
    val = sum(v["valor"] for v in vs)
    return {"kg": kg, "valor": val, "notas": len(vs), "clientes": len(set(v["cliente"] for v in vs))}


def linha_venda(t):
    if not t["kg"]:
        return "sem venda"
    return "%s kg · R$ %s · R$ %s/kg · %d notas · %d clientes" % (brl(t["kg"], 0), brl(t["valor"]), brl(t["valor"] / t["kg"]), t["notas"], t["clientes"])


def vendas_d1(pac, dia):
    """Totais do dia e do mês até o dia, por consultor."""
    mes = dia[:7]
    dia_v, mes_v = {}, {}
    for v in pac["vendas"]:
        if v["emissao"][:7] != mes or v["emissao"] > dia:
            continue
        cons = v["consultor"] or "SEM CONSULTOR"
        mes_v.setdefault(cons, []).append(v)
        if v["emissao"] == dia:
            dia_v.setdefault(cons, []).append(v)
    todos = sorted(set(dia_v) | set(mes_v), key=lambda c: (c not in CONS_ORDEM, CONS_ORDEM.index(c) if c in CONS_ORDEM else 0, c))
    return {c: (soma(dia_v.get(c, [])), soma(mes_v.get(c, []))) for c in todos}, soma(sum(dia_v.values(), [])), soma(sum(mes_v.values(), []))


def texto_d1_consultor(cons, d1, dia_br, periodo):
    td, tm = d1.get(cons, (soma([]), soma([])))
    return "*Venda D-1 – %s*\n*%s*\nDia: %s\nMês (%s): %s" % (dia_br, cons.title(), linha_venda(td), periodo, linha_venda(tm))


def texto_d1_gestor(d1, tot_d, tot_m, dia_br, periodo):
    out = ["*Venda D-1 – %s*" % dia_br, "*Resumo da equipe*", ""]
    for c, (td, tm) in d1.items():
        out.append("• *%s*\n   Dia: %s\n   Mês: %s" % (c.title(), linha_venda(td), linha_venda(tm)))
    out += ["", "*Total do dia:* " + linha_venda(tot_d), "*Total do mês (%s):* %s" % (periodo, linha_venda(tot_m))]
    return "\n".join(out)


def montar(pac, dia, limite):
    nomes = {c["codigo"]: c["nome"] or c["codigo"] for c in pac["clientes"]}
    do_dia = [v for v in pac["vendas"] if v["emissao"] == dia and v["kg"] > 0]
    por_cons = {}
    for v in do_dia:
        cons = v["consultor"] or "SEM CONSULTOR"
        p = por_cons.setdefault(cons, {"clientes": set(), "kg": 0.0, "baixos": {}})
        p["clientes"].add(v["cliente"])
        p["kg"] += v["kg"]
        if v["valor"] / v["kg"] < limite:
            b = p["baixos"].setdefault(v["cliente"], {"kg": 0.0, "valor": 0.0, "notas": 0})
            b["kg"] += v["kg"]
            b["valor"] += v["valor"]
            b["notas"] += 1
    return nomes, por_cons


def texto_consultor(cons, p, nomes, dia_br, limite):
    lim = brl(limite)
    cab = "*Preço abaixo de R$ %s – %s*\n*%s*\n" % (lim, dia_br, cons.title())
    if not p["baixos"]:
        return cab + "\nNenhum cliente abasteceu abaixo de R$ %s. ✅" % lim
    linhas = []
    tkg = tval = 0.0
    rep = [nome_curto(nomes.get(c, c)) for c in p["baixos"]]
    for cli, b in sorted(p["baixos"].items(), key=lambda kv: kv[1]["valor"] / kv[1]["kg"]):
        preco = b["valor"] / b["kg"]
        notas = " (%d notas)" % b["notas"] if b["notas"] > 1 else ""
        nm = nome_curto(nomes.get(cli, cli))
        if rep.count(nm) > 1:
            nm += " (cód. %s)" % cli
        linhas.append("• %s%s\n   %s kg · R$ %s/kg · R$ %s" % (nm, notas, brl(b["kg"]), brl(preco), brl(b["valor"])))
        tkg += b["kg"]
        tval += b["valor"]
    res = "%d de %d clientes que abasteceram · %s kg · média R$ %s/kg" % (len(p["baixos"]), len(p["clientes"]), brl(tkg, 0), brl(tval / tkg))
    return cab + res + "\n\n" + "\n".join(linhas)


def texto_gestor(por_cons, dia_br, limite):
    lim = brl(limite)
    out = ["*Preço abaixo de R$ %s – %s*" % (lim, dia_br), "*Resumo da equipe*", ""]
    tc = tt = 0
    tkg = tval = 0.0
    for cons in CONS_ORDEM + sorted(k for k in por_cons if k not in CONS_ORDEM):
        p = por_cons.get(cons)
        if not p:
            continue
        kg = sum(b["kg"] for b in p["baixos"].values())
        val = sum(b["valor"] for b in p["baixos"].values())
        media = " · R$ %s/kg" % brl(val / kg) if kg else ""
        out.append("• %s: %d de %d clientes · %s kg%s" % (cons.title(), len(p["baixos"]), len(p["clientes"]), brl(kg, 0), media))
        tc += len(p["baixos"])
        tt += len(p["clientes"])
        tkg += kg
        tval += val
    out.append("")
    out.append("*Total: %d de %d clientes · %s kg%s*" % (tc, tt, brl(tkg, 0), " · R$ %s/kg" % brl(tval / tkg) if tkg else ""))
    return "\n".join(out)


def gerar(cfg, dia=None, limite=None):
    """Monta as mensagens. Devolve (dia ISO, {consultor ou GESTORES: texto}, {consultor ou GESTORES: HTML da imagem})."""
    import relatorio_imagem as ri
    limite = float(limite or cfg.get("relatorio_limite") or 8)
    pac = ler_planilha(caminho(cfg, "arquivo"))
    if not dia:  # D-1: último dia com venda antes de hoje
        hoje = dt.date.today().isoformat()
        dias = sorted(set(v["emissao"] for v in pac["vendas"] if v["emissao"] < hoje))
        if not dias:
            raise SystemExit("A planilha não tem vendas antes de hoje.")
        dia = dias[-1]
    d = dt.date.fromisoformat(dia)
    dia_br = d.strftime("%d/%m/%Y")
    periodo = "01 a %s" % d.strftime("%d/%m")
    nomes, por_cons = montar(pac, dia, limite)
    d1, tot_d, tot_m = vendas_d1(pac, dia)
    os.makedirs(SAIDA, exist_ok=True)
    import projetado as pjm
    proj = pjm.carregar(cfg)
    ritmo = pjm.pesos_mes(dia, cfg.get("feriados") or [])
    msgs, htmls = {}, {}
    for cons in CONS_ORDEM:
        if cons not in d1:
            continue
        p = por_cons.get(cons) or {"clientes": set(), "kg": 0.0, "baixos": {}}
        msgs[cons] = texto_d1_consultor(cons, d1, dia_br, periodo) + "\n\n" + texto_consultor(cons, p, nomes, dia_br, limite)
        htmls[cons] = ri.html_consultor(cons, d1[cons][0], d1[cons][1], p, nomes, dia_br, periodo, limite, proj.get(cons), ritmo)
    htmls["GESTORES"] = ri.html_gestor(d1, tot_d, tot_m, por_cons, dia_br, periodo, limite, CONS_ORDEM, proj, ritmo)
    msgs["GESTORES"] = texto_d1_gestor(d1, tot_d, tot_m, dia_br, periodo) + "\n\n" + texto_gestor(por_cons, dia_br, limite) + "\n\n" + "\n\n".join(
        texto_consultor(c, por_cons[c], nomes, dia_br, limite) for c in CONS_ORDEM if c in por_cons and por_cons[c]["baixos"])
    for quem, txt in msgs.items():
        with open(os.path.join(SAIDA, "%s_%s.txt" % (dia, quem)), "w", encoding="utf-8") as f:
            f.write(txt)
    log("Relatório diário %s: %d mensagens em %s" % (dia_br, len(msgs), SAIDA))
    return dia, msgs, htmls


def ler_config():
    with open(CONFIG, encoding="utf-8-sig") as f:
        return json.load(f)


def main():
    args = sys.argv[1:]
    dia = args[args.index("--data") + 1] if "--data" in args else None
    lim = args[args.index("--limite") + 1].replace(",", ".") if "--limite" in args else None
    dia, msgs, htmls = gerar(ler_config(), dia, lim)
    if "--imagens" in args:  # salva os PNG em relatorios/ para conferir
        from playwright.sync_api import sync_playwright
        import relatorio_imagem as ri
        with sync_playwright() as pw:
            b = pw.chromium.launch(**navegador_headless())
            ctx = b.new_context(device_scale_factor=2)
            for quem, h in htmls.items():
                print(ri.fotografar(ctx, h, os.path.join(SAIDA, "%s_%s.png" % (dia, quem))))
            b.close()
    return msgs


def navegador_headless():
    """Edge no Windows; em outro lugar, o Chromium do Playwright (ou GLP_CHROMIUM)."""
    if os.environ.get("GLP_CHROMIUM"):
        return {"executable_path": os.environ["GLP_CHROMIUM"]}
    return {"channel": "msedge"} if os.name == "nt" else {}


if __name__ == "__main__":
    for quem, txt in (main() or {}).items():
        print("=" * 20, quem, "=" * 20)
        print(txt)
