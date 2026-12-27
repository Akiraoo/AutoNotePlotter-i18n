> [!IMPORTANT]
> **繁體中文**：這是 [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter) 的非官方 fork，用來製作中文翻譯。中文已併入原作（v2.1.1 起內建），**程式請到[原作的發布頁面](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)下載**。想提早使用最新的翻譯，可以到[這裡的 Release](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest) 下載語言包，自行安裝。這裡的舊版程式（v1.1.0〜v1.2.0）只留作紀念，不再更新；當時的內容在 [`master`](https://github.com/Akiraoo/AutoNotePlotter-i18n/tree/master) 分支。
>
> **简体中文**：这是 [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter) 的非官方 fork，用来制作中文翻译。中文已并入原作（v2.1.1 起内置），**应用请到[原作的发布页面](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)下载**。想提早使用最新的翻译，可以到[这里的 Release](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest) 下载语言包，自行安装。这里的旧版应用（v1.1.0〜v1.2.0）只留作纪念，不再更新；当时的内容在 [`master`](https://github.com/Akiraoo/AutoNotePlotter-i18n/tree/master) 分支。
>
> **English**: This is an unofficial fork of [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter), used to make the Chinese translation. Chinese is now part of the original app (since v2.1.1), so **please download the app from the [original releases page](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)**. The newest Chinese language packs are in [the releases here](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest) and can be installed separately. The old app versions here (v1.1.0–v1.2.0) are kept only as a memento and are no longer updated; their source is on the [`master`](https://github.com/Akiraoo/AutoNotePlotter-i18n/tree/master) branch.
>
> **日本語**: ここは [Oz-Co-two/AutoNotePlotter](https://github.com/Oz-Co-two/AutoNotePlotter) の非公式のフォークで、中国語の翻訳のための物です。中国語は公式の版（v2.1.1 から）に入ったので、**[公式のリリースページ](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest)からダウンロードしてください**。最新の中国語の言語パックは[ここのリリース](https://github.com/Akiraoo/AutoNotePlotter-i18n/releases/latest)にあります。

# Auto Note Plotter（ANP）

**English**: A free Windows app that generates Beat Saber maps from a song (no AI places the notes). The app can be shown in English.
→ [README in English](README.en.md)

Beat Saber の譜面を自動で作る Windows アプリです。曲を「歌・ドラム・ベース・その他」の音に分けて曲を理解し、
ノーツの置き方は **BeatLeader と ScoreSaber のランク譜面から集めた「型」** を組み合わせて、決まりと計算で決めます（ノーツを置くのに AI は使いません）。
型は、ランク譜面の中で曲の運び（メロディ・ほかの楽器・ドラム）が近い所に使われた物を優先し、元の音源を種にしたくじで選ぶので、
同じ曲なら何度作っても同じ結果になります。
区間ごとに方針（意思入れ）を付けて作り直し、Beat Saber で遊べる形に書き出せます。作った譜面は
[Non-Linear Mapper（NLM）Oz-Co2版](https://github.com/Oz-Co-two/nlm-oz-co2) のプロジェクトファイル（.nlmf）なので、NLM で開いて手直し・ライティングもできます。

はじめて使う方は、まず **[チュートリアル](docs/tutorial.md)** をどうぞ。インストールから、曲の取り込み・意思入れ・難易度の作り分け・
Beat Saber への書き出しまでを、画像付きで順番に説明しています。版ごとの変更は [リリースノート](docs/リリースノート.md) にあります。

![Auto Note Plotter の画面](docs/images/tutorial/04-overview.png)

## できること

- **曲を取り込むだけで最初の譜面まで**: 音源を 4 つの音に分け、テンポ・構成（NLM と同じ解析）を調べて、歌・ドラムの打点と盛り上がり・くり返しに合わせて打ちます。
  すぐ後ろにくり返す所は、2 回目を 1 回目の左右反転で置きます。
- **量と難しさを選べる**: 曲ごとに「量と難しさ」の窓で、量の目安（1 秒のノーツの数）と振りにくさ（下）を決められます。型を取る譜面と型の珍しさも振りにくさの段で決まり、
  盛り上がる所ほど珍しい型が出ます。
- **振りにくさを選べる**: 振りの曲がり・移動の大きさなどを 6 段（−2 かなり素直〜+3 よく動く）から、曲全体・難易度ごと・区間ごとに選べます。
  既定では、上の段で振り下ろす・真横に切る・両手同時の向きが 45° ずれる などの切りにくい置き方を避けます（+2 から両手同時のずれ、+3 で真横も少し入ります。
  段ごとに何が変わるかは、「量と難しさ」の窓の振りにくさの欄の下の表で見られます）。
- **意思入れで作り直す**: 区間ごとに「元にする音」「量」「両手」「休み」「手の開き」「振りにくさ」「歌を拍に寄せる」などの方針を付け、何度でも作り直せます（変えていない所は前の譜面のまま）。
- **難易度をまとめて作る**: 基準の難易度から上下の難易度を作り、★（BeatLeader の★の近似）・NJS・見え始める距離（JD）も決めます。
- **Beat Saber に書き出す**: 曲の情報・カバー・プレイリストごと、Beat Saber の譜面フォルダへ直接書き出します。
- **遊んだリプレイを見ながら直す**: BeatLeader のリプレイを、譜面と再生位置をそろえてアプリの中で見られます。
- **NLM で仕上げる**: NLM で手直ししたクリップは、アプリで作り直しても残ります。
- **画面の言語を選べる**: 日本語・英語・中国語（簡体字・繁体字）を同梱しています。最初に開いた時は Windows の表示言語で決まり（日本語の Windows は日本語・それ以外は英語）、
  「準備と設定」の「6. 言語（Language）」で切り替えられます。訳す人が作った言語パック（JSON のファイル 1 つ）をインストールすると、
  ほかの言語も選べます（作り方は [言語パックの作り方](docs/language-packs.md)）。作り直した結果の報告など、一部の文は日本語のままです。
  訳を公式のアプリに入れる送り方は [CONTRIBUTING.md](CONTRIBUTING.md)、訳に協力してくれた人は [TRANSLATORS.md](TRANSLATORS.md) にあります。

## 動かすのに要る物

- Windows（64 ビット）。Windows 11 で確かめています。
- 音を分ける部品（初めて開いた時にアプリの中からダウンロード・GPU 版は NVIDIA のグラフィックボード向け）。
- NLM（任意・手直しとライティングに）・BeatLeader の Mod（任意・リプレイを見る時に）。

★の値は BeatLeader の公開されている計算からの近似、型のライブラリは BeatLeader・ScoreSaber の公開されているランク譜面から集めた物で、
BeatLeader・ScoreSaber・BeatSaver の公式の道具ではありません。

書き出した譜面の Info.dat には、このアプリで作った印（`_customData._editors`）が入ります。BeatSaver に上げる時は、BeatSaver の決まり
（[Content Policy](https://beatsaver.com/policy/tos)）に従って申告してください（アップロード画面で「BeatSage or another AI mapping tool was used to create this map」を選ぶ）。

## 型の元にしている譜面の作者の方へ

- アプリと一緒に配っている型の表には、ランク譜面に出てくる短い動き（2〜8 振り）の数え上げと、曲の運びが近い場所の短い並びだけが入っています。
  短い並びはつながりを切ってあるので、譜面に戻すことはできません。譜面そのもの・曲名・作者名は配っていません。
- BeatSaver のプロフィールで AI への利用などを断っている、または反対している作者の譜面は、型の元から外しています。版を公開するたびに確かめ直しています。
- ご自分の譜面を型の元から外してほしい方は、できるだけ [GitHub の Issue](https://github.com/Oz-Co-two/AutoNotePlotter/issues) でお知らせください。
  X（[@OzCotwo](https://x.com/OzCotwo)）への公開の返信・メンションでも受け付けますが、見落とすことがあります。ご連絡をいただけたら、次の版から外します（公開済みの版には残ります）。

## ダウンロード

[リリースのページ](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest) から `AutoNotePlotter-<版>-win-x64.zip` をダウンロードして展開し、
`AutoNotePlotter.exe` を開きます。初めて開いた時に、曲を理解するための部品（GPU 版 約 3.1GB・CPU 版 約 0.5GB）をダウンロードします。
新しい版はアプリの中で更新できます。

## 名前とフォークについて

改変して配ること（フォーク）は歓迎します。ただ、改変した版が公式の Auto Note Plotter と取り違えられないように、
改変した版を配る時は、別の名前にするか、名前に改変版と分かる言葉を足し、元にした物としてこのリポジトリを書いてください。
決まりの全文は [ADDITIONAL_TERMS.md](ADDITIONAL_TERMS.md)（GPLv3 の追加の条項）にあります。訳を足したいだけなら、改変しなくても言語パックで配れます。
公式の Auto Note Plotter の配布元は、このリポジトリ（https://github.com/Oz-Co-two/AutoNotePlotter ）だけです。

## 開発（ソースから動かす）

開発のリポジトリ名は nlm-automap です。開発の決まりと構成は [CLAUDE.md](CLAUDE.md)、領域ごとの詳しい開発メモは [docs/開発メモ/](docs/開発メモ/)、検討の中身は [docs/方針.md](docs/方針.md)、
アプリの仕様は [docs/アプリ仕様.md](docs/アプリ仕様.md)、配布物の作り方は [tools/dist/README.md](tools/dist/README.md) にあります。
画面の訳（`lang/`）の仕組みは [docs/開発メモ/多言語.md](docs/開発メモ/多言語.md) にあります。

```
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe app\server.py
```

音を分ける部品は別の環境（`.venv-sep`・`requirements-sep.txt`）か、アプリの準備の窓からインストールします。

### テスト

```
.venv\Scripts\python.exe -m pytest -q
```

## ライセンス

GPLv3（[LICENSE](LICENSE)）。ただし音を分ける道具（`tools/separate.py`・`tools/sep_install.py`）は MIT です。
GPLv3 の 7 条に基づく追加の条項（改変した版の名前の決まり）が [ADDITIONAL_TERMS.md](ADDITIONAL_TERMS.md) にあります。
写した物（NLM の曲の解析・書き出し・3D の見え方 ほか）と使っている部品のライセンスは [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) にあります。
