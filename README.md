**English** | [日本語](README.ja.md) | [繁體中文](README.zh-Hant.md) | [简体中文](README.zh-Hans.md)

# Auto Note Plotter (ANP)

> This is the multilingual edition of [Auto Note Plotter](https://github.com/Oz-Co-two/AutoNotePlotter) by Oz-Co-two, available in Japanese, Simplified Chinese, Traditional Chinese and English.
> You can change the app's language using 🌐 at the bottom of the window.

Auto Note Plotter is a Windows app that automatically creates Beat Saber maps. It analyzes songs by separating them into four stems: vocals, drums, bass and other sounds. It then places notes by combining **patterns collected from BeatLeader and ScoreSaber ranked maps** with rules and calculations (AI is not used to place notes).
Pattern selection is deterministic and seeded by the original audio, so generating a map from the same song always produces the same result.
You can add per-section Instructions and regenerate the map, then export it in a format ready to play in Beat Saber. Maps are saved as project files (.nlmf) for [Non-Linear Mapper (NLM) Oz-Co2 edition](https://github.com/Oz-Co-two/nlm-oz-co2), where you can further edit them and add lighting.

If you're new to the app, start with the **[tutorial](docs/tutorial.md)** (in Japanese). It walks you through everything from installation and importing a song to adding Instructions, creating multiple difficulties and exporting to Beat Saber, with step-by-step screenshots. Changes in each version are documented in the [release notes](docs/リリースノート.md) (in Japanese).

![Auto Note Plotter screen](docs/images/tutorial/04-overview.png)

## Features

- **Generate your first map from a song**: splits the audio into four stems, analyzes tempo and song structure (using the same analysis as NLM), and places notes based on vocal and drum hits, build-ups and repetitions.
- **Choose your pattern range**: customize the source maps by year, ★ band, difficulty and Pattern frequency for each song. Pattern frequency has five levels: Standard, Common, Somewhat rare, Rare and Very rare. More intense sections are more likely to use rarer patterns.
- **Regenerate with Instructions**: set per-section parameters such as Source sound, Amount, Doubles, Rest and Snap vocals to beats, then regenerate as often as you like. Sections you haven't changed keep the previous map.
- **Generate multiple difficulties**: use Expand difficulties to create easier and harder difficulties from the base difficulty. You can also set the ★ rating (an approximation of BeatLeader's ★), NJS and jump distance (JD).
- **Export to Beat Saber**: export directly to Beat Saber's song folder, including song information, cover art and playlist.
- **Review your replays**: watch BeatLeader replays inside the app, synchronized with the map's playback position.
- **Continue editing in NLM**: clips edited in NLM are preserved when you regenerate the map in the app.

## Requirements

- Windows (64-bit). Tested on Windows 11.
- The stem-separation pack (downloaded from inside the app on first launch; the GPU version requires an NVIDIA graphics card).
- NLM (optional, for further editing and lighting) and the BeatLeader mod (optional, for viewing replays).

The ★ values are approximations based on BeatLeader's published rating calculation. The Pattern library is built from publicly available ranked maps from BeatLeader and ScoreSaber. This is not an official tool from BeatLeader, ScoreSaber or BeatSaver.

Exported maps include an entry in Info.dat (`_customData._editors`) identifying them as created with this app. When uploading to BeatSaver, make sure to follow its rules ([Content Policy](https://beatsaver.com/policy/tos)) and declare the use of the tool by selecting "BeatSage or another AI mapping tool was used to create this map" on the upload page.

## Download

Download `AutoNotePlotter-<version>-win-x64.zip` from the [releases page](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest), extract it and run `AutoNotePlotter.exe`. On first launch, the app downloads the components needed to analyze songs (GPU version: approximately 3.1 GB; CPU version: approximately 0.5 GB).
You can update to newer versions from inside the app.

## Development (running from source)

The development repository is named nlm-automap. Development guidelines and project structure are documented in [CLAUDE.md](CLAUDE.md), design notes in [docs/方針.md](docs/方針.md), the app specification in [docs/アプリ仕様.md](docs/アプリ仕様.md), and distribution build instructions in [tools/dist/README.md](tools/dist/README.md). All of these documents are in Japanese.

```
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe app\server.py
```

Install the stem-separation pack in a separate environment (`.venv-sep`, `requirements-sep.txt`) or through the Setup & Settings window in the app.

### Tests

```
.venv\Scripts\python.exe -m pytest -q
```

### Translations

UI translations are stored in `tools/i18n/messages.json`. Run `python tools/i18n/build.py` to build the app's translation dictionaries, and `python tools/i18n/missing.py` to list untranslated strings.

## License

GPLv3 ([LICENSE](LICENSE)). The stem-separation tools (`tools/separate.py`, `tools/sep_install.py`) are licensed under MIT.
Licenses for reused components (including NLM's song analysis, export functionality and 3D visualization) and other dependencies are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
