# KeygenPlayer2000

[Português (BR)](README.md) · **English**

[![Release](https://img.shields.io/github/v/release/omfgnick/KeygenPlayer2000?color=informational)](https://github.com/omfgnick/KeygenPlayer2000/releases/latest)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-informational)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-informational)](requirements.txt)

A desktop museum of keygen and cracktro music — guided tour, timeline,
formats room, glossary and an archive of 4,871 tracker modules — in
**Python + PySide6**, built as a **single executable**, styled like a
skinned 2000s media player.

Written by [Nicolas Mesquita](https://github.com/omfgnick). The idea is to
play the original files and tell where this music came from: who composed
it, which groups released it, how trackers worked and why a whole song fit
in a few KB.

> The app does **not** contain cracks or keygens. It only plays the music,
> which is tracker modules, and tells its story. The music belongs to its
> authors and is not part of this repository.

![Classics room in English](docs/screenshot-classics-en.png)

## Layout

```
main.py               entry point
KeygenPlayer2000.spec builds the single-file executable (PyInstaller)
keygen_player/
  app.py              main window in the exhibit layout
  exhibit.py          room rail and the stops / eras / formats strip
  museum.py           eras, guided tour, glossary, formats, dating
  lore.py             group, musician and classic stories; the NFO
  content_en.py       all museum text in English
  engine.py           real-time audio, mute/solo, Amiga, speed
  openmpt.py          ctypes wrapper for libopenmpt
  pattern.py          the tracker score scrolling
  art.py              procedural 320×200 cracktro art
  skin.py             7-segment LCD, buttons, sliders, spectrum
  winframe.py         native frame: maximize, Snap, resize edges
  media.py            media keys and the Windows media overlay
  catalog.py stats.py games.py i18n.py about.py
data/catalog.json.gz  archive index (metadata, no audio)
lib/                  libopenmpt 0.8.10 (BSD)
tools/                rebuild the index and the icon
```

## The rooms

The window is laid out like an exhibition. Rooms sit on the left; in the
centre, **the piece** (cracktro art or pattern) with the **wall text**
beside it; below, the works in the room and the technical NFO; the player
sits at the bottom.

| Room | What it shows |
| --- | --- |
| Guided tour | 11 stops, from the Amiga cracktro to *Unreal Superhero 3*; advances by itself |
| Timeline | Six eras, from 1982 to the revival, with the tracks dated in each |
| Formats | MOD, S3M, XM, IT, Future Composer and MO3, with archive statistics |
| Glossary | Keygen, cracktro, tracker, NFO, greets, the Paula chip and more |
| Classics | 24 iconic tracks, each with a note on why it became a classic |
| Games | Game keygens, cracks, trainers, cracktros and installers |
| Groups and Musicians | 600+ groups and the musicians found in the credits |
| Your collection | Favorites, most played, history and tour progress |
| Local files | Your own `.mod/.xm/.s3m/.it/.mo3…`, by button or drag and drop |

Every track gets its own procedural art (plasma, starfield, tunnel, 3D
checkerboard, raster bars), exportable as PNG, and an NFO with the
technical record and the messages musicians hid in instrument names. The
pattern view shows the score scrolling, with per-channel mute and solo. The
player has Amiga sound (the Paula chip's filter and resampler), 0.5x–2x
speed, subsongs, stereo separation and media keys. The whole app, museum
texts included, switches between Portuguese and English without stopping
the music.

## Three decisions worth knowing

**The date belongs to the music, not the crack.** A 1993 tune may have
been used in a 2005 keygen, so the timeline year comes from what is written
inside the module: credits, copyright and dates in instrument names. Lines
left by whoever ripped the file are skipped, since they date the
extraction, not the composition. Only when none of that exists does the
year come from the release name, and the NFO says which source was used.

**Wall texts are 50 to 80 words.** In a museum almost nobody reads a long
label word by word. Every stop, era and room opens with a short text and a
headline; the full text sits behind "Read more", and the technical record
moved to the NFO, where it does not compete with the story.

**The frameless window is still a Windows window.** A frameless Qt window
loses Snap, `Win+arrows` and edge resizing. `winframe.py` restores the
native styles and answers `WM_NCHITTEST` and `WM_NCCALCSIZE` directly —
maximized, it fills the monitor's work area, not the whole screen, so the
taskbar stays visible.

## About the music

The repository only carries the index (`data/catalog.json.gz`): name,
group, release, format, channels and credits for each track, read from the
modules themselves. The audio is downloaded from the
[sxiii/keygen-music](https://github.com/sxiii/keygen-music) mirror, which
preserves the KeygenMusic.net archive, the first time a track plays, and is
cached locally from then on.

## Install

Download `KeygenPlayer2000.exe` from the
[Releases page](https://github.com/omfgnick/KeygenPlayer2000/releases/latest).
It is a single file: no installer, no Python needed.

The exe is not code-signed, so SmartScreen may warn about an unknown
publisher. Click "More info" and then "Run anyway".

Or run from source:

```powershell
git clone https://github.com/omfgnick/KeygenPlayer2000.git
cd KeygenPlayer2000
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

## Shortcuts

| Key | Action | Key | Action |
| --- | --- | --- | --- |
| `Space` | play / pause | `P` | art / pattern |
| `Z` / `B` | previous / next | `A` | Amiga sound |
| `X` / `C` / `V` | play / pause / stop | `S` | next subsong |
| `←` / `→` | back / forward 5 s | `N` | show / hide NFO |
| `F` | favorite | `Ctrl+F` | search |
| `Ctrl+O` | open files | `F1` | about and credits |

## Data and privacy

Everything stays local. Favorites, plays, history and tour progress live in
`%LOCALAPPDATA%\KeygenPlayer2000\stats.json`, and downloaded tracks in
`%LOCALAPPDATA%\KeygenPlayer2000\cache`. There is no account and no
telemetry: the only connection the app opens on its own is the track
download from `raw.githubusercontent.com`.

## Requirements

- Windows 10 or 11
- Internet to download each track the first time it plays
- Python 3.12+ and the packages in `requirements.txt` — only to run or
  build from source

## Development

Build the executable:

```powershell
.venv\Scripts\pyinstaller KeygenPlayer2000.spec --noconfirm
```

The result is `dist\KeygenPlayer2000.exe`, about 53 MB.

Rebuild the index from a clone of `sxiii/keygen-music`:

```powershell
.venv\Scripts\python tools\build_index.py C:\path\to\keygen-music\music
```

## Credits

**Music**: © its authors, the scene musicians. KeygenMusic.net archive,
much of it extracted by Rav3n, via the `sxiii/keygen-music` mirror.
**libopenmpt**, BSD — the playback engine, the same one OpenMPT uses.
**Qt / PySide6**, LGPLv3. **sounddevice** + PortAudio, MIT. **NumPy**, BSD.
**PyWinRT**, MIT — Windows media keys. **PyInstaller** — the single
executable. The look is original, inspired by the skinned players of the
era.

## License

GPL-3.0. See [LICENSE](LICENSE). libopenmpt in `lib/` has its own BSD
license (`lib/LICENSE-libopenmpt.txt`).
