---
name: canal-producao
description: Produz o vídeo de um roteiro validado (narração, imagens ou animação, legendas e montagem), manda para o dono aprovar e, só depois da aprovação explícita dele, agenda a publicação no YouTube Shorts, TikTok e Instagram Reels pelo Buffer. Use depois de escrever os roteiros do dia e quando o dono responder sobre um vídeo produzido (aprovar, pedir mudanças, reprovar ou cancelar um agendamento).
---

# Produzir, aprovar e publicar

`<canal>` é o canal desta conversa (`python -m studio usar` mostra qual é). Os comandos do `studio` já trabalham nele.

## Narração

Enquanto `[voz] plano = "gratis"` no `canais/<canal>/config.toml`, a narração não sai pela API: o plano
grátis da ElevenLabs não tem uso comercial. O dono grava cada narração no site da ElevenLabs, na conta paga dele
(voz e ajustes no "Histórico de decisões" do playbook), e manda o MP3 nesta conversa.

1. Depois de validar os roteiros do dia, mande ao dono o texto de cada narração, como sai de
   `python -m studio narracao canais/<canal>/data/rascunhos/<id>.json`, com o id do vídeo, a voz e os ajustes.
2. Não mude a narração do roteiro depois disso: o áudio tem de bater com o texto. Se precisar mudar,
   mande o texto novo e peça outro MP3.
3. Quando o MP3 chegar, produza com `--audio` (abaixo). O `studio` acha o tempo de cada palavra no
   próprio áudio, sem API e sem custo, para as legendas e as trocas de cena.
   - Se parar com "não parece ser a narração deste roteiro": o MP3 é de outro vídeo, ou o texto mudou
     depois da gravação. Tente o outro roteiro do dia; se não for isso, pergunte ao dono.
   - Se avisar "Legenda: confira em m:ss", olhe os quadros desse ponto antes de mandar ao dono e
     diga na mensagem que a legenda ali pode estar um pouco fora.

Com chave de conta paga no ambiente (`plano = "pago"`), `produzir` sem `--audio` gera a narração pela API.

## Produzir

1. `python -m studio produzir canais/<canal>/data/rascunhos/<id>.json --audio <arquivo.mp3>`
   Usa a narração do dono e gera as imagens (Cloudflare, fal.ai ou OpenAI), os mapas (sem custo), as
   legendas e `producao/<canal>/<id>/final.mp4`. No modo animação, veja a seção "Modo animação" abaixo.
   Imagens que não mudaram são reaproveitadas, então refazer depois de um ajuste pequeno custa pouco.
   Se a Cloudflare avisar que acabou a cota grátis do dia, produza o resto depois das 21h (Brasília);
   não troque para a fal.ai ou a OpenAI, que são pagas, sem falar com o dono.
2. Confira antes de mandar ao dono:
   - a duração e os avisos que o comando imprime;
   - 4 quadros do vídeo (ex.: `ffmpeg -ss 5 -i producao/<canal>/<id>/final.mp4 -frames:v 1 quadro5.png`), para
     ver se as imagens combinam com a narração e não têm texto, rostos ou mãos deformados, e se os
     mapas mostram o lugar certo, com os nomes legíveis.
   - a capa (`producao/<canal>/<id>/capa.png`): texto inteiro, legível, com o destaque nas palavras certas.
   - se o canal tem mascote (`[video.mascote]` no config), que ele não cobre o assunto da imagem nem a
     legenda; se cobrir, peça no `visual` da cena o assunto no meio ou em cima. A pose de cada cena
     aparece no `revisao.md`; para trocar, ponha `pose` na cena do rascunho e produza de novo.
   - com a legenda em balão (`legenda_estilo = "balao"`), que cada balão é legível, sem uma palavra
     sozinha, e que os `destaques` saíram nas palavras certas, na cor certa.
   Para refazer uma imagem, mude o `visual` daquela cena no rascunho e rode `produzir` de novo: só ela
   é gerada outra vez. Para corrigir um mapa, mude o `mapa` da cena (confira com
   `python -m studio mapa <rascunho> --cena N`) e produza de novo.

## Modo animação (`[video] modo = "animacao"`, o Lab do Faísca)

O comando é o mesmo (`produzir ... --audio <arquivo.mp3>`), mas o vídeo é desenhado em código, no design
original do canal (skill `canal-roteiro`, "Modo animação"):

- Precisa do módulo com os desenhos, `<id>.py`, ao lado do rascunho. O `produzir` guarda uma cópia dele
  com o roteiro em `canais/<canal>/data/roteiros/`.
- Não gera imagens nem mapas e não usa música (se pedir `--musica`, ela fica de fora, com aviso): o som é
  a voz com os efeitos sonoros do design. Não gasta nada além da narração.
- Demora mais que o modo imagens, porque desenha quadro a quadro: uns 40 s a alguns minutos por vídeo.
- A fala começa no primeiro quadro (o silêncio do começo do MP3 é cortado), e o primeiro quadro, com o
  gancho escrito, é a capa (`capa.png`). Não há cartão de capa no fim: o vídeo emenda no começo (loop).
- O `produzir` confere como o kit: número de quadros, emenda do loop, volume (média de -20 a -14 dB, pico
  até -0,5 dB) e a voz pelo menos 10 dB acima dos efeitos. O que sair fora vira aviso no fim do comando
  e no `revisao.md`.

Confira antes de mandar ao dono:

