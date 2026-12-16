---
name: canal-pesquisa
description: Pesquisa semanal do canal dark. Roda a pesquisa de nichos do YouTube Shorts nos mercados do config.toml do canal, acha os tipos de vídeo e formatos mais virais do nicho com a skill last30days, completa com tendências do TikTok e do Instagram, recomenda idioma e nicho no primeiro uso e monta as pautas da semana em canais/<canal>/data/pautas.md. Use toda segunda-feira, quando o dono pedir pesquisa de nichos ou "o que está bombando", e sempre que idioma ou nicho estiverem "a-definir" no config.toml do canal (canal novo).
---

# Pesquisa de nichos e pautas da semana

`<canal>` é o canal desta conversa (`python -m studio usar` mostra qual é). Os comandos do `studio` já trabalham nele.

## 1. Dados do YouTube Shorts

1. `python -m studio pesquisar --simular` e confira se a estimativa fica abaixo de `cota_max`.
   A cota do YouTube é de 10 mil unidades por dia e cada busca custa 100. A cota é uma só para todos os
   canais do projeto (a mesma chave): se outro canal já pesquisou hoje, pesquise só o mercado deste.
2. `python -m studio pesquisar`. Depois que o idioma estiver decidido, pesquise só o mercado do canal
   (`--mercados pt-BR`, por exemplo) e, uma vez por mês, os três, para ver se vale mudar.
3. Leia `canais/<canal>/data/pesquisa/<data>/relatorio.md`. O que importa:
   - **Nota:** junta demanda, abertura para canais pequenos, viralidade, diversidade e quanto o mercado paga.
   - **Canais pequenos e novos no topo:** sinal de que um canal novo consegue entrar.
   - **Provas:** Shorts de canais pequenos que estão bombando. Leia os títulos e anote padrões
     (tema, ângulo, gancho, duração). Não baixe nem reaproveite os vídeos.

## 2. O que está em alta no TikTok, no Instagram e no YouTube

A pesquisa do `studio` só enxerga o YouTube, e pela API. Complete com a skill `last30days` e com a busca na web.

### Vídeos mais virais do nicho (skill `last30days`)

Toda segunda. A skill (em `.claude/skills/last30days/`, do autor mvanhorn) traz os vídeos do nicho que
mais bombaram nos últimos 30 dias no TikTok e no Instagram. O objetivo é achar **os tipos de vídeo e os
formatos mais virais do nicho do canal** para as pautas da semana (pedido do dono em 2026-12-08).

**Preparar** (na nuvem, cada sessão começa do zero):

1. Grave as escolhas do dono, para a skill não abrir o assistente de primeiro uso: sem cookies do
   navegador, sem X (Twitter) e sem login no Reddit.
   ```
   mkdir -p ~/.config/last30days && chmod 700 ~/.config/last30days
   [ -s ~/.config/last30days/.env ] || printf 'SETUP_COMPLETE=true\nBROWSER_CONSENT=false\nFROM_BROWSER=off\n' > ~/.config/last30days/.env
   ```
2. TikTok e Instagram vêm pela ScrapeCreators. A chave está guardada no ambiente nicho-dark desde
   2026-12-08 (endereço `api.scrapecreators.com`, cabeçalho `x-api-key`) e nunca vai para arquivo:
   cada comando da skill leva `SCRAPECREATORS_API_KEY=via-ambiente`, que o ambiente troca pela chave
   de verdade (localmente, ela vem do `.env` do projeto). Acrescente ao arquivo acima
   `INCLUDE_SOURCES=tiktok,instagram,youtube_comments,tiktok_comments,instagram_comments`.
   Se a ScrapeCreators recusar a chave (erro 401 ou 403), pule esta parte e diga isso no resumo.
3. Na nuvem, não instale o yt-dlp: o YouTube barra a leitura feita daqui com um teste de robô
   (conferido em 2026-12-08). Os Shorts virais vêm do passo 1.

**Rodar:** chame a skill `last30days` e siga as instruções dela, com estes ajustes:

