# Playbook do canal

Documento vivo. O agente lê antes de escrever roteiros e atualiza depois de cada relatório de
aprendizado (skill `canal-desempenho`).

## Canal

- **Nome:** Lab do Faísca (escolhido pelo dono em 2026-12-16; é o nome do repositório)
- **Contas:** a criar no YouTube, no TikTok e no Instagram (conta profissional), depois de decididos
  idioma e nicho; conferir se o @ está livre nas três redes
- **Publicação:** pelo Buffer, numa conta grátis só deste canal, criada com outro e-mail e separada da
  do Planisfério. A chave fica no ambiente Projeto psi (veja "Histórico de decisões")
- **Identidade visual:** foto de perfil e banner na pasta `marca/` deste canal, a fazer
- **Idioma:** a definir (depois da primeira pesquisa)
- **Nicho:** a definir; precisa combinar com o nome
- **Público:** a definir (quem é e o que quer sentir ao ver o vídeo)
- **Voz do canal:** a definir (tom do narrador e voz da ElevenLabs)

## Fórmulas que funcionam

_Ainda sem dados. Cada item entra com a nota, o número de vídeos e a data._

## Evitar

_Ainda sem dados do canal._ Lições sobre as ferramentas, aprendidas no Planisfério (valem para qualquer
canal; nada sobre os temas e formatos dele):

- **Três vídeos no YouTube em menos de 24 h:** o plano grátis do Buffer só manda 2 posts a cada 24 h por
  canal do YouTube, e o 3º falha
  ([erros do YouTube no Buffer](https://support.buffer.com/article/973-youtube-error-library)). Com a
  grade de 12h e 19h cabe certinho. Antes de aceitar um horário fora da grade ou mandar de novo um vídeo
  que falhou, conferir quantos vídeos subiram ao YouTube nas 24 h anteriores: no máximo 1.
- **Mapas, fronteiras, bandeiras e texto feitos pelo gerador de imagens:** ele erra formas e letras.
  Mapa vem do campo `mapa` da cena, desenhado com contornos reais.
- **Animal de frente e de boca aberta no `visual`:** o gerador deforma. Peça o animal inteiro, visto de
  cima ou de lado.
- **TikTok de conta nova que só posta pelo Buffer:** no Planisfério, os 18 primeiros vídeos tiveram 0
  views no TikTok, mesmo com a conta pública: a rede não recomendou nenhum. Suspeita: conta que nunca foi
  usada como uma pessoa usaria (assistir, curtir, seguir). Aqui, usar a conta pelo app antes e durante os
  primeiros posts e conferir o status dela (Configurações e privacidade > Conta > Status da conta).
  Conta comercial não entra no Creator Rewards.

## Preferências do dono

_O que o dono pediu para mudar ou reprovou e vale para os próximos vídeos deste canal._

Vindas do Planisfério: em 2026-12-16, ao criar o canal, o dono escolheu as quatro que valem também aqui.

- **Todo vídeo começa com o próprio título, dito como pergunta direta ao ouvinte**, na cena 1. Então o
  título é sempre uma pergunta, e o fato concreto que seria o gancho vai para a cena 2. Para os vídeos não
  ficarem iguais, varie o tipo de pergunta (por que, e se, quiz, contradição, número) e o resto da
  estrutura.
- **Capa (thumbnail) de todo vídeo com o título em letras grandes.** O Buffer usa a capa no TikTok e no
  Instagram; no YouTube, não: o agente manda a `capa.png` junto com cada vídeo aprovado, e o dono troca a
  miniatura à mão no YouTube Studio, se quiser.
- **Narração gravada pelo dono:** ele gera o áudio no site da ElevenLabs, na conta paga dele, e manda o
  MP3 (`produzir --audio`). Ao pedir os áudios, mandar o texto exato de cada narração
  (`python -m studio narracao`), com a voz e os ajustes. `[voz] plano = "gratis"` enquanto a chave do
  ambiente não for de uma conta paga.
- **No YouTube, o vídeo sai público no horário**, junto com TikTok e Instagram, sem passo à mão
  (`youtube_privacidade = "publico"`, `youtube_antecedencia_min = 0`). Ao agendar, lembrar do limite do
  Buffer grátis: no máximo 2 vídeos no YouTube em 24 h.

## Testes em andamento

| Hipótese | Variável | Vídeos | Resultado parcial |
|---|---|---|---|

## Histórico de decisões

| Data | Decisão | Motivo |
|---|---|---|
| 2026-12-16 | Canal novo, o Lab do Faísca, num repositório só dele (Nicho-dark-Lab-do-faísca, copiado do Nicho-dark-Planisferio). Segue os mesmos passos do Planisfério: pesquisa, idioma e nicho, contas, voz e publicação | pedido do dono |
| 2026-12-16 | Nome: Lab do Faísca | escolha do dono (é o nome do repositório). O nicho escolhido depois da pesquisa precisa combinar com ele |
| 2026-12-16 | Quatro preferências do Planisfério valem aqui: título em pergunta, capa com o título, narração gravada pelo dono e YouTube público no horário | escolha do dono, ao criar o canal (veja "Preferências do dono") |
| 2026-12-16 | Publicação por uma conta grátis do Buffer só deste canal, criada com outro e-mail. As chaves do canal ficam no ambiente Projeto psi, não no nicho-dark | escolha do dono: sem custo, e as contas dos dois canais nunca se misturam. O nicho-dark guarda a chave do Buffer do Planisfério |
| 2026-12-16 | `[publicacao.buffer_canais]` com "a-definir" nas três redes: o `publicar` recusa até as contas deste canal estarem ligadas no Buffer dele e os ids gravados (`python -m studio canais` mostra os ids) | segurança enquanto as contas não existem: com os ids vazios, uma conversa aberta por engano no nicho-dark publicaria nas contas do Planisfério |
| 2026-12-16 | A pasta do Planisfério sai deste repositório; o Planisfério continua no Nicho-dark-Planisferio. Os testes passam a usar um canal de exemplo em `tests/canais/` (cópia da configuração dele, sem os ids das contas), e o manual (CLAUDE.md, README e a skill de pesquisa) passa a falar do Lab do Faísca e do ambiente Projeto psi | escolha do dono: nada do Planisfério é mexido ou publicado daqui por engano |
