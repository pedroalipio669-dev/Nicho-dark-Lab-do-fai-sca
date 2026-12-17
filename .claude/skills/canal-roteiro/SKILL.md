---
name: canal-roteiro
description: Escreve roteiros do canal dark no formato JSON do projeto (canais/<canal>/data/rascunhos/<id>.json), com gancho forte, fatos conferidos com fontes, prompts de imagem, mapas corretos e variação em relação aos vídeos anteriores, e valida com o studio. Use ao criar os vídeos do dia, quando o dono pedir um roteiro novo ou mudanças num roteiro.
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

## Estrutura: 60 a 90 s, 6 a 10 cenas

A faixa de duração vem de `duracao_alvo_seg` no `canais/<canal>/config.toml` (cerca de 2,6 palavras por segundo em
português: 160 a 230 palavras).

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

## Validar

`python -m studio validar canais/<canal>/data/rascunhos/<id>.json`

O `validar` também confere se o roteiro é do canal desta conversa (pasta, idioma e nicho).
Corrija todos os erros e leia os avisos (gancho longo, duração no limite, formato e gancho repetidos
nos últimos vídeos). Se a trava de variação apontar semelhança com um vídeo anterior, mude o ângulo,
a estrutura e o gancho; trocar sinônimos não basta.

Ao usar uma pauta, marque-a como "roteiro" na coluna Status de `canais/<canal>/data/pautas.md`.
