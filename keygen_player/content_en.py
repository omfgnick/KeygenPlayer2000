"""English versions of the museum and history texts (same facts as lore.py / museum.py)."""
from __future__ import annotations

# --------------------------------------------------------------------------- lore.py
KINDS = {
    "keygen": ("KEYGEN",
               "Serial number generator. It was the group's 'signature': a window with a pixel-art "
               "logo and a tracker tune blasting as soon as it opened. Since the program had to be "
               "tiny, the music came as a tracker module of just a few KB."),
    "crack": ("CRACK",
              "A patch that removes a program's protection. Many played music while patching, "
              "inheriting the keygen aesthetic."),
    "trainer": ("TRAINER",
                "A game modifier (infinite lives, ammo, money…). The '+N' in the name tells how "
                "many options the trainer offers."),
    "cracktro": ("CRACKTRO",
                 "Crack intro: the animated screen shown before a pirated game. Born in the 80s on "
                 "the Commodore 64 and the Amiga, it is the direct ancestor of the demoscene and of "
                 "keygen music."),
    "instalador": ("INSTALLER", "The release's custom installer, with its own music."),
    "launcher": ("LAUNCHER", "Launcher for the cracked game/program, with its own music."),
    "nfo viewer": ("NFO VIEWER", "Viewer for the release's .NFO file (the group's ASCII-art "
                   "'business card')."),
    "patch": ("PATCH", "A fix applied to the original executable."),
    "loader": ("LOADER", "A loader that changes the program in memory instead of modifying the file."),
}

FORMATS = {
    "mod": "MOD: the Amiga format. Born with Ultimate Soundtracker (1987); the classic version has "
           "4 channels, exactly what the Amiga's Paula sound chip could play.",
    "xm": "XM: the FastTracker 2 format (Triton, 1994), the tracker most used by keygen musicians "
          "on the PC. Up to 32 channels, instruments with envelopes.",
    "s3m": "S3M: the Scream Tracker 3 format, by Future Crew (1994), a pillar of the 90s PC scene.",
    "it": "IT: the Impulse Tracker format (Jeffrey Lim, 1995), with resonant filters and New Note "
          "Actions.",
    "mo3": "MO3: a compressed module (samples in MP3/Vorbis) created by Un4seen. Ideal for fitting "
           "inside a small executable.",
    "mptm": "MPTM: OpenMPT's own format.",
}

GROUPS = {
    "Razor1911": "One of the oldest groups in the scene: founded in 1985 in Norway, it started on "
                 "the Commodore 64, moved to the Amiga and then to the PC. It makes cracks and "
                 "demos. It was one of the targets of Operation Buccaneer (2001), the big US "
                 "offensive against the warez scene, and still kept going. Swedish musician "
                 "Dubmood is closely associated with the group.",
    "FAiRLiGHT": "Founded in 1987 in Sweden, in the Commodore 64 days. It is both a cracking group "
                 "and a demoscene legend, and one of the oldest names still active.",
    "PARADOX": "Veteran group from the late 80s Amiga era. It later became famous on the PC and on "
               "consoles. Its keygens and intros carried music by names like Dubmood and Estrayk.",
    "SKiD ROW": "An Amiga-era group (early 90s) that came back in the 2000s with PC games.",
    "HYBRiD": "Amiga and DOS era veteran, known for its game intros.",
    "CORE": "CORE (Challenge Of Reverse Engineering) is perhaps the name most associated with "
            "keygen music. It made keygens for Windows and Mac for years, always with polished "
            "windows and memorable chip tunes.",
    "FFF": "FFF (Fighting For Fun) was one of the most prolific keygen teams of the 2000s. It is the "
           "group with the most tracks in this collection.",
    "TSRh": "TSRh TeaM, a team of Russian origin very active in the 2000s with application cracks "
            "and keygens.",
    "AGAiN": "Team AGAiN: application cracks and keygens in the 2000s. It used tunes by chip scene "
             "musicians such as LHS.",
    "tPORt": "tPORt: one of the most prolific application cracking teams of the 2000s.",
    "SnD": "SnD (Seek and Destroy): application keygens and cracks, with a huge music collection.",
    "AT4RE": "AT4RE (Arab Team 4 Reverse Engineering): an Arab reverse engineering team, also known "
             "for its tutorials.",
    "R2R": "Team R2R: specialized in audio software (DAWs, VST plugins). It made sense to take the "
           "soundtrack seriously.",
    "AiR": "AiR: specialized in plugins and audio software, as the titles in the collection show "
           "(Melodyne, Omnisphere, Reason…).",
    "DEViANCE": "An early-2000s PC games group, also known for its trainers.",
    "HOODLUM": "A PC games group of the 2000s.",
    "ECLiPSE": "Application cracking team. Notice the 'intro number NN' series in the tunes.",
    "DYNAMiCS140685": "Application cracking team with a large module collection.",
    "TorbyTorrents": "Not a cracking group, but a collection of releases from many sources "
                     "distributed via torrent.",
    "Diversos": "Loose releases from smaller or unidentified groups.",
}

