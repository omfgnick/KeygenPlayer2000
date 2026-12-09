"""Histórias: grupos, músicos, formatos e as notas de cada clássico.

Regra deste arquivo: só entra aqui o que é fato conhecido ou o que o próprio
arquivo da música revela. O resto o app calcula a partir do acervo.
"""
from __future__ import annotations

import html
from collections import Counter

from . import content_en as EN
from .i18n import pick, tr

# --------------------------------------------------------------------------
KINDS = {
    "keygen": ("KEYGEN",
               "Gerador de números de série. Era a 'assinatura' do grupo: janela com "
               "logotipo pixelado e uma música tracker tocando no talo assim que abria. "
               "Como o programa tinha que ser minúsculo, a música vinha em formato tracker, "
               "com poucos KB."),
    "crack": ("CRACK",
              "Patch que remove a proteção do programa. Muitos tocavam música durante a "
              "aplicação do patch, herdando a estética dos keygens."),
    "trainer": ("TRAINER",
                "Modificador de jogo (vidas infinitas, munição, dinheiro…). O '+N' no nome "
                "indica quantas opções o trainer oferece."),
    "cracktro": ("CRACKTRO",
                 "Intro de crack: a tela animada que aparecia antes do jogo pirateado. "
                 "Nasceu nos anos 80 no Commodore 64 e no Amiga, e é a mãe direta da "
                 "demoscene e da música de keygen."),
    "instalador": ("INSTALADOR",
                   "Instalador customizado do release, com música própria."),
    "launcher": ("LAUNCHER", "Lançador do jogo/programa crackeado, com música própria."),
    "nfo viewer": ("NFO VIEWER", "Visualizador do arquivo .NFO do release (o 'cartão de visita' "
                   "do grupo em arte ASCII)."),
    "patch": ("PATCH", "Correção aplicada sobre o executável original."),
    "loader": ("LOADER", "Carregador que altera o programa na memória em vez de modificar o arquivo."),
}

FORMATS = {
    "mod": "MOD: o formato do Amiga. Nasceu com o Ultimate Soundtracker (1987); a versão "
           "clássica tem 4 canais, exatamente o que o chip de som Paula do Amiga tocava.",
    "xm": "XM: formato do FastTracker 2 (Triton, 1994), o tracker mais usado pelos músicos de keygen "
          "no PC. Até 32 canais, instrumentos com envelopes.",
    "s3m": "S3M: formato do Scream Tracker 3, da Future Crew (1994), um dos pilares da cena PC dos anos 90.",
    "it": "IT: formato do Impulse Tracker (Jeffrey Lim, 1995), com filtros ressonantes e "
          "New Note Actions.",
    "mo3": "MO3: módulo comprimido (samples em MP3/Vorbis) criado pela Un4seen. Ideal para caber "
           "num executável pequeno.",
    "mptm": "MPTM: formato próprio do OpenMPT.",
}

