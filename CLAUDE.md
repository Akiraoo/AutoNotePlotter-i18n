# nlm-automap — 開発メモ

**名前は Auto Note Plotter（略して ANP）**。nlm-automap は開発のリポジトリ名。リリースの準備（配布物・準備と設定・書き出し・更新・脆弱性の確かめ）は docs/アプリ仕様.md の 21〜23 節。
使う人向けの説明は docs/tutorial.md（画像は docs/images/tutorial/・撮り直しの台本は CLAUDE.local.md）。リリースノートは docs/リリースノート.md（短い変更点は automap/version.py の CHANGES＝更新の窓）。
Beat Saber の譜面を、**AI（学習済みのモデル）に頼らず規則と計算で**作る。作った譜面は NLM（Non-Linear Mapper Oz-Co2版、https://github.com/Oz-Co-two/nlm-oz-co2 ）の .nlmf として出し、利用者が NLM で見て・遊んで・手直しする。
**NLM とは別の「譜面づくりのアプリ」**（2026-10-25 利用者）: アプリで方針（意思入れ）を決めて作り直す → .nlmf を出す → NLM で微調整・ライティング、を何度でも行き来する。仕様は **`docs/アプリ仕様.md`**。
検討の中身・手元の譜面の統計・決めていないことは **`docs/方針.md`**（まずそれを読む）。型のライブラリを★の帯で広げる計画は **`docs/ライブラリ仕様.md`**。

## このファイルの書き方（太らせない）

このファイルは毎回全部が読み込まれるので小さく保つ（分ける前の全文はタグ `before-claude-md-slim-20261205`）。
- **ここに書く物**: 方針・モジュールの地図（1 モジュール 1〜3 行）・守る決まり（〜したら〜も・〜しない・〜を通す）・よく使うコマンド・どこに何が書いてあるか。
- **ここに書かない物**: 経緯（前は〜だった・〜で直した）・日付・測った数値・試して見送った物・仕組みの細かい説明。それは `docs/開発メモ/<領域>.md` に足す（検討と仕様の記録は下の「文書の案内」）。
- 直しを入れた時: 守る決まりが増えたら、そのモジュールの項目に「決まり:」を 1 行足す（段落を足さない）。理由と詳しい説明は開発メモへ。
  同じ決まりを 2 つの節に書かない。分けた時の約 400 行・2.7 万字より増やさない（増えたら重なりをまとめるか開発メモへ移す）。
- **コードを直す前に、その領域の開発メモを読む**（下の「構成」の各節の頭にファイルの名前・該当のファイルに触ると `.claude/rules/` の規則も案内を出す）。
- **公開する可能性があるので、PC内のパス・NASの場所など環境固有の情報は書かない**（それは `CLAUDE.local.md`＝git の管理外へ）。
  `docs/開発メモ/` と `.claude/rules/` も公開される（同じ決まり）。

## 方針（一番大事）

- **人が方針を決め、計算が埋める。** 何に合わせて・どんな振りにしたいかは人のパラメータ（`flow.Style`）。計算はそれを守る置き方を探す。
- 打ち込みの規則・点数は計算で決める（学習済みのモデルは使わない）。例外は音源分離（Demucs・2026-10-20 利用者了承）だけ＝分離で出るのは音だけで、どこに打つか・どう置くかは規則と計算。
- **区間ごとにテーマの動きを1つ決め、フレーズごとに展開する**（利用者の案・理由は試作の教訓）。テーマは手元の譜面から抜き出してよい。
- 今は**試行錯誤の段階**: 見た目は作り込まない。役に立たない案は遠慮なく捨てる。確かめ方は「NLM で開いて見る＋遊ぶ」と、比べの表（`<出力>.report.md`）。元の .nlmf は書き換えない（出力は別のファイル）。
- **利用者は結果のファイル（`out/…`）で設定（無音追加・NJS 等）・マーカー・カバー画像・書き出し先（`graph.out`）・難易度を直して Beat Saber で遊ぶ**＝作り直しは結果のファイルがあれば
  常に土台にして引き継ぐ（元を直した時だけ `--fresh`）・NLM で直されていたら上書きの前に `out/old/` へ控え（`__main__._open_project`）・作った難易度のノーツ以外を消さない・
  NLM で手で直した分はクリップごとに残す（下の「NLM とのやり取りの決まり」）。気に入った版は別の名前で写して残す（`out/<曲>.試作3-完成.nlmf`）。経緯は `docs/開発メモ/意思入れと作り直し.md`。
- 結果のファイルのノーツが、利用者が触っていないのに変わっていたことがある。人の直しをお手本にする前に本人に確かめる。
- マーカーの名前の ★・静・ドラム・歌は書き込みで区間を切らない（`namewords.parse_marker`・ドラム・歌・静は区切った一語の時だけ＝「ドラムソロ」は区間の名前で報告に 1 行）。
  ★・静と、区間の指示の型の変わり方（variety）・腕の高さの上げる側は効きを除いた（読む時に外す＝下の intent の決まり・報告の「除いた指示」）。
  「※」「//」で始まる名前は人のコメント（区間を切らず、compose の報告に一覧）。「ここから」＝その拍より前は結果のファイルのまま残し（手で直した物・ボム・アーク・標準外の項目も）、
  後ろだけ作り直す（`nlmf.items_before`・`flow.init_from`・結果のファイルを土台にした時だけ＝`--fresh` では無視）。

## 文書の案内

- 検討と仕様の記録（日付順に足していく）: `docs/方針.md`（譜面の作り方の検討・調べ・試作の記録）・`docs/アプリ仕様.md`（アプリ・配布・リリース）・
  `docs/ライブラリ仕様.md`（型のライブラリ）・`docs/意思入れ.md`（意思入れの種類と効かせ方）。
- `docs/カバレッジ.md`（テストのカバレッジの記録）・`tools/dist/README.md`（配布物の作り方・公開の手順・脆弱性の確かめ）。
- **領域ごとの開発メモ `docs/開発メモ/`**（仕組み・経緯・数値・はまりどころ）: 流れの計算.md・型と手本の箱.md・くり返し.md・意思入れと作り直し.md・
  展開とNJSと★.md・音と曲の解析.md・アプリのサーバーと守り.md・アプリの画面と窓.md・多言語.md・配布と道具.md・テストと環境.md・試作の教訓.md。
  何が書いてあるかは下の「構成」の各節の頭と項目の「メモにある事」。
- `.claude/rules/` — 該当のファイルに触った時に「どの開発メモを読むか」を出す案内（パスで絞った規則・中身は案内だけ）。
  開発メモのファイルを足した・名前を変えた・モジュールを足した時はここの `paths` も直す。

## 構成

- 使わなくなった物と戻し方は **`docs/除いた物.md`**（タグ `before-cleanup-20261109`）。下の各節は「何をするか・守る決まり・開発メモに何が書いてあるか」だけ。

### 意思入れと作り直し
→ 詳しくは `docs/開発メモ/意思入れと作り直し.md`（compose の動かし方・区間の指示と同じ振り・量の目安・.nlmf の形・NLM とのやり取りの決まり）

