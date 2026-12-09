"""Conteúdo do museu: eras, glossário, sala dos formatos e visita guiada.

Mesma regra de lore.py: só fatos conhecidos ou o que os próprios arquivos dizem.
Os anos das faixas vêm do texto gravado dentro do módulo (créditos, datas,
copyright). Quando não há, usa-se um ano no nome do release (ex.: 'FIFA 2002').
"""
from __future__ import annotations

import html
import re
from collections import Counter
from urllib.parse import quote

from . import content_en as EN
from .i18n import is_en, tr

_YEAR = re.compile(r"(?<!\d)(19[89]\d|20[01]\d)(?!\d)")
_SHORT_YEAR = re.compile(r"(?:\(c\)|©|[-'’])\s?([89]\d)(?!\d)", re.I)   # "Purple Motion -93", "(c) 97"
_RIP = re.compile(r"extracted|ripped|keygenmusic|converted|pro-wizard|^\s*\d\d/\d\d/20\d\d\s*$", re.I)
_AUTHOR_CTX = re.compile(r"\(c\)|©|copyright|\bby\b|made|done|finish|compos|track(ed|ing)|written|"
                         r"releas|date|coded|music|tune|song|\d{4}\s*$", re.I)


def _line_years(line: str) -> list[int]:
    """Anos de uma linha, só quando ela tem cara de crédito/data (não de referência solta)."""
    found = [int(y) for y in _YEAR.findall(line)]
    found += [1900 + int(y) for y in _SHORT_YEAR.findall(line)]
    if not found:
        return []
    stripped = line.strip()
    if len(stripped) <= 12 or _AUTHOR_CTX.search(line):
        return [y for y in found if 1982 <= y <= 2019]
    return []


def track_year(t: dict) -> tuple[int | None, str]:
    """(ano, fonte). Fonte: 'arquivo' (texto do módulo) ou 'release' (nome do software)."""
    lines = [t.get("t", "")] + t.get("msg", "").splitlines()
    lines += [x for x in t.get("txt", []) if not _RIP.search(x)]
    years = [y for ln in lines for y in _line_years(ln)]
    if years:
        return max(years), "arquivo"
    years = [int(y) for y in _YEAR.findall(t.get("r", "")) if 1985 <= int(y) <= 2019]
    if years:
        return max(years), "release"
    return None, ""


