"""Classifica cada release como JOGO ou APLICATIVO.

O acervo não traz essa informação, então ela é deduzida assim:
  1. o tipo do release: trainer é sempre de jogo; cracktro/intro quase sempre;
  2. marcas de plataforma e de pirataria de jogos (No-CD, PSX, GBA, +N…);
  3. uma lista de franquias e títulos de jogos;
  4. palavras típicas de títulos de jogos, desde que o nome não tenha cara de aplicativo;
  5. ajustes manuais para os casos ambíguos (ALWAYS_GAME / NEVER_GAME).
"""
from __future__ import annotations

import re
from collections import Counter


def _rx(words: str) -> re.Pattern:
    parts = [w.strip() for w in words.replace("\n", "|").split("|")]
    return re.compile("|".join(p for p in parts if p), re.I)


# Franquias, títulos e marcas de plataforma: basta aparecer no nome do release.
_strong = _rx(r"""
no-?cd | nocd | no-?dvd | fixed[ ._-]?exe | psx | ps2 | \bnds\b | \bgba\b | xbox | \bwii\b |
dreamcast | \bn64\b | megadrive | \bsnes\b | \bgoty\b | game of the year | region selector |
unreal | quake | \bdoom\b | half[ -]?life | counter[ -]?strike | call of duty | battlefield |
medal of honou?r | need for speed | \bnfs\b | fifa | pro evolution | \bnba\b | \bnhl\b | madden |
tomb raider | hitman | splinter cell | prince of persia | assassin'?s creed | far ?cry | crysis |
\bgta\b | grand theft | max payne | \bmafia\b | \bthe sims\b | \bmysims\b | simcity | sim city |
civilization | age of empires | age of mythology | warcraft | starcraft | \bdiablo\b(?!2oo2) |
command (and|&) con[qg]uer | \bcnc\b | red alert | tiberium | total war | might (and|&) magic |
heroes of | fallout | elder scrolls | oblivi?on | morrowind | skyrim | mass effect | dragon age |
bioshock | s\.?t\.?a\.?l\.?k\.?e\.?r | metro 20 | resident evil | silent hill | devil may cry |
street fighter | mortal kombat | tekken | \bsonic\b | \bmario\b | zelda | pokemon | final fantasy |
\blego\b | harry potter | star wars | lord of the rings | batman | spider-?man | x-men |
tom clancy | rainbow six | ghost recon | commandos | hearts of iron | europa universalis |
\banno \d | settlers | tropico | rollercoaster | zoo tycoon | flight simulator | colin mcrae |
\bdirt ?\d | test drive | burnout | flatout | trackmania | \bworms\b | lemmings | wolfenstein |
duke nukem | serious sam | painkiller | f\.e\.a\.r | dead space | dead island | dead rising |
left 4 dead | borderlands | bulletstorm | witcher | \bgothic\b | \brisen\b | two worlds | \bsacred\b |
titan quest | dungeon siege | neverwinter | baldur | icewind | old republic | \bjedi\b |
battlefront | empire at war | homeworld | supreme commander | company of heroes | dawn of war |
warhammer | world in conflict | rise of nations | stronghold | cossacks | blitzkrieg |
sudden strike | men of war | \bx-?com\b | jagged alliance | silent storm | operation flashpoint |
armed assault | \barma ?\d | delta force | vietcong | brothers in arms | day of defeat |
return to castle | \bil-2\b | sniper elite | ghostbusters | tony hawk | crazy taxi | \bspore\b |
sins of a solar | galactic civilizations | master of orion | space rangers | \bx3\b | freelancer |
\bportal ?2\b | dishonored | deus ex | \bthief\b | alan wake | l\.a\. noire | sleeping dogs |
saints row | just cause | red faction | \bhalo\b | gears of war | lost planet | bionic commando |
darksiders | the darkness | \bfable\b | dark souls | dragon'?s dogma | overlord | majesty |
evil genius | black (and|&) white | populous | dungeon keeper | theme hospital | theme park |
railroad tycoon | transport tycoon | patrician | port royale | pharaoh | rome total | shogun |
bet on soldier | first responder | pinball | chessmaster | solitaire | mahjongg? | mah jong |
bejeweled | \bzuma\b | plants vs | peggle | diner dash | cake mania | feeding frenzy | bookworm |
chuzzle | \bluxor\b | call of juarez | riddick | alone in the dark | king of fighters |
\bamnesia\b | penumbra | minecraft | terraria | angry birds | cut the rope | fruit ninja |
tycoon | (?<!pic)(?<!pic10f)(?<!pic18)(?<!avr)(?<!z80) simulator(?! ide) | \bracing\b | \brally\b |
motogp | formula 1 | \bf1 20 | nascar | \bwrc\b | \bpga\b | tiger woods | football manager |
championship manager | cricket | \brugby\b | \bgolf\b | snooker | billiard | bowling |
space invaders | asteroids | arkanoid | tetris | pac-?man | frogger | \bbreakout\b | bomberman |
lode runner | boulder dash | gauntlet | missile command | bubble bobble | magicka | \brage\b |
endless space | space marine | re-volt | superbike | team arena | airline tycoon | tintin |
richard burns | rocket league | another world | creature in the well | defenders of ekron |
operencia | valthirian | \bpoker\b | blood ?rayne | catastronauts | bugdom | big mutha |
billy hatcher | xlive | binding of isaac | edd the duck | cabela | maldita castilla |
bricks of | hydro thunder | motoracer | eternal eyes | well of souls | combat mission | act of war |
hollywood tycoon | no lives forever | black panther | duels of the planeswalkers | republic commando |
gamehouse | reflexive arcade | alawar | jigsaw | \bpuzzle\b | talisman | jewel match | chameleon gems |
cosmic stacker | jurassic realm | garden dreams | cooking dash | monopoly | da vinci code |
\bplatypus\b | mosaic tomb | ocean express | text express | cakemania | arkandroid | happy farm |
swap & fall | slimy blobs | silly balls | ricochet | star ?trek | hexen | carnivores |
giants\. citizen | hooligans\. | midnight outlaw | sports car gt | hard truck | extreme angler |
spintires | state of decay | supreme ruler | powerdrome | freedom fighter | torchlight | mx vs atv |
shadowgrounds | devastation | europa 1400 | onimusha | spell ?force | croc 2 | desperados |
gangsters | madtown madness | metal fatigu | no one lives forever | project igi? | submarine titan |
weakest lin | breakneck | starsiege | statrsiege | alice madness | assas+ins? creed | black mesa |
code of honor | \bdakar\b | infra complete | \binfernal\b | kingpin | machinarium | outrun |
\bshrek\b | the hobbit | antigraviator | battlestar galactica | ghost reco | earth 21\d\d |
\bmemoria\b | alter life | color hash | geneforge | warlords battlecry | age of wonders |
\bsnack 1 | \bboat 1 | 13th skull | magic checkers | magic(al)? ball | jewel of atlantis |
super stealball
""")

