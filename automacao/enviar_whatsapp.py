# -*- coding: utf-8 -*-
"""
Envia o relatório diário (venda D-1 + clientes abaixo de R$ 8) pelo WhatsApp Web deste computador.

Cada consultor recebe SÓ a mensagem dele, no grupo dele (config_robo.json > whatsapp > grupos).
Antes de digitar, o robô confere se o grupo aberto tem exatamente o nome configurado
(ignorando emojis, acentos e maiúsculas). Se não bater, não envia e registra o erro.
O mesmo D-1 nunca é enviado duas vezes para o mesmo grupo (estado_whatsapp.json).

Uso:
  python enviar_whatsapp.py --login            abre o WhatsApp Web para ler o QR Code (só na 1ª vez)
  python enviar_whatsapp.py --simular          mostra quem receberia o quê, sem abrir o WhatsApp
  python enviar_whatsapp.py --teste "Nome"     manda TODAS as mensagens para um chat de teste
  python enviar_whatsapp.py                    envia o D-1 que ainda não foi enviado (uso do agendador)
  python enviar_whatsapp.py --forcar           reenvia mesmo se já foi enviado
  python enviar_whatsapp.py --so PEDRA         envia só para um consultor
  python enviar_whatsapp.py --data 2026-12-02  usa um dia específico
"""
import datetime as dt
import json
import os
import re
import sys
import time

from importar_venda_diaria import PASTA, log, sem_ac
from relatorio_diario import CONS_ORDEM, gerar, ler_config

# O login do WhatsApp fica fora da pasta do robô, que pode estar sincronizada com o SharePoint.
PERFIL = os.path.join(os.environ.get("LOCALAPPDATA") or PASTA, "GLP-robo", "whatsapp_perfil")
ESTADO = os.path.join(PASTA, "estado_whatsapp.json")
# O envio automático (tarefa agendada) só acontece se este arquivo existir: ativar_whatsapp.bat cria, desativar_whatsapp.bat apaga.
ATIVO = os.path.join(PASTA, "WHATSAPP_ATIVO.txt")
URL = os.environ.get("GLP_WA_URL", "https://web.whatsapp.com/")  # a variável só é usada em teste

GRUPOS_PADRAO = {c: "COMERCIAL " + c for c in CONS_ORDEM}


def norm(t):
    """'COMERCIAL PEDRA🤝 ' -> 'COMERCIAL PEDRA' (sem emoji, acento, pontuação)."""
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", sem_ac(t))).strip()