- `automap/__main__.py` — コマンド（`compose`・`--intent` で意思入れ・`--variant K` で別の案・`--only` で区間だけ）。
  - 決まり: compose は `--form --style` を必ず付ける（無い道は除いた）・`--variant K` と区間の `set.variant` は `intent.variant_spec` の同じ決まり。
- `automap/intent.py` — 意思入れ（区間の指示・量のラインで自動の打点を選び直す・足す・両手にする・消す。速さ・同じ振り・置き方は打点の印で流れの計算へ）。
  - 決まり: 報告の行 `SHORT_LINE` の形を変えたら `parse_short`・`app/shortfall.py` とテストも直す。
  - 決まり: 印 `speed_single` の打点を後の段で両手に戻さない・全体の量のラインは自動のくり返しの後に `apply_line` で効かせる。
  - 決まり: 除いた指示（`rare`・珍しい型まで・`band`・variety・height が正）は読む時に外す（`library_setting.SET_DROPPED`・`set_dropped`・`migrate_work`）。外した名前（区間の `dropped`）は set の外＝compose・比べは読まない・中身が無くなった区間も消さない。
  - 決まり: 元にする音は `'vocal'・'drums'・'bass'・'inst'` を `+` でつないだ形（`intent._kinds`・store.js の `SOURCES`）。ベースは打点の元にだけ使う（盛り上がりに使わない）。
  - 決まり: 指示 `side`・`pair` は振りにくさの段より勝つ・形ごとの指示は形の手本に効かせ直してから写す（`intent.form_set`）。形の設定を変えたらグループの全部の回を小節まで自由に。形の名前 `store.motifForms` は作る側と同じ決まり。
  - メモにある事: 振りの速さの上限・手の開き・案 k・除いた指示・振りにくさ・同じ振りの作り方（偶奇・アレンジの量）。
- `automap/amount.py` — 量の目安に自動の打点を小節ごとに同じ倍率で合わせる（`--nps-target`）。増やした倍率に両手の数も合わせる（`add_doubles`）。
- `automap/nlmf.py` — .nlmf の読み書き（クリップのノーツ・ノーツ系を消す・レーンに入れる・テンポ）。

### NLM とのやり取りの決まり
→ 詳しくは同じメモの「.nlmf の形」「NLM とのやり取りの決まり」（アプリで作る → NLM で仕上げる → また作り直す、をくり返す前提）

- .nlmf の形 — 難易度ごとにクリップ（`sections`）とフラットの配列。
  - 決まり: 正はクリップの中身（NLM が開くたびにフラットを作り直す）。フラットもクリップと同じにしておく。クリップの中の拍はクリップの頭から。
  - 決まり: レーンの番号は 0 が一番上。一番上に足す時は全難易度のノーツ系（クリップとフラット）と `laneStates`・`editOnly` をずらし、ライトはずらさない。上限は 10 本。
  - 決まり: ミュートは 3D で隠れるだけ＝同じ難易度に別の譜面を残さない（初めて書く時と `--fresh` は `nlmf.clear_notes`）。
- 作ったクリップの id — 「au」＋中身の指紋（`nlmf.clip_id`）を読む時に計算し直して比べる。
  - 決まり: 手元に控えを持たない・レーンの番号は指紋に入れない・作ったクリップは曲の頭から終わりまで隙間なく（`_cover_clips`）＝そのレーンの隙間（NLM で消した所）は空のまま。
- 入れ替える物・残す物（`nlmf.classify`・`__main__._keep_plan`） — 作ったまま（名前の頭が「自動」・id と指紋が一致）は入れ替え、中身が変わった物・名前に「固定」・利用者のクリップ・別のレーンの物は残す。ライトは触らない。
  - 決まり: 手元のファイル全体の指紋（`out/.state/`）で「作ったまま」とみるのは前の形式の時だけ。
  - 決まり: 名前の字（固定・自動・ここから・ドラム・歌・※・サビ）の見分けと書く字は `automap/namewords.py` の 1 か所（英数字の別名 `#keep` 等はいつも受ける・書く字は画面の言語で 2 通り＝日本語は前のまま・言語は `namewords.ui_lang`）。
  - 利用者が NLM でやること: 直すだけ（自動で残る）・気に入った所は名前に「固定」・要らない所はクリップを消す。
- 前の譜面に寄せる作り直し（`--prev-intent`） — 指示を変えていない所を前の譜面に弱く寄せる。確かめは `tests/test_compose_regen.py`。
  - 決まり: 自由な所の振りの数の偶奇まで前に合わせる・寄せる所では `_motif_breath` をしない（`_anchored_spans`）・新しい作りで全部作り直した直後の 1 回目の「変えた所だけ」が少し動くのは了承済み（直さない）。
  - メモにある事: 同じ振りの手本（`_model_drift`）・片手と両手（`_prev_sync`）・つなぎ目のゆとり（`_prev_anchor`）。
- 残したノーツ — 決めたノーツとして流れに入れる（`_kept_hits`・出力には入れない）。
  - 決まり: 残した範囲と消した所には打たない・残したノーツから 1/8 拍未満にも打たない。
- 選び直した打点（`hit.picked`） — 区間の指示（元にする音・量）で選び直した打点。
  - 決まり: 自動の調整で抜かない（打点を抜く調整を足す時も）。入りの前に足すのは休みの区間（`intent.rest_spans`）の外だけ。
  - メモにある事: 選び直した打点の両手（`rhythm.auto_hands`）・選び直しの強さの下限（`intent.AMOUNT`）。
- 意思入れの重なり（store.js の `clashes`） — ふつうの指示どうし・同じ振りの回どうしは重ねない（同じ振りの回とふつうの指示はよい）。
  - 決まり: 指示の区間を作る・動かす所を足したら `clashes` で確かめる。
- 選んだ区間だけ作り直す（`--only`） — 外の作ったクリップは残し、流れの計算は区間の前後だけ（`automap/window.py`）。
  - 決まり: 報告から引き継ぐ物を足したら、区間だけ・「ここから」の報告にも曲の全部の分を書く（`_part_carry`）。
- 作り方の印（`automap/make_mark.py`・報告の行 `- 作り方: `） — 前の版の報告と違えば前の譜面に寄せない。
  - 決まり: 作り方を変える引数（設定）を足したら `make_mark` にも足す。部分の行・作り方の行の形を変えたら `versions._part_of` とテストも直す。
  - メモにある事: 知らせの言い方・基準と作り方の違う派生。
- 曲の終わりを詰めてある時（`automap/tail.py`・持ち方は NLM と同じ `musicSegs`・`fadeOut`） — 切る所の 2 秒前より後ろに新しく打たない。
  - 決まり: 曲の終わりの拍・クリップを敷く範囲は元の長さのまま・打点を足す段は plan の `blocked` を避ける・報告の行 `tail.LINE` の形を変えたら `parse_line` とテストも。
- テンポ・analysis — テンポは `bpm`＋`tempoParts`。無音追加は拍の位置に関係しない（元の音源の秒＝拍の時刻−無音追加）。`analysis` の `grid` が今と違うと NLM は解析し直しを求める。
- NLM の版が上がった時 — .nlmf の形が変わり得る。
  - 決まり: 入力の .nlmf に倣ってレーンとクリップを足すだけにし、他の項目に触れない。版が上がったら出力を NLM で開けるかを確かめる。

