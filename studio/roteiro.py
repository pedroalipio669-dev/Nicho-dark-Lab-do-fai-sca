"""Roteiros: formato, validação e trava de variação.

Desde 2025 (e de novo em julho de 2026) o YouTube corta a monetização de vídeos "genéricos,
repetitivos ou feitos por template, com pouca variação entre um e outro". A trava de variação
compara cada roteiro novo com os anteriores e barra textos, ganchos e títulos parecidos demais.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

FORMATOS = {
    "lista", "historia", "mito-vs-fato", "pergunta-resposta", "pov", "comparacao",
    "linha-do-tempo", "ranking", "explicacao", "antes-e-depois",
}
GANCHOS = {
    "pergunta", "choque", "contradicao", "promessa", "curiosidade", "numero", "segredo", "desafio",
}
PALAVRAS_POR_SEGUNDO = {"pt": 2.6, "en": 2.7, "es": 2.8}
# O gerador de imagens desenha mapas, bandeiras e fronteiras errados; mapas de verdade vêm do campo "mapa".
PEDE_MAPA = re.compile(r"\b(maps?|flags?|borders?|mapas?|bandeiras?|fronteiras?)\b", re.IGNORECASE)
CAMPOS = ("id", "idioma", "nicho", "formato", "tipo_gancho", "titulo", "legenda", "cenas")


def carregar(caminho: str | Path) -> dict:
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def tokens(texto: str) -> list[str]:
    return re.findall(r"\w+(?:['’]\w+)?", texto.lower())


def narracao(roteiro: dict) -> str:
    return " ".join(str(c.get("narracao", "")).strip() for c in roteiro["cenas"])


def duracao_estimada(roteiro: dict) -> float:
    pps = PALAVRAS_POR_SEGUNDO.get(str(roteiro.get("idioma", "pt"))[:2], 2.6)
    return len(tokens(narracao(roteiro))) / pps


def _ngramas(toks: list[str], n: int) -> set[tuple]:
    return {tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def similaridade(a: str, b: str, n: int = 3) -> float:
    """Sobreposição de sequências de n palavras (0 = nada em comum, 1 = idênticos)."""
    A, B = _ngramas(tokens(a), n), _ngramas(tokens(b), n)
    if not A or not B:
        return 0.0
    return len(A & B) / len(A | B)


def validar_poses_e_destaques(cenas: list[dict], cfg_video: dict) -> tuple[list[str], list[str]]:
    """Confere `pose` (a pose do mascote na cena) e `destaques` (as palavras em cor no balão de fala)."""
    from . import balao
    erros, avisos = [], []
    nomes = [Path(a).stem for a in ((cfg_video.get("mascote") or {}).get("imagens") or [])]
    em_balao = cfg_video.get("legenda_estilo", "faixa") == "balao"
    for i, c in enumerate(cenas, 1):
        pose = c.get("pose")
        if pose is not None:
            lista = [pose] if isinstance(pose, str) else pose
            if not isinstance(lista, list) or not lista or not all(isinstance(p, str) and p for p in lista):
                erros.append(f'Cena {i}: "pose" deve ser o nome de uma pose do mascote ou uma lista de nomes, '
                             'ex.: "surpreso" ou ["pensando", "surpreso"].')
            elif not nomes:
                avisos.append(f"Cena {i}: o canal não tem mascote ([video.mascote] no config.toml); a pose fica "
                              "de fora.")
            else:
                # no modo animação, "pose@palavra" troca a pose quando a palavra é dita
                faltam = [p for p in (x.partition("@")[0].strip() for x in lista) if p not in nomes]
                if faltam:
                    erros.append(f"Cena {i}: a pose {', '.join(faltam)} não existe. "
                                 f"Poses do mascote: {', '.join(nomes)}.")
        destaques = c.get("destaques")
        if destaques is None:
            continue
        if isinstance(destaques, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in destaques.items()):
            itens = list(destaques.items())
        elif isinstance(destaques, list) and all(isinstance(x, str) for x in destaques):
            itens = [(x, None) for x in destaques]
        else:
            erros.append(f'Cena {i}: "destaques" deve ser uma lista de trechos da narração, ex.: ["banguela"], ou '
                         'um objeto com a cor de cada um, ex.: {"gasta mais": "vermelho"}.')
            continue
        if not em_balao:
            avisos.append(f"Cena {i}: os destaques só aparecem com legenda_estilo = \"balao\" no config.toml.")
        narracao_cena = [balao.normal(p) for p in str(c.get("narracao", "")).split()]
        for trecho, nome in itens:
            if nome is not None and not balao.cor_valida(nome, cfg_video):
                erros.append(f'Cena {i}: a cor "{nome}" do destaque "{trecho}" não existe. Cores: '
                             f"{', '.join(balao.cores(cfg_video))} (ou #RRGGBB).")
            toks = [balao.normal(p) for p in str(trecho).split() if balao.normal(p)]
            n = len(toks)
            if not n or not any(narracao_cena[j:j + n] == toks for j in range(len(narracao_cena) - n + 1)):
                avisos.append(f'Cena {i}: o destaque "{trecho}" não aparece igual na narração da cena e fica sem cor.')
    return erros, avisos


def validar(roteiro: dict, cfg: dict, historico: list[dict] = ()) -> tuple[list[str], list[str]]:
    """Devolve (erros, avisos). Erros impedem a produção; avisos são recomendações.

    `historico` são os roteiros anteriores, do mais recente para o mais antigo.
    """
    erros, avisos = [], []
    faltando = [c for c in CAMPOS if not roteiro.get(c)]
    if faltando:
        return [f"Campos obrigatórios faltando: {', '.join(faltando)}."], []

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", str(roteiro["id"])):
        erros.append("O id deve ter só letras minúsculas, números e hífens (ex.: 2026-12-04-farol-perdido).")
    if roteiro["formato"] not in FORMATOS:
        erros.append(f"Formato '{roteiro['formato']}' não existe. Use um destes: {', '.join(sorted(FORMATOS))}.")
    if roteiro["tipo_gancho"] not in GANCHOS:
        erros.append(f"Tipo de gancho '{roteiro['tipo_gancho']}' não existe. "
                     f"Use um destes: {', '.join(sorted(GANCHOS))}.")

    cenas = roteiro["cenas"]
    animado = cfg.get("video", {}).get("modo") == "animacao"  # os desenhos ficam no módulo do vídeo
    if not 3 <= len(cenas) <= 14:
        erros.append(f"O roteiro tem {len(cenas)} cenas; use de 3 a 14.")
    for i, c in enumerate(cenas, 1):
        if not str(c.get("narracao", "")).strip():
            erros.append(f"A cena {i} está sem narração.")
        if animado:
            continue
        if not (c.get("visual") or c.get("imagem") or c.get("video") or c.get("mapa")):
            erros.append(f"A cena {i} está sem visual (descrição em 'visual', mapa em 'mapa' ou arquivo em "
                         "'imagem'/'video').")
        if c.get("mapa") is not None and not (c.get("imagem") or c.get("video")):
            from . import mapas
            erros += [f"Cena {i}: {e}" for e in mapas.validar(c["mapa"])]
        elif c.get("visual") and not (c.get("imagem") or c.get("video")) and PEDE_MAPA.search(str(c["visual"])):
            erros.append(f"A cena {i} pede mapa, bandeira ou fronteira ao gerador de imagens, que erra esses "
                         "desenhos. Para mapa, use o campo 'mapa'; para o resto, descreva outra cena.")
    erros_cena, avisos_cena = validar_poses_e_destaques(cenas, cfg.get("video", {}))
    erros += erros_cena
    avisos += avisos_cena
    capa = roteiro.get("capa")
    if capa is not None:
        if not isinstance(capa, dict):
            erros.append('O campo "capa" deve ser um objeto, ex.: {"texto": "Por que o Brasil tem *4 fusos*?", '
                         '"cena": 2}.')
        else:
            n = capa.get("cena", 1)
            if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= len(cenas):
                erros.append(f"capa.cena deve ser o número de uma cena, de 1 a {len(cenas)}.")
            if "texto" in capa and not str(capa["texto"]).strip(" *"):
                erros.append("capa.texto está vazio; apague o campo para a capa usar o título.")
            elif str(capa.get("texto", "")).count("*") % 2:
                erros.append("capa.texto tem um * sem par: o destaque abre e fecha com *, ex.: *4 fusos*.")
    if erros:
        return erros, avisos

    palavras_gancho = len(tokens(cenas[0]["narracao"]))
    if palavras_gancho > 22:
        erros.append(f"O gancho (cena 1) tem {palavras_gancho} palavras. Corte para no máximo 16: "
                     "ele precisa prender nos dois primeiros segundos.")
    elif palavras_gancho > 16:
        avisos.append(f"O gancho tem {palavras_gancho} palavras; o ideal é até 16.")

    dmin, dmax = cfg["canal"]["duracao_alvo_seg"]
    dur = duracao_estimada(roteiro)
    if dur < dmin * 0.85 or dur > dmax * 1.15:
        erros.append(f"Duração estimada de {dur:.0f} s, fora da faixa de {dmin} a {dmax} s.")
    elif not dmin <= dur <= dmax:
        avisos.append(f"Duração estimada de {dur:.0f} s, um pouco fora da faixa de {dmin} a {dmax} s.")

    if len(roteiro["titulo"]) > 100:
        erros.append("O título passa de 100 caracteres, o limite do YouTube.")
    if float(cfg.get("video", {}).get("capa_seg", 0.6) or 0) > 0 and not animado:
        from . import capa as _capa
        n_capa = len(_capa.texto(roteiro).replace("*", ""))
        if n_capa > _capa.CARACTERES_IDEAL:
            avisos.append(f"O texto da capa tem {n_capa} caracteres; acima de {_capa.CARACTERES_IDEAL} a letra "
                          "fica pequena. Ponha em capa.texto uma versão curta do título.")
    if len(roteiro["legenda"]) > 2000:
        erros.append("A legenda passa de 2.000 caracteres; com as hashtags, estoura o limite das redes.")
    hashtags = roteiro.get("hashtags", [])
    if any(not str(h).startswith("#") for h in hashtags):
        erros.append("Toda hashtag deve começar com #.")
    if len(hashtags) > 5:
        avisos.append("Mais de 5 hashtags; as redes recomendam de 3 a 5.")
    if not roteiro.get("ficcao") and not [f for f in roteiro.get("fontes", []) if str(f).startswith("http")]:
        erros.append("Inclua ao menos um link em 'fontes' que comprove os fatos do roteiro, "
                     "ou marque \"ficcao\": true se for uma história inventada.")

    # trava de variação
    texto = narracao(roteiro)
    recentes = list(historico)[:30]
    for ant in recentes:
        s = similaridade(texto, narracao(ant))
        if s >= 0.30:
            erros.append(f"A narração está {s:.0%} igual à de '{ant['id']}'. Vídeos repetitivos são "
                         "desmonetizados; reescreva com outro ângulo.")
        elif s >= 0.15:
            avisos.append(f"A narração lembra a de '{ant['id']}' ({s:.0%} de trechos em comum).")
        if similaridade(cenas[0]["narracao"], ant["cenas"][0]["narracao"], n=2) >= 0.5:
            erros.append(f"O gancho está quase igual ao de '{ant['id']}'.")
        st = similaridade(roteiro["titulo"], ant["titulo"], n=1)
        if st >= 0.8:
            erros.append(f"O título está quase igual ao de '{ant['id']}'.")
        elif st >= 0.6:
            avisos.append(f"O título lembra o de '{ant['id']}'.")
    combos = [(a.get("formato"), a.get("tipo_gancho")) for a in recentes[:5]]
    if combos.count((roteiro["formato"], roteiro["tipo_gancho"])) >= 3:
        avisos.append("Mesmo formato e tipo de gancho em 3 dos últimos 5 vídeos. Varie para não "
                      "parecer produção em série.")
    return erros, avisos