# --------------------------------------------------------------------------
ERAS = [
    {
        "key": "origens", "span": (1982, 1989), "label": "1982–1989 · AS ORIGENS",
        "title": "As origens: cracktros no Commodore 64 e no Amiga",
        "text": [
            "No começo dos anos 80, quem crackeava jogos no Commodore 64 passou a colocar uma "
            "pequena intro antes do jogo: logotipo do grupo, texto rolando e música. Era a "
            "assinatura do cracker e o lugar de mandar 'greets' para os amigos. Nasceu a cracktro.",
            "O Amiga (1985) trouxe o chip de som Paula, com 4 canais de samples de 8 bits. Em 1987 "
            "o Ultimate Soundtracker, de Karsten Obarski, criou o formato MOD e a ideia de 'tracker': "
            "a música é escrita em tabelas (patterns) que rolam de cima para baixo.",
            "Daquelas intros nasceu a demoscene: grupos que passaram a fazer demos só para exibir "
            "código, arte e música, sem jogo nenhum.",
        ],
    },
    {
        "key": "trackers", "span": (1990, 1994), "label": "1990–1994 · A ERA DOS TRACKERS",
        "title": "A era dos trackers: Amiga no auge, PC chegando",
        "text": [
            "O ProTracker vira o padrão no Amiga. No PC, as placas de som abrem caminho para trackers "
            "próprios: Scream Tracker 3 (Future Crew, 1994, formato S3M) e FastTracker 2 (Triton, "
            "1994, formato XM).",
            "Second Reality, da finlandesa Future Crew, apresentada na Assembly de 1993, vira um dos "
            "demos mais famosos de todos os tempos. Seus músicos, Purple Motion e Skaven, estão neste "
            "acervo com faixas da época reaproveitadas em cracks.",
            "A troca de arquivos acontecia em BBSs (servidores de discagem) e por disquetes enviados "
            "pelo correio.",
        ],
    },
    {
        "key": "pc", "span": (1995, 1999), "label": "1995–1999 · O PC ASSUME",
        "title": "O PC assume e nasce o keygen musical",
        "text": [
            "O Impulse Tracker (1995) completa o trio de trackers do PC. A internet substitui as BBSs, "
            "e a warez scene passa a circular por FTP e IRC.",
            "Com a proteção por número de série se espalhando, os grupos lançam pequenos geradores "
            "de chaves: programas de Windows com janela em pixel art e um módulo tracker tocando. "
            "Como o executável precisava ser minúsculo, dominam os loops curtos de estilo chip "
            "(chiptunes), herdeiros diretos das cracktros.",
            "A cena chip cresce em paralelo. Zalza, um dos músicos mais presentes neste acervo, "
            "assina 'tekilla groove' em 1999.",
        ],
    },
    {
        "key": "auge", "span": (2000, 2005), "label": "2000–2005 · O AUGE DOS KEYGENS",
        "title": "O auge: keygens chegam a todo mundo",
        "text": [
            "Com o Windows XP, o P2P (Napster, Kazaa, eMule) e o BitTorrent (2001), keygens e cracks "
            "saem do círculo fechado da cena e chegam ao usuário comum. Foi assim que uma geração "
            "inteira ouviu essa música, muitas vezes sem saber de onde vinha.",
            "Equipes como FFF, TSRh, tPORt, CORE, AGAiN e SnD lançam centenas de releases, cada um com "
            "sua trilha. Unreal Superhero 3 (Kenët & Rez) vira hino. Moonflight, de LHS, é de 2003.",
            "A repressão também cresce: a Operação Buccaneer (dezembro de 2001) e a Operação Fastlink "
            "(2004), dos EUA, prendem membros de vários grupos.",
        ],
    },
    {
        "key": "tardia", "span": (2006, 2012), "label": "2006–2012 · ERA TARDIA",
        "title": "Era tardia e o começo da preservação",
        "text": [
            "Ativação online, DRM e lojas como o Steam mudam o jogo, e os keygens musicais vão "
            "ficando mais raros.",
            "Os músicos chip seguem ativos: Laamaa vence uma One Hour Compo em 2007 com 'nelly in 8bit "
            "land', e 4mat assina 'black lipstick' em 2009.",
            "Começa a preservação. O KeygenMusic.net reúne milhares de faixas extraídas dos "
            "executáveis. Centenas de arquivos deste acervo trazem a nota 'Extracted by Rav3n for "
            "KeygenMusic.net', datada de 2012.",
        ],
    },
    {
        "key": "revival", "span": (2013, 2100), "label": "2013+ · REVIVAL",
        "title": "Revival: a música sai do executável",
        "text": [
            "A música de keygen vira nostalgia e cultura: coletâneas no YouTube, players no navegador "
            "(como o keygenmusic.tk) e artistas que compõem no estilo keygen de "
            "propósito.",
            "Este museu faz parte desse movimento: tocar os módulos originais, ler os recados que os "
            "músicos deixaram nos instrumentos e entender de onde tudo isso veio.",
        ],
    },
]


def era_label(era: dict) -> str:
    return EN.ERAS[era["key"]][0] if is_en() else era["label"]


def era_title(era: dict) -> str:
    return EN.ERAS[era["key"]][1] if is_en() else era["title"]


def era_text(era: dict) -> list[str]:
    return EN.ERAS[era["key"]][2] if is_en() else era["text"]


def term_name(term: str) -> str:
    return EN.GLOSSARY[term][0] if is_en() and term in EN.GLOSSARY else term


def term_def(term: str) -> str:
    return EN.GLOSSARY[term][1] if is_en() and term in EN.GLOSSARY else GLOSSARY[term]


def format_room(ext: str) -> tuple[str, str]:
    for x, title, text in FORMAT_ROOM:
        if x == ext:
            return EN.FORMAT_ROOM[ext] if is_en() and ext in EN.FORMAT_ROOM else (title, text)
    raise KeyError(ext)


def tour_stop(i: int) -> tuple[str, str]:
    return EN.TOUR[i] if is_en() else TOUR[i][1:]


def era_of(year: int | None) -> str | None:
    if year is None:
        return None
    for e in ERAS:
        lo, hi = e["span"]
        if lo <= year <= hi:
            return e["key"]
    return None