### 音と曲の解析
→ 詳しくは `docs/開発メモ/音と曲の解析.md`（打点の候補・元の音源の読み方・音源分離・歌のタイミングの教訓・曲の中身・NLM から写した曲の解析）

- `automap/audio.py` — 分けた音から打点の候補（ドラムの帯ごと・歌の音符の表・ベース）。秒→拍・目盛りへの寄せ。
  - 決まり: 分けた音のフォルダの控え（onsets.json・music.json）を書く所を足したら `audio.write_json` を通す（同時に読み書きされる）。
  - 決まり: `scipy.signal` は使う関数の中で読む（重い部品を頭で読まない）。打点の候補・曲の中身を作る所は `audio.kept()` の中。
- `automap/sfread.py` — 元の音源を soundfile で読む（終わりだけが壊れた音源も）。
  - 決まり: 元の音源を soundfile で読む所を足したらこれを通す。
- `tools/separate.py` — 音源分離（Demucs・別の環境 `.venv-sep`）。`read_audio` は sfread と同じ決まりの写し（MIT で本体を読み込めない・torch は main の中で読む）。
- `automap/rhythm.py` — どこに打つか（まとまりごとの密度・両手同時）。打点の候補は onsets.json に控える。
  - 決まり: 打点の候補の決まりを変えたら `CACHE_VER` を上げる。控えが使えるかは `cache_ok` の 1 か所で決める。
- 遊んでもらって分かったこと（歌のタイミング） — 歌の打点の遅れの差し引き・寄せ方（`vocal_lag`・`snap_vocals`・`merge_phantoms`・`vocal_pull`）。
  - 決まり: 歌の打点の拾い方・寄せ方を変えたら `tools/eval_vocal.py`（`--seg`・`--pull`）で前より悪くならないかを見る・歌を拍に寄せるのは compose の打点の候補（`_song_setup`）の直後の 1 回だけ（後の段は寄せた候補を読む）。
- `automap/music.py` — 曲の中身（小節の頭・くり返しの記号・転調）。控えは music.json（鍵に歌の音符の指紋 `vocal_sig`）。
  - 決まり: 曲の中身が onsets の新しい項目を読むようにしたら、その項目も指紋に入れる・music・hooks に `@`・`np.dot` を足さない（BLAS はスレッドの数で答えが変わる・掛け算は `_gram`・threadpoolctl も使わない）。
- 曲の中身の解析で分かったこと — 曲の流れを拾う手がかり。
  - 決まり: 小節の目盛りを曲全体で 1 つに固定しない（`music.bar_starts`）。ベースは盛り上がりに使わない。
  - メモにある事: 和音の比べ方・ドラムの型・転調の見方・盛り上がりの手がかり・音が一回途切れる所は区切り・人の譜面の盛り上がり。
- `automap/form.py` — 曲の流れの表（まとまり・くり返しの記号・盛り上がりの段階・途切れ・転調）と譜面づくりへの渡し方（`compose --form`）。
- `automap/hooks.py` — 盛り上がりの繰り返し（同じ振りの候補）を探す（曲のデータの `hooks`）。
- `automap/song_analysis/` — NLM の曲の解析（テンポ・無音追加・構成）の手を加えない写し（元は `SOURCE.md`）。
  - 決まり: ここを直さない。NLM 側を直して `tools/sync_nlm_analysis.py` で写し直す。行の終わりを変えない（指紋がずれる）。
- `automap/analyze_song.py` — 写した解析を NLM の画面と同じ手順・目盛りで呼ぶ包み（`analysis()` は .nlmf の `analysis` と同じ形）。
- `automap/new_project.py` — 元のプロジェクトを NLM を使わずに作る（NLM と同じ中身・`new_project.compare`）。
  - 決まり: 音源のタグの字を読む所は `fix_tag` を通す（Shift_JIS の化けの読み直し・欧文の字を壊さない決まりはメモ）。

### 流れの計算
→ 詳しくは `docs/開発メモ/流れの計算.md`（減点の決まりと重み・Numba で答えを変えない決まり・区間だけの窓・打ち方の数字・揺らぎ）

- `automap/flow.py` — 流れと配置（手・マス・向き）。ビームサーチで減点の合計が一番小さい並びを探す（打点の印 `Event`・方針の数 `Style`）。
  - 決まり: 速くする直しは答えを 1 ビットも変えない（足し算の値と順を変えない）。
  - 決まり: `generate` が読む物を Event・Style の項目の外に増やしたら指紋に入れる（入れないと前の答えが返る・確かめは `flow.forget()`）。
  - 決まり: Style の重みの既定は 0（前と同じ答え）・compose の値は `__main__` の定数（`HOME_W`・`W_RESET` 等）。
  - 決まり: 報告の行 `HOME_LINE`・`CONT_LINE`（切る引数の字も）の形を変えたら `_home_mark`・`_line_mark` とテストも直す。
  - 決まり: 段の重み（`flow.TOUGH`）を変えたら画面の表 `library_setting.TOUGH_GUIDE` の字も直す（tests/test_tough.py）・段の一覧は `library_setting.TOUGH_STEPS` と `flow.TOUGH` の 2 か所＝足す・外す時は両方。
  - 決まり: 区間の段の差は自動の同じ振りの組の全部の回の同じ所に（`_group_tough`）。
  - 決まり: 上の隅の振り上げ・左右に開く同時・右手の外の列の下段は避けない（利用者）。
  - 決まり: 手ごとの曲の最初のノーツは振り下ろし側・もう片方の手をまたがない（`FIRST_LIFT_W`・`FIRST_CROSS_W`＝手がまだ振っていない打点だけ・長い休みの後は入れない・派生は `derive.parity_head` と組）。
  - 決まり: 揺らぎは候補ごとに `flow._jitter` で決める＝乱数の列（random.Random）に戻さない・決めたノーツを足して計算し直す時は外側を 1 回目の結果に弱く留める（`kime.anchor`）。
  - 決まり: 答えをわざと変えた時だけ `tests/test_flow_same.py --write`・ケースを足した時は `--add`。
  - メモにある事: 両手の広がり・手から見たマス・片手だけの速い続き…は右手に・切りやすさの決まり・前の小節の居場所・型を使い切る・振りにくい置き方を避ける既定・振りにくさの段・先読み・揺らぎ・手ごとの最初のノーツ。
- `automap/flow_nb.py` — 流れの計算の本体（ビームサーチ・先読みの表・直近の割合の更新）の Numba 版。
  - 決まり: 減点の決まりを足す・変える時はここを直す（印・方針の数は flow.py の Event・Style に足し `_events`・`_style_array` で詰める）。
  - 決まり: 全部の候補を数える（絞り込まない）・同じキーは点数の小さい方・同点は先に数えた方・並べ替えは安定。
  - 決まり: fastmath を使わない・足す順を変えない・hypot・atan2 は Python で表にして渡す（`_tables`・`_pair_flags`・`_HYP`）。
  - 決まり: べき乗の底を定数にしない（`_tf`）・符号なしの整数と整数を混ぜない・先読み（`_look_tables`）は振りの順のやり直し（`w_reset`）を見込む。
  - 決まり: 作り直しのプロセスは `NUMBA_CPU_NAME=generic`・直した後の最初の 1 回は 20 秒ほどコンパイル。