- Tema no idioma do canal, com as palavras que o público usa (ex.: geografia em pt-BR: "curiosidades de
  geografia", "mapa", "países"; no TikTok, hashtags como `geografia`, `curiosidades` e `mapas`).
- No Instagram, uma palavra só por busca (ex.: `geografia`): a busca de reels da ScrapeCreators falha
  com frases. O TikTok aceita frases.
- `--search tiktok,instagram`: o YouTube vem do passo 1; Reddit, X, Hacker News, Polymarket e GitHub
  ficam de fora.
- Vêm vídeos em espanhol também. Anote o idioma: formato de vídeo em outra língua vale como ideia, mas
  o retrato do nicho são os vídeos no idioma do canal.
- `--save-dir` numa pasta temporária fora do projeto: o banco de dados que a skill grava não vai para o git.
- Uma vez por mês, rode também em inglês (ex.: "geography facts shorts"), para ver formatos de fora que
  ainda não chegaram ao Brasil.
- O relatório da skill sai em inglês e é para você. Com o dono, fale como manda o CLAUDE.md.

**Anotar** em `canais/<canal>/data/pesquisa/<data>/virais.md`:

- os 10 vídeos de maior alcance (TikTok e Instagram pela skill, Shorts pelas Provas do passo 1), numa
  tabela: rede, link, idioma, views, formato, tipo de gancho, duração e estilo visual (mapa, imagem,
  pessoa falando, texto na tela...). Use os formatos e ganchos aceitos (seção 4);
  formato que não caiba em nenhum vira sugestão para o dono, não pauta;
- 3 a 5 padrões que se repetem (ex.: "um país desenhado sobre o outro para comparar o tamanho",
  "pergunta no título e resposta só no fim"), dizendo quais o canal ainda não testou;
- a pauta que cada padrão pode render.

**Regras:**

- Post e comentário mostram o que viralizou; não são fonte de fato. Os fatos dos roteiros seguem a
  skill `canal-roteiro`.
- Copie o formato, nunca o vídeo: nada de baixar, recortar ou refazer vídeo de outro criador, e cada
  vídeo do canal tem informação, gancho e estrutura próprios (regras 2 e 5 do CLAUDE.md).
- A ScrapeCreators dá 10 mil consultas grátis, e cada pesquisa gasta umas 10. Se ela avisar que
  acabaram, pare e avise o dono. Não ligue fontes pagas (X, xAI, Perplexity, OpenAI) sem ele decidir.
- Se a rede recusar um endereço (erro 403), não procure outro caminho: anote no resumo o que ficou de fora.
- Se a skill falhar, siga com a busca na web e diga isso no resumo.

### Busca na web

- temas, hashtags e sons em alta no TikTok e no Reels no país do canal
  (ex.: "TikTok Creative Center trending hashtags Brazil", "trending reels audio this week");
- datas e notícias da semana que rendem pauta no nicho (aniversários de eventos, descobertas, lançamentos);
- perguntas que o público faz (buscas relacionadas, fóruns, comentários de vídeos do nicho).

Use só páginas públicas. Se um site recusar o acesso, siga sem ele.

## 3. Primeiro uso: recomendar idioma e nicho

Monte para o dono uma comparação curta dos três mercados:

- a recomendação do relatório e os 3 melhores nichos de cada mercado, com os números;
- quanto cada mercado paga no Shorts (estimativas de terceiros, em US$ por mil views: EUA ~0,20,
  Brasil ~0,04, México ~0,035);
- no TikTok, o que vale é o país da conta: Brasil e México estão no Creator Rewards, que exige vídeos
  de 60 s ou mais, 10 mil seguidores e 100 mil views em 30 dias;
- o ponto prático: o dono aprova cada vídeo, então precisa entender o idioma escolhido;
- um alerta para nichos marcados com ⚠️.

Espere a decisão do dono. Depois grave `idioma` e `nicho` em `[canal]` no `canais/<canal>/config.toml`
e registre a decisão, com data e motivo, em "Histórico de decisões" no `canais/<canal>/data/playbook.md`.

## 4. Pautas da semana

Escreva em `canais/<canal>/data/pautas.md` uma tabela com `videos_por_dia × 7` linhas (mantenha as pautas
não usadas da semana anterior): data, tema, formato, tipo de gancho, hipótese e 1 ou 2 fontes iniciais.

- **70% fórmulas comprovadas:** o que o `canais/<canal>/data/playbook.md` lista em "Fórmulas que funcionam".
- **30% testes:** cada teste muda **uma** coisa (gancho, formato, faixa de duração, estilo visual ou
  horário) e diz na hipótese o que vai medir. Sem histórico ainda, espalhe os vídeos entre formatos
  e tipos de gancho para aprender rápido. Os testes partem primeiro dos padrões de `virais.md` que o
  canal ainda não testou.
- Varie os temas: nunca dois vídeos seguidos sobre o mesmo assunto.

Formatos aceitos: lista, historia, mito-vs-fato, pergunta-resposta, pov, comparacao, linha-do-tempo,
ranking, explicacao, antes-e-depois. Ganchos: pergunta, choque, contradicao, promessa, curiosidade,
numero, segredo, desafio.

## 5. Resumo para o dono

Até cinco linhas: nicho e mercado da semana, 2 ou 3 tendências ou formatos virais que entraram nas
pautas, os testes planejados e qualquer decisão que dependa dele.

Antes do resumo, salve no GitHub o relatório, o `virais.md`, as pautas e o playbook (seção "Salvar no GitHub" do CLAUDE.md).
