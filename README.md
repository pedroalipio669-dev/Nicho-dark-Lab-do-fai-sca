# Canal Dark: estúdio automatizado de vídeos curtos

Projeto para operar canais "dark" (sem rosto) de vídeos curtos no **YouTube Shorts**, no
**TikTok** e no **Instagram Reels**, com quase tudo automatizado: o Claude pesquisa os nichos em alta,
escreve os roteiros, produz os vídeos (narração, imagens, legendas e música), publica nas três redes
depois da sua aprovação e usa as métricas para corrigir os vídeos seguintes.

## Como funciona

```
 SEGUNDA-FEIRA                               TODO DIA
 pesquisa de nichos (YouTube) ──┐            métricas das 3 redes ──> relatório de aprendizado
 tendências TikTok/Instagram  ──┴─> pautas         │
                                      │            v
                                      └──> playbook atualizado ──> roteiros ──> vídeos
                                                                                  │
                                            agendado nas 3 redes <── VOCÊ APROVA ─┘
```

| Etapa | Quem faz | Como |
|---|---|---|
| Pesquisa de nichos | automático | YouTube Data API: Shorts mais vistos dos últimos 30 dias em pt-BR, en-US e es-MX, com nota por demanda, abertura para canais pequenos, viralidade e quanto o mercado paga |
| Tendências | Claude | busca na web por temas, hashtags e sons em alta no TikTok e no Reels |
| Roteiros | Claude | formato JSON com gancho, cenas, fontes e prompts de imagem; o `studio` valida duração, gancho e fontes e barra roteiros parecidos demais com os anteriores |
| Produção | automático | narração (ElevenLabs), imagens (Cloudflare, fal.ai ou OpenAI), mapas desenhados com contornos reais (Natural Earth), legendas palavra por palavra (ou em balão de fala, com o mascote do canal animado), movimento de câmera, música com abaixamento automático na fala, áudio a -14 LUFS, 1080×1920. No modo animação (o Lab do Faísca), o vídeo é desenhado em código no design original do canal, com efeitos sonoros e sem imagens geradas nem música |
| **Aprovação** | **você** | o Claude manda o vídeo e a ficha de revisão; nada vai ao ar sem "aprovado &lt;id&gt;" |
| Publicação | automático | o Buffer (plano grátis) agenda nas três redes no próximo horário livre, com o rótulo de IA ligado. Opcional: no YouTube, o vídeo sobe privado alguns minutos antes, para você deixá-lo público à mão (`youtube_privacidade` e `youtube_antecedencia_min` no `config.toml` do canal) |
| Métricas | automático | views, curtidas, comentários, compartilhamentos, salvamentos e tempo assistido (Buffer); retenção do YouTube (Windsor.ai) |
| Correção dos próximos vídeos | Claude | relatório por nicho, formato, gancho, duração, horário e música; o playbook é atualizado e as próximas pautas seguem 70% do que funciona e 30% de testes |

**O que fica com você:** aprovar cada vídeo (uns 2 minutos por vídeo), decidir idioma, nicho, voz e
frequência, e criar as contas e chaves uma vez.

## Custo mensal estimado (2 vídeos por dia, cerca de 60 por mês)

| Serviço | Para quê | Custo aproximado |
|---|---|---|
| ElevenLabs (plano Creator) | narração: ~800 caracteres por vídeo, ~50 mil por mês | US$ 22 |
| Cloudflare Workers AI (FLUX) | ~420 imagens por mês (cerca de 14 por dia) | grátis: a cota diária dá para cerca de 170 imagens |
| fal.ai (FLUX), alternativa paga | as mesmas imagens, já no formato vertical | US$ 1 a 11, conforme o modelo (pago por uso) |
| Buffer (plano grátis) | publicar nas 3 redes e métricas (3 canais, até 10 posts agendados por canal) | grátis |
| YouTube Data API | pesquisa de nichos | grátis |
| Windsor.ai | retenção do YouTube (opcional; o seu acesso atual é de teste) | veja o preço no site |
| **Total** | | **cerca de US$ 22 com as imagens da Cloudflare (US$ 25 a 35 com a fal.ai)** |