# --------------------------------------------------------------------------
GLOSSARY = {
    "Keygen": "Gerador de chaves: programa que calcula números de série válidos para um software. "
              "Na cena, virou também vitrine do grupo, com janela estilizada e música tracker.",
    "Crack": "Modificação que remove ou contorna a proteção de um programa ou jogo.",
    "Patch": "Programa que aplica um crack alterando bytes do executável original.",
    "Loader": "Programa que inicia o software e altera sua memória em tempo de execução, sem mexer "
              "no arquivo em disco.",
    "Trainer": "Modificador de jogo com 'cheats' (vidas infinitas, dinheiro…). O '+12' no nome indica "
               "quantas opções ele tem.",
    "Cracktro": "Contração de 'crack intro': a tela animada exibida antes de um jogo crackeado, com "
                "logotipo, texto rolando, efeitos e música. Nasceu no Commodore 64 e no Amiga.",
    "Demoscene": "Subcultura de programadores, artistas e músicos que fazem 'demos': produções "
                 "audiovisuais em tempo real para mostrar habilidade técnica. Nasceu das cracktros.",
    "Warez scene": "A 'cena' organizada de grupos que competem para lançar primeiro software e jogos "
                   "crackeados, com regras próprias de formato e qualidade.",
    "Release group": "O grupo que assina um lançamento da cena (Razor 1911, CORE, FFF…). O nome vai "
                     "no arquivo, no NFO e na janela do keygen.",
    "NFO": "Arquivo de texto que acompanha um release, com informações e arte ASCII. É o 'cartão de "
           "visita' do grupo.",
    "Greets": "Saudações para outros grupos e amigos, presentes em cracktros, NFOs e até nos nomes "
              "dos instrumentos dos módulos.",
    "Tracker": "Programa de composição em que a música é escrita em tabelas verticais (patterns), "
               "linha a linha, com nota, instrumento, volume e efeito por canal.",
    "Módulo": "O arquivo de música de um tracker (.mod, .xm, .s3m, .it). Guarda partitura e samples "
              "juntos, por isso cabe em poucos KB e toca igual em qualquer máquina.",
    "Pattern": "Um bloco da música no tracker, normalmente com 64 linhas. A música é uma sequência "
               "de patterns.",
    "Order list": "A sequência em que as patterns são tocadas. Uma mesma pattern pode se repetir "
                  "várias vezes.",
    "Sample": "Um som gravado (um bumbo, um acorde, uma onda quadrada) que o tracker toca em "
              "várias alturas.",
    "Canal": "Uma 'voz' independente do tracker. O MOD clássico tem 4 canais, o mesmo número do "
             "chip Paula do Amiga.",
    "Chiptune": "Música que imita (ou usa) os chips de som antigos: ondas quadradas, arpejos "
                "rápidos e samples minúsculos. O estilo dominante nos keygens.",
    "Paula": "O chip de som do Amiga: 4 canais de samples de 8 bits. Seu som característico pode "
             "ser emulado neste player (botão AMIGA).",
    "Ripar": "Extrair a música (ou outro recurso) de dentro de um executável. Foi assim que os "
             "acervos de música de keygen foram montados.",
    "BBS": "Bulletin Board System: servidor acessado por modem discado. Foi a principal forma de "
           "troca de arquivos da cena antes da internet.",
    "Compo": "Competição em festas da demoscene (música, gráficos, demos). Uma OHC, ou One Hour Compo, "
             "dá só uma hora para compor.",
    "Subsong": "Algumas músicas tracker guardam mais de uma faixa no mesmo arquivo. O botão SUB "
               "alterna entre elas.",
}


# --------------------------------------------------------------------------
# Sala dos formatos: (extensão, título, texto)
FORMAT_ROOM = [
    ("mod", "MOD · ProTracker e o Amiga",
     "O formato original. Nasceu com o Ultimate Soundtracker (1987), consolidou-se com o ProTracker "
     "e tem 4 canais na versão clássica, um por canal do chip Paula. Ligue o botão AMIGA para "
     "ouvir com o filtro e o resampler do Amiga."),
    ("s3m", "S3M · Scream Tracker 3",
     "Formato do Scream Tracker 3, da Future Crew (1994). Trouxe mais canais e suporte a síntese "
     "FM (OPL). Foi a ferramenta da era Second Reality."),
    ("xm", "XM · FastTracker 2",
     "Formato do FastTracker 2, do grupo Triton (1994). Instrumentos com envelopes, até 32 canais. "
     "É o formato mais comum na música de keygen. Repare quantos arquivos daqui foram salvos por "
     "MilkyTracker, MadTracker ou XMLiTE, que também gravam XM."),
    ("it", "IT · Impulse Tracker",
     "Formato do Impulse Tracker (Jeffrey Lim, 1995): filtros ressonantes, New Note Actions e "
     "muitos canais. Mais comum nas faixas mais elaboradas."),
    ("fc14", "FC · Future Composer",
     "Formato de Amiga baseado em sons sintetizados e macros em vez de samples longos, o que gera "
     "o timbre 'chip' típico das cracktros e intros do Amiga. Aparece aqui em FC13 e FC14."),
    ("mo3", "MO3 · módulo comprimido",
     "Criado pela Un4seen: os samples são comprimidos em MP3 ou Vorbis, o que deixa o arquivo "
     "pequeno o bastante para caber dentro de um keygen."),
]


