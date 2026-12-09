# KeygenPlayer2000

**Português (BR)** · [English](README.en.md)

[![Release](https://img.shields.io/github/v/release/omfgnick/KeygenPlayer2000?color=informational)](https://github.com/omfgnick/KeygenPlayer2000/releases/latest)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-informational)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-informational)](requirements.txt)

Museu desktop da música de keygen e cracktro — visita guiada, linha do
tempo, sala dos formatos, glossário e um acervo de 4.871 módulos tracker —
em **Python + PySide6**, compilado num **executável único**, com cara de
player skinnado dos anos 2000.

Escrito por [Nicolas Mesquita](https://github.com/omfgnick). A ideia é tocar
os arquivos originais e contar de onde essa música veio: quem compôs, quais
grupos lançavam, como funcionavam os trackers e por que uma música inteira
cabia em poucos KB.

> O app **não** contém cracks nem keygens. Ele só toca as músicas, que são
> módulos tracker, e conta a história delas. As músicas pertencem aos seus
> autores e não fazem parte deste repositório.

![Visita guiada tocando, com a visão de pattern aberta](docs/screenshot-tour.png)

## Layout

```
main.py               entrada
KeygenPlayer2000.spec gera o executável de arquivo único (PyInstaller)
keygen_player/
  app.py              janela principal no layout de exposição
  exhibit.py          trilho de salas e faixa de paradas, eras e formatos
  museum.py           eras, visita guiada, glossário, formatos, datação
  lore.py             histórias de grupos, músicos e clássicos; o NFO
  content_en.py       todo o texto do museu em inglês
  engine.py           áudio em tempo real, mute/solo, Amiga, velocidade
  openmpt.py          wrapper ctypes da libopenmpt
  pattern.py          a partitura do tracker rolando
  art.py              arte de cracktro procedural 320×200
  skin.py             LCD de 7 segmentos, botões, sliders, espectro
  winframe.py         moldura nativa: maximizar, Snap, bordas
  media.py            teclas de mídia e painel de mídia do Windows
  catalog.py stats.py games.py i18n.py about.py
data/catalog.json.gz  índice do acervo (metadados, sem áudio)
lib/                  libopenmpt 0.8.10 (BSD)
tools/                regerar o índice e o ícone
```

## As salas

A janela é organizada como uma exposição. As salas ficam à esquerda; no
centro, **a obra** (arte de cracktro ou pattern) com o **texto de parede**
ao lado; embaixo, as obras da sala e o NFO técnico; o player fica no rodapé.

| Sala | O que mostra |
| --- | --- |
| Visita guiada | 11 paradas, da cracktro do Amiga ao *Unreal Superhero 3*; avança sozinha |
| Linha do tempo | Seis eras, de 1982 ao revival, com as faixas datadas em cada uma |
| Formatos | MOD, S3M, XM, IT, Future Composer e MO3, com estatísticas do acervo |
| Glossário | Keygen, cracktro, tracker, NFO, greets, chip Paula e outros termos |
| Clássicos | 24 faixas icônicas, cada uma com uma nota sobre por que virou clássico |
| Jogos | Keygens, cracks, trainers, cracktros e instaladores de jogos |
| Grupos e Músicos | Mais de 600 grupos e os músicos detectados nos créditos |
| Sua coleção | Favoritos, mais tocadas, histórico e progresso da visita |
| Arquivos locais | Seus próprios `.mod/.xm/.s3m/.it/.mo3…`, por botão ou arrastando |

Cada faixa tem arte procedural própria (plasma, starfield, túnel, xadrez 3D,
raster bars), exportável em PNG, e um NFO com a ficha técnica e os recados
que os músicos escondiam nos nomes dos instrumentos. A visão de pattern
mostra a partitura rolando, com mute e solo por canal. O player tem som de
Amiga (filtro e resampler do chip Paula), velocidade de 0,5x a 2x, subsongs,
separação estéreo e teclas de mídia. O app inteiro, textos do museu
incluídos, troca entre português e inglês sem parar a música.

![Linha do tempo](docs/screenshot-timeline.png)

## Três decisões que valem conhecer

**A data é da música, não do crack.** Uma faixa de 1993 pode ter sido usada
num keygen de 2005, então o ano da linha do tempo vem do que está escrito
dentro do módulo: créditos, copyright e datas nos nomes dos instrumentos.
Linhas de quem ripou o arquivo são ignoradas, porque datam a extração, não a
composição. Só sem nada disso o ano sai do nome do release, e o NFO diz qual
das duas fontes foi usada.

**O texto de parede tem de 50 a 80 palavras.** Em museu, quase ninguém lê
uma placa longa palavra por palavra. Cada parada, era e sala abre com um
texto curto e um título; o texto completo fica atrás de "Ler mais", e a
ficha técnica foi para o NFO, onde não disputa atenção com a história.

**A janela sem moldura continua sendo uma janela do Windows.** Uma janela
Qt sem moldura perde o Snap, o `Win+setas` e o redimensionar pelas bordas.
`winframe.py` devolve os estilos nativos e responde `WM_NCHITTEST` e
`WM_NCCALCSIZE` direto — maximizada, ela ocupa a área de trabalho do
monitor, não a tela inteira, e a barra de tarefas continua visível.

## Sobre as músicas

O repositório traz só o índice (`data/catalog.json.gz`): nome, grupo,
release, formato, canais e créditos de cada faixa, extraídos dos próprios
módulos. O áudio é baixado do espelho
[sxiii/keygen-music](https://github.com/sxiii/keygen-music), que preserva o
acervo do KeygenMusic.net, na primeira vez que a faixa toca, e fica em cache
local a partir daí.

## Instalação

Baixe o `KeygenPlayer2000.exe` na
[página de Releases](https://github.com/omfgnick/KeygenPlayer2000/releases/latest).
É um arquivo único: não precisa de instalação nem de Python.

O exe não tem assinatura digital, então o SmartScreen pode avisar que o
editor é desconhecido. Clique em "Mais informações" e depois em "Executar
assim mesmo".

Ou rode pelo código:

```powershell
git clone https://github.com/omfgnick/KeygenPlayer2000.git
cd KeygenPlayer2000
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

## Atalhos

| Tecla | Ação | Tecla | Ação |
| --- | --- | --- | --- |
| `Espaço` | tocar / pausar | `P` | arte / pattern |
| `Z` / `B` | anterior / próxima | `A` | som de Amiga |
| `X` / `C` / `V` | tocar / pausar / parar | `S` | próximo subsong |
| `←` / `→` | voltar / avançar 5 s | `N` | mostrar / ocultar NFO |
| `F` | favoritar | `Ctrl+F` | buscar |
| `Ctrl+O` | abrir arquivos | `F1` | sobre e créditos |

## Dados e privacidade

Tudo fica local. Favoritos, plays, histórico e progresso da visita ficam em
`%LOCALAPPDATA%\KeygenPlayer2000\stats.json`, e as faixas baixadas em
`%LOCALAPPDATA%\KeygenPlayer2000\cache`. Não há conta nem telemetria: a
única conexão que o app abre sozinho é o download da faixa no
`raw.githubusercontent.com`.

## Requisitos

- Windows 10 ou 11
- Internet para baixar cada faixa na primeira vez que ela toca
- Python 3.12+ e os pacotes de `requirements.txt` — só para rodar ou
  compilar do código

## Desenvolvimento

Gerar o executável:

```powershell
.venv\Scripts\pyinstaller KeygenPlayer2000.spec --noconfirm
```

O resultado é `dist\KeygenPlayer2000.exe`, com cerca de 53 MB.

Regerar o índice a partir de um clone de `sxiii/keygen-music`:

```powershell
.venv\Scripts\python tools\build_index.py C:\caminho\keygen-music\music
```

## Créditos

**Músicas**: © seus autores, os músicos da cena. Acervo do KeygenMusic.net,
com boa parte das extrações feitas por Rav3n, pelo espelho
`sxiii/keygen-music`. **libopenmpt**, BSD — o motor de reprodução, o mesmo
do OpenMPT. **Qt / PySide6**, LGPLv3. **sounddevice** + PortAudio, MIT.
**NumPy**, BSD. **PyWinRT**, MIT — teclas de mídia do Windows.
**PyInstaller** — o executável único. O visual é original, inspirado nos
players skinnados da época.

## Licença

GPL-3.0. Veja [LICENSE](LICENSE). A libopenmpt em `lib/` tem licença BSD
própria (`lib/LICENSE-libopenmpt.txt`).
