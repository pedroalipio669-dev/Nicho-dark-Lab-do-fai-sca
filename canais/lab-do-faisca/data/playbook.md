# Playbook do canal

Documento vivo. O agente lê antes de escrever roteiros e atualiza depois de cada relatório de
aprendizado (skill `canal-desempenho`).

## Canal

- **Nome:** Lab do Faísca (escolhido pelo dono em 2026-12-16; é o nome do repositório)
- **Contas:** já existem. YouTube @labdofaisca, criado em 2026-11-18, com 26 Shorts feitos em outro
  projeto do dono, antes deste (números em `aprendizados/2026-12-17-canal-no-youtube.md`). Instagram e
  TikTok @labdofaisca, com vídeos deste projeto desde 2026-12-22; o TikTok é conta pessoal. No
  Windsor.ai, o YouTube deste canal é a conta 116874 e, desde 2026-12-23, a única que ela lê: o plano
  grátis cobre 1 conta, e o dono tirou da seleção o Instagram, o TikTok e o YouTube do Planisfério
  (seguem ligados e voltam pelo app da Windsor). Os números do TikTok e do Instagram vêm do Buffer
- **Publicação:** pelo Buffer, numa conta grátis só deste canal, criada com outro e-mail e separada da
  do Planisfério. A chave fica no ambiente Projeto psi (veja "Histórico de decisões"). As três redes
  estão ligadas nela desde 2026-12-22 (YouTube "Lab do Faísca", TikTok e Instagram "labdofaisca"), com
  os ids em `[publicacao.buffer_canais]` no `config.toml`
- **Identidade visual:** desde 2026-12-21, o design original do canal, o do kit do dono e dos vídeos de
  dezembro (a banguela, o etanol), desenhado em código (`[video] modo = "animacao"`; veja a skill
  `canal-roteiro`). Fundo claro com o cenário do assunto e desenhos que se mexem no meio da tela,
  acompanhando a fala; no topo, as pílulas numeradas dos passos, o cabeçalho e a descrição em cartões;
  selos, rótulos, a enquete SIM/NÃO e o CTA "MANDA ESSE VÍDEO!" com "SEGUE O FAÍSCA!"; transições de
  varredura e de íris, e o fim emenda no começo (loop). O Faísca (cientista de jaleco) fica embaixo à
  direita, balança de leve e muda de pose com a fala (8 poses em `marca/faisca/`: apontando, explicando,
  surpreso, joinha, pensando, acenando, nervoso, olhala), com a narração num balão de fala branco e as
  palavras-chave em cor (`destaques`). Som: a voz com efeitos sonoros sintetizados, sem música. Capa: o
  primeiro quadro, com o gancho escrito. Letras: Fredoka e Luckiest Guy. Foto de perfil e banner na
  pasta `marca/`, a trazer
- **Idioma:** português do Brasil (97% das visualizações dos 26 vídeos vêm do Brasil)
- **Nicho:** como as coisas funcionam no dia a dia: carro, casa, máquinas, corpo. Melhor ainda quando há
  dinheiro ou segurança em jogo (veja "Fórmulas que funcionam"). No programa, `ciencia`, o nicho de
  `nichos.toml` mais perto
- **Público:** a definir (quem é e o que quer sentir ao ver o vídeo)
- **Voz do canal:** "John Fernandes (Energetic, Clear)", da ElevenLabs, a mesma dos vídeos de antes
  (confirmada pelo dono em 2026-12-22). O dono grava na conta paga dele, com o modelo e os ajustes do
  `[voz]` no `config.toml`. Em 2026-12-23, o MP3 do pisca-pisca levou nota 0,2 na conferência do áudio
  (o limite é 0), por pausas um pouco diferentes das esperadas, mas os 25 trechos de fala caíam nas
  frases certas: o vídeo saiu com os tempos desse alinhamento (`produzir --tempos`), e as legendas
  foram conferidas nos quadros desses pontos

## Fórmulas que funcionam

_Cada item entra com a nota, o número de vídeos e a data._

