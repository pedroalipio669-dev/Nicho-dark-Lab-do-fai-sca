---
name: canal-desempenho
description: Coleta as métricas dos vídeos publicados (Buffer e Windsor.ai), gera o relatório de aprendizado e atualiza o playbook do canal (canais/<canal>/data/playbook.md) com o que fazer mais e o que evitar, para que os próximos roteiros se corrijam. Use todo dia antes de escrever roteiros e quando o dono perguntar como os vídeos estão indo.
---

# Métricas e aprendizado

`<canal>` é o canal desta conversa (`python -m studio usar` mostra qual é). Os comandos do `studio` já trabalham nele.

## 1. Coletar

1. `python -m studio coletar-metricas`
   Traz do Buffer views, curtidas, comentários, compartilhamentos e salvamentos das três redes e, no
   TikTok e no Instagram, o tempo médio assistido (que vira a porcentagem em `retencao_media_pct`).
   Também atualiza a situação dos vídeos agendados. O Buffer atualiza os números uma vez por dia (até
   24 h de atraso) e para 30 dias depois do envio (90 no YouTube). A falha de um vídeo não para os
   outros; os que falharem entram na coleta do dia seguinte.
2. Retenção do YouTube pelo Windsor.ai, se o conector estiver disponível nesta sessão:
   - `get_connectors` para achar a conta do canal. Se houver mais de uma conta do YouTube, use o id de
     `[metricas].windsor_conta_youtube` no `canais/<canal>/config.toml`; se estiver vazio, pergunte ao dono qual é a
     conta do canal e grave o id lá.
   - `get_data` com `connector="youtube"`, `accounts=[<id>]`, `date_preset="last_30d"` (o acesso de
     teste só cobre 30 dias) e `fields=["video", "creator_content_type", "views", "engaged_views",
     "likes", "comments", "shares", "average_view_percentage", "average_view_duration",
     "subscribers_gained"]`. Sem campo de data, vem uma linha por vídeo com o total do período.
   - Grave a lista de linhas (`data`) num arquivo JSON temporário e rode
     `python -m studio registrar-youtube <arquivo>`. Só entram os vídeos publicados por este projeto.
3. `python -m studio aprender` e leia `canais/<canal>/data/aprendizados/<data>.md`.

## 2. Interpretar

- **Nota:** compara as views de cada vídeo, medidas logo depois de 48 h no ar, com a média da mesma
  rede (0 = na média, +1 = bem acima, -1 = bem abaixo). Assim os vídeos antigos não levam vantagem.
- **Evidência:** forte (8 ou mais vídeos), média (4 a 7) ou fraca (1 a 3). Com evidência fraca, trate
  como pista e programe mais testes; não mude a estratégia.
- **Retenção do YouTube** (porcentagem média assistida; passa de 100% quando as pessoas reveem).
  Referência prática, não oficial: abaixo de 50% o gancho ou o meio estão perdendo gente; 70% ou mais
  é bom. A melhor referência é a média do próprio canal. No TikTok e no Instagram, a mesma conta sai
  do tempo médio assistido que o Buffer traz (coluna `retencao_media_pct` do `canais/<canal>/data/metricas.csv`).
- **Compartilhamentos e salvamentos por view** pesam muito no TikTok e no Instagram: um vídeo com views
  médias e muitos compartilhamentos traz uma fórmula para repetir.
- **Reprovações do dono** são o sinal mais direto do que ele não quer.

## 3. Corrigir os próximos vídeos

Atualize `canais/<canal>/data/playbook.md`:

- **Fórmulas que funcionam:** nota de +0,3 ou mais com evidência média ou forte, com números e data.
- **Evitar:** nota de -0,3 ou menos com evidência média ou forte, e o que o dono reprovou.
- **Testes em andamento:** feche as hipóteses que já têm 4 ou mais vídeos (confirmada ou não) e abra as próximas.
- **Ajustes de configuração:** mude o `canais/<canal>/config.toml` quando os dados mostrarem (faixa de
  `duracao_alvo_seg`, `horarios`, `estilo_visual`, `volume_musica`) e registre em "Histórico de
  decisões", com data e motivo. Mudanças grandes (nicho, idioma, voz, frequência) você propõe ao dono
  e espera a decisão.

As pautas e os roteiros seguintes partem do playbook atualizado: é assim que os vídeos se corrigem.

## 4. Resumo para o dono

Até seis linhas: o vídeo que foi melhor e o que foi pior (com o número que importa), o que mudou no
playbook e o que vai ser testado agora.
