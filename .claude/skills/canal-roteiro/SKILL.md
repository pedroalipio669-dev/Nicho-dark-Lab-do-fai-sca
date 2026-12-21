---
name: canal-roteiro
description: Escreve roteiros do canal dark no formato JSON do projeto (canais/<canal>/data/rascunhos/<id>.json), com gancho forte, fatos conferidos com fontes, prompts de imagem e mapas corretos (ou, no modo animação, os textos da tela e o módulo com os desenhos) e variação em relação aos vídeos anteriores, e valida com o studio. Use ao criar os vídeos do dia, quando o dono pedir um roteiro novo ou mudanças num roteiro.
---

# Escrever um roteiro

`<canal>` é o canal desta conversa (`python -m studio usar` mostra qual é). Os comandos do `studio` já trabalham nele.

## Antes de escrever

1. Leia `canais/<canal>/data/playbook.md` (o que funciona, o que evitar, preferências do dono) e a pauta
   do dia em `canais/<canal>/data/pautas.md`.
2. Veja os títulos dos últimos roteiros em `canais/<canal>/data/roteiros/` para não repetir tema nem ângulo.
3. Pesquise o tema na web e confira cada fato importante em pelo menos uma fonte confiável, de
   preferência duas: enciclopédias, órgãos oficiais, universidades, imprensa reconhecida. Evite sites
   de curiosidades sem fonte. Fato que não se confirma sai do roteiro ou vira "dizem que", como lenda.

## Dois modos de vídeo

Veja `[video] modo` no `canais/<canal>/config.toml`:

- **`"animacao"` (o Lab do Faísca):** o vídeo é desenhado em código, no design original do canal. Siga a
  seção "Modo animação" no fim desta skill; as seções "Imagem de cada cena", "Mapas" e "Capa" não valem.
- **`"imagens"` (ou sem `modo`):** imagens geradas por IA e mapas, com as seções abaixo.

Gancho, fatos com fonte, legenda, hashtags e variação valem nos dois.

## Estrutura: 60 a 90 s, 6 a 10 cenas

A faixa de duração vem de `duracao_alvo_seg` no `canais/<canal>/config.toml` (cerca de 2,6 palavras por segundo em
português: 160 a 230 palavras). No modo animação, a estrutura é outra (veja "Modo animação").

- **Cena 1, o gancho (até 3 s; até 16 palavras, o ideal é até 12):** a promessa ou o choque do vídeo,
  sem introdução. "Neste vídeo..." e "Você sabia..." gastam o gancho. Use a skill `viral-hooks` para
  gerar 5 opções de tipos diferentes e escolha pelo playbook.
- **Contexto (1 cena):** só o necessário para entender.
- **Escalada (3 a 6 cenas):** cada cena traz um fato novo ou uma virada. Corte o que não avança.
- **Revelação ou clímax (1 cena).**
- **Final (1 cena):** uma pergunta que dê vontade de comentar ou uma frase que fecha o ciclo e convida
  a rever. Nada de "se inscreva" genérico.