# --------------------------------------------------------------------------
# Visita guiada: (caminho no acervo, título da parada, texto)
TOUR = [
    ("!Others/HTB - Total Commander6.53 crk.xm", "Raízes no Amiga",
     "Comece pela origem. Esta é a música de uma cracktro da Fairlight, composta por Jogeir "
     "Liljedahl ('(c) 1993 noiseless') e ripada do formato original do Amiga. Anos depois, alguém "
     "a reaproveitou num crack de Windows. É o elo entre as duas eras."),
    ("!Others/MANtiCORE - IRLink 3.xxx crk.s3m", "A demoscene finlandesa",
     "Purple Motion, da Future Crew, em 1993. Ele escreveu nos instrumentos: 'used only 2 "
     "channels!!!!!!!'. Fazer muito com pouco é a ética da cena inteira."),
    ("CHAOS!/CHAOS! - Image Line Deckadance 1.94 crk.s3m", "Scream Tracker 3",
     "Skaven, o outro músico da Future Crew, num reggae feito no Scream Tracker 3, o tracker da "
     "própria Future Crew. A música de demo vai parar dentro de um crack."),
    ("AGAiN/AGAiN - Total Commander 6.0 kg+crk.mod", "Música de game reciclada",
     "'by Barry Leitch': o título aponta para a trilha de Lotus Turbo Challenge 2, do Amiga. "
     "Muitos keygens usavam músicas de jogos e demos que os crackers adoravam."),
    ("DiGERATi/DiGERATi - Preeminence All crk.xm", "Nasce o som chip",
     "'by zalza of tql 1999'. Loops curtos, ondas quadradas, arpejos rápidos: o som que vai definir "
     "a música de keygen. Repare nas saudações nos instrumentos."),
    ("CFF/CFF - Amor All-to-Video kg.xm", "chipmusic rulez forever!",
     "Look & Zalza, 2000. O recado está nos instrumentos. A virada do milênio é o começo da era "
     "de ouro."),
    ("!Others/DYNAMITE - Winamp 5.0RC8 crk.xm", "O hino",
     "Unreal Superhero 3, de Kenët & Rez: a música de keygen mais famosa de todas. Foi usada em "
     "inúmeros releases e virou meme, remix e símbolo do gênero."),
    ("AGAiN/AGAiN - AutoShutdown kg.xm", "Era de ouro",
     "Moonflight, de LHS, terminada em 01.11.2003, segundo os instrumentos. É o auge dos keygens, "
     "quando o P2P levava essas músicas a milhões de computadores."),
    ("PARADOX/PARADOX - nVidia DVD Decoder 1.00.58 kg.xm", "Dubmood",
     "'dubmood / Razor1911' no primeiro instrumento, num keygen da Paradox. Dubmood é um dos nomes "
     "mais reconhecíveis do gênero."),
    ("JMP/JMP - Bricks of Atlantis 1.01 +2 trn_1.it", "Cultura de compo",
     "Laamaa, 2007: feita numa One Hour Compo (uma hora para compor) e vencedora. A cena chip "
     "seguia viva enquanto os keygens musicais rareavam."),
    ("AiR/AiR - Overloud All Product crk.xm", "Preservação",
     "4mat, 2009. Note a linha 'Extracted by Rav3n, For KeygenMusic.net': foi assim, arquivo por "
     "arquivo, que este acervo foi salvo. Fim da visita. Agora explore a linha do tempo, os "
     "grupos e os músicos."),
]


# --------------------------------------------------------------------------
_CSS = """<style>
 body { color:#c8d3c0; font-family:Consolas,'Lucida Console',monospace; font-size:12px; }
 h1 { color:#ffb347; font-size:15px; margin:4px 0 6px 0; }
 h2 { color:#ffb347; font-size:13px; margin:10px 0 2px 0; }
 .dim { color:#9fb39a; } .v { color:#39ff7a; } .k { color:#7fdcff; }
 pre { color:#39ff7a; margin:0; font-family:Consolas,'Lucida Console',monospace; }
</style>"""