- `automap/window.py` — 区間だけ作り直す時（compose `--only`）の流れの計算を区間の前後の窓だけで行う。
  - 決まり: compose の流れの計算の呼び出しは全部 `flow_gen` を通す・flow に後ろから前を見る印を足したら `window._refs` にも足す。
  - 決まり: `--only` 無しでは使わない・比べ・測りは環境変数 `AUTOMAP_ONLY_FULL=1`。
- `automap/stats.py` — 打ち方の数字（段・列・向き・角度・交互・NLM の振りの警告と同じ決まり）。人の譜面との比べに使う。
  - 決まり: 両手の広がり（`spread`）は `tools/library_spread.py`・型のライブラリの swings と同じ物差し（振りは 1/8 拍でまとめる）。

### 型と手本の箱
→ 詳しくは `docs/開発メモ/型と手本の箱.md`（テーマの型・曲の個性・くじ・手本の箱・決め・型のデータベース・区間の点検・試しの切り替え）

- `automap/theme.py` — テーマの型・選び方（`fit`）・変え方（どれも `tf_ease` を通す）。
- `automap/style.py` — 曲の個性（型の狙いの傾き・流れの計算の目標の割合・性格ごとの主・副のテーマ）。
  - 決まり: 強い散らし（`EASE_HABIT_K`）と上の段の振り下ろしを避けるのは組で使う。
- `automap/lottery.py` — くじで型を選ぶ（種は元の音源の中身・当たりと外れ）。
  - 決まり: アプリは `app/library.pick_extra` で必ず `--pick lottery`（compose の既定 `fit` は比べ用）・くじは場所ごとに引く（1 本の乱数の列にしない）。
  - 決まり: くじの型の集まり・型の範囲を決める所は振りにくさの段から（`library_setting.tough_filters`・`tough_lift`・区間の差は効かせない）。
  - 決まり: くじを届ける所＝基準・別の案（`compose_extra`＋`pick_extra`）・取り込みと展開の派生（`type_extra`）。
  - メモにある事: 派生の決めはくじの時だけ・作り直しを止める判定・除いた「ごく珍しい型まで」の作る側の口（flat）。
- `automap/melody.py` — 手本の箱（ほかの曲の似た場所の型で小節のテーマ・表は `tools/library_build/melody_full.py`）。
  - 決まり: アプリの作り直しは必ず `--melody-box`（設定に `melody_box: false` と書いた時だけ切れる）。
  - 決まり: 表の場所は `melody.box_path` の 1 か所・使えない訳は `box_problem` で止める（黙って前の作りにしない）・開発の PC は設定に書く。
  - 決まり: 表を読む問い合わせ・列・索引の名前を変えたら、配る形でも同じ答えかを見る（tests/test_box_dist.py）。
  - 決まり: 表に焼き込む決まりを変えたら `melody.FULL_VER`、`place_level` を変えたら `melody.LV_VER` を上げる。
  - 決まり: 箱を引く小節は段によらず `draw_bars`・前の小節の型に合わせる形は入れない（型の変わりが後ろへ伝わる）・配る表は `--max-chain` で曲の続きを戻せないように切る（利用者）・`next_rows` は調べ役の study_c.py と同じ決まりに。
  - 決まり: 小節のテーマを箱の後で替える所を足したら `fbox` の決め方を確かめる（報告は箱の型が残った小節で数える）。
  - 決まり: 同じ振り・自動の同じ音楽の区間にも箱の型を渡す（`MOTIF_BOX`・`RESET_BOX_W` と組）・`other_notes.json` は一時ファイルから置き換える（展開の派生が同時に書く）。
  - メモにある事: 索引で要る行だけ引く（`--reindex`）・振りにくさの段で箱を絞る・配る表から曲の続きを戻せないように切る・報告の数え方・別の案の引き直し・試して切った重み。
- 試しの切り替え（compose `--erun-min-sec`・`--echo-min-sec`・`--box-follow`・`--ease-inner`）— 比べ用。
  - 決まり: 既定は切・アプリは設定に手で書いた時だけ渡す（`app/library.melody_extra`）・採用は利用者が遊んでから・足したら `_trial_switches` で compose のたびに定数へ入れ直す（同じプロセスに前の値を残さない）。
  - 決まり: `--box-follow K` では置き方の指示の重みと段 +2・+3 の斜めのずれの減点も K 倍（`mod_k`・`skew_k`・`BOX_FOLLOW_KEEP`）。
- `automap/kime.py` — 珍しい型を「決め」に（1 回だけの並びを曲の 1 回だけの場所へ）。
  - 決まり: 報告の決めの表の形を変えたら `kime.parse_row` とテストも直す（作る側も読む）・区間だけの報告の節「決め（残したノーツの中・前の版のまま）」は外さない（次の作り直しが読む）。
- `automap/library_db.py` — 型のライブラリを読む口（作る側とアプリはこれだけを使う）。
  - 決まり: 表の形・型の決め方を変えたら `SCHEMA_VERSION`・`EXTRACT_VERSION` を上げて作り直す。
- `automap/library_use.py` — 型のデータベースの絞り込み・型の書き出し（`export`）・量の目安。
  - 決まり: 型は BeatLeader のランク譜面だけから（`sources=['ranked']` に固定・利用者）・使えない時は `Unavailable` で止める。
- `automap/section_check.py` — 区間の点検（人の譜面との近さ・区間どうしの重なり・崩れ）。
  - 決まり: 型のデータベースを作り直したらサーバーを起動し直す（並びの数を覚えている）。
- `tools/library_themes.py` — 型の決め方の元（`build_db.py` と区間の点検が使う）。

### くり返し
→ 詳しくは `docs/開発メモ/くり返し.md`（リズムの型・ドラムで両手・同じ音楽の区間・短い往復・続けて左右反転・くり返しのセット・受け渡し）

- `automap/groove.py` — リズムの型（同じ音楽の小節は同じリズム・似たリズムは型に寄せる）。
  - 決まり: リズムをそろえる段（groove・echo）で、はっきりした歌の打点（`rhythm.clear_vocals`）を消さない（利用者）。
- `automap/drummap.py` — ドラムの種類で両手（鳴っていない両手と鳴っている片手を 1 対 1 で入れ替える）。
  - 決まり: アプリの作り直しは必ず `--drum-map`（`app/library.melody_extra`・設定の `drum_map: false` だけ切れる）・CLI は引数無しなら前と 1 ビットも同じ。
  - 決まり: 区間ごとの両手の数を変えない・組の回と左右反転のセットは一緒に入れ替える・`intent.HANDS_KEYS` の区間は動かさない。
- `automap/repeat.py` — 同じ音楽の区間は譜面ごとくり返す（同じ振りの自動版・左右反転の回は交互）。
  - 決まり: 報告の「同じ音楽の区間」の行（`report_line`）の形を変えたら `parse_line`（画面は `parse_groups`）とテストも直す。
  - 決まり: 前の譜面に寄せる時は前の版の組を引き継ぐ（`carry`）・分けた写す側は自由に作らない・外した所は分かれた組だけ戻す（`regrow`・利用者）。
