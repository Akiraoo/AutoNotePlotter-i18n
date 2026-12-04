**English** | [日本語](README.ja.md) | [繁體中文](README.zh-Hant.md) | [简体中文](README.zh-Hans.md)

# Auto Note Plotter (ANP)

> This is the multilingual edition (Japanese, Simplified Chinese, Traditional Chinese, English) of
> [Auto Note Plotter](https://github.com/Oz-Co-two/AutoNotePlotter) by Oz-Co-two. Switch the app's language with 🌐 at the bottom of the window.

Auto Note Plotter is a Windows app that makes Beat Saber maps automatically. It splits a song into vocals, drums, bass and other sounds to
understand it, then places notes by combining **"patterns" collected from BeatLeader and ScoreSaber ranked maps** with rules and scoring
(no AI is used to place notes). Patterns are picked by a lottery seeded by the original audio, so the same song always gives the same result.
You can add per-section instructions, regenerate, and export a map that is ready to play in Beat Saber. Maps are saved as project files (.nlmf) for
[Non-Linear Mapper (NLM) Oz-Co2 edition](https://github.com/Oz-Co-two/nlm-oz-co2), so you can also open them in NLM to touch them up and add lighting.

New users should start with the **[tutorial](docs/tutorial.md)** (in Japanese). It walks through installation, importing a song, instructions,
making several difficulties and exporting to Beat Saber, step by step with screenshots. Changes per version are in the [release notes](docs/リリースノート.md) (in Japanese).

![Auto Note Plotter screen](docs/images/tutorial/04-overview.png)

## Features

- **From a song to a first map in one step**: splits the audio into 4 stems, analyzes tempo and structure (the same analysis as NLM), and places notes following vocal and drum hits, build-ups and repetitions.
- **Choose the pattern range**: for each song, choose the years, ★ band, difficulties and pattern frequency (5 levels from Standard to Very rare) of the maps patterns come from. The bigger the build-up, the rarer the patterns.
- **Regenerate with instructions**: add instructions per section such as "Source sound", "Amount", "Doubles", "Rest" and "Snap vocals to beats", and regenerate as often as you like (parts you didn't change stay as in the previous map).
- **Make several difficulties at once**: create harder and easier difficulties from the base difficulty, and set ★ (an approximation of BeatLeader's ★), NJS and jump distance (JD).
- **Export to Beat Saber**: export straight to Beat Saber's song folder, together with song info, cover and playlist.
- **Review with your replays**: watch your BeatLeader replays inside the app, synced with the map's playback position.
- **Finish in NLM**: clips you edit in NLM are kept when you regenerate in the app.

## Requirements

- Windows (64-bit). Tested on Windows 11.
- The stem-separation pack (downloaded from inside the app the first time you open it; the GPU version is for NVIDIA graphics cards).
- NLM (optional, for touch-ups and lighting) and the BeatLeader mod (optional, for viewing replays).

★ values are an approximation from BeatLeader's published calculation, and the pattern library is collected from ranked maps published by
BeatLeader and ScoreSaber. This is not an official tool of BeatLeader, ScoreSaber or BeatSaver.

Pretrained models are used only to split the audio into stems (Demucs) and inside the ★ estimate (BeatLeader's own calculation); neither places notes.

Exported maps carry a tag in Info.dat (`_customData._editors`) showing they were made with this app. When uploading to BeatSaver, please follow
BeatSaver's rules ([Content Policy](https://beatsaver.com/policy/tos)) and declare it (choose "BeatSage or another AI mapping tool was used to create this map" on the upload page).

## Download

Download `AutoNotePlotter-<version>-win-x64.zip` from the [releases page](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest), extract it and
open `AutoNotePlotter.exe`. The first time you open it, it downloads the components for understanding songs (GPU version about 3.1 GB, CPU version about 0.5 GB).
New versions can be installed from inside the app.

## Development (running from source)

The development repository name is nlm-automap. Development rules and structure are in [CLAUDE.md](CLAUDE.md), design notes in [docs/方針.md](docs/方針.md),
the app specification in [docs/アプリ仕様.md](docs/アプリ仕様.md), and how to build the distribution in [tools/dist/README.md](tools/dist/README.md) (all in Japanese).

```
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe app\server.py
```

Install the stem-separation pack in a separate environment (`.venv-sep`, `requirements-sep.txt`) or from the setup window in the app.

### Tests

```
.venv\Scripts\python.exe -m pytest -q
```

### Translations

UI translations are in `tools/i18n/messages.json`. Build the app's dictionaries with `python tools/i18n/build.py`, and list strings without a
translation with `python tools/i18n/missing.py`.

## License

GPLv3 ([LICENSE](LICENSE)). The stem-separation tools (`tools/separate.py`, `tools/sep_install.py`) are MIT.
Licenses of copied code (NLM's song analysis, export, 3D view, etc.) and the components used are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
