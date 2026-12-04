# Robô da venda diária e do Planner

Leva a planilha **VENDA_POR_VENDEDOR_DIARIO.xlsx** (e, se você quiser, a exportação do Planner **Gestão de Contratos**) do SharePoint para o Supabase do Painel do Consultor, sem ninguém precisar importar no painel.
Ele roda num computador da empresa, de hora em hora, e só importa quando a planilha mudou.
Faz exatamente o que "Importar planilhas" faz no painel: troca as vendas do período do arquivo, cria clientes novos e preenche nomes que faltam. No Planner, troca todos os contratos pelos da planilha.

## Antes de começar

1. **Usuário do robô.** No painel, toque em **Criar conta** e cadastre um e-mail que vocês controlem (ex.: `robo.painel@...`). Confirme o e-mail. Depois, no menu **Usuários**, libere esse usuário como **Gestor**. O robô entra com ele, nunca com a chave secreta do Supabase.
2. **Pasta sincronizada.** No SharePoint, abra a pasta da planilha e clique em **Sincronizar**. No Explorador de Arquivos, clique com o botão direito na planilha e escolha **Sempre manter neste dispositivo**.
3. **Python.** Instale o Python 3 em https://www.python.org/downloads/ e marque **Add python.exe to PATH** na primeira tela.

## Instalação

1. Copie esta pasta `automacao` para um caminho curto, por exemplo `C:\GLP\robo`.
2. Dê dois cliques em **instalar.bat**.
3. O Bloco de Notas abre o `config_robo.json`. Preencha:
   - `email` e `senha`: do usuário robô.
   - `arquivo`: o caminho da planilha de venda diária. Para pegar, segure **Shift**, clique com o botão direito na planilha e escolha **Copiar como caminho**. Cole e troque cada `\` por `/` e tire as aspas extras.
   - `planner` (opcional): o caminho da planilha exportada do Planner, do mesmo jeito. Se não for usar, deixe `"planner": ""`.
4. Salve e feche. O instalador testa a leitura da planilha e cria a tarefa agendada **GLP - Venda diaria**.
5. Para importar na hora, dê dois cliques em **rodar_agora.bat**.

## Planner

Há dois jeitos:
- **Automático (recomendado):** um fluxo gratuito do Power Automate grava o arquivo `planner_contratos.json` todo dia na pasta do SharePoint. O passo a passo está em **FLUXO-PLANNER.md**. No `config_robo.json`, preencha `planner_json` com o caminho desse arquivo.
- **Manual:** no Planner, abra o plano **Gestão de Contratos** > **...** > **Exportar plano para o Excel** e salve o arquivo sempre com o mesmo nome, na pasta sincronizada, substituindo o anterior. Preencha `planner` com esse caminho.

## No dia a dia

- O computador precisa estar ligado e com o usuário logado (o OneDrive só sincroniza assim).
- O histórico fica em `importacao.log`, na mesma pasta. Cada importação aparece como `OK: ... notas de ... a ...`.
- Se der erro (sem internet, senha trocada), a próxima hora tenta de novo.
- Para parar o robô, rode **desinstalar.bat**.

O `config_robo.json` guarda a senha do usuário robô: deixe a pasta só para quem usa esse computador e não envie esse arquivo para ninguém.

## Relatório D-1 no WhatsApp

Todo dia o robô manda, no grupo **COMERCIAL** de cada consultor, uma **imagem** com a venda D-1 (dia e mês até o D-1) e os clientes que abasteceram abaixo de **R$ 8,00/kg**, com a legenda "Bom dia a todos. Segue D-1". Cada consultor recebe só os dados dele. As imagens também ficam salvas na pasta `relatorios`. Para mandar em texto em vez de imagem, use `"formato": "texto"`.

**Segurança contra troca de consultor:** antes de digitar e de novo antes de apertar Enter, o robô confere se o grupo aberto tem exatamente o nome configurado (ignora emoji e maiúsculas, então "COMERCIAL FRANK" nunca casa com "COMERCIAL FRANKLIN"). Se não bater, não envia e registra o erro no `importacao.log`. Cada D-1 vai uma vez só para cada grupo (`estado_whatsapp.json`).

### Instalação (no mesmo PC do robô)
1. Copie os arquivos novos para a pasta do robô (`C:\GLP\robo`).
2. No `config_robo.json`, se quiser mudar algo, acrescente o bloco `"whatsapp"` do `config_robo.exemplo.json`. Sem ele, o robô usa os grupos `COMERCIAL <CONSULTOR>`, a saudação "Bom dia a todos. Segue D-1" e envia às 11h.
3. Dê dois cliques em **instalar_whatsapp.bat**. Ele confere quem recebe o quê (arquivo `simulacao_whatsapp.txt`), abre o WhatsApp Web no Edge para você ler o QR Code com o celular do número da empresa e cria a tarefa **GLP - WhatsApp D-1**.
4. Rode **testar_whatsapp.bat** e informe um chat seu: todas as mensagens chegam lá com "[TESTE – iria para ...]", sem ir para os grupos.

### Ligar e desligar
O envio automático vem **desligado**. Para ligar, rode **ativar_whatsapp.bat** (cria o arquivo `WHATSAPP_ATIVO.txt`). Para desligar, **desativar_whatsapp.bat**. O teste (`testar_whatsapp.bat`) funciona com ele desligado.

### No dia a dia
- Todo dia às 11h o robô envia o D-1. Se a planilha ainda não tiver o D-1 novo ou um grupo falhar, tenta de novo de hora em hora até as 18h. Cada D-1 vai uma vez só.
- O WhatsApp Web abre numa janela do Edge enquanto envia e fecha sozinho. Não mexa no mouse nesses segundos.
- Para enviar na hora: **enviar_whatsapp_agora.bat**. Se o WhatsApp desconectar: **login_whatsapp.bat**.
- Para gestores receberem o resumo da equipe, coloque o nome do grupo deles em `"gestores"`.
- Para mudar o limite de preço, altere `"relatorio_limite"`.


## Projetado x Realizado

A imagem do D-1 mostra o projetado do mês (soma do "Consumo projetado" da carteira de cada consultor) contra o realizado até o D-1, o % atingido e a tendência de fechamento.
- O projetado vem do `projetado.json`. Para atualizar quando sair carteira nova: `python projetado.py "PASTA_COM_AS_CARTEIRAS"` (lê o arquivo mais recente `Carteira_AAAA-MM-DD_CONSULTOR.xlsx` de cada um).
- Ou coloque em `config_robo.json` a chave `"carteiras": "PASTA"` e o robô lê a pasta sozinho todo dia.
- Tendência: seg a sex contam 1 dia, sábado 0,4 (média histórica), domingo e `"feriados"` 0.