def _e(s: str) -> str:
    return html.escape(s, quote=False)


def _head(label: str) -> str:
    word = tr("M U S E U   ", "M U S E U M ")
    return f"""<pre>
 ╔══════════════════════════════════════════════╗
 ║  {word}·  {label:<29}║
 ╚══════════════════════════════════════════════╝</pre>"""


def era_html(era: dict, tracks: list[dict]) -> str:
    years = Counter(t["_year"] for t in tracks if t.get("_year"))
    groups = Counter(t["g"] for t in tracks)
    mus = Counter(m for t in tracks for m in t.get("mu", []))
    parts = [_CSS, _head(tr("LINHA DO TEMPO", "TIMELINE")), f"<h1>{_e(era_title(era))}</h1>"]
    parts += [f"<p>{_e(p)}</p>" for p in era_text(era)]
    if tracks:
        parts.append(tr("<h2>▓ NO ACERVO</h2>", "<h2>▓ IN THE COLLECTION</h2>"))
        parts.append(f"<p class='dim'><span class='v'>{len(tracks)}</span> "
                     f"{tr('faixas datadas nesta era', 'tracks dated in this era')} · "
                     f"{tr('anos', 'years')}: {_e(', '.join(f'{y} ({n})' for y, n in sorted(years.items())))}<br>"
                     f"{tr('Grupos mais presentes', 'Most present groups')}: <span class='v'>"
                     f"{_e(', '.join(g for g, _ in groups.most_common(8)))}</span><br>"
                     f"{tr('Músicos detectados', 'Detected musicians')}: <span class='v'>"
                     f"{_e(', '.join(m for m, _ in mus.most_common(8)) or '—')}</span></p>")
    parts.append(tr("<p class='dim'>O ano de cada faixa vem do que está escrito dentro do arquivo "
                    "(créditos, datas, copyright) ou, na falta disso, de um ano no nome do release. "
                    "É uma pista, não uma certidão.</p>",
                    "<p class='dim'>Each track's year comes from what is written inside the file "
                    "(credits, dates, copyright) or, failing that, from a year in the release name. "
                    "It is a hint, not a certificate.</p>"))
    return "".join(parts)


def term_link(k: str, text: str | None = None) -> str:
    return (f"<a style='color:#7fdcff; text-decoration:none' href='museu:term/{quote(k)}'>"
            f"{_e(text or term_name(k))}</a>")


def glossary_html(term: str | None = None) -> str:
    parts = [_CSS, _head(tr("GLOSSÁRIO", "GLOSSARY"))]
    if term:
        parts += [f"<h1>{_e(term_name(term))}</h1>", f"<p>{_e(term_def(term))}</p>",
                  tr("<h2>▓ OUTROS TERMOS</h2>", "<h2>▓ OTHER TERMS</h2>")]
    parts.append("<p>" + " · ".join(term_link(k) for k in GLOSSARY) + "</p>")
    if not term:
        parts.append(tr("<p class='dim'>Escolha um termo na lista para ler a definição.</p>",
                        "<p class='dim'>Pick a term in the list to read its definition.</p>"))
    return "".join(parts)


def format_html(ext: str, title: str, text: str, tracks: list[dict]) -> str:
    trk = Counter(t["tr"] for t in tracks if t.get("tr") and t["tr"] != "Unknown")
    ch = Counter(t["ch"] for t in tracks)
    return "".join([
        _CSS, _head(tr("SALA DOS FORMATOS", "FORMATS ROOM")), f"<h1>{_e(title)}</h1>", f"<p>{_e(text)}</p>",
        tr("<h2>▓ NO ACERVO</h2>", "<h2>▓ IN THE COLLECTION</h2>"),
        f"<p class='dim'><span class='v'>{len(tracks)}</span> {tr('faixas', 'tracks')} .{ext} · "
        f"{tr('canais mais comuns', 'most common channel counts')}: "
        f"{_e(', '.join(f'{c} ({n})' for c, n in ch.most_common(4)))}<br>"
        f"{tr('Programas que salvaram estes arquivos', 'Programs that saved these files')}: "
        f"<span class='v'>{_e(', '.join(k for k, _ in trk.most_common(6)) or '—')}</span></p>",
    ])