No modo animação (`[video] modo = "animacao"`, o do Lab do Faísca), os desenhos são feitos em código: não há gasto com imagens, só com a narração.

O Upload-Post (US$ 19 a 24 por mês) continua disponível como alternativa paga: mude
`[publicacao] servico` para `"upload-post"`. Gerar imagens pela OpenAI em vez da fal.ai custa mais
(algo como US$ 25 por mês nesse volume). O plano Starter da ElevenLabs (30 mil créditos) não chega
para 60 vídeos. Confirme os preços nos sites antes de assinar: eles mudam com frequência.

## Monetização: o que esperar

- **YouTube:** o Programa de Parcerias exige 1.000 inscritos e 10 milhões de views válidas de Shorts
  em 90 dias (ou 4.000 horas de exibição em vídeos longos). Shorts pagam pouco por view: estimativas
  de terceiros falam em cerca de US$ 0,04 por mil views no Brasil e US$ 0,20 nos EUA.
- **TikTok:** o Creator Rewards paga vídeos de 60 s ou mais, para contas de países elegíveis
  (Brasil e México estão na lista), com 10 mil seguidores e 100 mil views nos últimos 30 dias.
- **Instagram:** conte com ele para alcance e seguidores; pagamento por view não é garantido.
- Nenhum sistema garante views ou dinheiro. Este projeto aumenta as chances (pesquisa, testes,
  correção contínua) e tira o trabalho repetitivo das suas mãos.

## Regras das plataformas que o projeto respeita

- **Conteúdo inautêntico (YouTube, atualizado em julho de 2026):** canais com vídeos em massa,
  repetitivos ou de template perdem a monetização. Por isso há a trava de variação, fontes
  obrigatórias para fatos e a sua aprovação em cada vídeo.
- **Rótulo de IA:** todo post sai marcado como feito com IA (`isAiGenerated`), o que liga o rótulo
  de IA de cada rede.
- **Música:** só faixas com licença (veja `assets/musica/LEIA-ME.md`).
- **Publicação pelo Buffer:** vídeos enviados pela API do YouTube de um app não verificado ficam
  privados; o Buffer é um app verificado e publica nas três redes.

## Configuração (uma vez)

### 1. Escolher idioma e nicho

Com a chave do YouTube pronta, peça ao Claude: **"faça a pesquisa de nichos"**. Ele compara os três
mercados e recomenda idioma e nicho; você decide. Só depois crie as contas do canal.

### 2. Contas do canal

Com o nome do canal definido, crie o canal do YouTube (de preferência como conta de marca), a conta do
TikTok e uma conta **profissional** do Instagram (a API só publica em contas profissionais).

### 3. Chaves e serviços