GROUPS = {
    "Razor1911": "Um dos grupos mais antigos da cena: fundado em 1985 na Noruega, começou no "
                 "Commodore 64, passou pelo Amiga e chegou ao PC. Faz cracks e demos. Foi um dos "
                 "alvos da Operação Buccaneer (2001), a grande ofensiva dos EUA contra a warez "
                 "scene, e mesmo assim continuou ativo. O músico sueco Dubmood é muito associado "
                 "ao grupo.",
    "FAiRLiGHT": "Fundado em 1987 na Suécia, na época do Commodore 64. É ao mesmo tempo grupo de "
                 "crack e lenda da demoscene, e está entre os nomes mais antigos ainda em atividade.",
    "PARADOX": "Grupo veterano surgido no fim dos anos 80, na era Amiga. Depois ficou famoso no PC "
               "e nos consoles. Seus keygens e intros ganharam músicas de nomes como Dubmood e Estrayk.",
    "SKiD ROW": "Grupo da era Amiga (início dos anos 90) que voltou à ativa nos anos 2000 com "
                "jogos de PC.",
    "HYBRiD": "Veterano da era Amiga e DOS, conhecido pelas intros de jogos.",
    "CORE": "CORE (Challenge Of Reverse Engineering) é talvez o nome mais associado à música de "
            "keygen. Fez keygens para Windows e Mac durante anos, sempre com janelas caprichadas "
            "e músicas chip memoráveis.",
    "FFF": "FFF (Fighting For Fun) foi uma das equipes de keygen mais prolíficas dos anos 2000. "
           "É o grupo com mais faixas neste acervo.",
    "TSRh": "TSRh TeaM, equipe de origem russa muito ativa nos anos 2000 com cracks e keygens "
            "de aplicativos.",
    "AGAiN": "Team AGAiN: cracks e keygens de aplicativos nos anos 2000. Usava músicas de músicos "
             "da cena chip, como LHS.",
    "tPORt": "tPORt: uma das equipes mais prolíficas de cracks de aplicativos dos anos 2000.",
    "SnD": "SnD (Seek and Destroy): keygens e cracks de aplicativos, com um acervo enorme de músicas.",
    "AT4RE": "AT4RE (Arab Team 4 Reverse Engineering): equipe árabe de engenharia reversa, "
             "conhecida também pelos tutoriais.",
    "R2R": "Team R2R: especializada em software de áudio (DAWs, plugins VST). Fazia sentido "
           "caprichar na trilha.",
    "AiR": "AiR: especializada em plugins e software de áudio, como mostram os títulos do acervo "
           "(Melodyne, Omnisphere, Reason…).",
    "DEViANCE": "Grupo de jogos de PC do início dos anos 2000, também conhecido pelos trainers.",
    "HOODLUM": "Grupo de jogos de PC dos anos 2000.",
    "ECLiPSE": "Equipe de cracks de aplicativos. Repare na série 'intro number NN' nas músicas.",
    "DYNAMiCS140685": "Equipe de cracks de aplicativos com acervo grande de módulos.",
    "TorbyTorrents": "Não é um grupo de crack, e sim uma coleção de releases de várias origens "
                     "distribuída via torrent.",
    "Diversos": "Releases soltos de grupos menores ou não identificados.",
}

MUSICIANS = {
    "Dubmood": "Músico chip sueco que mora em Marseille. Publicou seus primeiros chiptunes no "
               "Mod Archive em 1996 e compôs para vários grupos de crack, sobretudo a Razor 1911. "
               "É um dos nomes mais reconhecíveis do gênero.",
    "4mat": "4mat (Matthew Simmonds), músico britânico da era Amiga (grupo Anarchy). Depois fez "
            "trilhas de games e virou referência do chiptune.",
    "Purple Motion": "Jonne Valtonen, finlandês, músico da lendária Future Crew (Second Reality). "
                     "Mais tarde virou compositor orquestral.",
    "Skaven": "Peter Hajba, finlandês, também da Future Crew e coautor da trilha de Second Reality. "
              "Depois foi para a indústria de games.",
    "Necros": "Andrew Sega, músico tracker norte-americano da era Impulse Tracker.",
    "Drax": "Thomas Mogensen, músico dinamarquês de Commodore 64.",
    "Barry Leitch": "Compositor escocês de trilhas de games dos anos 80 e 90 (a série Lotus, entre "
                    "outras).",
    "Rez": "Metade da dupla por trás de Unreal Superhero 3. Nos arquivos assina como 'rez/eclipse'.",
    "Kenët": "Parceiro de Rez em Unreal Superhero 3.",
}