def tour_intro_html() -> str:
    stops = "".join(f"<br><span class='k'>{i + 1:2d}.</span> {_e(tour_stop(i)[0])}" for i in range(len(TOUR)))
    return "".join([
        _CSS, _head(tr("VISITA GUIADA", "GUIDED TOUR")),
        tr("<h1>Uma história da música de keygen em 11 faixas</h1>",
           "<h1>A history of keygen music in 11 tracks</h1>"),
        tr("<p>Da cracktro do Amiga ao hino Unreal Superhero 3, passando pela demoscene finlandesa e "
           "pela cena chip. Cada parada toca uma faixa do acervo e conta o seu contexto.</p>",
           "<p>From the Amiga cracktro to the Unreal Superhero 3 anthem, through the Finnish demoscene "
           "and the chip scene. Each stop plays a track from the collection and tells its context.</p>"),
        tr("<p>Clique em <a style='color:#39ff7a' href='museu:tour'>▶ INICIAR VISITA</a> "
           "(ou dê dois cliques numa parada). "
           "Quando uma faixa termina, a visita segue sozinha para a próxima.</p>",
           "<p>Click <a style='color:#39ff7a' href='museu:tour'>▶ START THE TOUR</a> "
           "(or double-click a stop). When a track ends, the tour moves on to the next one by itself.</p>"),
        f"<p class='dim'>{stops}</p>",
    ])


def tour_stop_html(index: int) -> str:
    title, text = tour_stop(index)
    label = tr("VISITA GUIADA · PARADA", "GUIDED TOUR · STOP")
    return (f"{_CSS}<pre>  ▶ {label} {index + 1}/{len(TOUR)}</pre>"
            f"<h1>{_e(title)}</h1><p class='v'>{_e(text)}</p><hr>")


def timeline_html(counts: dict[str, int]) -> str:
    top = max(counts.values() or [1]) or 1
    rows = []
    for e in ERAS:
        n = counts.get(e["key"], 0)
        bar = "█" * max(1, round(24 * n / top)) if n else ""
        rows.append(f"<p><a style='color:#ffb347; text-decoration:none' href='museu:era/{e['key']}'>"
                    f"{_e(era_label(e))}</a><br><span class='v'>{bar}</span> <span class='dim'>{n} "
                    f"{tr('faixas', 'tracks')}</span><br>{_e(era_title(e))}</p>")
    return "".join([
        _CSS, _head(tr("LINHA DO TEMPO", "TIMELINE")),
        tr("<h1>De 1982 até hoje: como a música de keygen nasceu</h1>",
           "<h1>From 1982 to today: how keygen music was born</h1>"),
        tr("<p>Cada sala conta um capítulo e reúne as faixas do acervo datadas naquela época. "
           "Clique numa era aqui ou abra a pasta na lista.</p>",
           "<p>Each room tells a chapter and gathers the collection's tracks dated to that time. "
           "Click an era here or open its folder in the list.</p>"),
        *rows,
        tr("<p class='dim'>Só entram as faixas com ano conhecido: escrito dentro do arquivo "
           "(créditos, copyright, datas) ou, na falta, no nome do release. Uma faixa de 1993 pode "
           "ter sido usada num keygen de 2005. A data é da música, não do crack.</p>",
           "<p class='dim'>Only tracks with a known year are included: written inside the file "
           "(credits, copyright, dates) or, failing that, in the release name. A 1993 tune may have "
           "been used in a 2005 keygen. The date belongs to the music, not to the crack.</p>"),
    ])