MUSICIANS = {
    "Dubmood": "Swedish chip musician living in Marseille. He published his first chiptunes on the "
               "Mod Archive in 1996 and composed for several cracking groups, above all Razor 1911. "
               "One of the most recognizable names of the genre.",
    "4mat": "4mat (Matthew Simmonds), British musician from the Amiga era (group Anarchy). He later "
            "made game soundtracks and became a chiptune reference.",
    "Purple Motion": "Jonne Valtonen, Finnish, musician of the legendary Future Crew (Second "
                     "Reality). He later became an orchestral composer.",
    "Skaven": "Peter Hajba, Finnish, also from Future Crew and co-author of the Second Reality "
              "soundtrack. He later moved to the games industry.",
    "Necros": "Andrew Sega, American tracker musician from the Impulse Tracker era.",
    "Drax": "Thomas Mogensen, Danish Commodore 64 musician.",
    "Barry Leitch": "Scottish composer of 80s and 90s game soundtracks (the Lotus series, among "
                    "others).",
    "Rez": "One half of the duo behind Unreal Superhero 3. In the files he signs as 'rez/eclipse'.",
    "Kenët": "Rez's partner on Unreal Superhero 3.",
}

CLASSIC_NOTES = {
    "unreal-superhero-3":
        "The most iconic keygen tune of all. Kenët & Rez composed it as the 'third anthem' for a "
        "friend nicknamed Unreal (Rez's own words on chipmusic.org). It was used in countless "
        "keygens and became the basis of remixes, YouTube Poops and YTPMVs. This copy came from a "
        "Winamp 5.0 RC8 crack by DYNAMITE. The instrument names greet eclipse, mandarine, tpolm, "
        "rebels, digisonic…",
    "unreal-superhero-2":
        "The predecessor of Unreal Superhero 3. In the instruments, Rez signs 'by rez/eclipse+tpolm' "
        "and says it was 'especially done for my super wojtek'.",
    "paradox-3":
        "Dubmood signs 'dubmood / Razor1911' in the first instrument. The internal title is "
        "'Paradox #3'. The other instruments carry a message in Swedish about a hangover "
        "('Bakfullechip' is something like 'hangover chip'). It played in Paradox's nVidia DVD "
        "Decoder keygen, one of the most remembered tracks of the genre.",
    "moonflight":
        "'Composed and tracked 100% by LHS', finished on 01.11.2003, originally for a Lightforce GBA "
        "intro, according to the instruments themselves. It became famous in Team AGAiN's keygen.",
    "toilet-story":
        "Ghidorah and his 'Toilet Story' series, reused many times in cracks. In this 'looped & "
        "extended' version he thanks Zalza for samples.",
    "black-lipstick":
        "4mat, 'atebit 2009'. It is among the 100 of the 'Essential Keygen Music' collection. The "
        "note 'Extracted by Rav3n, for KeygenMusic.net' shows where this copy came from.",
    "her-10":
        "'(c) estrayk ^ paradox'. Estrayk has dozens of tracks spread across the collection.",
    "a-sad-touch":
        "By arachno \\ coolphat. It is no. 2 in the 'Essential Keygen Music' collection. This copy "
        "was in a DEViANCE trainer for Age of Empires III.",
    "grannys-mambo":
        "'granny's doing tha mambo, and grandpa's banging that bongo', by arachno & decibelter.",
    "tuborg-heaven":
        "'by zalza (rebels) - 02', with a 'hello all chippers!'. Zalza is one of the musicians most "
        "present in the collection.",
    "synergetic":
        "A cooptune by gusse & keyg & loonie (DIGISONIX).",
    "little-computer-boy":
        "Look & Zalza, 2000: 'chipmusic rulez forever!'.",
    "spineless":
        "Falcon/pulse+tdr, made in Skale Tracker.",
    "nelly-8bit":
        "Laamaa, 2007. Composed for an OHC (One Hour Compo), where it took 1st place.",
    "ninja-bolognese":
        "Credited to Chavez in the 'Essential Keygen Music' collection. This copy has no internal "
        "credits.",
    "tekilla-groove":
        "'by zalza of tql 1999', with greetings to maktone, dawn and others.",
    "broken-heart":
        "'Broken heart' by Kluris, dated 21.08.00, 4:56 long.",
    "alone-in-the-scene":
        "An anonymous anthem: the 'Essential Keygen Music' collection also lists the author as "
        "unknown.",
    "core-1992":
        "Maktone made this chipremix of 'superstars n class', in his words 'one of the first and "
        "best mods I've got'. It is one of CORE's most played tracks on Last.fm.",
    "fairlight-cracktro":
        "Fairlight cracktro music by Jogeir Liljedahl ('(c) 1993 noiseless'). It was ripped from "
        "the original Amiga format and converted.",
    "minimum-velocity":
        "Purple Motion of Future Crew, 1993, 'used only 2 channels!!!!!!!'. A Scream Tracker 3 S3M "
        "reused in a crack.",
    "mangrove":
        "Skaven/FC (Future Crew), a reggae tune in Scream Tracker 3.",
    "lotus-2":
        "'by Barry Leitch': the title and credit point to the Lotus Turbo Challenge 2 soundtrack. "
        "Game music reused in an AGAiN keygen for Total Commander.",
    "r2d2":
        "Funky Fish, 'R2-D2', October 2005. Part of the 'Essential Keygen Music' collection.",
}

