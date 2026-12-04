# -*- coding: utf-8 -*-
"""
Projetado do mês por consultor, a partir das planilhas de Carteira (Carteira_AAAA-MM-DD_CONSULTOR.xlsx).

Cada carteira tem a aba "base" com uma linha por cliente e as colunas "Consumo projetado" (kg/mês)
e "Preco Tabela". O projetado do consultor é a soma dos clientes ativos:
  kg = soma(Consumo projetado)      R$ = soma(Consumo projetado x Preço tabela)

Uso:
  python projetado.py PASTA_DAS_CARTEIRAS   grava projetado.json (o robô lê esse arquivo)
No config_robo.json, "carteiras" pode apontar para a pasta: o robô relê sozinho quando chega carteira nova.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(PASTA, "projetado.json")
CONS = ["MAURO", "FRANK", "PEDRA", "FRANKLIN", "VINICIUS", "FABIO"]


def _num(v):
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v or "").replace(".", "").replace(",", "."))
    except ValueError:
        return 0.0


def ler_carteira(caminho):
    import openpyxl
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    ws = wb["base"] if "base" in wb.sheetnames else wb[wb.sheetnames[-1]]
    linhas = ws.iter_rows(values_only=True)
    cab = [str(c or "").strip().upper() for c in next(linhas)]
    def c(*nomes):
        for n in nomes:
            if n in cab:
                return cab.index(n)
        return -1
    ip, it, ist, icod = c("CONSUMO PROJETADO"), c("PRECO TABELA", "PREÇO TABELA"), c("STATUS"), c("CODIGO", "CÓDIGO")
    if ip < 0:
        raise SystemExit("A carteira %s não tem a coluna 'Consumo projetado'." % os.path.basename(caminho))
    kg = rs = 0.0
    n = 0
    for l in linhas:
        if not l or (icod >= 0 and not l[icod]):
            continue
        if ist >= 0 and str(l[ist] or "").strip().upper() == "INATIVO":
            continue
        k = _num(l[ip])
        if k <= 0:
            continue
        kg += k
        rs += k * (_num(l[it]) if it >= 0 else 0)
        n += 1
    return {"kg": round(kg, 2), "valor": round(rs, 2), "clientes": n}


def da_pasta(pasta):
    """Lê a carteira mais recente de cada consultor (pela data no nome do arquivo)."""
    ult = {}
    for f in glob.glob(os.path.join(pasta, "Carteira_*.xlsx")):
        m = re.search(r"Carteira_(\d{4}-\d{2}-\d{2})_([A-ZÁÉÍÓÚÇ]+)", os.path.basename(f), re.I)
        if not m or m.group(2).upper() not in CONS:
            continue
        cons, data = m.group(2).upper(), m.group(1)
        if cons not in ult or data > ult[cons][0]:
            ult[cons] = (data, f)
    out = {}
    for cons, (data, f) in ult.items():
        out[cons] = dict(ler_carteira(f), data=data)
    return out


def carregar(cfg):
    """{CONSULTOR: {kg, valor, clientes, data}} — da pasta de carteiras, se configurada, senão do projetado.json."""
    pasta = os.path.expandvars(os.path.expanduser((cfg.get("carteiras") or "").strip()))
    if pasta and os.path.isdir(pasta):
        d = da_pasta(pasta)
        if d:
            return d
    try:
        with open(ARQ, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


# ---------- ritmo do mês: dias de venda ----------
# Pelo histórico da venda diária, o sábado vende ~40% de um dia de semana; domingo não vende.
PESO_DIA = {0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 0.4, 6: 0.0}


def pesos_mes(dia_iso, feriados=()):
    """(peso dos dias do mês até o D-1, peso do mês inteiro)."""
    d = dt.date.fromisoformat(dia_iso)
    ini = d.replace(day=1)
    fim = (ini.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    fer = set(feriados or ())
    feito = total = 0.0
    x = ini
    while x < fim:
        p = 0.0 if x.isoformat() in fer else PESO_DIA[x.weekday()]
        total += p
        if x <= d:
            feito += p
        x += dt.timedelta(days=1)
    return feito, total


if __name__ == "__main__":
    pasta = sys.argv[1] if len(sys.argv) > 1 else PASTA
    d = da_pasta(pasta)
    if not d:
        raise SystemExit("Nenhuma Carteira_AAAA-MM-DD_CONSULTOR.xlsx em " + pasta)
    with open(ARQ, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    for k, v in sorted(d.items()):
        print("%-9s %s  %10.0f kg  R$ %12.2f  %d clientes" % (k, v["data"], v["kg"], v["valor"], v["clientes"]))
    print("Gravado em", ARQ)