CLASSIC_NOTES = {
    "unreal-superhero-3":
        "A música de keygen mais icônica de todas. Kenët & Rez a compuseram como o 'terceiro hino' "
        "para um amigo apelidado Unreal (palavras do próprio Rez no chipmusic.org). Foi usada em "
        "inúmeros keygens e virou base de remixes, YouTube Poops e YTPMVs. Esta cópia veio de um "
        "crack do Winamp 5.0 RC8, do grupo DYNAMITE. Os nomes dos instrumentos saúdam eclipse, "
        "mandarine, tpolm, rebels, digisonic…",
    "unreal-superhero-2":
        "A antecessora de Unreal Superhero 3. Nos instrumentos, Rez assina 'by rez/eclipse+tpolm' e "
        "conta que a fez 'especially done for my super wojtek'.",
    "paradox-3":
        "Dubmood assina 'dubmood / Razor1911' no primeiro instrumento. O título interno é "
        "'Paradox #3'. Os outros instrumentos trazem um recado em sueco sobre ressaca "
        "('Bakfullechip' é algo como 'chip de ressaca'). Tocava no keygen do nVidia DVD Decoder "
        "da Paradox, uma das faixas mais lembradas do gênero.",
    "moonflight":
        "'Composed and tracked 100% by LHS', terminada em 01.11.2003, originalmente para uma intro "
        "de GBA da Lightforce, segundo os próprios instrumentos. Ficou famosa no keygen da Team AGAiN.",
    "toilet-story":
        "Ghidorah e sua série 'Toilet Story', várias vezes reaproveitada em cracks. Nesta versão "
        "'looped & extended' ele agradece a Zalza por samples.",
    "black-lipstick":
        "4mat, 'atebit 2009'. Está entre as 100 da coleção 'Essential Keygen Music'. A nota "
        "'Extracted by Rav3n, for KeygenMusic.net' mostra de onde veio esta cópia.",
    "her-10":
        "'(c) estrayk ^ paradox'. Estrayk tem dezenas de faixas espalhadas pelo acervo.",
    "a-sad-touch":
        "De arachno \\ coolphat. É a nº 2 da coleção 'Essential Keygen Music'. Esta cópia "
        "estava num trainer da DEViANCE para Age of Empires III.",
    "grannys-mambo":
        "'granny's doing tha mambo, and grandpa's banging that bongo', de arachno & decibelter.",
    "tuborg-heaven":
        "'by zalza (rebels) - 02', com um 'hello all chippers!'. Zalza é um dos músicos mais "
        "presentes no acervo.",
    "synergetic":
        "Cooptune de gusse & keyg & loonie (DIGISONIX).",
    "little-computer-boy":
        "Look & Zalza, 2000: 'chipmusic rulez forever!'.",
    "spineless":
        "Falcon/pulse+tdr, feita no Skale Tracker.",
    "nelly-8bit":
        "Laamaa, 2007. Composta para uma OHC (One Hour Compo, competição de uma hora), onde ficou "
        "em 1º lugar.",
    "ninja-bolognese":
        "Atribuída a Chavez na coleção 'Essential Keygen Music'. Esta cópia não traz créditos "
        "internos.",
    "tekilla-groove":
        "'by zalza of tql 1999', com saudações para maktone, dawn e outros.",
    "broken-heart":
        "'Broken heart' de Kluris, datada de 21.08.00, com 4:56 min.",
    "alone-in-the-scene":
        "Um hino anônimo: a coleção 'Essential Keygen Music' também lista o autor como desconhecido.",
    "core-1992":
        "Maktone fez esta chipremix de 'superstars n class', segundo ele 'one of the first and "
        "best mods I've got'. É uma das faixas do CORE mais tocadas no Last.fm.",
    "fairlight-cracktro":
        "Música de cracktro da Fairlight, por Jogeir Liljedahl ('(c) 1993 noiseless'). Foi "
        "ripada do formato original do Amiga e convertida.",
    "minimum-velocity":
        "Purple Motion, da Future Crew, em 1993, 'used only 2 channels!!!!!!!'. Um S3M de "
        "Scream Tracker 3 reaproveitado num crack.",
    "mangrove":
        "Skaven/FC (Future Crew), um reggae em Scream Tracker 3.",
    "lotus-2":
        "'by Barry Leitch': o título e o crédito apontam para a trilha de Lotus Turbo Challenge 2. "
        "Música de game reaproveitada num keygen da AGAiN para o Total Commander.",
    "r2d2":
        "Funky Fish, 'R2-D2', outubro de 2005. Está na coleção 'Essential Keygen Music'.",
}