- `automap/loops.py` — 短い往復（1〜2 小節の往復の区間の印 `Event.loop`）。
  - 決まり: 前の譜面に寄せる時も区間は寄せない作りと同じ状態の写し（`__main__._fresh_like`）で選ぶ・報告の行は次が読む（`parse_line`）。
- `automap/echo.py` — 続けて左右反転（続けてくり返すリズムをセットにそろえ、1 セット前の左右反転に寄せる）。
  - 決まり: セットの片手の打点は偶数に（奇数だと反転を置けない）・前の譜面に寄せた打点にも反転の印を付ける（anchored_free）。
  - 決まり: 報告の場所の表は次が読む（`parse_table`）・`--rep-sets` の時も表には unify の続きを全部出す。
- くり返しのセット（compose `--rep-sets`）— 見つけたすぐ後ろのくり返しを 2 つずつ（元・左右逆）に組む（段は `__main__` の `_sets_*`）。
  - `automap/rep_detect.py` — 見つける（1/4 拍の升の特徴の似方・控えは分けた音のフォルダの `rep_features.npz`）。
  - `automap/nest.py` — 使い方・セットの役・打点をそろえる・印・見直し・切った続き。
  - 決まり: アプリの作り直しは必ず付ける（`--drum-map` と同じ口・設定の `rep_sets: false` だけ切れる）・無しの道は前と 1 ビットも同じに保つ。
  - 決まり: 特徴の作り方を変えたら `FEAT_VER` を上げる・控えは `audio.write_npz` で書く（pickle を使わない）・行列の掛け算（@）を使わない・切り替えは `_rep_sets_switch` で毎回入れ直し `cmd_compose` の終わりに切る（同じプロセスに前の値を残さない）。
  - 決まり: 表 `SETS_HEAD`（派生が読む）の形を変えたら `_sets_parse`、行 `SETS_CARRY_LINE` なら `_sets_carry_parse` とテストも直す（表の行は「| 拍 」で始める）。
  - 決まり: 区間の振りにくさ・量のラインは左右逆の組の単位の全部の同じ所に（`_sets_tough`・`intent.apply_line` の sets）。
  - メモにある事: 全部作り直すで試し 14 に届かせる直し・前の版のセットを引き継ぐ（`REGROUP_LINE`）・比べ用 `--rep-sets-anchor`・`--box-follow` を渡さない訳。
- `automap/handoff.py` — 左右の受け渡し（片手の打点が 2 つずつ並ぶ所を 2 振りずつ交代・半分は左右反転）。
  - 決まり: `flow.generate` の want・flex は印のある打点だけに効かせる（受け渡しの無い打点の答えを変えない）。

### 展開とNJSと★
→ 詳しくは `docs/開発メモ/展開とNJSと★.md`（展開（派生）・書き出す印・NJS と JD・★と★の物差しの組）

- `automap/derive.py` — 難易度の展開の作る側（compose `--derive-from <基準> --ratio <割合>`・下は間引き・上は足し・置き方は基準に寄せる）。
  - 決まり: 展開は派生ごとに写しで作り、その難易度の中身・書き出す印・njsCfg だけ本物へ入れ替える（`app/expand.py`・`--base-report` を渡す）。
  - 決まり: 派生の組の回の中と回と回の間の片手の数の偶奇は、間引く・足す前に戻す（`keep_parity`）。
  - 決まり: 報告の行（`BARS_LINE`・`DRUM_LINE`）の形を変えたら `parse_bars`／`parse_drum` とテスト（tests/test_derive_box.py）も直す（セットの表は `_sets_parse`）。
  - 決まり: 振りの順のやり直しの減点は `__main__._reset_rule` の 1 か所で決める・入りの 1 小節を軽くするのと入りのそろい方を合わせるのは組で。
  - 決まり: `sets=None` が前の道（`--rep-sets` 無しは前と 1 ビットも同じ）。
  - メモにある事: 同じ音楽の区間は派生でもそろえる・基準の小節の型を受け継ぐ・`--drum-map` の派生の両手の数・くり返しのセットも派生でそろえる。
- `automap/diffs.py` — 難易度の名前・並び・足す（`ensure`）・移す（`move`）・派生の報告の場所。
  - 決まり: 書き出す印は `graph.out.diffs` と infoGraph の set の節の `data.diffs` の両方をそろえる。
  - 決まり: 空（`{}`）＝どれも書き出さない・基準は誰も決めていなければ付ける（`mark_default`・NLM で外した 0 は触らない）・派生は作った時に付ける・`move` は決めていないまま移す。
- `automap/njs.py` — NJS を★・BPM・難易度の式で決め、狙いの JD になるオフセットも書く（`fix_jd`）。
  - 決まり: njsCfg の `auto` と違う値（NLM で決めた値）は上書きしない・offset も `auto_offset` と違えば触らない・作業ファイルの `njs.base` は NLM の値に書き換えない（元に戻すで消える）・派生の元の基準は `njs.base_value`。
  - 決まり: 3D の `jdTarget`（preview.js）は `njs.target_jd` と同じ決まりに保つ。
  - メモにある事: 3D で決めた基準の NJS・見え始める距離（JD）・確かめの入口。
- `automap/rating.py` — 作った譜面の★（nlm-rating・場所は `NLM_RATING_EXE` か設定の `nlm_rating_exe`）。
  - 決まり: v2 の .dat のテンポの変化は `_events` の type 100 だけ（`_BPMChanges` を入れると★がずれる）・★の控えは nlm-rating の版ごと（PPv3・PPv4・PPv4.1 の★は比べられない）。
- `automap/rating_scale.py`＋`.json` — ★の物差しの組（nlm-rating・型のデータベースの★・★から決めた数）。
  - 決まり: 物差しの組はそろえてアプリの版と一緒に上げる（そろっていないと `build_embed.py`・`checkset.py` が止まる）・json は `update_rating.py` が書く＝手で直さない。
  - 決まり: ★の帯の数字をコード・画面に直に書かない（`rating_scale.BANDS`・`library_use.NPS_BANDS`）。
  - メモにある事: BeatLeader の★の版（PPv4・PPv4.1）・帯の境目を動かした訳。

### アプリのサーバーと守り
→ 詳しくは `docs/開発メモ/アプリのサーバーと守り.md`（起動・出入りの守り・曲のデータの控え・重い部品・起動の見張り・設定・準備・更新）