- Frases curtas, para serem faladas, em ordem direta.
- Particularidades de cada rede: skills `viral-youtube-shorts`, `viral-tiktok-content` e
  `viral-instagram-reels`. Legenda e hashtags: `viral-captions-and-ctas` (3 a 5 hashtags do assunto,
  sem #fyp).

## Imagem de cada cena

O campo `visual` é o prompt da imagem, **em inglês** e concreto: assunto, cenário, luz e enquadramento.
O estilo do canal (`[imagens].estilo_visual`) e a regra "sem texto" são acrescentados pelo `studio`.
Não peça rostos de pessoas reais, marcas, logotipos nem texto na imagem. Em cenas históricas,
descreva a época ("1900s", "Victorian era") e os objetos, não pessoas famosas.

O gerador de imagens desenha letras e números errados em qualquer objeto que costuma ter texto (placa,
multa, painel, tela, documento, rótulo, embalagem, mostrador): troque por objetos sem escrita (no
lugar da multa, a luz de uma viatura; no lugar do painel, o ponteiro sozinho ou moedas saindo do
escapamento).

No lugar de `visual`, dá para usar `"imagem": "caminho/arquivo.png"` ou `"video": "caminho/clipe.mp4"`
com material próprio ou licenciado.

Não peça mapas, fronteiras nem bandeiras no `visual`: o gerador erra esses desenhos e o `validar`
barra o roteiro. Mapa vem do campo `mapa` (abaixo). Bandeira não entra em imagem nenhuma.

## Mapas

Para mostrar onde fica um lugar, troque `visual` por `mapa`. O `studio` desenha o mapa com contornos
reais (Natural Earth, domínio público), sem custo por vídeo:

```json
"mapa": {"destacar": ["RUS", "USA"], "regiao": [-178, 62, -160, 69],
         "pontos": [{"lonlat": [-169.0, 65.77], "texto": "Ilhas Diomedes"}]}
```

| Campo | O que faz |
|---|---|
| `destacar` | pinta países (código de 3 letras, ex.: `BRA`) ou estados do Brasil (ex.: `BR-SP`), cada um de uma cor |
| `mover` | `[{"pais": "BRA", "para": "JPN"}]` leva o contorno, no tamanho real, até outro lugar ou até `[longitude, latitude]` |
| `ocultar` | lugares que somem do mapa (viram mar) |
| `pontos` | `[{"lonlat": [longitude, latitude], "texto": "Altamira"}]`: cidades, ilhas, estreitos |
| `rotulos` | nomes escritos no mapa, por `lugar` ou `lonlat`. Sem o campo, os lugares destacados e movidos ganham o nome; com `[]`, nenhum nome |
| `regiao` | `[oeste, sul, leste, norte]` em graus. Sem ela, o mapa enquadra o que foi destacado, movido ou marcado |
| `divisas` | `true` mostra as divisas dos estados do Brasil |
| `projecao` | `"plana"` (padrão, o mapa da escola) ou `"globo"` (a Terra vista do espaço, boa para "onde fica") |

- Códigos: `python -m studio paises japão` (busca por nome ou código).
- Coordenadas: confira numa fonte (a Wikipédia traz no topo da página de cada lugar). Longitude
  primeiro; oeste e sul são negativos.
- Antes de produzir, desenhe e olhe cada mapa: `python -m studio mapa canais/<canal>/data/rascunhos/<id>.json`
  (as imagens ficam em `producao/<canal>/<id>/previa/`). Confira se o lugar certo está no meio, se os nomes
  não se cobrem e se nada importante ficou atrás das legendas.
- "E se dois países trocassem de lugar": faça duas cenas, uma para cada país levado (`mover` mais o
  `ocultar` do país que sai). Num mapa só, o mundo inteiro aparece e os dois países ficam pequenos
  demais no celular.
- Ilhas muito pequenas não aparecem nos contornos (a escala é de 1:50 milhões): marque com `pontos`.
- Varie: alterne mapas com imagens; mapa em toda cena cansa.

## Capa

Todo vídeo fecha com um cartão de 0,6 s com o título em letras grandes sobre a imagem de uma cena
(`producao/<canal>/<id>/capa.png`); esse quadro vira a capa no TikTok e no Instagram. Pedido do dono.

- Sem o campo `capa`, vale o título sobre a cena 1. Com `"cena": N`, a imagem é a da cena N: escolha a
  mais forte e que tenha a ver com o título.
- Em amarelo: as palavras entre `*asteriscos*` em `capa.texto`. Sem marca, o número e a palavra
  seguinte ("4 fusos") ou, sem número, a última palavra. Destaque o que dá curiosidade.
- Até 55 caracteres: título maior que isso deixa a letra pequena; ponha uma versão curta em `capa.texto`.
- Com `[video.mascote].pose_capa` no config (no Lab do Faísca, apontando), o mascote aparece na capa no
  mesmo lugar do vídeo e o título sobe para o espaço acima dele: quanto mais curto, maior a letra.

**Gancho na tela** (com `[video].gancho_na_tela = true` no config do canal): o mesmo texto da capa aparece
escrito, inteiro, durante toda a cena 1, desde o primeiro quadro, no lugar da legenda. Quem vê sem som
entende a pergunta na hora. Por isso o texto da capa tem de ser a pergunta da cena 1 (pode ser uma versão
mais curta), com o destaque na palavra que dá curiosidade. O texto ocupa mais ou menos de 25% a 50% da altura
da tela. Se a cena 1 for um mapa, os nomes do mapa desviam do texto e podem sumir nessa cena: use um mapa que
se entende sem nomes, ou uma imagem, e olhe a `abertura.png` que o comando `mapa` salva para ver se o lugar
destacado não ficou escondido atrás da pergunta.

## Mascote e balão de fala

Nos canais com mascote (`[video.mascote]` no config) e legenda em balão (`[video].legenda_estilo = "balao"`),
como o Lab do Faísca, o mascote fica embaixo, num canto, e a narração aparece num balão que sai dele,
uma frase (ou meia frase) por vez.

- `pose` (opcional, em cada cena): a pose do mascote, ou uma lista de poses que dividem a cena em partes
  iguais (`["surpreso", "joinha"]`). Os nomes são os dos arquivos de `[video.mascote].imagens`; no Lab
  do Faísca: apontando, explicando, surpreso, joinha, pensando, acenando, nervoso, olhala. Sem `pose`,
  o `studio` escolhe: apontando no gancho, pensando na cena que termina em pergunta, surpreso na
  resposta, explicando e apontando no meio, acenando no fim. Escolha pelo que a fala sente: susto,
  surpreso; dúvida, pensando; dica certa, joinha; "olha isso", olhala; perigo ou erro, nervoso.
- `destaques` (opcional, em cada cena): palavras da narração daquela cena que ganham cor no balão. Em
  lista, na cor padrão do canal (`["gasta mais"]`), ou com a cor de cada uma
  (`{"gasta mais": "vermelho", "engatado": "verde"}`). Cores em `[video.balao.cores]`: vermelho para o
  que dá errado, verde para o certo, azul para números e regras, laranja para o assunto, roxo e cinza.
  Uma ou duas por cena, só no que importa. O `validar` avisa se a palavra não está na narração da cena.
- O mascote e o balão cobrem o terço de baixo da tela, do lado do mascote: no `visual`, ponha o assunto
  no meio ou em cima ("subject in the upper half of the frame").

## Formato do arquivo

Salve em `canais/<canal>/data/rascunhos/<id>.json`. O id usa letras minúsculas, números e hífen
(ex.: `misterio-farol-flannan`). Modelos completos: `exemplos/roteiro-geografia.json` (com mapas) e
`exemplos/roteiro-exemplo.json`.

| Campo | Regra |
|---|---|
| `id`, `idioma`, `nicho` | `idioma` e `nicho` iguais aos do `canais/<canal>/config.toml` |
| `formato`, `tipo_gancho` | os da pauta (lista de valores na skill `canal-pesquisa`) |
| `titulo` | até 100 caracteres; diz o assunto e cria curiosidade, sem prometer o que o vídeo não entrega |
| `legenda` | 1 a 3 frases; a primeira precisa funcionar sozinha |
| `hashtags` | 3 a 5, com `#` |
| `cenas` | lista de `{"narracao": "...", "visual": "..."}` ou `{"narracao": "...", "mapa": {...}}` |
| `fontes` | URLs conferidas; obrigatório, exceto com `"ficcao": true` |
| `hipotese` | o que este vídeo testa, quando for um dos 30% de teste |
| `capa` | opcional: `{"texto": "Por que o Brasil tem *4 fusos*?", "cena": 2}` (veja "Capa") |
| `pose`, `destaques` | opcionais, em cada cena, nos canais com mascote e balão (veja "Mascote e balão de fala") |
| `tela`; `passo` e `enquete` nas cenas | só no modo animação (veja "Modo animação") |

## Validar

`python -m studio validar canais/<canal>/data/rascunhos/<id>.json`

O `validar` também confere se o roteiro é do canal desta conversa (pasta, idioma e nicho).
Corrija todos os erros e leia os avisos (gancho longo, duração no limite, formato e gancho repetidos
nos últimos vídeos). Se a trava de variação apontar semelhança com um vídeo anterior, mude o ângulo,
a estrutura e o gancho; trocar sinônimos não basta.

Ao usar uma pauta, marque-a como "roteiro" na coluna Status de `canais/<canal>/data/pautas.md`.

## Modo animação

Com `[video] modo = "animacao"`, cada quadro é desenhado em código, como nos vídeos que o Lab do Faísca já
publicou: fundo claro com o cenário do assunto, desenhos que se mexem no meio da tela, as pílulas
numeradas dos passos no topo, cabeçalho e descrição em cartões, selos, a enquete SIM/NÃO, o CTA, o Faísca
com o balão de fala embaixo à direita e efeitos sonoros, sem música. Não há imagens geradas nem mapas, e
a capa é o primeiro quadro (o gancho já escrito na tela).

Cada vídeo tem dois arquivos em `canais/<canal>/data/rascunhos/`: `<id>.json` (o roteiro) e `<id>.py` (os
desenhos). Modelos completos: `exemplos/roteiro-animacao.json` e `exemplos/roteiro-animacao.py` (a banguela
na serra, o vídeo do kit de design do dono). O exemplo tem `"exemplo": true` e o `produzir` o recusa:
copie, troque o id, tire essa marca e escreva o vídeo novo.

### Estrutura: gancho, passos, enquete e fim

Cada cena tem `passo`:

- `"passo": 0`: o gancho, uma cena só, a pergunta ou o mito ("Você desce a serra na banguela pra
  economizar gasolina... economiza mesmo?").
- `"passo": 1` a `N`: os passos da resposta (o formato do canal usa 4; aceita de 2 a 5). Um passo pode
  ter mais de uma cena. Cada passo é uma ideia: o consumo, a multa, o freio, o certo.
- No último passo, uma cena com `"enquete": true`: a pergunta para comentar ("Você já desceu na
  banguela? Comenta aí: sim ou não.").
- `"passo": "fim"`: a última fala, curta, que emenda no começo do vídeo (o vídeo roda em loop): "Agora
  você sabe o que acontece quando..." puxa de volta para a pergunta do gancho.

A duração segue `duracao_alvo_seg` do config.

### O que fica escrito na tela (`tela`)

```json
"tela": {
  "gancho": {"pilula": "DESCE A SERRA NA BANGUELA PRA ECONOMIZAR...", "pergunta": "ECONOMIZA MESMO?",
             "no_final": "NO FINAL: O QUE ACONTECE COM SEU FREIO!"},
  "passos": [
    {"pilula": "CONSUMO", "titulo": "O CONSUMO", "cor": "roxo",
     "descricao": ["Engatado, a injeção *corta a gasolina*.", "Na banguela, ela *queima em marcha lenta*."],
     "selo": {"texto": "GASTA MAIS!", "quando": "gasta", "ate": "engatado"},
     "rotulos": [{"texto": "mito do tempo do carburador", "quando": "queimando+0.5", "pos": [230, 1176]}]}
  ],
  "enquete": "VOCÊ JÁ DESCEU NA BANGUELA?",
  "fim": {"descricao": ["Vai pegar *estrada* no fim de ano?", "*Manda pra quem dirige*!"],
          "selo": "SEGUE O FAÍSCA!"}
}
```

| Campo | O que é |
|---|---|
| `gancho` | `pilula` (a situação, em cima), `pergunta` (2 ou 3 palavras em letra grande) e `no_final` (a promessa do fim do vídeo). Já aparecem no primeiro quadro: são a capa |
| `passos[].pilula` | 1 ou 2 palavras curtas: as pílulas de todos os passos dividem a linha do topo |
| `passos[].titulo` | o cabeçalho do passo |
| `passos[].cor` | roxo, azul, vermelho, verde, cinza, laranja, amarelo ou `#RRGGBB`. Sem ela, a ordem é roxo, azul, vermelho, verde, cinza. Verde é bom para "o certo" |
| `passos[].descricao` | 1 ou 2 linhas; `*palavras*` saem na cor do passo. O `validar` acusa a linha que não cabe |
| `passos[].selo` | o carimbo do passo (até umas 20 letras): texto ou `{"texto", "quando", "ate", "cor", "tamanho"}` |
| `passos[].rotulos` | textos pequenos que explicam partes do desenho: texto ou `{"texto", "quando", "ate", "pos": [x, y], "alvo": [x, y], "tamanho"}`. `pos` é o canto de cima à esquerda; com `alvo`, uma linha liga o rótulo ao ponto do desenho |
| `enquete` | a pergunta do cartão SIM/NÃO (até umas 30 letras) |
| `fim` | `descricao` (1 ou 2 linhas: o convite para mandar o vídeo), `selo` e, se quiser, `titulo`. Sem `selo` e `titulo`, valem os de `[video.animacao]` no config |

`quando` e `ate` marcam quando o selo ou o rótulo entra e sai: uma palavra da fala daquele passo
(`"gasta"`; `"engatado#2"`, a segunda vez; `"queimando+0.5"`, meio segundo depois) ou um número
(segundos depois do começo do passo). Sem `quando`, o selo entra perto do meio do passo.

Nas cenas, `pose` aceita "nome@palavra" para trocar a pose do Faísca quando a palavra é dita:
`["apontando", "pensando@economiza"]`. Sem `@`, as poses dividem a cena em partes iguais; sem `pose`, o
`studio` escolhe (e põe "pensando" na enquete). `destaques` funciona como no modo imagens. As cenas não
têm `visual` nem `mapa`.

### Os desenhos (`<id>.py`)

O módulo é Python com os nomes abaixo já prontos (não precisa de `import`). Ele define:

- `FUNDO = tela_svg('...')`: o cenário de todas as cenas, em SVG de 1080x1920 (a estrada na serra, a
  cozinha, o céu). Claro e simples: os textos e os desenhos ficam por cima.
- `gancho(q, t, c)`: o desenho do gancho. Precisa estar completo no primeiro quadro, que é a capa.
- `passo_1(q, t, c)` até `passo_N(q, t, c)`: o desenho de cada passo.
- Opcionais: `fim(q, t, c)` (sem ela, o fim repete o gancho, o que fecha o loop) e `sons(por)`.

`q` é o quadro (imagem RGBA, já com o FUNDO), `t` é o segundo do vídeo e `c` é o passo: `c.ini`, `c.fim`,
`c.cor`, `c.k` e `c.t("palavra")`, o segundo em que a palavra começa na fala do passo. As funções rodam em
cada quadro: monte as peças (`png(svg(...))`) no começo do módulo, fora delas.

| Nomes prontos | Para quê |
|---|---|
| `W`, `H`, `FPS`, `OUT`, `OUTC`, `LARANJA`, `AZUL`, `ROXO`, `VERMELHO`, `VERDE`, `CINZA`, `AMARELO`, `CORES`, `rgb()` | medidas e as cores do design (`OUT` é o contorno escuro de tudo) |
| `T("palavra")`, `S[k]`, `S["fim"]`, `FIM`, `PASSOS`, `PASSO[k]` | tempos: a palavra em toda a fala, o começo de cada passo e do CTA, o fim do vídeo, o número de passos e o `c` de cada passo (útil em `sons`) |
| `svg(w, h, corpo)`, `png(codigo)`, `tela_svg`, `esc` | desenhar em SVG e virar imagem (com cache) |
| `colar(q, img, cx, cy, escala, rot, alfa)`, `blit`, `misturar`, `com_alfa`, `sobre(q)` | pôr as peças no quadro (`with sobre(q) as d:` desenha com o ImageDraw por cima) |
| `pop`, `popout`, `janela`, `tremida`, `ease_out_back`, `ease_out_cubic`, `ease_in_out`, `ease_in`, `ease_in_out_sine`, `clamp`, `lerp` | movimento: entrar com pulinho, sair, tremer, suavizar |
| `setas`, `nuvens`, `brilhos`, `rotulo`, `selo`, `rotulo_em`, `selo_em`, `fredoka`, `luckiest`, `VEU`, `ESCURO` | peças do design: setas grossas, nuvens que andam, estrelinhas, rótulos e selos extras, as fontes, o véu branco que clareia o fundo nos passos |
| `ICONE["nome"]` | ícones do canal (`canais/<canal>/marca/icones/`): compartilhar, x, certo, pergunta, carro, termometro, brilho, bum, fumaca, poeira |
| `Image`, `ImageDraw`, `ImageFilter`, `np`, `math`, `random` | Pillow, numpy e o Python de sempre |
| `blip`, `click`, `chime`, `ping`, `thump`, `boom`, `whoomp`, `twang`, `hiss`, `jet`, `power_down`, `sizzle`, `zap`, `plop`, `cheer`, `gasp`... | efeitos sonoros sintetizados (a lista completa está em `studio/efeitos.py`) |

Em `sons(por)`, `por(som, segundo)` põe um efeito no vídeo. Os sons do design (transições, pílulas, selos,
rótulos, enquete, CTA, trocas de pose) o `studio` já põe: o módulo só acrescenta os dos desenhos. Deixe
os efeitos baixos (volume até uns 0,1): a voz precisa ficar pelo menos 10 dB acima, e o `produzir` avisa
onde não ficou.

Regras do design:

- O desenho do passo fica no meio da tela, entre y 560 e 1450 mais ou menos: em cima ficam as pílulas, o
  cabeçalho e a descrição; embaixo, a faixa escura, o selo e o Faísca à direita.
- O movimento acompanha a fala: cada peça entra quando a palavra dela é dita (`c.t("corta")`).
- Cada vídeo tem desenhos próprios, feitos para o assunto (regra 2, variação de verdade). Não reaproveite
  o módulo de outro vídeo trocando só os nomes.
- Só desenhos feitos em código e os ícones do canal: nada de logotipos, marcas, personagens de outros
  criadores ou fotos (regra 5).

### Conferir antes de pedir a narração

1. `python -m studio validar canais/<canal>/data/rascunhos/<id>.json` confere o campo `tela`, a ordem dos
   passos, as palavras de `quando`, `ate` e `pose@`, se os textos cabem, e desenha um quadro de cada parte
   com o módulo. Erro no módulo aparece com o nome da função e a linha.
2. `python -m studio previa canais/<canal>/data/rascunhos/<id>.json` salva a folha com os quadros principais
   em `producao/<canal>/<id>/previa/folha.png`, com os tempos estimados. Olhe a folha: textos legíveis,
   desenhos no lugar, nada escondido atrás do Faísca ou do balão. `--quadros 0,4.5,12` escolhe os
   segundos. Com a narração gravada, `--audio <mp3>` usa os tempos reais, e `--audio <mp3> --video` faz o
   vídeo inteiro com som (`previa.mp4`), sem registrar nada.