def formats_intro_html(counts: dict[str, int]) -> str:
    items = "".join(f"<br><span class='k'>.{_e(x)}</span> {n}" for x, n in
                    sorted(counts.items(), key=lambda kv: -kv[1]))
    if is_en():
        body = [
            "<h1>Why do these tunes fit in a few KB?</h1>",
            "<p>An MP3 stores finished sound. A " + term_link("Módulo") + " stores the score "
            "(the " + term_link("Pattern") + "s) and short " + term_link("Sample") + "s, and the "
            "computer assembles the music in real time. That is why a 50 KB keygen could play "
            "minutes of music.</p>",
            "<p>Each format was born from a different " + term_link("Tracker") + ". Open a room in "
            "the list to learn its story and hear examples. Tip: switch to the "
            "<span class='v'>PATTERN</span> view (P key) to watch the score scroll.</p>",
            f"<p class='dim'>In the collection:{items}</p>",
        ]
    else:
        body = [
            "<h1>Por que essas músicas cabem em poucos KB?</h1>",
            "<p>Um MP3 guarda o som pronto. Um " + term_link("Módulo") + " guarda a partitura "
            "(as " + term_link("Pattern") + "s) e os " + term_link("Sample") + "s curtos, e o "
            "computador monta a música em tempo real. Por isso um keygen de 50 KB conseguia tocar "
            "minutos de música.</p>",
            "<p>Cada formato nasceu de um " + term_link("Tracker") + " diferente. Abra uma sala na "
            "lista para conhecer a história e ouvir exemplos. Dica: troque para a visão "
            "<span class='v'>PATTERN</span> (tecla P) para ver a partitura rolando.</p>",
            f"<p class='dim'>No acervo:{items}</p>",
        ]
    return "".join([_CSS, _head(tr("SALA DOS FORMATOS", "FORMATS ROOM")), *body])


# --------------------------------------------------------------------------
# Modo exposição: textos de parede curtos (50 a 80 palavras) e o HTML da parede.
ERA_LEADS = {
    "origens": "No início dos anos 80, quem crackeava jogos no Commodore 64 passou a assinar o trabalho "
               "com uma pequena intro: logotipo, texto rolando e música. Nasceu a cracktro. Com o Amiga e "
               "o formato MOD (1987), a música passou a ser escrita em trackers, e dessas intros nasceu a "
               "demoscene.",
    "trackers": "O ProTracker domina o Amiga, e o PC ganha trackers próprios: Scream Tracker 3 e "
                "FastTracker 2, ambos de 1994. A Future Crew apresenta Second Reality em 1993. Os arquivos "
                "circulam por BBSs e por disquetes enviados pelo correio.",
    "pc": "Com o Impulse Tracker (1995) e a internet, a cena migra para FTP e IRC. Os grupos começam a "
          "lançar geradores de chaves com janela em pixel art e um módulo tocando. Como o executável "
          "precisava ser minúsculo, dominam os loops chip curtos.",
    "auge": "Windows XP, P2P e BitTorrent levam keygens e cracks ao usuário comum, e uma geração inteira "
            "ouve essa música sem saber de onde veio. FFF, CORE, AGAiN e SnD lançam centenas de releases. "
            "Unreal Superhero 3 vira hino, e a repressão cresce com as operações Buccaneer e Fastlink.",
    "tardia": "Ativação online, DRM e lojas como o Steam tornam os keygens musicais raros, mas os músicos "
              "chip seguem ativos. Começa a preservação: o KeygenMusic.net reúne milhares de faixas "
              "extraídas dos executáveis, muitas delas por Rav3n.",
    "revival": "A música de keygen vira nostalgia e cultura: coletâneas, players no navegador e artistas "
               "que compõem no estilo de propósito. Este museu faz parte desse movimento: tocar os módulos "
               "originais e contar de onde tudo veio.",
}

ROOM_INTROS = {
    "tour": ("VISITA GUIADA · 11 PARADAS", "Uma história da música de keygen em 11 faixas",
             "Da cracktro do Amiga ao hino Unreal Superhero 3, passando pela demoscene finlandesa e pela "
             "cena chip. Cada parada toca uma faixa e conta o seu contexto. Quando a faixa termina, a "
             "visita segue sozinha."),
    "eras": ("LINHA DO TEMPO", "De 1982 até hoje",
             "Seis eras, das primeiras cracktros ao revival. Escolha uma era na faixa abaixo para ler a "
             "história e ouvir as faixas datadas naquela época. A data é da música, não do crack: uma "
             "faixa de 1993 pode ter sido usada num keygen de 2005."),
    "formats": ("SALA DOS FORMATOS", "Por que essas músicas cabem em poucos KB?",
                "Um MP3 guarda o som pronto. Um módulo tracker guarda a partitura e samples curtos, e o "
                "computador monta a música em tempo real. Por isso um keygen de 50 KB tocava minutos de "
                "música. Escolha um formato na faixa abaixo."),
    "glossary": ("GLOSSÁRIO", "As palavras da cena",
                 "Keygen, cracktro, tracker, NFO, greets: o vocabulário para visitar o museu. Escolha um "
                 "termo na lista."),
    "classics": ("CLÁSSICOS", "As músicas mais lembradas",
                 "24 faixas icônicas, cada uma com uma nota sobre por que virou clássico. Selecione para "
                 "ler a história, dê dois cliques para tocar."),
    "games": ("JOGOS", "Músicas de releases de jogos",
              "Faixas de keygens, cracks, trainers, cracktros e instaladores de jogos, separadas pelo tipo "
              "de release."),
    "groups": ("GRUPOS", "Os grupos de release",
               "Mais de 600 grupos, de veteranos como Razor 1911 e Fairlight às equipes de keygen dos anos "
               "2000. Selecione um grupo para ler sobre ele."),
    "musicians": ("MÚSICOS", "Quem fez a música",
                  "Músicos detectados nos créditos gravados dentro dos arquivos. Muitas faixas não têm "
                  "autor conhecido: a cena muitas vezes assinava só com o nome do grupo."),
    "mine": ("SUA COLEÇÃO", "Sua visita até aqui",
             "Seus favoritos, as mais tocadas e o histórico. Tudo fica salvo neste computador."),
    "local": ("ARQUIVOS LOCAIS", "Seus próprios módulos",
              "Abra arquivos .mod, .xm, .s3m, .it e outros do seu disco com o botão ⏏, ou arraste para a "
              "janela."),
    "search": ("BUSCA", "Resultados da busca",
               "Grupo, software, título, músico ou um recado escondido nos instrumentos."),
}