- `app/server.py` — 手元のサーバー。Host・Origin を確かめ、画面の部品（/・/static/）の外は起動ごとの合言葉（頭 `X-Automap-Key`）を求める。
  - 決まり: サーバーの音・画像を src で読む所を足したら `window.anpUrl` を通し、`KEY_QUERY` にも足す。
  - 決まり: `#…test` の入口は同じ URL に正しい合言葉がある時だけ動く＝確かめの URL に `&k=<合言葉>` を足す。
  - 決まり: 受け取った名前・場所はファイルに触る（resolve を含む）前に `app/names.py` で確かめる。手元の譜面フォルダの Info.dat の名前も開く前に。取り込みの音源の UNC は断らない（守りは合言葉）。
  - 決まり: 待ち受けは番号を分け合わない（`server.ExclusiveServer`）・合言葉を付けられないページへ渡す物は使い捨ての鍵の場所（`/blr/<鍵>/…`）で・アプリの合言葉は渡さない・開くタブは noopener。
  - 決まり: `server.py` を直したらサーバーを起動し直す（読み込み直さない）・作り直しの確かめは Python から `/api/generate` を呼ぶ（bash の curl は日本語を UTF-8 で送らない）。
  - メモにある事: サーバーの出入りの守り（key.js・合言葉の置き場所・`AUTOMAP_TOKEN`・`safe_rel`）・見えない Edge での確かめ方。
- `app/start.bat`・`app/stop.bat` — 起動と止め方。決まり: bat は行の終わりを CRLF に（LF だと cmd が日本語の行を読み違える）。
- `app/instance_lock.py` — 同じ設定のアプリは 1 つだけ（二重起動の守り・窓のアプリと server.py の main が取る）。
  - 決まり: 並べて起こす道具は設定の写しを `AUTOMAP_CONFIG` で（抜け道 `AUTOMAP_MULTI=1` は使う人向けに出さない）・鍵が取れない時は守りなしで動く（起動を止めない）。
- `app/songdata.py`・`app/songcache.py` — 曲のデータ（/api/song）とそのディスクの控え。
  - 決まり: 曲のデータを作る所で読むファイルを足したら `server.data_inputs` にも足す。
- `automap/lazy.py`・`automap/written.py` — 重い部品（numpy・scipy・`automap.__main__`）を使う時まで読まない。
  - 決まり: server.py・versions.py・check.py 等の頭で重い部品を直に import しない（起動が遅くなる）。
- 起動の見張り（index.html の頭の `window.anpBoot`・窓のアプリ `app/desktop.py`）— 起動で止まったら読み込み直す。
  - 決まり: 起動の流れに待ちを足したら段（`anpBoot.set`）も足す。
- `automap/config.py` — 設定の置き場所（AUTOMAP_CONFIG → app/config.local.json → 配布物）と作業の場所。
  - 決まり: 設定を書くのは `config.update`（読んだ値から決める変更は関数で渡す＝load してから update しない）。同梱物・開発の場所を読む所は `config.app_root()`／`distributed()` を通す（`ROOT` で直に読むと配布物のふりをすり抜ける）。
- `app/setup.py` — 準備と設定（揃っているかの確かめ・続きから入れ直す）。`app/relocate.py` — 作業フォルダの引っ越し。
  - 決まり: 音を分ける部品は NLM と 1 つだけ（使う順は `sep_state`＝sep_dir → 入れかけ → 開発の .venv-sep → 案内ファイル → 無し）・案内ファイルは必ず `read_pointer` を通す・sep_dir は自分で入れた置き場だけ・入れる・消す・分ける・引っ越す間はパックの鍵・案内の置き場は `AUTOMAP_SEP_SHARED`（テスト・確かめの道具は自分の場所へ向ける）・使う順・sep_dir・sep_pending の形を変えたら NLM の会話へ（NLM の `_anp_uses` がなぞる）。
- `app/update.py`・`automap/version.py` — アプリの更新と版。
  - 決まり: 版は `automap/version.py` の VERSION だけ。公開したらすぐ次の番号に上げ、利用者に関係する直しはその時に CHANGES の頭へ 1 行。
  - 決まり: update.json・zip の名前と形・差し替えの引数は変えない（版をまたぐ約束）。URGENT・NG は足したら消さない。

### アプリの画面と窓
→ 詳しくは `docs/開発メモ/アプリの画面と窓.md`（受け口と画面の部品・基準と派生・ロック・確かめの入口・はまりどころ・4 つの音・書き出し・リプレイ）

- `app/server.py` の受け口 — まとまりごとの受け口は `routes(ctx)` でつなぐ（`server.connect`）・時間のかかる作業は `server.start_job`（/api/job）。
  - 決まり: 作業ファイルに項目を足したら store.js の `workBody`／`setWork` に通す（通さないと保存で消える）。譜面に関係ない項目は `versions.WORK_ONLY` にも・サーバーだけが書く項目は `server.SERVER_ONLY` に。
- 画面 `app/static/js/` — store.js（状態・元に戻す・自動保存）・player.js（4 つの音）・timeline.js（帯）・inspector.js（指示の欄）・preview.js（3D）・main.js。
  - 決まり: 作業ファイルを変える操作は `commit` を通す・編集のボタンを足したら `LOCKABLE` に足す（ロックをすり抜けない）。
  - 決まり: 色は app.css の :root の変数だけを使う（紫などを直に書かない）。
  - 決まり: 帯の表示の頭（`V.t0`）はデバイスのピクセルの目盛りにそろえ（`clampView`）、細い線は `devX` でデバイスのピクセルに直に描く。CSS の zoom は使わない（表示の大きさは `--u`・`UI.s`）。
  - 決まり: 帯を足すのは timeline.js の `addLane`・印を重ねるのは `addOverlay`。帯「作った譜面」のノーツの位置は `tl.chartNotesBox` を通す。
  - 決まり: 再生中に 1 つの音だけ currentTime を入れ直さない（4 つを止めてそろえる）。再生中かを見る所は `P.playing` でなく `player.busyPlaying()`。
  - 決まり: 上の列の ★・結果のファイル・再生の操作は preview.js の `init()` が 3D の中へ移す（index.html の上の列は移す元）。
  - メモにある事: アプリのはまりどころ（読み込み中の札・`openSong`・曲を選ぶ窓・切る音の予約・画面の覚え）・4 つの音のそろえ方。
- 基準と派生 — 作業ファイルの `diff`＝基準。派生は「見る」で帯・3D・★に出し、見ている間は編集できない（`store.locked()`）。
  - 決まり: 履歴から戻す・案を選ぶは基準の難易度のノーツ系だけ入れ替える（`versions._put_base`）。基準を置き直したら作ったクリップの id を付け直す。
- `app/importer.py` — 新しい曲の取り込み（音を分ける → 曲の解析 → 元のプロジェクト → 基本設定 → 最初の譜面）。
- `app/expand.py` — 難易度の展開の窓（派生を作る・選んだ難易度だけ作り直す）。
  - 決まり: 展開は COMPOSE_EXTRA を通らない＝曲全体の設定の引数を足したら展開にも足す。
  - 決まり: 展開の画面の覚え（`PLAN`・`RES`）は曲と曲の設定ごと（`planKey`）。
- `app/versions.py` — 別の案と履歴（`<out>/.history/`・`<out>/.cand/`・作り直しの前後の控え）。
- `app/library.py`・`automap/library_setting.py` — 曲ごとの「量と難しさ」（振りにくさの段・量の目安）と compose の引数（`compose_extra` ほか）。
  - 決まり: 段の表（`TOUGH_GUIDE`）は説明だけ＝升を押せる物に見せない。
  - 決まり: 前の設定（曲ごとのライブラリの設定・年の項目・★の帯）は読む時に `library_setting.migrate_work` で読み替える・外す（作業ファイルと履歴の版の両方）。