# --------------------------------------------------------------------------
def fmt_time(sec: float) -> str:
    sec = max(0, int(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def _esc(s: str) -> str:
    return html.escape(s, quote=False)


def group_stats(tracks: list[dict]) -> dict:
    kinds = Counter(t["k"] or "?" for t in tracks)
    mus = Counter(m for t in tracks for m in t.get("mu", []))
    trk = Counter(t["tr"] for t in tracks if t["tr"] and t["tr"] != "Unknown")
    return {"n": len(tracks), "kinds": kinds, "mus": mus, "trk": trk}


def kind_info(kind: str) -> tuple[str, str] | None:
    if kind not in KINDS:
        return None
    return pick(KINDS[kind], EN.KINDS, kind)


def kind_label(kind: str) -> str:
    info = kind_info(kind)
    return info[0] if info else (kind.upper() or "—")


def nfo_html(t: dict, catalog=None) -> str:
    g = t["g"]
    kind = t.get("k") or ""
    title = t["t"].strip(" '\"") or tr("(sem título interno)", "(no internal title)")
    css = """
    <style>
      body { color:#c8d3c0; font-family:Consolas,'Lucida Console',monospace; font-size:12px; }
      h2 { color:#ffb347; font-size:13px; margin:10px 0 2px 0; }
      .k { color:#7fdcff; } .v { color:#e8f5d0; } .dim { color:#9fb39a; }
      .hl { color:#39ff7a; } .warn { color:#ff6a6a; }
      pre { color:#39ff7a; margin:0; font-family:Consolas,'Lucida Console',monospace; }
      pre.msg { color:#d9c27a; }
    </style>"""
    head = f"""<pre>
 ╔══════════════════════════════════════════════╗
 ║  K E Y G E N   P L A Y E R   2 0 0 0  · NFO  ║
 ╚══════════════════════════════════════════════╝</pre>"""
    rows = [
        (tr("Título", "Title"), title),
        (tr("Grupo", "Group"), g),
        ("Release", t["r"]),
        (tr("Tipo", "Type"), kind_label(kind)),
        (tr("Categoria", "Category"), (tr("JOGO", "GAME") if t.get("game") else tr("APLICATIVO", "APP"))
         if t.get("src") == "repo" else "—"),
        (tr("Ano (pista)", "Year (hint)"),
         (f"{t['_year']} · " + (tr("escrito no arquivo", "written in the file")
                                if t.get("_year_src") == "arquivo" else tr("nome do release", "release name")))
         if t.get("_year") else "—"),
        (tr("Músicos", "Musicians"), ", ".join(t.get("mu") or t.get("cr") or []) or
         tr("não identificado", "unidentified")),
        ("Tracker", t["tr"] or "—"),
        (tr("Formato", "Format"), f"{t['x'].upper()} · {t['ty']}"),
        (tr("Canais", "Channels"), f"{t['ch']}  ·  {tr('padrões', 'patterns')}: {t['pt']}"),
        (tr("Duração", "Length"), fmt_time(t["d"])),
        (tr("Tamanho", "Size"), f"{t['sz'] / 1024:.1f} KB"),
    ]
    ficha = "<table cellspacing='0' cellpadding='1'>" + "".join(
        f"<tr><td class='k' width='96'>{k}</td><td class='v'>{_esc(str(v))}</td></tr>"
        for k, v in rows) + "</table>"
    parts = [css, head, tr("<h2>▓ FICHA</h2>", "<h2>▓ RECORD</h2>"), ficha]

    ckey = t.get("classic", "")
    note = pick(CLASSIC_NOTES.get(ckey), EN.CLASSIC_NOTES, ckey)
    if note:
        parts += [tr("<h2>★ POR QUE É UM CLÁSSICO</h2>", "<h2>★ WHY IT IS A CLASSIC</h2>"),
                  f"<p class='hl'>{_esc(note)}</p>"]

    info = kind_info(kind)
    if info:
        parts += [tr(f"<h2>▓ O QUE ERA UM {info[0]}</h2>", f"<h2>▓ WHAT WAS A {info[0]}</h2>"),
                  f"<p>{_esc(info[1])}</p>"]

    parts.append(tr(f"<h2>▓ O GRUPO · {_esc(g)}</h2>", f"<h2>▓ THE GROUP · {_esc(g)}</h2>"))
    if g in GROUPS:
        parts.append(f"<p>{_esc(pick(GROUPS[g], EN.GROUPS, g))}</p>")
    if catalog is not None and g in catalog.groups:
        st = group_stats(catalog.groups[g])
        kinds = ", ".join(f"{n} {kind_label(k).lower() if k != '?' else '?'}"
                          for k, n in st["kinds"].most_common(4))
        mus = ", ".join(f"{m} ({n})" for m, n in st["mus"].most_common(6)) or \
            tr("nenhum identificado", "none identified")
        trk = ", ".join(f"{k}" for k, _ in st["trk"].most_common(3)) or "—"
        parts.append(
            f"<p class='dim'>{tr('No acervo', 'In the collection')}: <span class='v'>{st['n']}</span> "
            f"{tr('faixas', 'tracks')} · {_esc(kinds)}<br>"
            f"{tr('Músicos detectados', 'Detected musicians')}: <span class='v'>{_esc(mus)}</span><br>"
            f"{tr('Trackers preferidos', 'Favorite trackers')}: {_esc(trk)}</p>")
    elif t.get("src") == "local":
        parts.append(tr("<p class='dim'>Arquivo aberto do seu disco.</p>",
                        "<p class='dim'>File opened from your disk.</p>"))

    for m in (t.get("mu") or []):
        bio = pick(MUSICIANS.get(m), EN.MUSICIANS, m)
        count = len(catalog.musicians.get(m, [])) if catalog is not None else 0
        if bio or count > 1:
            parts.append(tr(f"<h2>▓ O MÚSICO · {_esc(m)}</h2>", f"<h2>▓ THE MUSICIAN · {_esc(m)}</h2>"))
            if bio:
                parts.append(f"<p>{_esc(bio)}</p>")
            if count > 1:
                parts.append(tr(f"<p class='dim'>Aparece em <span class='v'>{count}</span> faixas deste acervo.</p>",
                                f"<p class='dim'>Appears in <span class='v'>{count}</span> tracks of this collection.</p>"))

    fmt = pick(FORMATS.get(t["x"]), EN.FORMATS, t["x"])
    if fmt:
        parts += [tr("<h2>▓ O FORMATO</h2>", "<h2>▓ THE FORMAT</h2>"), f"<p>{_esc(fmt)}</p>"]

    texts = [s for s in t.get("txt", []) if s.strip()]
    if texts:
        parts += [tr("<h2>▓ RECADOS ESCONDIDOS NOS INSTRUMENTOS</h2>",
                     "<h2>▓ MESSAGES HIDDEN IN THE INSTRUMENTS</h2>"),
                  tr("<p class='dim'>Os músicos escreviam créditos, saudações e piadas nos nomes "
                     "dos instrumentos e samples. Isto é o que está gravado dentro deste arquivo:</p>",
                     "<p class='dim'>Musicians wrote credits, greetings and jokes in the instrument "
                     "and sample names. This is what is stored inside this file:</p>"),
                  "<pre class='msg'>" + _esc("\n".join(texts[:48])) + "</pre>"]
    if t.get("msg", "").strip():
        parts += [tr("<h2>▓ MENSAGEM DO MÓDULO</h2>", "<h2>▓ MODULE MESSAGE</h2>"),
                  "<pre class='msg'>" + _esc(t["msg"]) + "</pre>"]

    if t.get("src") == "repo":
        parts.append(f"<p class='dim'><br>{tr('Fonte: acervo', 'Source: collection')} KeygenMusic.net "
                     f"via github.com/sxiii/keygen-music<br>{_esc(t['p'])}</p>")
    return "".join(parts)


def scroller_text(t: dict) -> str:
    """Texto do scroller da arte: créditos + recados do arquivo."""
    title = t["t"].strip(" '\"") or t["r"]
    bits = [f"*** {t['g'].upper()} PRESENTS ***", t["r"], f"MUSIC: {title}"]
    if t.get("mu"):
        bits.append("BY " + " & ".join(t["mu"]).upper())
    msg = [s.strip() for s in t.get("txt", []) if len(s.strip()) > 3][:12]
    bits += msg
    bits.append("GREETINGS TO ALL TRACKERS, CRACKERS AND CHIPPERS OF THE SCENE")
    return "   ·   ".join(bits) + "   ·   "