1. **YouTube Data API** (grátis): no [Google Cloud Console](https://console.cloud.google.com/) crie um
   projeto, ative a "YouTube Data API v3" em APIs e serviços e crie uma **chave de API** em
   Credenciais. Restrinja a chave a essa API.
2. **ElevenLabs:** assine o plano Creator e crie uma chave em API Keys. Escolha uma voz da Voice
   Library que permita uso comercial e cole o Voice ID no `config.toml` do canal → `[voz] voice_id`.
3. **Cloudflare** (grátis): crie a conta em [cloudflare.com](https://www.cloudflare.com/). No painel,
   abra "Workers AI" e a opção de usar a API REST: ali aparecem o **Account ID** (vai no
   `config.toml` do canal → `[imagens] conta_cloudflare`) e o botão para criar um token com permissão de
   Workers AI (`CLOUDFLARE_API_TOKEN`). A cota grátis volta todo dia às 00:00 UTC (21h em Brasília) e,
   como esse modelo só faz imagens quadradas, a montagem corta as laterais para o formato vertical.
   Para usar a fal.ai (paga), adicione créditos, crie uma chave (`FAL_KEY`) e mude
   `[imagens] provedor` para `"fal"`; para a OpenAI, crie `OPENAI_API_KEY` e use `"openai"`.
4. **Buffer** (grátis): crie a conta em [buffer.com](https://buffer.com/) e conecte o YouTube, o
   TikTok e o Instagram do canal (o Instagram precisa ser conta profissional; se o Buffer pedir, use
   conta comercial no TikTok). Depois crie uma chave em
   [Settings → API](https://publish.buffer.com/settings/api), com permissão para publicar, enviar
   vídeos (assets) e ler métricas. O Claude confere a ligação com `python -m studio canais`.
   Para usar o Upload-Post (pago), mude `[publicacao] servico` para `"upload-post"`, conecte as três
   redes num perfil de lá e coloque o nome do perfil em `[publicacao] perfil`.
5. **Windsor.ai** (opcional): conecte o canal novo do YouTube e anote o id da conta em
   `[metricas] windsor_conta_youtube`.

**Onde ficam as chaves:** no seu computador, num arquivo `.env` (copie de `.env.exemplo`). No Claude
Code na nuvem, elas ficam salvas no ambiente, fora do código: o Claude abre um formulário seguro para
cada chave, menos a do YouTube, que o formulário não aceita. Essa você salva nas configurações do
ambiente (menu do ambiente no topo da conversa → Editar → Network secrets): endereço
`www.googleapis.com`, cabeçalho `X-Goog-Api-Key`, sem prefixo. Nunca cole uma chave no chat.

### 4. Onde rodar

**Na nuvem (Claude Code na web ou no app):** a sessão roda numa máquina temporária, então o projeto
precisa estar num repositório do GitHub para não se perder. Conecte o GitHub em
[claude.ai/connect-github](https://claude.ai/connect-github) e instale o app do Claude no repositório.
Depois disso, cada sessão com o repositório selecionado continua de onde parou, e a rotina diária pode
virar uma tarefa agendada ("todo dia às 9h, rode a rotina diária"). Os vídeos chegam no app para
você aprovar.

Ao fim de cada rotina, o Claude salva sozinho no `main` o que mudou na pasta `data/` e no
`config.toml` do canal (autorizado em 2026-12-04). Mudanças no código, no manual ou nas rotinas ele só envia quando você pedir.

Os vídeos produzidos (`producao/`) não vão para o git porque são grandes. Aprove na mesma sessão em
que eles chegaram; se a sessão expirar antes, o Claude produz de novo e pede nova aprovação (custa
alguns centavos, e as imagens saem diferentes das que você viu).

**No seu computador:** instale Python 3.11 ou mais novo e o [ffmpeg](https://ffmpeg.org/), depois:

```bash
pip install -r requirements.txt
```

```bash
cp .env.exemplo .env
```

Abra o Claude Code na pasta do projeto e converse com ele. Para agendar, use o agendador do sistema
(cron, Agendador de Tarefas) chamando `claude -p "rode a rotina diária"`; as aprovações você faz
depois, numa conversa normal, porque os vídeos ficam no disco.

## Vários canais

Cada canal tem a própria pasta em `canais/` (neste repositório, `canais/lab-do-faisca/`; o Planisfério,
o primeiro canal, tem um repositório só dele), com o `config.toml`,
os dados (playbook, pautas, roteiros, vídeos e métricas) e a marca. O programa, os nichos e as chaves
são de todos. Use **uma conversa para cada canal**: o Claude escolhe o canal da conversa no começo
(`python -m studio usar <canal>`) e só mexe nele.

Para abrir um canal novo, numa conversa nova, peça: **"crie um canal novo de história"**. O Claude
cria a pasta a partir de `exemplos/canal-novo/`, faz a pesquisa para você decidir idioma e nicho e
combina com você nome, voz e frequência. Antes de publicar, falta resolver o Buffer: o plano grátis
liga só 3 contas (as do primeiro canal). Ou você assina um plano pago (todas as contas no mesmo
Buffer), ou cria outra conta grátis do Buffer; nesse caso, a chave dela fica num ambiente da nuvem
só para o canal novo, porque cada ambiente guarda uma chave por serviço.

## No dia a dia

Fale com o Claude na pasta do projeto:

| Você diz | O que acontece |
|---|---|
| "faça a pesquisa de nichos" | pesquisa, tendências e pautas da semana |
| "crie um canal novo de história" | cria a pasta do canal e começa a pesquisa de idioma e nicho |
| "rode a rotina diária" | métricas, aprendizado, roteiros e vídeos do dia para você aprovar |
| "aprovado misterio-farol" | aprova e agenda nas três redes |
| "cancela o misterio-farol" | tira do agendamento, se ainda não saiu |
| "no misterio-farol, troca a imagem da cena 3 e encurta o final" | refaz e manda de novo |
| "reprovado misterio-farol: tema batido" | registra o motivo, que vira aprendizado |
| "como estão os vídeos?" | resumo das métricas e do que mudou no playbook |

## Comandos

O Claude usa estes comandos; você também pode rodá-los à mão.

| Comando | O que faz |
|---|---|
| `python -m studio usar [canal]` | escolhe o canal da conversa; sem nome, lista os canais |
| `python -m studio novo-canal <nome>` | cria `canais/<nome>/` a partir do modelo |
| `python -m studio situacao` | canal em uso, vídeos por status, o que espera aprovação, última pesquisa |
| `python -m studio pesquisar [--simular] [--mercados pt-BR] [--nichos espaco,misterios]` | pesquisa de nichos |
| `python -m studio pesquisar --reprocessar AAAA-MM-DD` | refaz a análise de uma pesquisa já feita, sem gastar cota |
| `python -m studio validar <roteiro.json>` | confere um roteiro |
| `python -m studio paises <nome>` | códigos de países e estados do Brasil para os mapas |
| `python -m studio mapa <roteiro.json>` | desenha os mapas do roteiro para conferir antes de produzir |
| `python -m studio previa <roteiro.json> [--audio <mp3>] [--video] [--quadros 0,4.5]` | modo animação: folha com os quadros principais (ou o vídeo inteiro, com a narração) para conferir, sem registrar nada |
| `python -m studio produzir <roteiro.json>` | gera o vídeo e a ficha de revisão |
| `python -m studio aprovar <id>` | registra a sua aprovação |
| `python -m studio reprovar <id> --motivo "..."` | registra a reprovação |
| `python -m studio publicar <id> --agendar auto` | agenda nas três redes |
| `python -m studio status <id>` | resultado da publicação em cada rede |
| `python -m studio cancelar <id>` | tira do Buffer um vídeo agendado que ainda não saiu |
| `python -m studio canais` | redes ligadas no Buffer |
| `python -m studio coletar-metricas` | métricas de todos os vídeos publicados |
| `python -m studio registrar-youtube <arquivo.json>` | grava a retenção do YouTube vinda do Windsor.ai |
| `python -m studio aprender` | relatório do que funciona |
| `python -m unittest` | testes sem rede nem chaves; inclui a montagem de um vídeo sintético com mapas |

## Estrutura

```
canal-dark/
├── CLAUDE.md              manual do agente (regras e rotinas)
├── README.md              este arquivo
├── nichos.toml            16 nichos com buscas em pt, en e es
├── studio/                o código (python -m studio)
├── .claude/skills/        canal-pesquisa, canal-roteiro, canal-producao, canal-desempenho
│                          e 7 skills de referência sobre vídeos curtos (viral-*)
├── canais/
│   └── lab-do-faisca/     um canal (cada canal tem a sua pasta)
│       ├── config.toml    canal, voz, imagens, vídeo, publicação, métricas e pesquisa
│       ├── marca/         foto de perfil, banner, mascote e ícones dos desenhos (se o canal tiver)
│       └── data/
│           ├── playbook.md    o que funciona, o que evitar, decisões
│           ├── pautas.md      temas da semana
│           ├── rascunhos/     roteiros em edição
│           ├── roteiros/      roteiros produzidos
│           ├── videos.jsonl   registro de cada vídeo
│           ├── metricas.csv   leituras de métricas
│           ├── pesquisa/      relatórios de nichos
│           └── aprendizados/  relatórios de aprendizado
├── producao/<canal>/      vídeos e arquivos intermediários (fora do git)
├── assets/                fontes das legendas e da capa, músicas e contornos dos mapas (de todos os canais)
├── ferramentas/           dados_mapas.py: baixa e prepara os contornos (só para atualizar)
├── exemplos/              roteiros de exemplo (roteiro-geografia.json tem mapas; roteiro-animacao.json e
│                          roteiro-animacao.py, o modo animação) e canal-novo/, o modelo de pasta de um
│                          canal novo
└── tests/                 testes
```

## Limitações conhecidas

- A pesquisa quantitativa usa só dados do YouTube. TikTok e Instagram entram pela busca na web,
  porque não há API pública de tendências.
- Os valores por mil views são estimativas de terceiros, só para comparar mercados.
- A retenção do YouTube depende do Windsor.ai (o acesso atual é de teste, com 30 dias de histórico).
- As métricas do Buffer chegam com até 24 h de atraso e param de ser atualizadas 30 dias depois do
  envio (90 no YouTube). No plano grátis, cada rede aceita até 10 posts agendados de cada vez.
- Os mapas usam contornos na escala 1:50 milhões: ilhas muito pequenas não aparecem (marque-as com
  um ponto) e, muito de perto, o litoral fica simplificado.
- Contas novas que postam muito podem ter o alcance limitado no começo. Comece com 1 ou 2 vídeos por
  dia (`videos_por_dia`).

## Créditos

- Skills `viral-*`: [vyralcontent/content-skills](https://github.com/vyralcontent/content-skills), licença MIT (`licencas/vyralcontent-MIT.txt`).
- Fonte das legendas: Inter Display, SIL Open Font License 1.1 (`licencas/Inter-OFL.txt`).
- Fontes do Lab do Faísca: Fredoka (balão de fala e textos da animação), SIL Open Font License 1.1
  (`licencas/Fredoka-OFL.txt`), e Luckiest Guy (capa e títulos da animação), Apache License 2.0
  (`licencas/LuckiestGuy-Apache-2.0.txt`).
- Modo animação (`studio/animacao.py`, `studio/efeitos.py`, `exemplos/roteiro-animacao.*`) e ícones do Lab do
  Faísca (`canais/lab-do-faisca/marca/icones/`): portados do kit de design do canal, do dono.
- Contornos dos mapas: [Natural Earth](https://www.naturalearthdata.com/), versão 5.1.2, escala 1:50 milhões, domínio público.

## Fontes

- Política de conteúdo inautêntico do YouTube: [Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/), [TechCrunch](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/), [Ajuda do YouTube: políticas de monetização](https://support.google.com/youtube/answer/1311392)
- Envio pela API do YouTube fica privado sem auditoria: [YouTube Data API, videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert)
- Valor por mil views no Shorts por país: [AIR Media-Tech](https://air.io/en/monetization/what-rpm-can-you-expect-from-shorts-in-2026), [Fluxnote](https://fluxnote.io/guides/youtube-shorts-rpm-by-country)
- TikTok Creator Rewards: [países elegíveis em 2026](https://quasa.io/media/tiktok-creator-rewards-program-eligible-countries-in-2026), [requisitos](https://www.toptal.com/creator/post/how-to-join-the-tiktok-creator-rewards-program)
- Preços: [ElevenLabs](https://elevenlabs.io/pricing/api), [Buffer](https://buffer.com/pricing), [Upload-Post](https://www.upload-post.com/pricing/)
- API do Buffer: [documentação](https://developers.buffer.com/); API do Upload-Post: [documentação](https://docs.upload-post.com/)
