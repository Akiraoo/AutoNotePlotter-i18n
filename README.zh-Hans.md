[English](README.md) | [日本語](README.ja.md) | [繁體中文](README.zh-Hant.md) | **简体中文**

# Auto Note Plotter（ANP）

> 这是 Oz-Co-two 制作的 [Auto Note Plotter](https://github.com/Oz-Co-two/AutoNotePlotter) 的多语言版（日本語・简体中文・繁體中文・English）。
> 应用的语言可以在窗口底部的 🌐 切换。

Auto Note Plotter 是自动制作 Beat Saber 谱面的 Windows 应用。它先把歌曲分离成“人声・鼓・贝斯・其他”等声音来理解歌曲，
再把**从 BeatLeader 与 ScoreSaber 排位谱面中收集的“型”**组合起来，用规则与计算决定音符的摆放（摆放音符不使用 AI）。
用哪个型，是以原始音源为种子抽签决定的，所以同一首歌不管生成几次，结果都一样。
你可以为每个区间加上方针（意思注入）后重新生成，并导出成能在 Beat Saber 游玩的格式。生成的谱面是
[Non-Linear Mapper（NLM）Oz-Co2 版](https://github.com/Oz-Co-two/nlm-oz-co2)的项目文件（.nlmf），也可以用 NLM 打开来修改、制作灯光。

第一次使用的话，请先看 **[教程](docs/tutorial.md)**（日文）。从安装、导入歌曲、意思注入、分别制作难度，
到导出至 Beat Saber，都有配图依次说明。各版本的变更请见 [版本说明](docs/リリースノート.md)（日文）。

![Auto Note Plotter 的界面](docs/images/tutorial/04-overview.png)

## 功能

- **放入歌曲就能生成第一个谱面**：把音源分成 4 种声音，分析速度与结构（与 NLM 相同的分析），配合人声・鼓的打点以及高潮、重复的地方放置音符。
- **可以选择型的范围**：每首歌都能决定取型谱面的年份・★区间・难度・型的频率（从经典到极稀有共 5 级）。越到高潮处，越会出现稀有的型。
- **用意思注入重新生成**：为每个区间加上“作为基准的音轨”“量”“双手”“休止”“让人声对齐节拍”等方针，可以重新生成任意次数（没有修改的地方会保持之前的谱面）。
- **一次制作多个难度**：从基准难度制作上下的难度，并决定★（BeatLeader ★的近似值）・NJS・音符开始可见的距离（JD）。
- **导出到 Beat Saber**：连同歌曲信息・封面・播放列表，直接导出到 Beat Saber 的谱面文件夹。
- **一边看游玩回放一边修改**：BeatLeader 的回放可以在应用中观看，并与谱面的播放位置同步。
- **在 NLM 中完成**：在 NLM 中修改过的片段，在应用中重新生成时也会保留。

## 运行需求

- Windows（64 位）。已在 Windows 11 上确认。
- 音频分离组件（第一次打开时从应用中下载。GPU 版适用于 NVIDIA 显卡）。
- NLM（可选，用于修改与制作灯光）・BeatLeader 的 Mod（可选，用于观看回放）。

★的数值是依 BeatLeader 公开的计算方式得到的近似值，型库则是从 BeatLeader・ScoreSaber 公开的排位谱面中收集而来，
本程序并不是 BeatLeader・ScoreSaber・BeatSaver 的官方工具。

只有两个地方用到预训练模型：把音频分离成音轨（Demucs），以及★的估算（BeatLeader 本身的计算）。两者都不负责摆放音符。

导出的谱面在 Info.dat 中会带有“由本应用制作”的标记（`_customData._editors`）。上传到 BeatSaver 时，请依照 BeatSaver 的规定
（[Content Policy](https://beatsaver.com/policy/tos)）申报（在上传页面选择“BeatSage or another AI mapping tool was used to create this map”）。

## 下载

从 [Release 页面](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest)下载 `AutoNotePlotter-<版本>-win-x64.zip`，解压后
打开 `AutoNotePlotter.exe`。第一次打开时会下载用来理解歌曲的组件（GPU 版约 3.1GB・CPU 版约 0.5GB）。
新版本可以在应用中更新。

## 开发（从源代码运行）

开发用的仓库名称是 nlm-automap。开发规则与结构请见 [CLAUDE.md](CLAUDE.md)，设计上的讨论请见 [docs/方針.md](docs/方針.md)，
应用规格请见 [docs/アプリ仕様.md](docs/アプリ仕様.md)，发行版的打包方式请见 [tools/dist/README.md](tools/dist/README.md)（均为日文）。

```
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe app\server.py
```

音频分离组件请安装在另一个环境（`.venv-sep`・`requirements-sep.txt`），或从应用的准备窗口安装。

### 测试

```
.venv\Scripts\python.exe -m pytest -q
```

### 翻译

界面的译文在 `tools/i18n/messages.json`。用 `python tools/i18n/build.py` 生成应用的词典，用 `python tools/i18n/missing.py` 列出还没翻译的文字。

## 许可

GPLv3（[LICENSE](LICENSE)）。不过音频分离的工具（`tools/separate.py`・`tools/sep_install.py`）为 MIT。
复制来的代码（NLM 的歌曲分析・导出・3D 显示等）与所使用组件的许可，请见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