def ler_estado():
    try:
        with open(ESTADO, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def gravar_estado(e):
    with open(ESTADO, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=1)


def destinos(wcfg):
    """{chave da mensagem: nome do grupo}. Confere que nenhum grupo se repete."""
    g = dict(GRUPOS_PADRAO)
    g.update({k.upper(): v for k, v in (wcfg.get("grupos") or {}).items()})
    if wcfg.get("gestores"):
        g["GESTORES"] = wcfg["gestores"]
    g = {k: v for k, v in g.items() if v}
    vistos = {}
    for k, v in g.items():
        n = norm(v)
        if not n:
            raise SystemExit("Nome de grupo vazio para %s no config_robo.json." % k)
        if n in vistos:
            raise SystemExit("O grupo '%s' está configurado para %s e %s. Cada um precisa de um grupo próprio." % (v, vistos[n], k))
        vistos[n] = k
    return g


# ---------------- WhatsApp Web ----------------
def abrir_navegador(pw, wcfg):
    opts = dict(user_data_dir=PERFIL, headless=bool(os.environ.get("GLP_WA_HEADLESS")), viewport={"width": 1280, "height": 860}, locale="pt-BR")
    canal = wcfg.get("navegador", "msedge")
    try:
        ctx = pw.chromium.launch_persistent_context(channel=canal or None, **opts)
    except Exception:
        if wcfg.get("executavel"):
            ctx = pw.chromium.launch_persistent_context(executable_path=wcfg["executavel"], **opts)
        else:
            ctx = pw.chromium.launch_persistent_context(channel="chrome", **opts)
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    return ctx, pg


def esperar_whatsapp(pg, segundos):
    """Devolve True quando a lista de conversas aparece; False se ficou no QR Code."""
    pg.goto(URL, wait_until="domcontentloaded")
    fim = time.time() + segundos
    while time.time() < fim:
        if pg.locator("#pane-side").count():
            time.sleep(3)  # deixa a lista terminar de carregar
            return True
        time.sleep(1)
    return False


def caixa_busca(pg):
    for sel in ('#side [contenteditable="true"]', '#side input[type="text"]', '[aria-label*="Pesquisar"][contenteditable="true"]',
                '[aria-label*="Search"][contenteditable="true"]', 'input[aria-label*="Pesquisar"]', 'input[aria-label*="Search"]'):
        loc = pg.locator(sel)
        if loc.count():
            return loc.first
    raise RuntimeError("Não achei a caixa de pesquisa do WhatsApp Web.")


# Textos do cabeçalho da conversa aberta. Em grupo, o nome fica num span sem "title"
# e a lista de participantes num span com "title"; por isso lemos todos.
JS_CABECALHO = """() => {
  const h = document.querySelector('#main header');
  if (!h) return [];
  const out = [];
  h.querySelectorAll('span[title], span[dir="auto"], div[title]').forEach(e => {
    const t = (e.getAttribute('title') || e.innerText || '').trim();
    if (t && !out.includes(t)) out.push(t);
  });
  return out;
}"""

JS_MARCAR = """(alvo) => {
  const n = t => (t || '').normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toUpperCase()
                  .replace(/[^A-Z0-9 ]/g, ' ').replace(/\\s+/g, ' ').trim();
  document.querySelectorAll('[data-glp]').forEach(e => e.removeAttribute('data-glp'));
  const els = Array.from(document.querySelectorAll('#pane-side span[title], #pane-side span[dir="auto"], #pane-side div[title]'));
  const vistos = [];
  for (const e of els) {
    const nome = e.getAttribute('title') || e.innerText || '';
    if (n(nome) === alvo) { e.setAttribute('data-glp', '1'); return {ok: true, nome: nome}; }
    if (nome && vistos.length < 12 && !vistos.includes(nome)) vistos.push(nome);
  }
  return {ok: false, vistos: vistos};
}"""


def textos_cabecalho(pg):
    # lê tudo de uma vez no navegador: o WhatsApp redesenha a tela o tempo todo
    try:
        return pg.evaluate(JS_CABECALHO) or []
    except Exception:
        return []


def conversa_e(pg, alvo):
    """True se o nome da conversa aberta é exatamente o alvo (já normalizado)."""
    return any(norm(t) == alvo for t in textos_cabecalho(pg))


def titulo_aberto(pg):
    return " | ".join(textos_cabecalho(pg)[:2])


def abrir_chat(pg, nome):
    alvo = norm(nome)
    fechar_dialogos(pg)
    busca = caixa_busca(pg)
    busca.focus()
    pg.keyboard.press("Control+A")
    pg.keyboard.press("Backspace")
    pg.keyboard.insert_text(nome)
    time.sleep(1.5)
    r = {}
    for _ in range(24):
        try:
            r = pg.evaluate(JS_MARCAR, alvo) or {}
        except Exception:
            r = {}
        if r.get("ok"):
            try:
                pg.locator('#pane-side [data-glp="1"]').first.click(timeout=5000)
            except Exception:
                time.sleep(0.5)
                continue  # a lista mudou no meio do clique: tenta de novo
            for _ in range(20):
                time.sleep(0.5)
                if conversa_e(pg, alvo):
                    return
            raise RuntimeError("Abri uma conversa chamada '%s', não '%s'. Nada foi enviado." % (titulo_aberto(pg), nome))
        time.sleep(0.5)
    log("Nomes que apareceram na pesquisa: %s" % (", ".join(r.get("vistos") or []) or "(nenhum)"))
    raise RuntimeError("Não achei o grupo '%s' na pesquisa." % nome)


def enviar_texto(pg, nome, texto):
    alvo = norm(nome)
    caixa = pg.locator('#main footer [contenteditable="true"]').last
    focar_caixa(pg, nome)
    pg.keyboard.press("Control+A")
    pg.keyboard.press("Backspace")
    linhas = texto.split("\n")
    for i, ln in enumerate(linhas):
        if ln:
            pg.keyboard.insert_text(ln)
        if i < len(linhas) - 1:
            pg.keyboard.press("Shift+Enter")
    if not caixa.inner_text().strip():
        raise RuntimeError("O texto não entrou na caixa de mensagem de '%s'. Nada foi enviado." % nome)
    # última conferência antes do Enter: o grupo aberto ainda é o certo?
    if not conversa_e(pg, alvo):
        pg.keyboard.press("Control+A")
        pg.keyboard.press("Backspace")
        raise RuntimeError("A conversa mudou antes do envio (está em '%s'). Nada foi enviado." % titulo_aberto(pg))
    pg.keyboard.press("Enter")
    for _ in range(20):
        time.sleep(0.5)
        if not caixa.inner_text().strip():
            time.sleep(2)  # dá tempo da mensagem sair
            return
    raise RuntimeError("A mensagem ficou presa na caixa de texto de '%s'." % nome)


JS_FOCAR = """() => {
  const box = document.querySelector('#main footer [contenteditable="true"]')
           || document.querySelector('[data-testid="conversation-compose-box-input"]');
  if (!box) return {ok: false};
  box.focus();
  const r = box.getBoundingClientRect();
  const topo = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  let capa = '';
  if (topo && !box.contains(topo)) {
    const c = topo.closest('[aria-label], [role="dialog"]') || topo;
    capa = (c.getAttribute('aria-label') || c.innerText || c.className || '').slice(0, 120);
  }
  return {ok: document.activeElement === box || box.contains(document.activeElement), capa: capa};
}"""


def focar_caixa(pg, nome):
    """Põe o cursor na caixa de mensagem sem clicar (às vezes uma camada da tela fica por cima)."""
    r = {}
    for _ in range(10):
        try:
            r = pg.evaluate(JS_FOCAR) or {}
        except Exception:
            r = {}
        if r.get("ok"):
            if r.get("capa"):
                log("Aviso: há uma camada sobre a caixa de mensagem (%s); usei o foco direto." % r["capa"].replace("\n", " "))
            return
        time.sleep(0.5)
    raise RuntimeError("Não consegui pôr o cursor na caixa de mensagem de '%s'. Nada foi enviado." % nome)


JS_COLAR = """async (b64) => {
  const bin = atob(b64); const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  const dt = new DataTransfer();
  dt.items.add(new File([arr], 'D-1.png', {type: 'image/png'}));
  const box = document.querySelector('#main footer [contenteditable="true"]')
           || document.querySelector('[data-testid="conversation-compose-box-input"]');
  if (!box) return false;
  box.focus();
  box.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
  return true;
}"""

JS_DIALOGOS = """() => Array.from(document.querySelectorAll('[role="dialog"], [aria-modal="true"]'))
  .filter(d => { const r = d.getBoundingClientRect(); return r.width > 0 && r.height > 0; })
  .map(d => ({texto: (d.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 160),
              img: !!d.querySelector('img'), edit: !!d.querySelector('[contenteditable="true"]')}))"""

JS_DESCARTAR = """() => {
  const nomes = ['DESCARTAR', 'DISCARD', 'OK', 'ENTENDI', 'FECHAR', 'CLOSE', 'AGORA NAO', 'NOT NOW', 'CONTINUAR', 'CONTINUE', 'MAIS TARDE', 'LATER'];
  const n = t => (t || '').normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toUpperCase().trim();
  for (const d of document.querySelectorAll('[role="dialog"], [aria-modal="true"]')) {
    for (const b of d.querySelectorAll('button, [role="button"]')) {
      if (nomes.includes(n(b.innerText)) || nomes.includes(n(b.getAttribute('aria-label')))) { b.click(); return n(b.innerText) || n(b.getAttribute('aria-label')); }
    }
  }
  return '';
}"""


SEL_LEGENDA = ('[contenteditable="true"][aria-placeholder*="legenda" i], [contenteditable="true"][aria-placeholder*="caption" i], '
               '[contenteditable="true"][aria-label*="legenda" i], [contenteditable="true"][aria-label*="caption" i]')


def focar_legenda(pg):
    try:
        return bool(pg.evaluate("(sel) => { const e = document.querySelector(sel); if (!e) return false; e.focus(); return true; }", SEL_LEGENDA))
    except Exception:
        return False


def dialogos(pg):
    try:
        return pg.evaluate(JS_DIALOGOS) or []
    except Exception:
        return []


def fechar_dialogos(pg):
    """Fecha avisos do WhatsApp que ficam por cima da tela (e prévias de imagem esquecidas)."""
    for _ in range(4):
        if previa_aberta(pg):  # prévia de imagem esquecida: descarta
            log("Aviso: havia uma prévia de imagem aberta; descartando.")
            focar_legenda(pg)
            pg.keyboard.press("Escape")
            time.sleep(1)
            try:
                pg.evaluate(JS_DESCARTAR)
            except Exception:
                pass
            time.sleep(1)
            continue
        ds = dialogos(pg)
        if not ds:
            return
        log("Aviso: janela aberta no WhatsApp (%s); fechando." % (ds[0]["texto"] or "sem texto"))
        try:
            if not pg.evaluate(JS_DESCARTAR):
                pg.keyboard.press("Escape")
        except Exception:
            pass
        time.sleep(1)


def print_erro(pg, chave):
    try:
        from relatorio_diario import SAIDA
        os.makedirs(SAIDA, exist_ok=True)
        arq = os.path.join(SAIDA, "erro_%s_%s.png" % (dt.datetime.now().strftime("%Y%m%d_%H%M%S"), chave))
        pg.screenshot(path=arq)
        log("Print da tela do erro: %s" % arq)
    except Exception:
        pass


SEL_ENVIAR = ('[data-icon="send"], [data-icon="wds-ic-send-filled"], [aria-label="Enviar"], [aria-label="Send"]')


def previa_aberta(pg):
    """A janela de pré-visualização da imagem tem o botão de enviar e a caixa do rodapé fica vazia."""
    try:
        if pg.locator(SEL_LEGENDA).count():
            return True
        if pg.evaluate("(sel) => Array.from(document.querySelectorAll(sel)).some(el => !el.closest('#main footer'))", SEL_ENVIAR):
            return True
    except Exception:
        pass
    return any(d.get("img") and d.get("edit") for d in dialogos(pg))


def copiar_imagem_windows(arquivo):
    """Plano B: põe a imagem na área de transferência do Windows."""
    import subprocess
    ps = ("Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing; "
          "[System.Windows.Forms.Clipboard]::SetImage([System.Drawing.Image]::FromFile('%s'))" % arquivo.replace("'", "''"))
    subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], check=True, timeout=30,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