- os avisos;
- a folha de quadros com os tempos reais: `python -m studio previa <rascunho> --audio <arquivo.mp3>`
  (mais `--quadros 0,4.5,12` para escolher os segundos), ou quadros do `final.mp4` com o ffmpeg. Textos
  legíveis, desenhos no lugar, nada escondido atrás do Faísca ou do balão, selos e rótulos entrando nas
  palavras certas;
- o `revisao.md`: o que fica escrito na tela e a pose do Faísca em cada cena;
- o fim do vídeo emendando no começo, sem pulo.

Para corrigir um desenho, mude o `<id>.py` do rascunho; para corrigir um texto da tela, o campo `tela`.
Depois, `validar` e `produzir` de novo com o mesmo MP3. Mudou a narração: peça outro MP3.

## Pedir aprovação

Mande ao dono `producao/<canal>/<id>/final.mp4`, `producao/<canal>/<id>/capa.png` e `producao/<canal>/<id>/revisao.md` (com
SendUserFile, se existir; senão, informe os caminhos). Na mensagem: título, duração, o que o vídeo testa e "responda
**aprovado <id>** para publicar, ou diga o que mudar". Vários vídeos podem ir juntos, e o dono pode
aprovar todos de uma vez citando os ids.

A capa vale sozinha no TikTok e no Instagram. No YouTube, o Buffer não troca a capa: se o dono quiser,
ele sobe o `capa.png` no YouTube Studio depois que o vídeo sair.

Em seguida, salve no GitHub (seção "Salvar no GitHub" do CLAUDE.md).

## Quando o dono responder

- **Aprovou** ("aprovado <id>", ou "pode publicar os dois" logo depois de você mandar esses dois):
  1. `python -m studio aprovar <id> --nota "<o que ele disse, se disse algo>"`
  2. `python -m studio publicar <id> --agendar auto` (próximo horário livre da grade do config).
     Se ele pedir um horário: `--agendar 2026-12-05T19:00`, no fuso do canal.
     O vídeo vai uma vez ao Buffer e vira um post agendado em cada rede.
  3. Diga para quando ficou agendado. Com `youtube_privacidade` diferente de `"publico"` no config, o
     `publicar` mostra a hora em que o vídeo chega ao YouTube (privado, `youtube_antecedencia_min` antes
     das outras redes): passe essa hora ao dono, que deixa o vídeo público à mão no YouTube Studio.
- **Pediu mudança:** ajuste o rascunho, valide, produza de novo e mande outra vez. Se a mudança for uma
  preferência que vale para os próximos vídeos, anote em "Preferências do dono" no playbook.
- **Pediu mudança num vídeo já agendado, ou pediu para cancelar:** `python -m studio cancelar <id>`
  (só funciona antes de sair em qualquer rede; o vídeo volta a `aprovado`). Depois ajuste, produza de
  novo e peça nova aprovação. Se ele só quiser outro horário, cancele e rode `publicar` com o horário novo.
- **Reprovou:** `python -m studio reprovar <id> --motivo "<motivo dele>"` e registre a lição no playbook.
- **Resposta ambígua** ("ficou bom", sem dizer se publica): pergunte se pode publicar. Na dúvida, não publique.

Depois de aprovar e agendar, refazer ou reprovar, salve no GitHub (seção "Salvar no GitHub" do CLAUDE.md):
o registro do vídeo em `canais/<canal>/data/videos.jsonl` precisa sobreviver ao fim da sessão.

`aprovar` e `publicar` conferem se o arquivo é exatamente o que foi produzido e aprovado. Se o
`final.mp4` sumiu (por exemplo, a sessão na nuvem que o produziu acabou), produza de novo e peça nova
aprovação: as imagens novas saem diferentes das que o dono viu. A exceção é um vídeo que já foi ao
Buffer (falha em parte das redes, ou agendamento cancelado): `publicar` reaproveita o vídeo guardado lá,
que é o arquivo aprovado.

## Se o publicar falhar numa rede

O comando termina com `falhou no <rede>: <mensagem>`; as outras redes ficam agendadas. Se nenhuma
rede aceitar, aparece "Nenhuma rede aceitou o post" e o vídeo continua `aprovado`; o caminho é o mesmo.

- **O Buffer recusou** (ex.: canal desconectado, Instagram que não é conta profissional, vídeo fora
  das regras da rede): mostre a mensagem ao dono e diga o que ele precisa fazer. Depois que ele
  corrigir, rode `python -m studio publicar <id> --agendar auto` de novo: só as redes que faltaram
  são enviadas, no mesmo horário das outras se ele ainda não passou.
- **A mensagem começa com "Sem confirmação do Buffer":** a conexão caiu e o post pode ter sido criado.
  Não repita por conta própria: peça ao dono para olhar a fila daquela rede no Buffer. Só repita se ele
  disser que o post não está lá; se estiver, deixe como está.
- **Aviso "o Buffer recusou a capa escolhida":** o post foi criado, com a capa que a rede escolher.
  Conte ao dono; não crie outro post.
- Antes de publicar, `python -m studio canais` mostra as redes ligadas no Buffer e avisa se alguma
  está desconectada ou com a fila pausada.

## Depois de publicar

- `python -m studio status <id>` mostra a situação em cada rede (agendado, publicado com o link, ou
  falhou com a mensagem). O link aparece depois que o post sai; no TikTok, depois da moderação.
- Se uma rede aparecer como "falhou" depois de agendada (a rede recusou na hora de publicar), mostre a
  mensagem ao dono: ele pode corrigir e mandar de novo pelo próprio Buffer, onde o post fica guardado.
  Não crie outro post por conta própria.
