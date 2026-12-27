> [!IMPORTANT]
> **繁體中文**：這是 [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter) 的非官方 fork，用來製作中文翻譯。中文已併入原作（v2.1.1 起內建），**程式請到[原作的發布頁面](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)下載**。想提早使用最新的翻譯，可以到[這裡的 Release](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest) 下載語言包，自行安裝。這裡的舊版程式（v1.1.0〜v1.2.0）只留作紀念，不再更新；當時的內容在 [`master`](https://github.com/Akiraoo/AutoNotePlotter-i18n/tree/master) 分支。
>
> **简体中文**：这是 [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter) 的非官方 fork，用来制作中文翻译。中文已并入原作（v2.1.1 起内置），**应用请到[原作的发布页面](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)下载**。想提早使用最新的翻译，可以到[这里的 Release](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest) 下载语言包，自行安装。这里的旧版应用（v1.1.0〜v1.2.0）只留作纪念，不再更新；当时的内容在 [`master`](https://github.com/Akiraoo/AutoNotePlotter-i18n/tree/master) 分支。
>
> **English**: This is an unofficial fork of [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter), used to make the Chinese translation. Chinese is now part of the original app (since v2.1.1), so **please download the app from the [original releases page](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)**. The newest Chinese language packs are in [the releases here](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest) and can be installed separately. The old app versions here (v1.1.0–v1.2.0) are kept only as a memento and are no longer updated; their source is on the [`master`](https://github.com/Akiraoo/AutoNotePlotter-i18n/tree/master) branch.
>
> **日本語**: ここは [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter) の非公式のフォークで、中国語の翻訳のための物です。中国語は公式の版（v2.1.1 から）に入ったので、**[公式のリリースページ](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)からダウンロードしてください**。最新の中国語の言語パックは[ここのリリース](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest)にあります。

# Auto Note Plotter (ANP)

日本語: [README.md](README.md)

Auto Note Plotter is a Windows app that makes Beat Saber maps automatically. It splits a song into “vocals, drums, bass and other”
stems to understand it, and decides note placement by rules and calculation, combining **“patterns” collected from BeatLeader and
ScoreSaber ranked maps** (no AI is used to place notes).
Patterns used in places of ranked maps where the music moves similarly (melody, other instruments, drums) are preferred, and the
final pick is made by a lottery seeded by the source audio, so the same song always gives the same result.
You add a policy (intent) to each section, regenerate, and export the map in a form you can play in Beat Saber. The generated map is a
project file (.nlmf) of [Non-Linear Mapper (NLM) Oz-Co2 edition](https://github.com/Oz-Co-two/nlm-oz-co2), so you can also open it in
NLM to touch it up and add lighting.

If this is your first time, start with the **[tutorial](docs/tutorial.en.md)**. It explains, step by step with pictures, everything
from installation through importing a song, intent and making difficulties, to exporting to Beat Saber. Changes in each version are in
the [release notes](docs/release-notes.en.md).

![Auto Note Plotter screen](docs/images/tutorial-en/04-overview.png)

## What it can do

- **From importing a song to the first map**: the app splits the audio into four stems, analyzes the tempo and structure (the same
  analysis as NLM), and places notes following the vocal and drum hit timings, the song's intensity and its repeats.
  Where the music repeats right away, the second time is placed as a mirror of the first.
- **Choose density and difficulty**: for each song, set the target density (notes per second) and the tech level (below) in the
  “Density & difficulty” window. The tech level also decides which maps patterns are taken from and how rare they are; rarer patterns
  appear in the more intense parts.
- **Choose the tech level**: choose how much swings turn, how far the hands move and so on from six levels (−2 Very simple to
  +3 Very lively), for the whole song, per difficulty or per section.
  By default the app avoids placements that are hard to swing, such as top-row downswings, side swings cut straight sideways, and
  skewed doubles (directions 45° apart) (from +2 a few skewed doubles appear, and at +3 a few side swings as well.
  The table below the tech level field in the “Density & difficulty” window shows what changes at each level).
- **Regenerate with intent**: add policies to each section, such as “Source sounds”, “Density”, “Doubles”, “Rest”, “Hands apart”,
  “Tech level” and “Snap vocals”, and regenerate as many times as you like (parts you did not change stay as in the previous map).
- **Create difficulties all at once**: from the base difficulty, make the difficulties above and below it, and decide the ★ (an estimate
  of BeatLeader's ★), NJS and jump distance (JD).
- **Export to Beat Saber**: export directly to Beat Saber's song folder, together with the song information, cover and playlist.
- **Fix things while watching your replays**: watch BeatLeader replays inside the app, at the same playback position as the map.
- **Finish in NLM**: clips you touch up in NLM are kept when you regenerate in the app.
- **Choose the screen language**: Japanese, English and Chinese (Simplified and Traditional) are included. When you first open the app, the language follows the Windows
  display language (Japanese on a Japanese Windows, English otherwise), and you can switch it in “Setup” → “6. Language”. Installing a
  language pack made by a translator (a single JSON file) makes other languages available as well (see
  [Making a language pack](docs/language-packs.en.md)). Some texts, such as the report after regenerating, are still in Japanese.
  To get a translation bundled with the official app, see [CONTRIBUTING.md](CONTRIBUTING.md#english); the people who helped translate
  are listed in [TRANSLATORS.md](TRANSLATORS.md).

## Requirements

- Windows (64-bit). Tested on Windows 11.
- The stem separation component (downloaded from inside the app the first time you open it; the GPU version is for NVIDIA graphics
  cards).
- NLM (optional, for touching up and lighting) and the BeatLeader mod (optional, for watching replays).

The ★ values are approximations based on BeatLeader's public calculation, and the pattern library was collected from public ranked
maps on BeatLeader and ScoreSaber. This is not an official tool of BeatLeader, ScoreSaber or BeatSaver.

Exported maps carry a mark showing they were made with this app (`_customData._editors` in Info.dat). When uploading to BeatSaver,
please declare it according to BeatSaver's rules ([Content Policy](https://beatsaver.com/policy/tos)) (on the upload page, choose
“BeatSage or another AI mapping tool was used to create this map”).

## For mappers whose maps are used as pattern sources

- The pattern tables shipped with the app contain only counts of short movements (2–8 swings) found in ranked maps, and short sequences
  from places with a similar musical flow. The sequences are cut so that no map can be rebuilt from them. No map files, song titles or
  mapper names are distributed.
- Maps by mappers whose BeatSaver profiles refuse or oppose the use of their maps for AI (or similar uses) are excluded from the pattern
  sources. This is checked again before every release.
- If you would like your maps removed from the pattern sources, please tell us in a
  [GitHub Issue](https://github.com/Oz-Co-two/AutoNotePlotter/issues) if you can. Public replies or mentions on X
  ([@OzCotwo](https://x.com/OzCotwo)) are also accepted, but they may be missed. Once we hear from you, your maps will be removed
  from the next version (versions already released keep them).

## Download

Download `AutoNotePlotter-<version>-win-x64.zip` from the [releases page](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest),
extract it, and open `AutoNotePlotter.exe`. The first time you open it, the app downloads the components it uses to understand songs
(GPU version about 3.1 GB, CPU version about 0.5 GB). You can update to new versions from inside the app.

## About the name and forks

Modifying and redistributing the app (forks) is welcome. To keep modified versions from being mistaken for the official
Auto Note Plotter, please give a modified version you distribute a different name, or add words to the name that show it is a
modified version, and mention this repository as the original. The full rules are in [ADDITIONAL_TERMS.md](ADDITIONAL_TERMS.md)
(additional terms to the GPLv3). If you only want to add a translation, you can share a language pack without modifying the app.
The official Auto Note Plotter is distributed only from this repository (https://github.com/Oz-Co-two/AutoNotePlotter ).

## Development (running from source)

The development repository is named nlm-automap. The development rules and structure are in [CLAUDE.md](CLAUDE.md), detailed
development notes by area in [docs/開発メモ/](docs/開発メモ/), design discussions in [docs/方針.md](docs/方針.md), the app
specification in [docs/アプリ仕様.md](docs/アプリ仕様.md), and how to build the distribution in [tools/dist/README.md](tools/dist/README.md)
(these documents are in Japanese).
How screen translations (`lang/`) work is described in [docs/開発メモ/多言語.md](docs/開発メモ/多言語.md).

```
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe app\server.py
```

The stem separation component is installed in a separate environment (`.venv-sep`, `requirements-sep.txt`) or from the app's setup
window.

### Tests

```
.venv\Scripts\python.exe -m pytest -q
```

## License

GPLv3 ([LICENSE](LICENSE)). However, the stem separation tools (`tools/separate.py`, `tools/sep_install.py`) are MIT.
Additional terms under section 7 of the GPLv3 (naming rules for modified versions) are in [ADDITIONAL_TERMS.md](ADDITIONAL_TERMS.md).
The licenses of copied code (NLM's song analysis, export, 3D view and others) and of the components used are in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