# --------------------------------------------------------------------------- museum.py
ERAS = {
    "origens": ("1982–1989 · THE ORIGINS", "The origins: cracktros on the Commodore 64 and the Amiga", [
        "In the early 80s, people cracking Commodore 64 games started adding a small intro before "
        "the game: group logo, scrolling text and music. It was the cracker's signature and the "
        "place to send 'greets' to friends. The cracktro was born.",
        "The Amiga (1985) brought the Paula sound chip, with 4 channels of 8-bit samples. In 1987 "
        "Karsten Obarski's Ultimate Soundtracker created the MOD format and the idea of a "
        "'tracker': music written in tables (patterns) that scroll from top to bottom.",
        "Those intros gave birth to the demoscene: groups making demos just to show off code, art "
        "and music, with no game at all.",
    ]),
    "trackers": ("1990–1994 · THE TRACKER ERA", "The tracker era: the Amiga at its peak, the PC arrives", [
        "ProTracker becomes the standard on the Amiga. On the PC, sound cards open the way for its "
        "own trackers: Scream Tracker 3 (Future Crew, 1994, S3M format) and FastTracker 2 (Triton, "
        "1994, XM format).",
        "Second Reality, by Finland's Future Crew, shown at Assembly 1993, becomes one of the most "
        "famous demos of all time. Its musicians, Purple Motion and Skaven, are in this collection "
        "with tunes from that time reused in cracks.",
        "Files were traded on BBSs (dial-up servers) and on floppy disks sent by mail.",
    ]),
    "pc": ("1995–1999 · THE PC TAKES OVER", "The PC takes over and the musical keygen is born", [
        "Impulse Tracker (1995) completes the PC tracker trio. The internet replaces BBSs, and the "
        "warez scene starts circulating over FTP and IRC.",
        "As serial number protection spreads, groups release small key generators: Windows "
        "programs with a pixel-art window and a tracker module playing. Since the executable had "
        "to be tiny, short chip-style loops (chiptunes) dominate, direct heirs of the cracktros.",
        "The chip scene grows alongside. Zalza, one of the musicians most present in this "
        "collection, signs 'tekilla groove' in 1999.",
    ]),
    "auge": ("2000–2005 · THE GOLDEN AGE OF KEYGENS", "The golden age: keygens reach everyone", [
        "With Windows XP, P2P (Napster, Kazaa, eMule) and BitTorrent (2001), keygens and cracks "
        "leave the closed circle of the scene and reach ordinary users. That is how a whole "
        "generation heard this music, often without knowing where it came from.",
        "Teams like FFF, TSRh, tPORt, CORE, AGAiN and SnD put out hundreds of releases, each with "
        "its soundtrack. Unreal Superhero 3 (Kenët & Rez) becomes an anthem. LHS's Moonflight is "
        "from 2003.",
        "The crackdown grows too: the US Operation Buccaneer (December 2001) and Operation Fastlink "
        "(2004) arrest members of several groups.",
    ]),
    "tardia": ("2006–2012 · LATE ERA", "Late era and the start of preservation", [
        "Online activation, DRM and stores like Steam change the game, and musical keygens become "
        "rarer.",
        "Chip musicians remain active: Laamaa wins a One Hour Compo in 2007 with 'nelly in 8bit "
        "land', and 4mat signs 'black lipstick' in 2009.",
        "Preservation begins. KeygenMusic.net gathers thousands of tracks extracted from "
        "executables. Hundreds of files in this collection carry the note 'Extracted by Rav3n for "
        "KeygenMusic.net', dated 2012.",
    ]),
    "revival": ("2013+ · REVIVAL", "Revival: the music leaves the executable", [
        "Keygen music becomes nostalgia and culture: YouTube compilations, browser players (like "
        "keygenmusic.tk) and artists who compose in keygen style on purpose.",
        "This museum is part of that movement: playing the original modules, reading the messages "
        "the musicians left in the instruments and understanding where it all came from.",
    ]),
}