# Palavras comuns em títulos de jogos que também aparecem em aplicativos.
_weak = _rx(r"""
\bwar\b | \bwars\b | battle | soldier | commando | \bmission\b | tactical | knight | dragon |
legend | \bquest\b | \bsaga\b | chronicles | adventure | \bspace\b | galaxy | planet | kingdom |
empire | warrior | hunter | \bhero\b | heroes | sniper | \btank\b | pirate | ninja | samurai |
dungeon | castle | curse | island | treasure | monster | zombie | vampire | \bdemons?\b | \bhell\b |
apocalypse | survival | world of | rise of | fall of | age of | lord of | tales of | return of |
shadow of | night of | \bgames?\b
""")

# Cara de aplicativo (vence as palavras fracas, mas não as franquias).
_app = _rx(r"""
dvd | mp3 | mp4 | video | audio | convert | ripper | \bburn | recorder | editor | studio | office |
pdf | \bzip\b | \brar\b | backup | recovery | password | registry | clean | optimi[sz] | antivirus |
firewall | spyware | download | \bftp\b | mail | browser | screen ?saver | wallpaper | desktop |
clock | calendar | calender | photo | image | picture | icon | font | \bweb\b | html | php | sql |
database | server | network | monitor | manager | utilit | tools | toolkit | suite | driver | codec |
player | media | \btv\b | radio | karaoke | midi | vst | plug-?in | synth | drum | sampler | \bcad\b |
3ds max | maya | autocad | partition | \bdisk | drive | memory | \bram\b | \bcpu\b | benchmark |
3dmark | pcmark | system | windows | uninstall | translator | dictionary | typing | tutor |
accounting | invoice | finance | stock | camera | webcam | capture | scanner | \bocr\b | \bfax\b |
print | label | barcode | chart | diagram | mind ?map | encrypt | security | privacy | \block |
keylogger | \bspy | remote | \bvnc\b | \bvpn\b | proxy | chat | messenger | screenshot | \bide\b |
trojan | virus | malware | switcher | cookie | ebay | auction | \bfeed | subtitle | piano |
duplicate | finder | processor | maker | tweak | \bmac ?os | iso\b | swf | gif\b | \bpsp\b
""")