- **Dúvida prática do dia a dia, com dinheiro ou segurança em jogo:** "Misturou ETANOL com GASOLINA?
  Seu motor estraga?" e "Mexeu no CELULAR abastecendo? O posto EXPLODE?" tiveram 2.490 e 1.720 views,
  contra a mediana de 1.283 dos 19 anteriores. O do etanol teve 294 views da busca do YouTube (os
  outros, de 13 a 104) e é o único que segue recebendo views depois de uma semana: dúvida que as pessoas
  digitam na busca rende por mais tempo. (2 vídeos, 2026-12-17: pista, não prova.)
  Em 2026-12-22, o do etanol seguia crescendo (2.533 views, uns 9 por dia desde 17/12) e os outros 25
  estavam parados: a busca continua sendo a única fonte de views depois da primeira semana. Daí o título
  com a dúvida do jeito que as pessoas digitam. (Números públicos do YouTube, 2026-12-22.)
  Em 2026-12-23, o primeiro vídeo deste projeto (a garrafa de água, no ar desde 22/12 às 19h) tinha
  12 h: zero views no YouTube e no TikTok pelo Buffer, que atrasa até 24 h, e ainda fora do Windsor. A
  leitura que conta (48 h) sai na rotina de 25/12.
  Em 2026-12-24, pelo Buffer: a garrafa, com 36 h, tinha 1.199 views no YouTube (perto da mediana de
  1.283 dos vídeos antigos, que conta a vida toda de cada um), 111 no Instagram e 0 no TikTok. O
  pisca-pisca, com 12 h, tinha 556 views no YouTube e 20 curtidas (3,6% de quem viu, contra 1,3% da
  garrafa). Os dois ainda não aparecem na Windsor. No Instagram, a garrafa foi vista em média por 24%
  da duração (10,6 s de 44 s): pista de que lá o começo perde gente (1 vídeo).
  Em 2026-12-25, a leitura de 48 h da garrafa (com 60 h no ar): 1.204 views no YouTube, quase parada
  desde as 36 h (1.199), 111 no Instagram e 0 no TikTok. Pela Windsor, 46% do vídeo assistido em média
  (24 s por view), abaixo da mediana de 55% dos 16 vídeos antigos com mais de 400 views (só 3 ficaram
  abaixo dela); mas 61% das views passaram dos primeiros segundos (mediana dos antigos: 54%). O começo
  segura; o meio e o fim perdem gente. O pisca-pisca, com 36 h, tinha 1.159 views no YouTube (a garrafa
  tinha 1.199 com as mesmas 36 h), 126 no Instagram (26% assistido, 11,9 s de 46 s) e 0 no TikTok.
  (1 vídeo com 48 h: pista, não prova.)
  Em 2026-12-26, pela Windsor, o pisca-pisca (46 s) foi assistido em média por 64% da duração (33 s
  por view), acima de 12 dos 15 vídeos antigos com mais de 400 views nesta janela de 30 dias (mediana de
  54%), com 2,0% de curtidas por view (mediana dos antigos: 1,65%) e 3 inscritos. A garrafa (44 s) segue
  em 46%. A diferença entre os dois não parece ser a duração: o pisca-pisca é pergunta-resposta, com o
  gancho num número e a conta montada na tela. Leitura de 48 h do pisca-pisca (com 60 h no ar): 1.172
  views no YouTube, 130 no Instagram (25% assistido) e 0 no TikTok. A garrafa, com 84 h: 1.219 no
  YouTube, parada. A panela de pressão (no ar desde 25/12 às 19h) tinha 1.258 views no YouTube com 12 h,
  a largada mais rápida dos três (a garrafa tinha 1.199 com 36 h; o pisca-pisca, 556 com 12 h).
  (1 vídeo de cada: pista, não prova.)
  Em 2026-12-27, pelos números públicos do YouTube: a panela, com 36 h, tinha 1.278 views (1.258 com
  12 h). Fez quase tudo no primeiro dia e parou, como os outros: os três deste projeto pararam entre
  1.170 e 1.280 views, na mediana dos antigos (1.283). A largada rápida não mudou o total. Entre os
  antigos, só o do etanol (2.552) e o do celular no posto (1.727) passaram bem desse ponto, os dois
  sobre combustível, com prejuízo ou perigo no título. A meta é passar de umas 1.300 views, não chegar
  lá mais cedo. O botão de recircular o ar, com 12 h, tinha só 6 views (a panela tinha 1.258 com as
  mesmas 12 h), com o envio igual ao da panela (público, mesma categoria e idioma): pode ser atraso do
  YouTube, a conferir em 28/12. No Instagram, a panela teve 193 views com 36 h, o melhor começo dos
  três lá (a garrafa tem 111; o pisca-pisca, 130), com 24% assistido. TikTok: 0 views nos quatro.
  (3 vídeos: pista, não prova.)
  Em 2026-12-28, pelos números públicos do YouTube: a comida quente (no ar desde 27/12 às 19h) tinha
  1.007 views com 12 h, no ritmo dos outros; a panela, 1.282 com 60 h (parada desde as 36 h); a garrafa,
  1.226; o pisca-pisca, 1.178. Pela Windsor, a panela (44 s, 3 passos curtos) foi assistida em média por
  57% da duração (29 s por view), entre a garrafa (46%) e o pisca-pisca (64%), mas só 52% das views
  passaram dos primeiros segundos (garrafa, 60%; pisca-pisca, 59%): a largada mais rápida veio com o
  começo mais fraco. O botão de recircular o ar seguia com 10 views no YouTube com 36 h, com o envio igual
  ao dos outros (público, processado, mesma categoria e idioma): o YouTube não distribuiu o vídeo. No
  Instagram, o botão fez 142 views com 36 h (os outros, de 111 a 193). TikTok: 0 views nos cinco. Nota de
  48 h (`aprender`): panela +0,86, garrafa −0,34, pisca-pisca −0,52. (3 vídeos com 48 h: pista, não
  prova.)
  Em 2026-12-29, pelo Buffer: a comida quente (no ar desde 27/12 às 19h), com 36 h, tinha 1.023 views no
  YouTube, no ritmo dos outros, e 1.777 no Instagram, nove vezes o melhor dos outros lá (de 112 a 194),
  com 54 curtidas, 16 compartilhamentos (os outros, de 0 a 1), 3 salvamentos e 29% assistido (13 s de
  46 s; os outros, de 23% a 25%). Foi o primeiro vídeo deste projeto que o Instagram espalhou: assunto de
  cozinha, que serve para a casa toda, com o gancho de contradição ("Pode colocar comida quente na
  geladeira? O erro é deixar a panela horas esfriando na pia."). A Windsor vai até 26/12 e não mudou:
  panela 58%, pisca-pisca 64% e garrafa 46% assistidos no YouTube. Nota de 48 h (`aprender`): panela
  +0,72, pisca-pisca +0,05, garrafa −0,20, botão −0,57. (1 vídeo no Instagram: pista, não prova.)
  Em 2026-12-30: com 60 h, a comida quase parou no Instagram (1.789 views; 1.777 com 36 h) e tinha 1.044
  no YouTube. Pela Windsor, foi o vídeo que menos segurou gente no YouTube: 41% assistido (22 s de 46 s),
  contra 46% da garrafa, 58% da panela e 64% do pisca-pisca. O gancho de contradição já dá a resposta na
  primeira frase ("O erro é deixar a panela horas esfriando na pia"): pode espalhar no Instagram e, ao
  mesmo tempo, deixar menos motivo para ficar até o fim no YouTube (1 vídeo: pista). Nota de 48 h
  (`aprender`): comida +0,80, panela +0,12, pisca-pisca −0,02, garrafa −0,07, botão −0,83.
  Em 2026-12-31: no YouTube, os quatro vídeos distribuídos pararam entre 1 mil e 1,3 mil views, quase os
  mesmos números de ontem: garrafa 1.229 (204 h), pisca-pisca 1.179 (180 h), panela 1.292 (132 h) e
  comida 1.046 (84 h). Cada vídeo parece ganhar um primeiro lote de 1 mil a 1,3 mil views nos primeiros
  dias e depois quase para: passar disso depende de o vídeo segurar e trazer mais gente nesse começo. Os
  dois vídeos antigos que passaram de 1.700 eram de combustível (etanol, 2.561 views e 54% assistido;
  celular no posto, 1.729 e 68%). No Instagram, a comida parou em 1.790; o ar-condicionado (161 com 60 h)
  e o celular no sol (153 com 36 h) ficaram no normal (111 a 194). Nota de 48 h (`aprender`): comida
  +0,88, panela +0,14, pisca-pisca −0,02, garrafa −0,07, ar-condicionado −0,16, botão −0,82.
  Em 2027-01-01: o YouTube não mexeu desde ontem (Buffer e Windsor: garrafa 1.229, pisca-pisca 1.179,
  panela 1.293, comida 1.044). Pelas leituras de cada dia, os vídeos fizeram quase todas as views nas
  primeiras 24 a 48 h e depois ganharam de 0 a 20 por dia. Dois vídeos não estão no YouTube: o
  ar-condicionado (28/12) falhou na hora de sair ("limite diário de posts do canal") e o celular no sol
  (29/12) foi recusado pelo Buffer ("publicação automática no YouTube não disponível no plano grátis
  agora"). Segundo a central de ajuda do Buffer (lida em 2026-12-31), ele pausou os Shorts automáticos
  no plano grátis por um limite do Google, sem data para voltar; no grátis, só o Notify Me (aviso no
  celular e post à mão no app do YouTube). A rolha (31/12) ficou esperando aprovação e não saiu. Nota de
  48 h (`aprender`): comida +0,95, panela +0,15, pisca-pisca −0,01, garrafa −0,06, ar-condicionado
  −0,15, celular −0,18, botão −0,81.
  Em 2027-01-02: quase nada mudou desde ontem (de 0 a 3 views a mais por vídeo; YouTube pela Windsor:
  garrafa 1.229, pisca-pisca 1.179, panela 1.293, comida 1.045, botão 16; Instagram: comida 1.792, os
  outros de 112 a 194). O último vídeo novo saiu em 29/12 (o celular no sol, só no TikTok e no
  Instagram): como cada vídeo faz as views nos dois primeiros dias, sem vídeo novo o canal não cresce.
  Nota de 48 h (`aprender`): a mesma de ontem.

## Evitar

Do canal (26 Shorts de 18/11 a 09/12, feitos antes deste projeto; números em
`aprendizados/2026-12-17-canal-no-youtube.md`):

- **"E se...?" longe do dia a dia** (arma no espaço, raio no carro, buraco até o Japão, barra de
  urânio): uns 500 views cada, metade do normal, e mais gente passou direto no início. (4 vídeos,
  2026-12-17.)
- **Demorar depois da pergunta:** entre 10% e 30% do vídeo (uns 5 a 15 s) é onde os vídeos mais perdem
  para outros Shorts de mesma duração; ali sai de um quarto a quase metade de quem estava na tela. Logo
  depois da pergunta, entregar já um fato concreto. (8 curvas de retenção, 2026-12-17.)
- **Primeiro quadro cheio de texto pequeno:** quase metade das visualizações não passa dos primeiros
  segundos (53% passaram; mediana de 42% nos 5 últimos). (26 vídeos, 2026-12-17.)
- **Vídeo marcado como português de Portugal:** os 26 saíram com título e descrição em `pt-PT` e sem
  idioma do vídeo; o público é do Brasil. Nos padrões de envio do YouTube Studio, usar português do
  Brasil. (2026-12-17.)
  Em 2026-12-27, os vídeos novos ainda saem com `pt-PT`, mas 98,7% das views dos últimos 30 dias
  vieram do Brasil (Windsor): a marcação não está desviando o público.

Das prévias feitas neste projeto:

- **Rosto do Faísca, balão ou texto importante atrás dos botões e do título das redes** (a coluna da
  direita e a faixa do título, embaixo): no design do kit, o Faísca fica embaixo à direita, com o rosto e
  o balão acima do título e só o corpo passando por baixo dos botões. A conferir no celular no primeiro
  vídeo. (Prévias de 6 vídeos e do design do kit, 2026-12-17.)
- **Objetos que costumam ter escrita no `visual`** (só no modo imagens; multa, placa, painel, tela,
  documento, mostrador): o Flux desenha letras e números errados mesmo com "sem texto" no prompt (na prévia do design, "TRAFFIC
  FINE", "Empy" e números soltos num mostrador). Trocar por objetos sem escrita: a luz de uma viatura no
  lugar da multa, moedas saindo do escapamento no lugar do painel. (1 prévia, 2026-12-17.)

Lições sobre as ferramentas, aprendidas no Planisfério (valem para qualquer canal; nada sobre os temas e
formatos dele; as de imagens e mapas, só no modo imagens):

- **Três vídeos no YouTube em menos de 24 h:** o plano grátis do Buffer só manda 2 posts a cada 24 h por
  canal do YouTube, e o 3º falha
  ([erros do YouTube no Buffer](https://support.buffer.com/article/973-youtube-error-library)). Com um
  vídeo por dia às 19h, sobra folga. Antes de aceitar um horário fora da grade ou mandar de novo um vídeo
  que falhou, conferir quantos vídeos subiram ao YouTube nas 24 h anteriores: no máximo 1.
  Em 2026-12-28, o ar-condicionado ou janela falhou no YouTube ("This post would go over this channel's
  daily posting limit") 24 h e 2 min depois do vídeo anterior deste projeto (a comida, que saiu em 27/12
  às 19h). Na hora, a suspeita foi outro post no YouTube do canal pelo Buffer nesse intervalo; com a
  recusa de 2026-12-29 (abaixo), a causa mais provável é o Buffer ter parado de publicar sozinho no
  YouTube no plano grátis. O vídeo saiu no TikTok e no Instagram; o post do YouTube ficou guardado no
  Buffer.
- **YouTube parou no plano grátis do Buffer (2026-12-29):** ao agendar o celular no sol, o Buffer recusou
  criar o post do YouTube: "Automatic publishing to YouTube is not available on the Free plan right now.
  Use notification scheduling (Notify Me) instead, or upgrade your plan." TikTok e Instagram foram
  agendados normalmente. Enquanto o plano for o grátis, o YouTube não sai sozinho: o dono sobe o vídeo à
  mão no YouTube Studio, ou decide por um plano pago (o Essentials, pela página de preços do Buffer em
  2026-12-29, sai por uns US$ 6 por rede por mês). Vídeo postado à mão não tem o id do YouTube no
  registro: as métricas dele no YouTube não entram sozinhas pelo `registrar-youtube`.
- **Faixas pretas em cima e embaixo da imagem:** no estilo desenho, o Flux às vezes desenha a cena como
  um quadro de cinema dentro do quadrado (65 px de preto em cima e embaixo, num teste de 2026-12-17). O
  fim do `estilo_visual` pede imagem até as bordas; nos 3 testes seguintes, sem faixas. Conferir nos
  quadros de cada vídeo.
- **Mapas, fronteiras, bandeiras e texto feitos pelo gerador de imagens:** ele erra formas e letras.
  Mapa vem do campo `mapa` da cena, desenhado com contornos reais.
- **Animal de frente e de boca aberta no `visual`:** o gerador deforma. Peça o animal inteiro, visto de
  cima ou de lado.
- **TikTok de conta nova que só posta pelo Buffer:** no Planisfério, os 18 primeiros vídeos tiveram 0
  views no TikTok, mesmo com a conta pública: a rede não recomendou nenhum. Suspeita: conta que nunca foi
  usada como uma pessoa usaria (assistir, curtir, seguir). Aqui, usar a conta pelo app antes e durante os
  primeiros posts e conferir o status dela (Configurações e privacidade > Conta > Status da conta).
  Em 2026-12-24, a garrafa seguia com 0 views no TikTok pelo Buffer depois de 36 h (o pisca-pisca, com
  12 h, também). A conferir pelo dono, no app: se o vídeo tiver views, o zero é da leitura do Buffer.
  Em 2026-12-25, os dois seguiam com 0 views no TikTok pelo Buffer (com 60 h e 36 h no ar).
  Em 2026-12-26, os três (garrafa, pisca-pisca e panela) seguiam com 0 views no TikTok pelo Buffer,
  com 84 h, 60 h e 12 h no ar.
  Em 2026-12-28, os cinco vídeos seguiam com 0 views no TikTok pelo Buffer, de 12 h a 132 h no ar.
  Em 2026-12-29, os seis seguiam com 0 views no TikTok pelo Buffer, de 12 h a 156 h no ar.
  Em 2026-12-30, os sete seguiam com 0 views no TikTok pelo Buffer, de 12 h a 180 h no ar.
  Em 2026-12-31, os sete seguiam com 0 views no TikTok pelo Buffer, de 36 h a 204 h no ar.
  Em 2027-01-01, os sete seguiam com 0 views no TikTok pelo Buffer, de 60 h a 228 h no ar.
  Em 2027-01-02, os sete seguiam com 0 views no TikTok pelo Buffer, de 84 h a 252 h no ar.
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
  miniatura à mão no YouTube Studio, se quiser. No design original (modo animação), a capa é o primeiro
  quadro, com a pergunta do gancho em letras grandes, como nos vídeos de dezembro.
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
| "Para que serve X?", sobre um detalhe de um objeto comum, segura mais gente no começo e traz mais views da busca que o mito-vs-fato (padrão viral da pesquisa de 2026-12-21: "Para que serve o L do câmbio automático?", 3,3 milhões em 3 dias) | formato: explicacao | `botao-recircular-ar-carro` (no ar desde 26/12, 19h; 39 s) | 6 views no YouTube com 12 h, contra 1.258 da panela no mesmo ponto (2026-12-27). Com 36 h, 10 views (a comida quente fez 1.007 com 12 h), com o envio igual ao dos outros: o YouTube não distribuiu o vídeo, e o formato não pode ser medido por ele. No Instagram, 142 views com 36 h, no normal dos outros (111 a 193). A conferir pelo dono no YouTube Studio: algum aviso no vídeo (2026-12-28). Pela Windsor, 6 views no YouTube no primeiro dia, contra 1.142 a 1.259 dos outros: o YouTube não distribuiu (2026-12-29) |
| Comparação com a resposta só no fim segura mais gente até o fim e rende mais votos na enquete que o mito-vs-fato (padrão viral da mesma pesquisa: quiz dos carros clássicos, 1,5 milhão) | formato: comparacao | `ar-condicionado-ou-janela` (no ar desde 28/12, 19h; 49 s) | Saiu no TikTok e no Instagram; o YouTube recusou pelo limite de posts por dia do Buffer, e o teste fica sem a retenção do YouTube até o vídeo ser mandado de novo lá (2026-12-29). No Instagram, 157 views com 36 h, no normal dos outros (111 a 194) (2026-12-30) |
| Vídeo de 40 a 42 s, com passos mais curtos (uma ideia e um desenho por passo), segura mais gente do meio para o fim que os de 44 a 47 s (a garrafa, com 44 s, teve 46% assistido no YouTube; mediana dos 16 antigos com mais de 400 views, 55%) | duração | panela de pressão (no ar em 25/12); botão de recircular o ar (39 s, no ar em 26/12, que também testa o formato) | A panela saiu com 44 s (a gravação foi mais lenta que a estimativa de 42 s), quase a duração da garrafa: mede mais os 3 passos curtos que a duração. Contra a hipótese: o pisca-pisca, com 46 s, teve 64% (2026-12-26). Retenção da panela e do botão ainda fora da Windsor (2026-12-27). Pela Windsor, a panela (44 s, 3 passos curtos) teve 57% assistido, entre a garrafa (46%, 44 s) e o pisca-pisca (64%, 46 s): até aqui, a duração não separa os vídeos. O botão (39 s) não foi distribuído no YouTube e não mede nada (2026-12-28). |
| Pergunta-resposta com o gancho num número e a conta montada na tela segura mais gente até o fim que o mito-vs-fato (o pisca-pisca teve 64% assistido no YouTube; a garrafa, 46%) | formato: pergunta-resposta, gancho: numero | pisca-pisca; rolha do espumante (pauta de 31/12) | 1 vídeo (2026-12-26) |
| Título de emergência com "NUNCA faça X" ("Pneu estourou na estrada? NUNCA pise fundo no freio") segura mais gente nos primeiros segundos e traz mais views que o título "Pode...?" (padrão viral da pesquisa de 2026-12-28: um canal de 6,1 mil inscritos fez 1,7 milhão duas vezes com emergências no carro, em desenho 2D) | título e gancho | pauta de 3/1 (pneu estourou), contra a comida quente (27/12, mito-vs-fato com gancho de contradição e título "Pode...?") | ainda sem vídeo |

## Histórico de decisões

| Data | Decisão | Motivo |
|---|---|---|
| 2026-12-16 | Canal novo, o Lab do Faísca, num repositório só dele (Nicho-dark-Lab-do-faísca, copiado do Nicho-dark-Planisferio). Segue os mesmos passos do Planisfério: pesquisa, idioma e nicho, contas, voz e publicação | pedido do dono |
| 2026-12-16 | Nome: Lab do Faísca | escolha do dono (é o nome do repositório). O nicho escolhido depois da pesquisa precisa combinar com ele |
| 2026-12-16 | Quatro preferências do Planisfério valem aqui: título em pergunta, capa com o título, narração gravada pelo dono e YouTube público no horário | escolha do dono, ao criar o canal (veja "Preferências do dono") |
| 2026-12-16 | Publicação por uma conta grátis do Buffer só deste canal, criada com outro e-mail. As chaves do canal ficam no ambiente Projeto psi, não no nicho-dark | escolha do dono: sem custo, e as contas dos dois canais nunca se misturam. O nicho-dark guarda a chave do Buffer do Planisfério |
| 2026-12-16 | `[publicacao.buffer_canais]` com "a-definir" nas três redes: o `publicar` recusa até as contas deste canal estarem ligadas no Buffer dele e os ids gravados (`python -m studio canais` mostra os ids) | segurança enquanto as contas não existem: com os ids vazios, uma conversa aberta por engano no nicho-dark publicaria nas contas do Planisfério |
| 2026-12-17 | Seguir o canal que já existe (@labdofaisca), em português do Brasil, no nicho "como as coisas funcionam" (`ciencia` no programa), em vez de começar outro do zero | escolha do dono, depois da análise dos 26 vídeos: ele já tem público e está perto dos melhores nichos da pesquisa em português (curiosidades em 1º e ciência em 3º) |
| 2026-12-17 | Visual: imagens em tela cheia no estilo desenho, com o Faísca por cima, à esquerda e acima das legendas | escolha do dono. Nos 26 vídeos, quase metade das visualizações passava direto no começo, com a tela cheia de texto pequeno, e o Faísca ficava no canto coberto pelos botões das redes |
| 2026-12-17 | Design do canal tirado do kit do dono: Faísca embaixo à direita, com 8 poses, balanço e pulinho a cada troca; legenda em balão de fala com destaques coloridos; faixa escura embaixo; capa em Luckiest Guy com o Faísca apontando. Só o visual: roteiro, narração do dono, imagens, montagem, aprovação e Buffer continuam os deste projeto, e as regras de formato do kit (1 vídeo por dia, 40 a 45 s de fala, enquete) não entraram | pedido do dono ("pegue apenas o modelo do design do canal"). Substitui o Faísca à esquerda, acima das legendas, da decisão anterior |
| 2026-12-21 | Volta o design original do canal, o do kit do dono, desenhado em código (`[video] modo = "animacao"`): gancho com a pergunta escrita, passos com pílulas, cartões, selos e rótulos, enquete SIM/NÃO, CTA e loop, com efeitos sonoros e sem música; a capa é o primeiro quadro. Cada vídeo tem um módulo com os desenhos (`rascunhos/<id>.py`). Continuam os deste projeto: roteiro com fontes e trava de variação, narração gravada pelo dono, aprovação e Buffer | pedido do dono, que recusou o visual com imagens do Flux ("quero o design original do canal que já estava") e escolheu os desenhos em código, como no kit: sem custo de imagens, mais trabalho por vídeo. Substitui a decisão anterior sobre o design |
| 2026-12-21 | Um vídeo por dia, de 40 a 50 s (`videos_por_dia = 1`, `duracao_alvo_seg = [40, 50]`), como no kit e nos vídeos de dezembro | escolha do dono. O do etanol, de 49 s, foi o mais visto do canal. Abre mão do pagamento do TikTok, que só conta vídeos de 60 s ou mais |
| 2026-12-21 | Rotina automática todo dia às 6:50 (Brasília), numa conversa nova: métricas do canal e o que melhorar, e o roteiro do vídeo do dia mandado ao dono para gravar a narração. Na segunda, começa pela pesquisa de nichos e tendências e pelas pautas da semana. A rotina pode ler as métricas do YouTube pelo Windsor.ai | pedido do dono |
| 2026-12-17 | `windsor_conta_youtube = "116874"` no `config.toml` | o Windsor.ai tem duas contas do YouTube (esta e a do Planisfério); sem o id, as métricas podem vir da conta errada |
| 2026-12-16 | A pasta do Planisfério sai deste repositório; o Planisfério continua no Nicho-dark-Planisferio. Os testes passam a usar um canal de exemplo em `tests/canais/` (cópia da configuração dele, sem os ids das contas), e o manual (CLAUDE.md, README e a skill de pesquisa) passa a falar do Lab do Faísca e do ambiente Projeto psi | escolha do dono: nada do Planisfério é mexido ou publicado daqui por engano |
| 2026-12-22 | Ids das três redes gravados em `[publicacao.buffer_canais]`: YouTube "Lab do Faísca", TikTok e Instagram "labdofaisca", conferidos com `python -m studio canais` (nenhuma desconectada ou pausada). Substitui o "a-definir" de 2026-12-16 | o dono salvou a chave do Buffer do canal no Projeto psi e ligou as três redes. Com os ids fixos, o `publicar` só manda para estas contas |
| 2026-12-22 | Voz do canal: "John Fernandes (Energetic, Clear)", da ElevenLabs | confirmada pelo dono; é a voz dos vídeos de antes, citada no kit de design |
| 2026-12-22 | Publicação todo dia às 19h (Brasília), nas três redes ao mesmo tempo (`horarios = ["19:00"]`). O primeiro vídeo deste projeto, o da garrafa de água no carro, sai em 22/12 às 19h | escolha do dono |
| 2026-12-23 | Na Windsor.ai fica só o YouTube deste canal (conta 116874). O Instagram, o TikTok e o YouTube do Planisfério saíram da seleção da Windsor | escolha do dono, depois de a Windsor pausar as leituras: o plano grátis cobre 1 conta e havia 4. O Buffer já traz os números do TikTok e do Instagram. O Planisfério fica sem a Windsor |
| 2026-12-23 | A rotina das 6:50 passa a rodar dentro da conversa principal do dono com o Claude, e não numa conversa nova a cada dia. Substitui a "conversa nova" da decisão de 2026-12-21 | pedido do dono: na conversa nova, o roteiro de 23/12 não apareceu para ele |