GLOSSARY = {
    "Keygen": ("Keygen", "Key generator: a program that computes valid serial numbers for a piece "
               "of software. In the scene it also became the group's showcase, with a styled window "
               "and tracker music."),
    "Crack": ("Crack", "A modification that removes or bypasses the protection of a program or game."),
    "Patch": ("Patch", "A program that applies a crack by changing bytes of the original executable."),
    "Loader": ("Loader", "A program that starts the software and changes its memory at runtime, "
               "without touching the file on disk."),
    "Trainer": ("Trainer", "A game modifier with 'cheats' (infinite lives, money…). The '+12' in the "
                "name tells how many options it has."),
    "Cracktro": ("Cracktro", "Short for 'crack intro': the animated screen shown before a cracked "
                 "game, with logo, scrolling text, effects and music. Born on the Commodore 64 and "
                 "the Amiga."),
    "Demoscene": ("Demoscene", "A subculture of programmers, artists and musicians who make 'demos': "
                  "real-time audiovisual productions to show off technical skill. It grew out of "
                  "cracktros."),
    "Warez scene": ("Warez scene", "The organized 'scene' of groups competing to be first to "
                    "release cracked software and games, with its own format and quality rules."),
    "Release group": ("Release group", "The group that signs a scene release (Razor 1911, CORE, "
                      "FFF…). The name goes in the file, in the NFO and in the keygen window."),
    "NFO": ("NFO", "A text file that comes with a release, with information and ASCII art. It is "
            "the group's 'business card'."),
    "Greets": ("Greets", "Greetings to other groups and friends, found in cracktros, NFOs and even "
               "in the instrument names of modules."),
    "Tracker": ("Tracker", "A music program where songs are written in vertical tables (patterns), "
                "row by row, with note, instrument, volume and effect per channel."),
    "Módulo": ("Module", "A tracker music file (.mod, .xm, .s3m, .it). It stores score and samples "
               "together, which is why it fits in a few KB and sounds the same on any machine."),
    "Pattern": ("Pattern", "A block of the song in the tracker, usually 64 rows. A song is a "
                "sequence of patterns."),
    "Order list": ("Order list", "The sequence in which patterns are played. The same pattern can "
                   "repeat several times."),
    "Sample": ("Sample", "A recorded sound (a kick drum, a chord, a square wave) that the tracker "
               "plays at different pitches."),
    "Canal": ("Channel", "An independent tracker 'voice'. The classic MOD has 4 channels, the same "
              "number as the Amiga's Paula chip."),
    "Chiptune": ("Chiptune", "Music that imitates (or uses) old sound chips: square waves, fast "
                 "arpeggios and tiny samples. The dominant style in keygens."),
    "Paula": ("Paula", "The Amiga's sound chip: 4 channels of 8-bit samples. Its characteristic "
              "sound can be emulated in this player (AMIGA button)."),
    "Ripar": ("Ripping", "Extracting the music (or another resource) from inside an executable. "
              "That is how keygen music collections were built."),
    "BBS": ("BBS", "Bulletin Board System: a server reached by dial-up modem. It was the main way "
            "the scene traded files before the internet."),
    "Compo": ("Compo", "A competition at demoscene parties (music, graphics, demos). An OHC, or One "
              "Hour Compo, gives you just one hour to compose."),
    "Subsong": ("Subsong", "Some tracker songs store more than one track in the same file. The SUB "
                "button switches between them."),
}