# Ajustes manuais (comparação por trecho do nome do release, em minúsculas).
ALWAYS_GAME = (
    "teenage mutant", "merchants of brooklyn", "13th skull", "hod dog king", "ufo afterligh",
    "supreme commande", "advanced tactical fighters", "f22 - air dominance", "astro fire",
    "baku baku", "bud tucker", "red hell", "time warriors", "ultimate body blows", "m.a.x.",
    "new year lemmings", "agon lost sword", "aquatic games", "stubbs the zombie",
    "der getraenkeshop", "dragon ball", "the cartel", "gunslinger", "magic ball", "magical ball",
    "space taxi", "dungeon scroll", "elite billiard", "space tunnels", "dragon stone",
    "elf bowling", "heroes of hellas", "lost treasures of eldorado", "jewel of atlantis",
    "pirate isles", "battle castles", "battleship chess", "time hunter", "wik and the fable",
    "magic checkers", "super stealball", "snowy", "small games collection", "acky's xp breakout",
    "sex island", "monster mash", "manhattanchase", "blowouttrainer", "highschool possession",
    "chevliers et marchands", "dragonrider", "emperor battle for dune", "tank racer",
    "alien vs predato", "landwirtschafts", "hps simulations", "attack on london", "jump jet",
    "demons are beautiful", "omens of war", "the chosen", "racewarkingdoms", "rwk kdhunter",
)
NEVER_GAME = (
    "warez collection", "star downloader", "staroffice", "dragon naturally", "naturallyspeaking",
    "nvidia", "magiciso", "magic iso", "ultraiso", "adobe", "corel", "nero", "diablo2oo2",
    "alien skin", "alienskin", "alien connections", "spectrasonics", "sonic solutions", "magicbit",
    "gamegain", "quest central", "escapers", "warranty hero", "ninjasurfing", "tubehunter",
    "superwave", "positive grid", "superbot", "crackme", "keygenme", "activator", "emeditor",
    "ultraedit", "hypersnap", "synchromagic", "simpo", "simplecast", "made simple",
    "virtualsoundstage", "bandstand", "solarwinds", "mindsutra", "galaxy turbo", "feeddemon",
    "zip portal", "math mechanix", "maxidix", "simaquarium", "battlestar 3", "magic utilities",
    "magictweak", "softmagic", "magic calender", "super utilit", "atlantis word",
    "screensaver", "game collector", "screen thief", "puzzle maker", "talisman desktop",
)

# Grupos dedicados a jogos: o que eles lançaram é jogo, salvo se o nome tiver cara de aplicativo.
CURATED_GAME_GROUPS = {
    "Razor1911", "SKiD ROW", "FAiRLiGHT", "HOODLUM", "DEViANCE", "Reloaded", "RELOADED", "CLASS",
    "MYTH", "KaOs", "TECHNIC", "RiTUEL", "CODEX", "ORiGiN", "DECOY", "GENOCiDE", "BACKLASH",
    "PARADiGM", "POD", "DARKSiDERS", "CRiMiNALS", "VACE", "Vitality", "ViTALiTY", "PROPHET",
    "CPY", "PLAZA", "PiZZA", "iND", "FANTASY", "cRO", "NUCLEAR", "STATiC", "TRSi", "HYBRiD",
}

# Coleções que não são grupos: o perfil delas não serve de pista.
NOT_A_GROUP = {"TorbyTorrents", "Diversos"}

_plus = re.compile(r"\s\+\s?\d{1,2}(?=$|\s|_|trn|trainer)", re.I)


def classify(track: dict, game_groups: set[str] | None = None) -> bool:
    """True se o release parece ser de um jogo."""
    name = (track.get("r") or "").lower()
    kind = track.get("k") or ""
    if any(s in name for s in NEVER_GAME):
        return False
    if kind in ("trainer", "cracktro"):
        return True
    if any(s in name for s in ALWAYS_GAME):
        return True
    if _plus.search(name):            # "+16" é marca de trainer
        return True
    if _strong.search(name):
        return True
    if _app.search(name):
        return False
    g = track.get("g")
    if g in CURATED_GAME_GROUPS:
        return True
    if _weak.search(name):
        return True
    if game_groups and g in game_groups and g not in NOT_A_GROUP and kind in ("launcher", "instalador", ""):
        return True
    return False


def reason(track: dict, game_groups: set[str] | None = None) -> str:
    """Depuração: qual regra decidiu."""
    name = (track.get("r") or "").lower()
    for label, rx in (("plus", _plus), ("strong", _strong), ("app", _app), ("weak", _weak)):
        m = rx.search(name)
        if m:
            return f"{label}:{m.group(0)!r}"
    return "group" if game_groups and track.get("g") in game_groups else "-"


def game_groups(tracks: list[dict]) -> set[str]:
    """Grupos em que pelo menos metade dos releases são trainers/intros."""
    total, game = Counter(), Counter()
    for t in tracks:
        total[t["g"]] += 1
        if t.get("k") in ("trainer", "cracktro"):
            game[t["g"]] += 1
    return {g for g, n in total.items()
            if n >= 2 and game[g] / n >= 0.5 and g not in NOT_A_GROUP}


# Subcategorias exibidas na aba JOGOS (rótulo, tipos de release)
SECTIONS = [
    ("KEYGENS DE JOGOS", ("keygen",)),
    ("CRACKS / ACTIVATORS DE JOGOS", ("crack", "patch", "loader")),
    ("TRAINERS", ("trainer",)),
    ("CRACKTROS / INTROS", ("cracktro",)),
    ("INSTALADORES / LAUNCHERS", ("instalador", "launcher", "nfo viewer", "")),
]