SEL_ANEXO = ('[aria-label="Anexar"], [title="Anexar"], [aria-label="Attach"], [title="Attach"], '
             'span[data-icon="plus-rounded"], span[data-icon="plus"], span[data-icon="clip"], span[data-icon="attach-menu-plus"]')


def anexar_pelo_botao(pg, arquivo):
    try:
        if not pg.locator('input[type="file"][accept*="image"]').count():
            pg.locator("#main footer").locator(SEL_ANEXO).first.click(timeout=5000, force=True)
            time.sleep(1)
        inp = pg.locator('input[type="file"][accept*="image"]')
        if inp.count():
            inp.first.set_input_files(arquivo)
    except Exception as e:
        log("Aviso: anexo pelo botão falhou (%s)" % str(e).split("\n")[0])


def enviar_imagem(pg, nome, arquivo, legenda):
    import base64
    alvo = norm(nome)
    fechar_dialogos(pg)
    if not conversa_e(pg, alvo):
        raise RuntimeError("A conversa aberta não é '%s'. Nada foi enviado." % nome)
    with open(arquivo, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    focar_caixa(pg, nome)
    pg.evaluate(JS_COLAR, b64)
    for _ in range(20):
        time.sleep(0.5)
        if previa_aberta(pg):
            break
    else:
        if os.name == "nt":  # plano B: Ctrl+V de verdade
            copiar_imagem_windows(arquivo)
            focar_caixa(pg, nome)
            pg.keyboard.press("Control+V")
            for _ in range(20):
                time.sleep(0.5)
                if previa_aberta(pg):
                    break
        if not previa_aberta(pg):  # plano C: botão de anexo > Fotos e vídeos
            anexar_pelo_botao(pg, arquivo)
            for _ in range(20):
                time.sleep(0.5)
                if previa_aberta(pg):
                    break
        if not previa_aberta(pg):
            fechar_dialogos(pg)
            raise RuntimeError("Não consegui anexar a imagem em '%s'. Nada foi enviado." % nome)
    time.sleep(1)
    focar_legenda(pg)
    if legenda:
        pg.keyboard.type(legenda, delay=15)  # digitação de verdade: o WhatsApp ignora texto colado por fora
    # o cabeçalho pode ficar escondido pela pré-visualização; se aparecer, tem que ser o grupo certo
    ts = textos_cabecalho(pg)
    if ts and not any(norm(t) == alvo for t in ts):
        pg.keyboard.press("Escape")
        raise RuntimeError("A conversa mudou antes do envio (está em '%s'). Nada foi enviado." % " | ".join(ts[:2]))
    pg.keyboard.press("Enter")
    for _ in range(40):
        time.sleep(0.5)
        if not previa_aberta(pg):
            time.sleep(3)  # dá tempo do upload
            return
    raise RuntimeError("A imagem ficou parada na pré-visualização de '%s'." % nome)


# ---------------- fluxo ----------------
def main():
    args = sys.argv[1:]
    arg = lambda k: args[args.index(k) + 1] if k in args and args.index(k) + 1 < len(args) else None
    cfg = ler_config()
    wcfg = cfg.get("whatsapp") or {}
    from playwright.sync_api import sync_playwright

    if "--login" in args:
        with sync_playwright() as pw:
            ctx, pg = abrir_navegador(pw, wcfg)
            print("Leia o QR Code com o celular do número da empresa (WhatsApp > Aparelhos conectados > Conectar aparelho).")
            ok = esperar_whatsapp(pg, 300)
            log("WhatsApp conectado." if ok else "ERRO: o QR Code não foi lido em 5 minutos.")
            time.sleep(5)
            ctx.close()
        return

    agora = dt.datetime.now()
    automatico = not ({"--forcar", "--teste", "--simular", "--so", "--data", "--agora"} & set(args))
    ini, fim = (wcfg.get("janela") or [11, 18])[:2]
    if automatico and not os.path.exists(ATIVO):
        return  # envio automático desligado (aguardando liberação)
    if automatico and not (ini <= agora.hour < fim):
        return  # fora do horário de envio

    grupos = destinos(wcfg)
    teste = arg("--teste")
    if teste and norm(teste) in {norm(g) for g in grupos.values()}:
        raise SystemExit("O chat de teste '%s' é um grupo de consultor. No teste vão as imagens de TODOS os consultores; use um chat só seu." % teste)
    if "--teste" in args and not teste:
        raise SystemExit("Informe o nome do chat de teste.")
    so = (arg("--so") or "").upper()
    dia, msgs, htmls = gerar(cfg, arg("--data"))
    formato = (wcfg.get("formato") or "imagem").lower()
    estado = ler_estado()
    enviados = set((estado.get("enviados") or {}).get(dia, []))
    saud = wcfg.get("saudacao", "Bom dia a todos. Segue D-1")

    fila = []
    for chave, texto in msgs.items():
        if chave not in grupos or (so and chave != so):
            continue
        if not teste and chave in enviados and "--forcar" not in args:
            continue
        if formato == "imagem":
            corpo = saud or ""
        else:
            corpo = (saud + "\n\n" + texto) if saud else texto
        if teste:
            fila.append((chave, teste, ("[TESTE – iria para %s] %s" if formato == "imagem" else "[TESTE – iria para %s]\n\n%s") % (grupos[chave], corpo)))
        else:
            fila.append((chave, grupos[chave], corpo))

    pngs = {}
    if formato == "imagem" and fila:
        import relatorio_imagem as ri
        from relatorio_diario import SAIDA, navegador_headless
        with sync_playwright() as pw:
            b = pw.chromium.launch(**navegador_headless())
            c = b.new_context(device_scale_factor=2)
            for chave, _, _ in fila:
                pngs[chave] = ri.fotografar(c, htmls[chave], os.path.join(SAIDA, "%s_%s.png" % (dia, chave)))
            b.close()

    if "--simular" in args:
        for chave, grupo, corpo in fila:
            print("=" * 10, "%s -> %s" % (chave, grupo), "=" * 10)
            if chave in pngs:
                print("[imagem: %s]" % pngs[chave])
            print(corpo)
        print("\n%d mensagens seriam enviadas (D-1 %s)." % (len(fila), dia))
        return
    if not fila:
        return  # nada novo para enviar

    erros = 0
    with sync_playwright() as pw:
        ctx, pg = abrir_navegador(pw, wcfg)
        try:
            if not esperar_whatsapp(pg, 120):
                raise SystemExit("O WhatsApp Web está desconectado. Rode o login_whatsapp.bat e leia o QR Code.")
            for chave, grupo, corpo in fila:
                try:
                    abrir_chat(pg, grupo)
                    if chave in pngs:
                        enviar_imagem(pg, grupo, pngs[chave], corpo)
                    else:
                        enviar_texto(pg, grupo, corpo)
                    if not teste:
                        estado.setdefault("enviados", {}).setdefault(dia, [])
                        if chave not in estado["enviados"][dia]:
                            estado["enviados"][dia].append(chave)
                        gravar_estado(estado)
                    log("WhatsApp: D-1 %s enviado para %s (%s)" % (dia, grupo, chave))
                except Exception as e:
                    erros += 1
                    log("ERRO WhatsApp %s (%s): %s" % (chave, grupo, str(e).split("\n")[0]))
                    print_erro(pg, chave)
                    fechar_dialogos(pg)
        finally:
            ctx.close()
    # guarda só os últimos 60 dias no estado
    env = estado.get("enviados") or {}
    for d in sorted(env)[:-60]:
        env.pop(d, None)
    if not teste:
        gravar_estado(estado)
    if erros:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (None, 0):
            log("ERRO: %s" % e.code)
            sys.exit(1)
    except Exception as e:
        log("ERRO WhatsApp: %s" % e)
        sys.exit(1)