FORMAT_ROOM = {
    "mod": ("MOD · ProTracker and the Amiga",
            "The original format. Born with Ultimate Soundtracker (1987), consolidated by ProTracker, "
            "and with 4 channels in its classic version, one per channel of the Paula chip. Turn on "
            "the AMIGA button to hear it with the Amiga's filter and resampler."),
    "s3m": ("S3M · Scream Tracker 3",
            "The Scream Tracker 3 format, by Future Crew (1994). It brought more channels and FM "
            "synthesis (OPL) support. It was the tool of the Second Reality era."),
    "xm": ("XM · FastTracker 2",
           "The FastTracker 2 format, by the group Triton (1994). Instruments with envelopes, up to "
           "32 channels. It is the most common format in keygen music. Notice how many files here "
           "were saved by MilkyTracker, MadTracker or XMLiTE, which also write XM."),
    "it": ("IT · Impulse Tracker",
           "The Impulse Tracker format (Jeffrey Lim, 1995): resonant filters, New Note Actions and "
           "many channels. More common in the more elaborate tracks."),
    "fc14": ("FC · Future Composer",
             "An Amiga format based on synthesized sounds and macros instead of long samples, which "
             "produces the 'chip' timbre typical of Amiga cracktros and intros. It appears here as "
             "FC13 and FC14."),
    "mo3": ("MO3 · compressed module",
            "Created by Un4seen: samples are compressed as MP3 or Vorbis, which makes the file small "
            "enough to fit inside a keygen."),
}

TOUR = [
    ("Amiga roots",
     "Start at the origin. This is the music of a Fairlight cracktro, composed by Jogeir Liljedahl "
     "('(c) 1993 noiseless') and ripped from the original Amiga format. Years later, someone reused "
     "it in a Windows crack. It is the link between the two eras."),
    ("The Finnish demoscene",
     "Purple Motion of Future Crew, in 1993. He wrote in the instruments: 'used only 2 "
     "channels!!!!!!!'. Doing a lot with little is the ethic of the whole scene."),
    ("Scream Tracker 3",
     "Skaven, the other Future Crew musician, with a reggae tune made in Scream Tracker 3, Future "
     "Crew's own tracker. Demo music ends up inside a crack."),
    ("Recycled game music",
     "'by Barry Leitch': the title points to the Amiga Lotus Turbo Challenge 2 soundtrack. Many "
     "keygens used music from games and demos the crackers loved."),
    ("The chip sound is born",
     "'by zalza of tql 1999'. Short loops, square waves, fast arpeggios: the sound that would define "
     "keygen music. Notice the greetings in the instruments."),
    ("chipmusic rulez forever!",
     "Look & Zalza, 2000. The message is in the instruments. The turn of the millennium is the "
     "beginning of the golden age."),
    ("The anthem",
     "Unreal Superhero 3, by Kenët & Rez: the most famous keygen tune of all. Used in countless "
     "releases, it became a meme, a remix staple and a symbol of the genre."),
    ("Golden age",
     "Moonflight, by LHS, finished on 01.11.2003 according to the instruments. The peak of keygens, "
     "when P2P carried these tunes to millions of computers."),
    ("Dubmood",
     "'dubmood / Razor1911' in the first instrument, in a Paradox keygen. Dubmood is one of the most "
     "recognizable names of the genre."),
    ("Compo culture",
     "Laamaa, 2007: made in a One Hour Compo (one hour to compose) and the winner. The chip scene "
     "stayed alive while musical keygens grew rarer."),
    ("Preservation",
     "4mat, 2009. Notice the line 'Extracted by Rav3n, For KeygenMusic.net': that is how this "
     "collection was saved, file by file. End of the tour. Now explore the timeline, the groups and "
     "the musicians."),
]

