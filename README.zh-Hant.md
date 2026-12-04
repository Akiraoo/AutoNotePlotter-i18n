[English](README.md) | [日本語](README.ja.md) | **繁體中文** | [简体中文](README.zh-Hans.md)

# Auto Note Plotter（ANP）

> 這是 Oz-Co-two 製作的 [Auto Note Plotter](https://github.com/Oz-Co-two/AutoNotePlotter) 的多語言版（日本語・简体中文・繁體中文・English）。
> 應用程式的語言可以在視窗底部的 🌐 切換。

Auto Note Plotter 是自動製作 Beat Saber 譜面的 Windows 應用程式。它先把歌曲分離成「人聲・鼓・貝斯・其他」等聲音來理解歌曲，
再把**從 BeatLeader 與 ScoreSaber 排名譜面中收集的「型」**組合起來，用規則與計算決定音符的擺放（擺放音符不使用 AI）。
要用哪個型，是以原始音源為種子抽籤決定的，所以同一首歌不管產生幾次，結果都一樣。
你可以為每個區間加上方針（意思注入）後重新產生，並匯出成能在 Beat Saber 遊玩的格式。產生的譜面是
[Non-Linear Mapper（NLM）Oz-Co2 版](https://github.com/Oz-Co-two/nlm-oz-co2)的專案檔（.nlmf），也可以用 NLM 開啟來修改、製作燈光。

第一次使用的話，請先看 **[教學](docs/tutorial.md)**（日文）。從安裝、匯入歌曲、意思注入、分別製作難度，
到匯出至 Beat Saber，都有附圖依序說明。各版本的變更請見 [版本說明](docs/リリースノート.md)（日文）。

![Auto Note Plotter 的畫面](docs/images/tutorial/04-overview.png)

## 功能

- **放入歌曲就能產生第一個譜面**：把音源分成 4 種聲音，分析速度與結構（與 NLM 相同的分析），配合人聲・鼓的打點以及高潮、重複的地方放置音符。
- **可以選擇型的範圍**：每首歌都能決定取型譜面的年份・★區間・難度・型的頻率（從經典到極稀有共 5 級）。越到高潮處，越會出現稀有的型。
- **用意思注入重新產生**：為每個區間加上「作為基準的音軌」「量」「雙手」「休止」「讓人聲對齊節拍」等方針，可以重新產生任意次數（沒有修改的地方會保持之前的譜面）。
- **一次製作多個難度**：從基準難度製作上下的難度，並決定★（BeatLeader ★的近似值）・NJS・音符開始可見的距離（JD）。
- **匯出到 Beat Saber**：連同歌曲資訊・封面・播放清單，直接匯出到 Beat Saber 的譜面資料夾。
- **一邊看遊玩回放一邊修改**：BeatLeader 的回放可以在應用程式中觀看，並與譜面的播放位置同步。
- **在 NLM 中完成**：在 NLM 中修改過的片段，在應用程式中重新產生時也會保留。

## 執行需求

- Windows（64 位元）。已在 Windows 11 上確認。
- 音源分離元件（第一次開啟時從應用程式中下載。GPU 版適用於 NVIDIA 顯示卡）。
- NLM（選用，用於修改與製作燈光）・BeatLeader 的 Mod（選用，用於觀看回放）。

★的數值是依 BeatLeader 公開的計算方式得到的近似值，型庫則是從 BeatLeader・ScoreSaber 公開的排名譜面中收集而來，
本程式並不是 BeatLeader・ScoreSaber・BeatSaver 的官方工具。

只有兩個地方用到預訓練模型：把音訊分離成音軌（Demucs），以及★的估算（BeatLeader 本身的計算）。兩者都不負責擺放音符。

匯出的譜面在 Info.dat 中會帶有「由本應用程式製作」的標記（`_customData._editors`）。上傳到 BeatSaver 時，請依照 BeatSaver 的規定
（[Content Policy](https://beatsaver.com/policy/tos)）申報（在上傳頁面選擇「BeatSage or another AI mapping tool was used to create this map」）。

## 下載

從 [Release 頁面](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest)下載 `AutoNotePlotter-<版本>-win-x64.zip`，解壓縮後
開啟 `AutoNotePlotter.exe`。第一次開啟時會下載用來理解歌曲的元件（GPU 版約 3.1GB・CPU 版約 0.5GB）。
新版本可以在應用程式中更新。

## 開發（從原始碼執行）

開發用的儲存庫名稱是 nlm-automap。開發規則與結構請見 [CLAUDE.md](CLAUDE.md)，設計上的討論請見 [docs/方針.md](docs/方針.md)，
應用程式規格請見 [docs/アプリ仕様.md](docs/アプリ仕様.md)，發行版的打包方式請見 [tools/dist/README.md](tools/dist/README.md)（皆為日文）。

```
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe app\server.py
```

音源分離元件請安裝在另一個環境（`.venv-sep`・`requirements-sep.txt`），或從應用程式的準備視窗安裝。

### 測試

```
.venv\Scripts\python.exe -m pytest -q
```

### 翻譯

介面的譯文在 `tools/i18n/messages.json`。用 `python tools/i18n/build.py` 產生應用程式的辭典，用 `python tools/i18n/missing.py` 列出還沒翻譯的文字。

## 授權

GPLv3（[LICENSE](LICENSE)）。不過音源分離的工具（`tools/separate.py`・`tools/sep_install.py`）為 MIT。
複製來的程式（NLM 的歌曲分析・匯出・3D 顯示等）與所使用元件的授權，請見 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