- `app/rating.py` — 作った譜面の★と内訳。
  - 決まり: 内訳の項目名は `app/expand.PARTS` とそろえる。
- `app/bsexport.py` — Beat Saber へ書き出す窓（中身は NLM の書き出しの写し `automap/bs_export.py`＝違うのは ANP の印だけ）。
  - 決まり: ドライブ・フォルダがあるかは `app/drives.py` で確かめる（答えないドライブでプロセスが終われなくなる）。
  - 決まり: 難易度の .dat の必須の項目は書き出しの時に足す（.nlmf の土台に欠けた物がある）。
- `app/tail.py`＋`js/tail.js`・`js/tailcalc.js` — 曲の終わりを詰める窓（下の帯「全体」の左のボタン・NLM の写し）。
  - 決まり: 画面の時刻は元の音源の秒・区間は曲頭からの秒・4 つの音の volume は player.js の `volAt`、曲の終わりは `songEnd()` を通す。
- `app/replays.py` — 遊んだリプレイを BL のリプレイアプリで開く・左下の欄（`js/replaypane.js`）で再生位置をそろえる。
  - 決まり: `app/static/blreplay/`・`app/static/preview3d/` は写し＝手を入れない（blreplay の直しは `tools/blreplay_fetch.py` の PATCHES だけ）。
  - 決まり: リプレイの iframe は同じ番号で埋め込まない（別のオリジン `server.viewer_origin`・allow は `autoplay *`）・リプレイと 3D の JD はそろえない（利用者）。
- `app/workio.py` — 付けた指示の読み込みと全部外す。読むのは `<out>` の中の決まった場所だけ。

確かめの入口（`#…test`・URL に合言葉 `&k=` が要る）の一覧は開発メモの「app/ — 譜面づくりのアプリ」「アプリのはまりどころ」。

### 多言語
→ 詳しくは `docs/開発メモ/多言語.md`（仕組み・包み方の手引き・組ごとのファイルとキーの頭・共通の言葉・用語の表・確かめ方）

- `automap/i18n.py`・`app/langpack.py`・`js/i18n-boot.js`・`js/i18n.js`・`lang/` — 言語パック（アプリ仕様 27 節）。
  - 決まり: 字は `t`／`tf`・innerHTML は必ず `th`・サーバーは `T`（呼ぶ時に）・キーと既定の文は文字のまま・包んだら `tools/i18n/langcheck.py --write`→en.json→`--mark-checked`。
  - 決まり: 同梱の訳を利用者の置き場へ写さない・報告・作業ファイル・控えに訳した文を入れない・`lang/` を配布物と更新の差し替えから外さない。
  - 決まり: 別のプロセス（compose 等）を起こす所は `i18n.child_env` で言語を渡す（コマンドは AUTOMAP_LANG 無しなら設定で選んだ言語・自動は日本語）。
  - 決まり: 訳の PR の決まり（`CONTRIBUTING.md` の日本語と English・割合は `tools/i18n/packcheck.py` の `NEW_MIN`）を変えたら両方の節とテストも・パックを読む決まり（`i18n.parse`）を変えたら packcheck も・GitHub で訳の PR をマージした後は `git fetch github` → master に取り込んでから `make_public.py`。
  - 決まり: 訳の文・場所を PowerShell などの台本の文字列に入れる時は、その言語が引用符として読む字を全部重ねる（PowerShell は U+2018〜U+201B も `'`・`desktop.make_shortcut` の `q`）。

### 配布と道具
→ 詳しくは `docs/開発メモ/配布と道具.md`（確かめのセット・音を分ける部品・型のライブラリの道具・NLM を見えない状態で動かす・調べの道具）

- `tools/dist/checkset.py` — 確かめのセット（`dev`＝配布物のふりで起動・`release`＝リリースの前の通しの確かめ）。
  - 決まり: 配布物でだけ違う所（設定・作業の場所・同梱物・部品・更新）を直したら、テストに加えて `dev` か `release` で確かめる。
  - 決まり: 利用者が PC を使っている間は窓を出さない（`release --no-window-replay --quiet-apply`・`upgrade_check.py --quiet-apply`）。
  - 決まり: 公開の準備は部品と Python の版の見直しから始める（上げる物は利用者と決める・tools/dist/README.md「脆弱性の確かめ」）。
  - 決まり: 公開の前と、作業ファイル・設定・履歴の形を変えた時は、`tools/dist/upgrade_check.py --from <前に公開した版の zip>` で前の版のデータから続けられるかも見る。
- `tools/sep_install.py` — 音を分ける部品（Python＋PyTorch＋Demucs＋モデル）をインストールする道具。
  - 決まり: 標準ライブラリだけ・`tools/separate.py` と同じく MIT＝GPLv3 の automap と app を読み込まない。
  - 決まり: 版を上げる時は `lock --write` で一覧を作り直し、SIZES を測り直す。
  - 決まり: 画面に出る文はダウンロード・インストール・更新の言葉で（利用者）。
  - 決まり: 節「両アプリ共通の約束」は NLM の separator/sep_install.py と同じ字・一覧（FILES・WEIGHTS・MIN_VERSIONS ほか）は NLM と同じ日に同じ版へ（`NLM_ROOT=… pytest tests/test_sep_shared.py`）。
- `tools/library_build/` — 型のライブラリを作る道具（`fetch.py`・`build_db.py`・`update_rating.py` と、下の決まりの 3 つ）。
  - 決まり: 変えたら作り直す: 元の表・型の決め方・区間の点検の数え方は `make_dist.py`、手本の箱の表の作り方の版・配る形は `make_box_dist.py`。
  - 決まり: 配布用のライブラリに譜面に戻せる物（`swings`・型の出た場所）と曲名・作者・hash を入れない。
  - 決まり: ランク譜面だけにするのは `sources=['ranked']`（省略は手元の譜面と混ざる）・ランクかは版の hash で見る。
  - 決まり: Pool を使う台本は `if __name__ == '__main__'` で守る（Windows は子が読み直す）・`python -I` では台本のフォルダを `sys.path` に足す。
  - 決まり: 作者が断っている型の元は外す（`optout.py`・判断の記録は設定の `library_optout`＝開発の PC だけ・公開する物に名前と番号を書かない・表の info は指紋と数だけ）・公開の前は `optout_check.py` → 候補は利用者が決める（`checkset.py release` の関所が止める）。
  - メモにある事: 型のライブラリの作り方・自分で書き出した譜面の見分け（`build_db.own_reasons`・`library_own`）・つなぐ時の注意・ScoreSaber だけのランク譜面・型の元の作者の断り。
- `tools/nlm_project.py`・`tools/nlm_cdp.py` — NLM を見えない状態で動かす（`make`＝曲から .nlmf・`check`＝開けるか・譜面チェック）。
  - 決まり: NLM の `.venv-build` の Python に `NLM_ROOT` と `PYTHONDONTWRITEBYTECODE=1`（NLM のフォルダに何も書かない）。
  - 決まり: `make` を 3 つ並べない（失敗する曲が出る＝1 つずつやり直す）・NLM の版が上がって動かなければ `nlm_cdp.py` を NLM の `tools/cdp.py` から写し直す。