# --------------------------------------------------------------------------- games.py
SECTIONS = {
    "KEYGENS DE JOGOS": "GAME KEYGENS",
    "CRACKS / ACTIVATORS DE JOGOS": "GAME CRACKS / ACTIVATORS",
    "TRAINERS": "TRAINERS",
    "CRACKTROS / INTROS": "CRACKTROS / INTROS",
    "INSTALADORES / LAUNCHERS": "INSTALLERS / LAUNCHERS",
}

# --------------------------------------------------------------------------- exhibit mode
ERA_LEADS = {
    "origens": "In the early 80s, people cracking Commodore 64 games began signing their work with a "
               "small intro: logo, scrolling text and music. The cracktro was born. With the Amiga and "
               "the MOD format (1987), music started being written in trackers, and those intros gave "
               "birth to the demoscene.",
    "trackers": "ProTracker rules the Amiga, and the PC gets its own trackers: Scream Tracker 3 and "
                "FastTracker 2, both from 1994. Future Crew shows Second Reality in 1993. Files travel "
                "through BBSs and floppy disks sent by mail.",
    "pc": "With Impulse Tracker (1995) and the internet, the scene moves to FTP and IRC. Groups start "
          "releasing key generators with a pixel-art window and a module playing. Since the executable "
          "had to be tiny, short chip loops take over.",
    "auge": "Windows XP, P2P and BitTorrent bring keygens and cracks to ordinary users, and a whole "
            "generation hears this music without knowing where it came from. FFF, CORE, AGAiN and SnD "
            "put out hundreds of releases. Unreal Superhero 3 becomes an anthem, and the crackdown grows "
            "with operations Buccaneer and Fastlink.",
    "tardia": "Online activation, DRM and stores like Steam make musical keygens rare, but chip musicians "
              "stay active. Preservation begins: KeygenMusic.net gathers thousands of tracks extracted "
              "from executables, many of them by Rav3n.",
    "revival": "Keygen music becomes nostalgia and culture: compilations, browser players and artists who "
               "compose in the style on purpose. This museum is part of that movement: playing the "
               "original modules and telling where it all came from.",
}

ROOM_INTROS = {
    "tour": ("GUIDED TOUR · 11 STOPS", "A history of keygen music in 11 tracks",
             "From the Amiga cracktro to the Unreal Superhero 3 anthem, through the Finnish demoscene and "
             "the chip scene. Each stop plays a track and tells its context. When a track ends, the tour "
             "moves on by itself."),
    "eras": ("TIMELINE", "From 1982 to today",
             "Six eras, from the first cracktros to the revival. Pick an era on the strip below to read "
             "its story and hear the tracks dated to that time. The date belongs to the music, not to "
             "the crack: a 1993 tune may have been used in a 2005 keygen."),
    "formats": ("FORMATS ROOM", "Why do these tunes fit in a few KB?",
                "An MP3 stores finished sound. A tracker module stores the score and short samples, and "
                "the computer assembles the music in real time. That is how a 50 KB keygen could play "
                "minutes of music. Pick a format on the strip below."),
    "glossary": ("GLOSSARY", "The words of the scene",
                 "Keygen, cracktro, tracker, NFO, greets: the vocabulary you need to visit the museum. "
                 "Pick a term in the list."),
    "classics": ("CLASSICS", "The most remembered tunes",
                 "24 iconic tracks, each with a note on why it became a classic. Select one to read its "
                 "story, double-click to play."),
    "games": ("GAMES", "Music from game releases",
              "Tunes from game keygens, cracks, trainers, cracktros and installers, separated by type of "
              "release."),
    "groups": ("GROUPS", "The release groups",
               "More than 600 groups, from veterans like Razor 1911 and Fairlight to the keygen teams of "
               "the 2000s. Select a group to read about it."),
    "musicians": ("MUSICIANS", "Who made the music",
                  "Musicians detected from the credits written inside the files. Many tracks have no "
                  "known author: the scene often signed only with the group's name."),
    "mine": ("YOUR COLLECTION", "Your visit so far",
             "Your favorites, most played tracks and listening history. Everything is saved on this "
             "computer."),
    "local": ("LOCAL FILES", "Your own modules",
              "Open .mod, .xm, .s3m, .it and other tracker files from your disk with the ⏏ button, or drag "
              "them onto the window."),
    "search": ("SEARCH", "Search results",
               "Group, software, title, musician or a message hidden in the instruments."),
}