WALL_CSS = """<style>
 body { color:#d6dfd0; font-family:Verdana, Tahoma, sans-serif; font-size:13px; }
 .kicker { color:#9fb39a; font-size:11px; letter-spacing:1px; }
 h1 { color:#ffb347; font-family:Verdana, Tahoma, sans-serif; font-size:19px; font-weight:bold;
      margin:4px 0 8px 0; }
 p { line-height:150%; margin:0 0 8px 0; }
 .meta { color:#9fb39a; font-size:12px; }
 .v { color:#39ff7a; }
 a { color:#7fdcff; text-decoration:none; }
</style>"""


def era_lead(era: dict) -> str:
    return EN.ERA_LEADS[era["key"]] if is_en() else ERA_LEADS[era["key"]]


def room_intro(key: str) -> tuple[str, str, str]:
    return EN.ROOM_INTROS[key] if is_en() else ROOM_INTROS[key]


def wall_html(kicker: str, title: str, paragraphs: list[str], meta: str = "", more: bool = False,
              extra: str = "") -> str:
    """Texto de parede: rótulo pequeno, título, texto curto, linha de dados e 'ler mais'."""
    body = "".join(f"<p>{_e(t)}</p>" for t in paragraphs if t)
    link = (f"<p><a href='museu:more'>{tr('Ler mais ▾', 'Read more ▾')}</a></p>" if more else "")
    meta_html = f"<p class='meta'>{meta}</p>" if meta else ""
    return (f"{WALL_CSS}<p class='kicker'>{_e(kicker)}</p><h1>{_e(title)}</h1>{body}{link}"
            f"{extra}{meta_html}")


def era_stats(tracks: list[dict]) -> str:
    groups = Counter(t["g"] for t in tracks)
    mus = Counter(m for t in tracks for m in t.get("mu", []))
    parts = [f"<span class='v'>{len(tracks)}</span> {tr('faixas datadas nesta era', 'tracks dated in this era')}"]
    if groups:
        parts.append(f"{tr('Grupos', 'Groups')}: {_e(', '.join(g for g, _ in groups.most_common(5)))}")
    if mus:
        parts.append(f"{tr('Músicos', 'Musicians')}: {_e(', '.join(m for m, _ in mus.most_common(5)))}")
    return "<br>".join(parts)


def format_stats(ext: str, tracks: list[dict]) -> str:
    trk = Counter(t["tr"] for t in tracks if t.get("tr") and t["tr"] != "Unknown")
    ch = Counter(t["ch"] for t in tracks)
    return (f"<span class='v'>{len(tracks)}</span> {tr('faixas', 'tracks')} .{_e(ext)} · "
            f"{tr('canais mais comuns', 'most common channel counts')}: "
            f"{_e(', '.join(f'{c} ({n})' for c, n in ch.most_common(3)))}<br>"
            f"{tr('Salvos por', 'Saved by')}: {_e(', '.join(k for k, _ in trk.most_common(4)) or '—')}")


def related_terms(term: str) -> str:
    others = [k for k in GLOSSARY if k != term]
    return "<p class='meta'>" + " · ".join(term_link(k) for k in others) + "</p>"