- 調べと比べの道具・ほかの道具 — `tools/library_stats.py`・`library_music.py`・`song_similarity.py`・`replay_check.py`・`tools/dist/demo_song.py`（デモ曲）・`tools/nlm_export_check.py`・
  `tools/library_build/common.py`・`map_tempo.py`・`blcheck.py`（BL の基準の判定を記録）＝中身は開発メモ。
  - 決まり: `blcheck.py` に譜面を落とす処理をつながない（利用者が結果を見てから決める）。

### 試作の教訓
→ 詳しくは `docs/開発メモ/試作の教訓.md`（試作 0〜4 で分かったこと・今の減点と型の使い方の理由）

- 減点だけで探すと、一番退屈な譜面が勝つ（だから目標の割合・テーマで変化を作る）。
- 型は「軽くする」（`theme.tf_ease`）を通して使い、上の段は盛り上げだけ。
- NLM の譜面チェックで出やすい形（手拍子形・hitboxPath・hitboxInline 等）は、流れの計算の減点で先に避ける。
- NLM の振りの続きの警告は「置いた時」だけの判定で、開いただけでは出ない（同じ決まりは `stats` の `nlm_swing`）。
- 区間の大きさは名前で決めない（ドラムと全体の大きさで測る）。

## テスト・実行

→ 詳しくは `docs/開発メモ/テストと環境.md`（環境と部品の版・並べて流す決まり・曲の解析の答え合わせの控え・カバレッジ）

- 環境 — Python 3.14 の `.venv`（python.exe を直に使う）・音源分離は別の `.venv-sep`（作り方は `tools/separate.py` の頭）・窓のアプリは .venv に pywebview。
  - 決まり: 曲の解析には NLM と同じ版の librosa・scikit-learn・numba・llvmlite を入れる（版で答えが変わり得る）。上げる時は NLM の `.venv-build` と見比べ、tools/dist/README.md「脆弱性の確かめ」。
  - 決まり: 解析の答えを NLM と比べる時は数として比べる（175 と 175.0 が混じる）。
- テスト — 既定で並べて流す（`pytest.ini` の `-n auto`・決まりは `tests/conftest.py`）。
  - 決まり: 1 本で流すのは `-n 0`・前回落ちた物だけは `--lf`・長いテストは分けられる所で分ける（parametrize）・時間に頼るテストは CPU が混んでも通る形で書く。
  - 決まり: ★の帯・NJS の式を確かめるテストは固定の物差し（`pytest.mark.usefixtures('pinned_scale')`）。
  - 決まり: conftest の `PYTHONIOENCODING=utf-8`・`AUTOMAP_LANG=ja` を外さない・働き手の BLAS・numba のスレッドは 1 本のまま（増やすと答えのビットが変わる）。
  - 決まり: 新しい git worktree では 7 つ落ちる（曲の解析の写しが CRLF・git の管理外の tests/data/bs_export/rich*.nlmf が無い）＝本体から写す。
  - メモにある事: 働き手の数・配り方・通ったテストの tmp_path を消す・GPU は効かない。
- 曲の解析の答え合わせ（`tests/test_song_analysis.py`）— 答えを変え得る物が前回と同じなら控えで済ませる。
  - 決まり: リリースの前は必ず計算する（`AUTOMAP_FULL_ANALYSIS=1`・`checkset.py release` は計算して NLM と同じでないと止まる）。
  - 決まり: 答えを変え得る物（解析が新しく読むファイル・部品）を足したら `memo_key` に足す。
- カバレッジ — 測る時だけ（pytest-cov・`.coveragerc`）。
  - 決まり: Numba の関数は追えない＝流れの計算は `NUMBA_DISABLE_JIT=1` で test_flow_nb.py・test_flow_same.py だけ別に測る・記録は `docs/カバレッジ.md` に節を足す。

### よく使うコマンド

- `py -3.14 -m venv .venv` → `.venv/Scripts/python.exe -m pip install numpy scipy soundfile pytest pytest-xdist psutil` — 環境（曲の解析の部品は NLM と同じ版で足す）。
- `.venv/Scripts/python.exe -m pytest -q` — テスト（`AUTOMAP_FULL_ANALYSIS=1` で曲の解析の答え合わせを計算）。
- `AUTOMAP_FULL_ANALYSIS=1 COVERAGE_FILE=<控え>/.coverage .venv/Scripts/python.exe -m pytest --cov --cov-report=html:<出す場所>` — カバレッジ。
- `.venv/Scripts/python.exe -m automap compose out/<曲>.intent-s1.nlmf --stems cache/<曲> --form --style [--intent <表>] [--out <結果>]` — 作り直し（結果のファイルを土台にするなら入力と `--out` に同じ物）。
- `.venv/Scripts/python.exe -m automap.analyze_song <音源>` — 曲の解析だけを流す。
- `NLM_ROOT=<NLM の場所> .venv/Scripts/python.exe tools/sync_nlm_analysis.py diff|update|check` — NLM の曲の解析と見比べる・写し直す。
- `.venv/Scripts/python.exe -m automap.rating <.nlmf>` — 作った譜面の★を測る。
- `app/start.bat` で起動（合言葉付きの URL が開く）・`app/stop.bat` か画面の「終わる」で止める。
- `.venv/Scripts/python.exe app/server.py --port 8766 --out <写し>/out [--cache <写し>/cache]` — 写しの場所で確かめる（設定の写しは `AUTOMAP_CONFIG`・合言葉は `AUTOMAP_TOKEN` で決めて渡せる）。
- `.venv/Scripts/python.exe -I tools/library_build/fetch.py all --skip-local` → `... build_db.py` → `... make_dist.py` — 型のライブラリを取る → 作る → 配布用。
- `PYTHONDONTWRITEBYTECODE=1 NLM_ROOT=<NLM> <NLM の .venv-build の python> tools/nlm_project.py check <.nlmf>` — NLM で開けるか・譜面チェック。
- `.venv/Scripts/python.exe tools/dist/checkset.py release --no-window-replay --quiet-apply` — リリースの前の通しの確かめ（窓を出さない）。
- `cache/`（分けた音・打点の候補・テーマ）と `out/` は git の管理外（曲・人の譜面から作った物）。テスト素材に他人の譜面・曲を入れてコミットしない（再配布になる）。

## 決めたこと・決めていないこと

- ライセンスは GPLv3（2026-10-25 利用者。NLM の 3D・曲の解析を写すため。BeatLeader の解析・bsmap から持ってくる分は MIT・Demucs は MIT）。
  `tools/separate.py` と音を分けるパックを入れる道具だけ MIT（PyTorch の NVIDIA・Intel の部品と組み合わせるため・本体の GPLv3 のコードを読み込ませない）。
- 開発の履歴は NAS（remote `origin`）・公開版は GitHub（remote `github`・`tools/dist/make_public.py` が `public` ブランチに版ごとの 1 コミット・手順は tools/dist/README.md）。
  GitHub への push・リリースの作成は利用者の指示がある時だけ。
- 決めていないこと: 利用者の決めごと（docs/方針.md の「9. 決めてほしいこと」）。
