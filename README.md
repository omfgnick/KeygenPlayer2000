# KEYGEN PLAYER 2000

**Um museu desktop da música de keygen e cracktro**, com cara de player skinnado dos anos 2000.
O app toca os módulos tracker originais e conta a história de cada um: de onde veio essa música,
quem compôs, quais grupos lançavam e como funcionavam os trackers.

*A desktop museum of keygen and cracktro music. [English below](#english).*

![Visita guiada tocando, com a visão de pattern aberta](docs/screenshot-tour.png)

> Windows 10/11 · Python 3.12 + PySide6 · áudio pela libopenmpt · interface em português e inglês

---

## O que tem

### O museu
- **▶ Visita guiada**: a história em 11 faixas, da cracktro do Amiga ao *Unreal Superhero 3*.
  Cada parada tem um texto curto e a visita avança sozinha quando a música termina.
- **Linha do tempo**: seis eras, de 1982 ao revival, cada uma com texto curto, texto completo
  e as faixas daquela época. O ano vem do que está escrito dentro do módulo (créditos, copyright,
  datas) ou do nome do release.
- **Sala dos formatos**: MOD, S3M, XM, IT, Future Composer e MO3. Por que uma música inteira
  cabia em poucos KB?
- **Glossário**: keygen, cracktro, tracker, pattern, NFO, greets, chip Paula e outros termos da cena.

### O acervo
- **4.871 faixas** de **mais de 600 grupos** (acervo do KeygenMusic.net, pelo espelho
  [sxiii/keygen-music](https://github.com/sxiii/keygen-music)).
- **★ Clássicos**: 24 faixas icônicas (*Unreal Superhero 3*, *Paradox #3*, *Moonflight*,
  *Toilet Story*, *Black Lipstick*…), cada uma com uma nota sobre por que virou clássico.
- **Jogos**: só as músicas de releases de jogos, separadas em keygens, cracks, trainers,
  cracktros e instaladores.
- **Grupos** e **Músicos**, com histórias e estatísticas, e busca por grupo, software, título,
  músico ou recado escondido nos instrumentos.
- **Sua coleção**: favoritos, mais tocadas, histórico e progresso da visita.
- **Arquivos locais**: abra seus próprios `.mod/.xm/.s3m/.it/.mo3…` pelo botão ⏏ ou arraste
  para a janela.

### Cada faixa
- **Arte de cracktro procedural** (plasma, starfield, túnel, xadrez 3D, raster bars), gerada
  para a faixa e exportável em PNG.
- **Texto de parede** curto, com "Ler mais", e o **NFO técnico**: ficha, formato, tracker,
  canais e os recados que os músicos escondiam nos nomes dos instrumentos.
- **Visão de pattern**: a partitura do tracker rolando, com mute e solo por canal.

### O player
- LCD de 7 segmentos, analisador de espectro e VU por canal.
- **Som de Amiga**: emula o filtro e o resampler do chip Paula nos MODs.
- Velocidade de 0,5x a 2x, subsongs, separação estéreo, aleatório e repetir.
- Teclas de mídia do teclado e o painel de mídia do Windows.
- Janela que maximiza, redimensiona pelas bordas e aceita o Snap do Windows.

![Linha do tempo](docs/screenshot-timeline.png)

### Atalhos

| Tecla | Ação | Tecla | Ação |
|---|---|---|---|
| `Espaço` | tocar / pausar | `P` | arte / pattern |
| `Z` / `B` | anterior / próxima | `A` | som de Amiga |
| `X` / `C` / `V` | tocar / pausar / parar | `S` | próximo subsong |
| `←` / `→` | voltar / avançar 5 s | `N` | mostrar / ocultar NFO |
| `F` | favoritar | `Ctrl+F` | buscar |
| `Ctrl+O` | abrir arquivos | `F1` | sobre e créditos |

---

## Como rodar

### Baixar o .exe

Baixe o **[KeygenPlayer2000.exe](https://github.com/omfgnick/KeygenPlayer2000/releases/latest)** na
página de Releases e abra. É um arquivo único: não precisa de instalação nem de Python.
O Windows SmartScreen pode avisar que o editor é desconhecido, porque o exe não tem assinatura digital.
Nesse caso, clique em "Mais informações" e depois em "Executar assim mesmo".

### Pelo código

```powershell
git clone https://github.com/omfgnick/KeygenPlayer2000.git
cd KeygenPlayer2000
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

As músicas não vêm no repositório. Cada faixa é baixada do espelho `sxiii/keygen-music` na
primeira vez que toca e fica guardada em `%LOCALAPPDATA%\KeygenPlayer2000\cache`.
Favoritos e histórico ficam em `%LOCALAPPDATA%\KeygenPlayer2000\stats.json`.

### Gerar o .exe

```powershell
.venv\Scripts\pyinstaller KeygenPlayer2000.spec --noconfirm
```

O resultado é `dist\KeygenPlayer2000.exe`: um arquivo único (cerca de 53 MB) que não precisa de
instalação nem de Python.

### Regerar o índice do acervo

`data/catalog.json.gz` já vem pronto. Para recriá-lo, a partir de um clone de `sxiii/keygen-music`:

```powershell
.venv\Scripts\python tools\build_index.py C:\caminho\keygen-music\music
```

---

## Estrutura

| Arquivo | Função |
|---|---|
| `main.py` | Ponto de entrada |
| `keygen_player/app.py` | Janela principal (layout de exposição) |
| `keygen_player/exhibit.py` | Trilho de salas e faixa de navegação (paradas, eras, formatos) |
| `keygen_player/museum.py` | Eras, glossário, sala dos formatos, visita guiada e datação das faixas |
| `keygen_player/lore.py` | Histórias de grupos, músicos e tipos de release, notas dos clássicos, NFO |
| `keygen_player/content_en.py` | Textos do museu e das histórias em inglês |
| `keygen_player/i18n.py` | Idioma da interface (PT/EN) |
| `keygen_player/catalog.py` | Índice, clássicos, eras, download e cache |
| `keygen_player/games.py` | Classificação jogo × aplicativo |
| `keygen_player/openmpt.py` | Wrapper ctypes da libopenmpt |
| `keygen_player/engine.py` | Áudio em tempo real (sounddevice), mute/solo, Amiga, tempo |
| `keygen_player/pattern.py` | Visão de pattern do tracker |
| `keygen_player/art.py` | Arte de cracktro procedural 320×200 |
| `keygen_player/skin.py` | Widgets da skin (LCD, botões, sliders, espectro) |
| `keygen_player/winframe.py` | Moldura nativa do Windows: maximizar, Snap, bordas |
| `keygen_player/media.py` | Teclas de mídia e painel de mídia do Windows (SMTC) |
| `keygen_player/stats.py` | Favoritos, plays, histórico, arquivos locais |
| `keygen_player/about.py` | Janela Sobre e créditos |
| `tools/build_index.py` | Gera `data/catalog.json.gz` lendo os metadados de cada módulo |
| `lib/` | DLLs da libopenmpt 0.8.10 (licença BSD, ver `lib/LICENSE-libopenmpt.txt`) |

---

<a id="english"></a>
## English

**KEYGEN PLAYER 2000** is a desktop museum of keygen and cracktro music, styled like a
skinned 2000s media player. It plays the original tracker modules and tells their story:
where this music came from, who made it, which groups released it and how trackers worked.
The whole app, museum texts included, switches between Portuguese and English with the
**EN / PT** button.

![Classics room in English](docs/screenshot-classics-en.png)

- **Museum**: an 11-stop guided tour, a timeline of six eras (1982 to the revival), a formats
  room and a glossary.
- **Archive**: 4,871 tracks from 600+ groups (KeygenMusic.net archive, via
  [sxiii/keygen-music](https://github.com/sxiii/keygen-music)), 24 annotated classics, game
  releases, groups, musicians, your collection and your own local files.
- **Every track**: procedural cracktro art, a short wall text, the technical NFO with the
  messages hidden in instrument names, and a live pattern view with mute and solo.
- **Player**: 7-segment LCD, spectrum analyzer, Amiga sound emulation, speed control, subsongs,
  media keys and Windows Snap.

Download **[KeygenPlayer2000.exe](https://github.com/omfgnick/KeygenPlayer2000/releases/latest)** from
Releases (single file, no install), or run from source with the commands in [Como rodar](#como-rodar). Tracks are downloaded on
first play and cached in `%LOCALAPPDATA%\KeygenPlayer2000\cache`.

---

## Créditos · Credits

Desenvolvido por **Nicolas Mesquita** ([github.com/omfgnick](https://github.com/omfgnick)).

- **Música**: © seus autores, os músicos da cena. Acervo: KeygenMusic.net, com boa parte das
  extrações feitas por Rav3n, e o espelho `sxiii/keygen-music`.
- **Reprodução**: [libopenmpt](https://lib.openmpt.org/) (BSD).
- **Interface**: Qt / PySide6 (LGPLv3). **Áudio**: sounddevice + PortAudio (MIT), NumPy (BSD).
  **Mídia no Windows**: PyWinRT (MIT). **Empacotamento**: PyInstaller.
- O visual é original, inspirado nos players skinnados da época.

Este app **não contém cracks nem keygens**: só toca as músicas, que são módulos tracker, e conta
a história delas.

## Licença · License

Código sob a [GNU GPL v3](LICENSE). A libopenmpt em `lib/` tem a sua própria licença BSD.
As músicas pertencem aos seus autores e não fazem parte deste repositório.
