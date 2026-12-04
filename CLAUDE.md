# nlm-automap — 開発メモ

**名前は Auto Note Plotter（略して ANP）**（2026-11-03 利用者・docs/アプリ仕様.md 21 節）。nlm-automap は開発のリポジトリ名。
**リリースの準備**（Windows の配布物・準備と設定・Beat Saber への書き出し・更新・脆弱性の確かめ）は docs/アプリ仕様.md の 21〜23 節（23 節＝決めたことと残り）。
使う人向けの説明は docs/tutorial.md（画像は docs/images/tutorial/・撮り直しの台本は CLAUDE.local.md）。リリースノートは docs/リリースノート.md（版ごとに頭へ足す・短い変更点は automap/version.py の CHANGES＝更新の窓に出る）。
Beat Saber の譜面を、**AI（学習済みのモデル）に頼らず規則と計算で**作る試み。作った譜面は NLM（Non-Linear Mapper Oz-Co2版、
https://github.com/Oz-Co-two/nlm-oz-co2 ）のプロジェクトファイル（.nlmf）として出し、利用者が NLM で見て・遊んで・手直しする。
**NLM とは別の「譜面づくりのアプリ」にする**（2026-10-25 に利用者と決めた。2026-10-20 の「NLM から取り込むプラグイン」を置き換え）:
アプリで方針（意思入れ）を決めて作り直す → NLM 用の .nlmf を出す → NLM で微調整・ライティング、を何度でも行き来する。仕様は **`docs/アプリ仕様.md`**。
検討の中身・手元の譜面の統計・決めていないことは **`docs/方針.md`**（まずそれを読む）。
型のライブラリを難しさ（★の帯）で分けて広げる計画は **`docs/ライブラリ仕様.md`**（ライブラリ作りは別のチャットで行う・2026-10-26）。

このファイルには、コードを読むだけでは分からない方針・判断の理由・はまりどころだけを書く。
**公開する可能性があるので、PC内のパス・NASの場所など環境固有の情報は書かない**（それは `CLAUDE.local.md`＝git の管理外へ）。

## 方針（一番大事）

- **人が方針を決め、計算が埋める。** 何に合わせて・どんな振りにしたいかは人のパラメータ（`flow.Style`）。計算はそれを守る置き方を探す。
- 打ち込みの規則・点数は計算で決める（学習済みのモデルは使わない）。例外は「歌・ドラム等の音を分ける音源分離」（Demucs）だけで、
  2026-10-20 に利用者が了承した。分離で出てくるのは音だけで、どこに打つか・どう置くかは規則と計算。
- **区間ごとにテーマの動きを1つ決め、フレーズごとに展開する**（試作1・利用者の案）。1個ずつ減点で選ぶだけだと「AI が適当に打った」譜面になった（試作0）。
  テーマは手元の譜面から抜き出してよい（利用者）。
- 今は**試行錯誤の段階**: 見た目は作り込まない。役に立たない案は遠慮なく捨てる。確かめ方は「NLM で開いて見る＋遊ぶ」と、比べの表（`<出力>.report.md`）。
- 元の .nlmf は書き換えない（出力は別のファイル）。
- **利用者は結果のファイル（`out/…`）を開いて、そこで設定（無音追加・NJS 等）やマーカー（★・静・ドラム）を直す**（2026-10-20）。作り直す時は
  結果のファイルがあれば常にそれを土台にして設定を引き継ぎ（元のファイルを直した時だけ `--fresh`）、NLM で直されていたら上書きの前に `out/old/` へ
  控えを取る（`__main__._open_project`）。これが無かった時、利用者が結果のファイルで無音追加を直して保存した後に作り直して、直した物を消してしまった。
  「人が直した直後の1回だけ結果を土台にする」作りも、次の作り直しで★のマーカーが消えるので不可。作った難易度の譜面を NLM で手で直した分は、
  クリップごとに残す（下の「NLM とのやり取りの決まり」・2026-10-25）。
- 結果のファイルのノーツが、利用者が触っていないのに変わっていたことがある（何かの拍子の操作）。人の直しをお手本にする前に本人に確かめる。
- 利用者は結果のファイルにカバー画像・書き出し先（`graph.out`）・難易度を入れて Beat Saber で遊ぶ。作り直しで作った難易度のノーツ以外を消さないこと
  （結果のファイルを土台にするのはそのため）。気に入った版は `out/<曲>.試作3-完成.nlmf` のように別の名前で写して残す（作り直しで上書きしない）。
- マーカーの名前の ★・静・ドラム・歌は書き込みで、区間を切らない（`rhythm.parse_marker`）。「★サビ」は区間「サビ」＋★。
  「※」で始まる名前は人のコメント（区間を切らず、compose の報告に一覧を出す）＝流れの気になる所を書いてもらう口。
  「ここから」＝その拍より前は結果のファイルのまま残し（手で直した物・ボム・アーク・標準外の項目も）、後ろだけ作り直す（`nlmf.items_before`・
  `flow.init_from` で残した所の最後の振りを引き継ぐ）。結果のファイルを土台にした時だけ効く（`--fresh` の時は無視）。

## 構成

- 使わなくなった物と戻し方は **`docs/除いた物.md`**（2026-11-09・試作0〜4 の作り方・前のページと道具・研究の台本・「今の型」・2026-11-18 の緩急・タグ `before-cleanup-20261109`）。
- `automap/nlmf.py` — .nlmf の読み書き（クリップのノーツを読む・難易度のノーツ系を消す・一番上のノーツのレーンに入れる（空でなければ1本足す）・テンポ）。
- `automap/audio.py` — 分けた音から打点の候補（ドラムの帯ごとの立ち上がり・歌の音符の表＝YIN の高さ＋立ち上がり・ベースの立ち上がり）。秒→拍・目盛りへの寄せ。
  `scipy.signal` は使う関数の中で読む（作り直しは控えの打点を読み通らない＝読み込みの 0.7 秒・重い部品を頭で読まない決まり）。
  compose の打点の候補・曲の中身を作る所は `audio.kept()` の中＝同じ分けた音を読み直さない（11 回 → 4 回・2026-11-11）。
- `automap/sfread.py` — 元の音源を soundfile で読む（終わりだけが壊れた音源も・2026-11-11）: 最後のフレームが切れたまま ID3v1 のタグが続く
  MP3（iTunes で作った物）は libsndfile が「Unspecified internal error」で全体を読まない（ブラウザ・ffmpeg は鳴らす）→ 1 フレームずつ読み直し、
  読めなくなったのが終わり近く（見出しの長さの残り `TAIL_SEC` 3 秒未満）ならそこまで（ffmpeg と同じ音・位置で最後の 1 フレーム分短い）・途中が
  壊れた物はエラーのまま。使う所は書き出し（`bs_export.audio_frames`＝song.egg）・音量（`loudness.measure_file`）・ffmpeg の無い PC の曲の解析
  （`analyze_song._tail_load`＝librosa.load と同じ手順・ffmpeg があれば今まで通り ffmpeg）。分ける段は `tools/separate.py` の `read_audio`
  （同じ決まりの写し＝MIT で本体を読み込めない・torch は main の中で読む＝テストが読める）。**元の音源を soundfile で読む所を足したらこれを通す**。
- `automap/rhythm.py` — どこに打つか（曲の流れの表のまとまりごとの密度の段階・両手同時＝`form.plan`）。打点の候補は分けた音のフォルダの
  `onsets.json` に保存して使い回す。
- `automap/theme.py` — テーマの型（Theme）・型の選び方・変え方（そのまま・入れ替え・抑える。どれも軽くする `tf_ease` を通す）。
  型の選び方（`fit`）は渡す形（`tf_ease` の後）の外側の列と「両手を同時に外へ」の見込み（`spread`）が狙いより多い分を減点（docs/方針.md 6.21）。
- `automap/flow.py` — 流れと配置（手・マス・向き）。ビームサーチで減点の合計が一番小さい並びを探す。テーマがあれば狙いからのずれも減点。
  **両手の広がり**（2026-11-03・docs/方針.md 6.21）: 目標の割合に手から見た列（`hcol`・手ごとに別々に追う＝まとめると後から外へ出る手だけが
  内に引っ込んだ）と両手を同時に外へ（`wide`・置くたびにもう片方の手の直前の振り 1 秒以内と組）。重みは `w_target` の hcol・wide（既定 0＝前と
  同じ答え・試作5 は `style.W_TARGET` の 4・8）。意思入れの「横の広がり +1」の打点は効かせない。標準はランク譜面のふつう（両手を同時に外へ
  14〜20%＝密度で・3列に収まる 8 割）で、利用者が「左右に大きくばらける」と言った前の作りは 27〜39%（ランク譜面の上から 2〜16%）だった。
  **手から見たマス**（`cell`・12 個・2026-11-03・6.22・試し）: どの曲も 31 と 20 の2マスに 6〜7 割集まり曲どうしが似た（3振りの並びの重なり 43%・
  ランク譜面の同じ作者の違う曲 20%）→ ランク譜面のマスの割合へ寄せる（`w_target` の cell 12）。全部の曲を同じ目標に寄せると曲どうしのマスの
  使い方が 96% 同じになったので、目標は曲ごとに散らす（`style.habit_cells`）。
  **片手だけの速い続き・向きの曲がり・大きな移動は右手に**（`w_left_fast`・`w_hand_tech`＝角度と移動の減点を左 1.3・右 0.7 倍・compose は
  `__main__.LEFT_FAST_W` 1.0・`HAND_TECH_K` 0.3・右利きが基本・右手の振りが 52〜55% に・6.25）。前の譜面に寄せる作り直しでは変わらない。
  **ビームサーチの本体は `automap/flow_nb.py`（Numba・2026-11-10・下の行）**。速くする直しは**答えを1ビットも変えない**こと（足し算の値と順を
  変えない・docs/アプリ仕様.md 19 節）。`generate` は直前と同じ入力なら
  覚えた答えの写しを返す（`_LAST`・指紋は Event と Style の型の項目と init の pickle）＝**generate が読む物を Event・Style の項目の外（後から足した
  印・モジュールの外の値）に増やしたら指紋に入れる**（入れないと前の答えが返る）。同じ入力を続けて計算させる確かめは `flow.forget()`。
  `tests/test_flow_same.py` が前の答えの控え（tests/data/flow_same.json）と比べる（RICH＝今の作り直しの道・絞り込みが外れる所を数える）。
  答えをわざと変える直しの時だけ `--write`・ケースを足した時は `--add`（前の控えを変えずに終わりに足す）。
  **先読み（`flow_nb._look_tables`）は振りの順のやり直し（その手の前の振りから `reset_gap` 秒以上なら同じ向きを続けてよい・`w_reset`）を見込む**
  （2026-11-10・状態に「最後の片手の打点が同じ手で続いた数」＝もう片方の手が空いた長さ）。前は見込まず、前の譜面が先でやり直していると、
  手前の休みで片方の手の振りの順をやり直して間の 100 拍を全部逆の向きにした（点数も 3 割高い答え）。手が空いたかを数えない甘い見込みは
  NLM の振りの警告が倍になった。compose のやり直しの減点は `__main__.W_RESET` 60（派生の derive.W_RESET と同じ・NLM はやり直しを間の長さに
  よらず警告にする・3 のままだと 11 曲の警告が 11 → 24・30 で 13・60 で 11＝直す前と同じ）。
- `automap/flow_nb.py` — 流れの計算の本体（ビームサーチ・先読みの表・直近の割合の更新）の Numba 版（2026-11-10・利用者「やるなら全部」・
  docs/アプリ仕様.md 19 節）。前の Python 版は除いた＝**減点の決まりを足す・変える時はここを直す**（打点の印・方針の数は flow.py の Event・Style に足し、
  `_events`・`_style_array` で配列に詰める）。全部の候補を数える（絞り込まない）。**答えを変えないための決まり**: fastmath を使わない・足す順を
  変えない・hypot・atan2 を使う物は Python で表にして渡す（`_tables`・`_pair_flags`・`_HYP`）・**べき乗の底を定数にしない**（`_tf`＝定数の 4 だと
  LLVM が exp2 に書き換えて最後の桁がずれた）・符号なしの整数と整数を混ぜない（Numba は float にする）。同じキーの候補は点数の小さい方・
  同点は先に数えた方・並べ替えは安定（同点は先にキーを入れた順）。コンパイル済みの控えは `automap/__pycache__`（中身の sha256 で古さを見る・
  直した後の最初の 1 回は 20 秒ほどコンパイル）。作り直しのプロセスは `NUMBA_CPU_NAME=generic`（`__main__.py` の頭・配布物の控えをどの PC でも
  読む）・配布物は `build_embed.py` の `warm_flow` が控えを作り、`checkset.py release` がコンパイルしなかったかを見る。確かめは
  tests/test_flow_same.py（答え）・tests/test_flow_nb.py（べき乗・揺らぎ・表・generic）。
- `automap/window.py` — 選んだ区間だけ作り直す時（compose `--only`）の流れの計算を区間の前後だけで（2026-11-09・案 B1・docs/アプリ仕様.md 9 節・
  7〜36 秒 → 3〜10 秒・案 A と合わせて 2.4〜5.7 秒）。窓＝区間の前後 `MARGIN`（16 拍・8 拍以下だとつなぎ目の振りの警告が増えた）。後ろから前を見る印
  （続けて左右反転・短い往復・受け渡しの反転・前のセットを片手に）の相手が窓の前にあればそこまで前へ・残したノーツでない打点は全部窓へ。窓の頭は
  前の残したノーツから `flow.init_from`・窓の中の区間の前後の残したノーツは決めたノーツのまま・窓の外の答えは残したノーツそのもの（曲の全部の答えの
  形は前と同じ＝同じ振り・決め・報告がそのまま読む）。**compose の流れの計算の呼び出しは全部 `flow_gen` を通す**（足す時も通す）。`--only` 無しでは
  使わない（答えは 1 ビットも変えない）。区間の中は全部で計算した時と 34〜100% 同じ（別の案の 1 つ・利用者が了承）。比べ・測りは環境変数
  `AUTOMAP_ONLY_FULL=1`（前の作り）。**flow に後ろから前を見る印を足したら `window._refs` にも足す**。
- `automap/song_analysis/` — NLM の曲の解析（テンポ・無音追加・構成）の**手を加えない写し**（写した元のコミットと指紋は `SOURCE.md`・GPLv3）。
  直したい時は NLM 側を直して写し直す（`tools/sync_nlm_analysis.py diff|update|check`）。`.gitattributes` で行の終わりを変えない（変えると指紋がずれる）。
- `automap/analyze_song.py` — 写した解析を NLM の画面と同じ手順・同じ目盛り（`anaAtGrid`）・同じ整え方で呼ぶ包み（`analysis()` は .nlmf の
  `analysis` と同じ形・`python -m automap.analyze_song <音源>`）。NLM で作った元のプロジェクト 7 曲で、テンポ・区間・細かい区切り・サビの候補が全部一致。
  `analysis` は HPSS を `song_analysis.hpss` で 1 回だけ分けてテンポ（`hp[1]`）と構成（`hp[0]`）へ渡す（NLM の service と同じ・2026-11-11 の
  NLM 94dcf8e から）。写しの道具は NLM の作業中のファイルの CRLF を LF にそろえて写す（NLM は autocrlf＝指紋は NLM の git の中の中身）。
- `automap/music.py` — 曲の中身（試し）: 小節の頭・小節ごとのくり返しの記号（伴奏の和音・歌の音名・ドラムの型）・調のずれ（転調）。
  曲に合わせた展開（テーマをくり返しの記号に結びつける）の下ごしらえ。分けた音のフォルダの `music.json` に保存して使い回す。
- `automap/form.py` — 曲の流れの表（試作4）: 小節をまとまりに分け、くり返しの記号・盛り上がりの段階・歌の有無・途切れ・転調を付ける。
  譜面づくりへの渡し方（区間・密度と両手・テーマの性格・型のたどり直し・途切れ）も。`compose --form` で使う。
- `automap/style.py` — 曲の個性（試作5）: 曲全体の特徴（テンポ・歌の裏拍・音の長さ・跳び・ドラムの細かさと裏拍）→ 手元の 143 曲の中の位置 →
  型の狙いの傾き（外側の列・斜め・上の段・動き）・流れの計算の目標の割合・性格ごとに主・副2つのテーマ（`style.pick`）。
  列の目標はランク譜面の 1秒の振りの数ごとの中央値（`rank_spread`）＋曲の個性 ±3%（前は外側 48%±15% で、外へ広げすぎた・6.21）。
  マスの目標（`rank_cells`）は列ごとの合計を hcol にそろえ、列の中の段の割合を曲ごとの癖で散らす（`habit_cells`・`HABIT_K`）。癖とテーマを選ぶ
  揺らぎの種は曲の名前と種（`habit_seed`・`__main__` が分けた音のフォルダ名で渡す＝難易度を展開しても同じ癖）。前はどの曲も種 1 の同じ揺らぎだった。
- `automap/groove.py` — リズムの型（compose は既定で入る・`--no-groove`・docs/方針.md 6.30・6.31）: 自動の打点（choose_hits の後・途切れの前）を
  4 拍の小節ごとに、同じ音楽の小節（伴奏と歌のくり返しの記号）は同じリズム（組の打点の数の中央値だけ多く打つ位置から＝密度を変えない）・
  似たリズム（違い 0.45 以下）は型に寄せる・両手と強さは型の位置ごとにそろえる（展開で同じように間引く）。人の譜面はリズムの型を使い回す
  （同じリズムの 4 拍がほかにもある 83%）が、細かい立ち上がりから拾うと 5〜40% だった。
- `automap/repeat.py` — 同じ音楽の区間は譜面ごとくり返す（同じ振りの自動版・`--no-auto-repeat`）: 伴奏の記号が 2 小節以上同じ並びで歌も 7 割
  同じ所を、意思入れの同じ振りと同じ印（hit.motif・番号 100000〜・'auto'）で写す。左右反転の回（motif['mirror']・手本は反転しない）はグループごとに交互
  （`_fix_motifs` が手を入れ替えて反転）。利用者の意思入れの区間とは重ねない・写す側には受け渡しを計画しない（ev.no_ho）。派生では基準の
  組をそろえ直す（下の derive.py・2026-11-11）。報告の行は画面の帯も読む（`parse_groups`＝回ごとの種類まで・`app/repeats.py`）。
  前の譜面に寄せる作り直し（--prev-intent）では**前の版の組を報告の「同じ音楽の区間」の行から引き継ぐ**（`parse_line`・`carry`・
  `__main__._prev_groups`＝曲の全部で組み直さない・区間の指示を 1 つ足すと前は外の 7〜8 割が変わった）。指示が変わった小節にかかる組は分け、
  分けた写す側は自由に作らない（前の譜面に弱く寄せる・利用者「休みは特徴的なところや意図的なところに入れたいので、ミラー側へコピーする
  必要はない」）。**指示を外した所では分かれた組を元の形に戻す**（`regrow`・利用者「分かれた組だけ元の形に戻す」＝まっさらに作った組の形まで
  まとめる・完全に消えた組は戻さない・2026-11-10）。報告に「前の版のくり返しの組を引き継いだ」の行（組から外した小節・元の形に戻した小節）。
  **報告の行の形（`report_line`）は作る側も読む**（変えたら `parse_line` とテストを直す）。
- `automap/loops.py` — 短い往復（`--no-loops`・docs/方針.md 6.32）: 曲の一部（片手の打点の 32%）に往復の区間（1〜2 小節）の印（`Event.loop`）を付け、流れの計算が同じ手の 2 つ前の振りの置き方に寄せる（A B A B）。
  前の譜面に寄せる時は、寄せない作りと同じ印の状態の写し（`__main__._fresh_like`＝寄せた決めを外し、受け渡しは新しく計画）で往復の区間を選ぶ
  （前は寄せた決めと受け渡しの carry で区間が 0 になった・2026-11-09）。往復の区間は前の版の報告の「短い往復」の行から引き継ぐ（`parse_line`・
  `plan` の keep＝指示が変わった所にかからない区間はそのまま・新しく選ぶのは変わった所の小節だけ）。
- `automap/echo.py` — 続けて左右反転（`--no-echo`・docs/方針.md 6.33）: リズムが続けてくり返す所を、2 拍・1・2・4 小節の短い方から「セット」に
  （`_chains`）し、打点の段（意思入れの後・自動の同じ振りの前）で続きのどのセットも型の写しにそろえ（`unify`・片手の打点は偶数に＝奇数だと手を
  入れ替えた反転はどう割り振っても置けない）、2 つ目からのセットに印（`Event.echo`＝セットの長さ）＝流れの計算が 1 セット前の手を入れ替えた
  左右反転に寄せる（右 → 左 → 右…）。反転の後ろのセットでは短い往復の狙いは使わない（前のセットが往復なら反転した往復になる）。
  2 拍・1 小節のセットは前のセットを片手に（`Event.erun`・手は流れの計算が候補ごとに選ぶ・両手同時が奇数のセットは不可）＝左右交互の
  セットの反転は L R L R＝ふつうの交互にしか見えない。続きは同じ音楽の区間の手本の境目・写す側にかけない（`_span_ok`）。報告に場所の表。
  前の譜面に寄せる作り直し（--prev-intent）では、寄せた打点（Event.anchored）にも反転の印を付ける（`plan` の anchored_free・派生は今まで通り）。
  前は印を付けず、指示を変えない作り直しのたびに反転の印が全部外れていた（こだまの写しで 205 → 0・2026-11-09）。
  続きも前の版の報告の表から引き継ぐ（`parse_table`・`unify` の keep＝指示が変わった所にかからない続きはそのまま）・指示を外した所では
  元の続きに戻す（`unify` の grow・repeat.py と同じ）。
- `automap/handoff.py` — 左右の受け渡し（compose は既定で入る・`--no-handoff`・docs/方針.md 6.28・6.29）: 片手の打点が 2 つずつ同じ間合いで並ぶ所を、
  手が 2 振りずつ交代する形に（`Event.want`）。半分は左右反転（`Event.hoflex`＝始まりと先の手は流れの計算が候補ごとに道をさかのぼって決める・
  両手の振りの向きがそろう所から始めないと反転を置けない）。前の譜面に寄せる作り直しでは、前の同じ手の続きと反転を残す（`carry`）。
  受け渡しの無い打点の答えは前と 1 ビットも変わらない（`flow.generate` の want・flex は印のある打点だけ）。
- `automap/intent.py` — 意思入れ（docs/意思入れ.md 10 節）: 利用者がページで作った `<曲>.intent.json` の区間の指示・量のラインで、自動の打点を
  選び直す・足す・両手にする・消す（全体の量のラインだけは compose が自動のくり返しの後に `apply_line` で効かせる＝くり返しの回は同じ位置で足し抜き・
  前は続けて左右反転と自動の同じ振りが写し直して減らした分が戻った・docs/方針.md 6.33）。振りの速さの上限・同じ振り・置き方の6つ（`mods`→`flow._mods_cost`）・型の変わり方（`variety`→
  `__main__._bar_theme`）は打点の印で流れの計算へ。自動の休みも効く。「そのまま残す」も効く（2026-10-26 から・区間の作ったクリップを「固定」と同じに残す＝intent.NOT_YET は空）。
  「案 k」（`set.variant`・アプリの別の案の「これにする」が付ける）＝区間の小節のテーマを案 k に（打点は変えない・`variant_spec`）。
  「珍しい型まで」（`rare`）・「決め」（`kime`）は `intent.theme_ranges`／`kime_ranges` → `__main__._apply_variants`（小節ごと・案と別々）／
  `kime.choose(want, avoid)`。同じ振りの形の型も、形の設定（`intent.form_specs`）の案 k・珍しい型まで・★の帯で選び直す（`__main__._form_pick`・
  B に設定が無ければ A の型の左右入れ替え）。形の設定を変えたらグループの全部の回を小節まで自由に（狭めると手本の写しが崩れた）。
  ★の帯（`band`）も同じ道（`library_use.export_band`・帯の段は `rating_scale.BANDS`＝画面は `/api/library/bands` から）。
- `automap/lottery.py` — くじで型を選ぶ（2026-11-16・**2026-11-17 にアプリはくじへ一本化**＝利用者「前の選び方をやめる」・docs/ライブラリ仕様.md 6.13）:
  種は元の音源の中身・くじは場所ごと（1 本の乱数の列にしない）・盛り上がりの段階で使える珍しさの段・当たり（曲に合う上位）と外れ（`--wild`・主テーマは
  引かない）。決めは `kime._pick_lot`。型のデータベースの珍しさの段は `library_db.RARITY`（型ごとの rarity）。compose の既定は今も `--pick fit`
  （前の選び方＝合い方の点・比べとテストのため残す）＝**アプリは `app/library.pick_extra` で必ず `--pick lottery`**（設定に `type_pick: "fit"` と手で
  書いた時だけ前の選び方・画面には出さない）・外れは設定の `type_wild`（既定 0.1・ライブラリの窓は外れの割合だけ）。使える段は曲のライブラリの設定の
  段（`library_use.level_of`）。**くじが届く所**: 基準の作り直し・別の案・取り込みの最初の譜面（importer）・**派生（展開＝expand.py も pick_extra を
  足す）**。区間・形・別の案の「ごく珍しい型まで」は `lottery.pick(flat=True)`（盛り上がりで段を下げずにどの所もごく珍しいまで・既定と別の順で引く
  ＝step に 'rare'）・「★の帯」はその帯の型からくじ。**派生の決めはくじの時だけ入れる**（2026-11-17 案 A・前は入れず、基準の決めが派生に同じ置き方で
  残ったのは 15〜38%・派生の報告に決めの表）。窓の「テーマに使える型」と作り直しを止める判定（`library_use.export(pick='lottery')`・MIN_THEMES）は
  くじの候補（選んだ段までの 2 曲以上の型＝`lottery.level_counts`）で数える。前の選び方の 5 段は「やや珍しい・珍しい」だけ下限が決め打ち
  （theme.RARITY_MIN）で段の順に増えないことがある＝前の選び方では使わない。
  **型が足りない時は作る前に了承を取る**（2026-11-17 利用者「警告を出して了承を取った上で動かす」）: `app/library._judge`（/api/library/count の
  `warns`・`block`・`ack`）＝使える型が 8 未満は作れない・選んだ段（やや珍しい・珍しい）に型が無い・静かな所の型がくじの箱（BOX）より少ない・
  60 未満。画面は `library.ensureOk`（作り直す・区間だけ・別の案・展開の行ごと・取り込みの基本設定）→ 窓「このまま作る／ライブラリの設定を見直す／
  やめる」。了承は曲と scope（展開の派生の名前）と ack（数えた絞り込みの指紋）ごとに画面の覚え `automap-liback`＝同じ設定の間は聞かない。
  作る入口を足したら ensureOk を通す。確かめは作業ファイルの型の範囲を狭くした写しで `#asktest`（窓の document.title は `lwtest` の時）。
- `automap/stats.py` — 打ち方の数字（段・列・向き・角度・交互・NLM の振りの警告と同じ決まり…）。人の譜面と作った譜面の比べに使う。
  両手の広がり（`wide`・`in3`・`hcol`・`sps`＝`spread`。振りは 1/8 拍でまとめる＝型のライブラリの swings と同じ）は `tools/library_spread.py`
  （ランク譜面の難易度・★・密度ごとの表と、作った譜面がランク譜面の上から何%か）と同じ物差し。
  曲どうしの似方（3振りの並び・置き方の重なり・曲の中の変化・マスの偏り `top2`・往復 `aba`）は `tools/song_similarity.py`（`--ref` でランク譜面の
  違う作者・同じ作者の基準・6.22）。
- `automap/config.py` — 設定の置き場所と読み書き（環境変数 AUTOMAP_CONFIG → 開発の PC は app/config.local.json → 配布物は
  `<LOCALAPPDATA>/AutoNotePlotter/config.json`）・作業の場所（work_dir＝out/・cache/ の親・無ければリポジトリの out/・cache/）。各モジュールの
  `CONFIG` は読み込んだ時の `config.path()`（テストはそれを差し替える）。設定を書くのは `config.update`（ほかの項目・字下げ・CRLF はそのまま）。
- `tools/dist/checkset.py` — 確かめのセット（docs/アプリ仕様.md 23 節）: `dev`＝配布物のふりでアプリを起動（環境変数 `AUTOMAP_AS_DIST`＝
  `config.as_dist`・同梱物と作業の場所が決まる前の out/・cache/ は `config.app_root()` から＝開発の PC の config.local.json・
  .venv-sep・開発用のデータベース・リポジトリの out/ を見ない・更新はしない＝`config.packaged` だけ）・`release`＝リリースの前の通しの確かめ
  （1 コマンド・`run/report.md`）。**配布物でだけ違う所（設定・作業の場所・同梱物・部品・更新）を直したら、テストに加えて `dev` か `release` で確かめる**。
  `release` は窓のアプリ（起動用の exe → WebView2）も起こし、CDP でつないで左下の欄のリプレイを確かめる（`window_replay`・書き出したデモ曲の合成リプレイ・#rstest=real・本物のマウスの ▶ で WebAudio が running・2026-11-15・画面に窓が出る・`--no-window-replay` で飛ばす）。
  同梱物・開発の場所を読む所を足す時は `config.app_root()`／`distributed()` を通す（`ROOT` で直に読むとふりをすり抜ける）。
  **公開の前は `tools/dist/upgrade_check.py --from <前に公開した版の zip>` も**（2026-11-21・release の更新の段は同じ中身の次の番号への更新だけ＝
  前の版の更新の仕組みと前の版で作った作業ファイル・履歴・展開の設定を今の版が読めるかはこれで見る・tools/dist/README.md）。
  作業ファイル・設定・履歴の形を変えたら、これで前の版のデータから続けられるかを見る。
- `app/static/js/i18n.js` — 表示の言語（日本語・简体中文・繁體中文・English・画面の下の 🌐・設定の `ui_prefs` の `automap-lang`）。
  コードの字は日本語のまま、画面に出た字（字の節・title・placeholder・canvas の fillText・alert/confirm）を辞書で訳す（そのまま→
  `{0}` の型→行ごと→知っている切れ端）。辞書の元は `tools/i18n/messages.json`（ja・en・zh-Hans・繁體は OpenCC の s2twp で作る）→
  `python tools/i18n/build.py` が `app/static/i18n/<言語>.json` を書く。**画面の字を足したら `tools/i18n/missing.py` で訳の無い字を見て
  messages.json に足す**。曲名など訳さない所は `translate="no"`（songpick.js）。NLM で打つ「固定」等の名前は訳さずそのまま。
  **多言語版の README**（2026-12-05）: `README.md`＝英語（GitHub の既定）・`README.ja.md`＝原作の README.md の日本語・`README.zh-Hant.md`・
  `README.zh-Hans.md`。原作を取り込んで README.md がぶつかったら、原作の変更を README.ja.md に入れ、ほかの 3 つにも同じ所を訳して足す。
- `app/setup.py`＋`static/js/setup.js` — 準備と設定（初回の設定画面・起動のたびに作業の場所・音を分ける部品・型のライブラリが揃って
  いるかを確かめ、足りなければ窓＝続きから入れ直す・docs/アプリ仕様.md 21 節）。取り込みの音源分離の Python は `setup.sep_runner`
  （入れたパック＝tools/sep_install.py・開発の PC は .venv-sep）。確かめは `#sutest`（=first・=resume・=running・=ok・=dev）。
  部品の版の 2 段: 設定の `update_ng`（更新の確かめが控えた NG）を check に渡す＝おすすめ（止めない・上の列に小さな印）／必須／アプリの更新（`#sutest=rec|must|appng|planng`）。
- `tools/sep_install.py` — 音を分ける部品（パック専用の Python＋PyTorch＋Demucs＋学習済みモデル htdemucs_ft）をインストールする道具（**MIT**・
  標準ライブラリだけ・automap と app を読み込まない）。取る物は道具の中の一覧（URL・大きさ・sha256）に固定・続きから取れる（Range）・pip は
  取った wheel だけから入れる（ネット・証明書・pip.ini に頼らない）・証明書は Windows の置き場（ssl.create_default_context）。種類は cu128・
  cu126・cpu（`detect_gpu` が NVML／nvidia-smi で決める）。版を上げる時は `lock --write` で一覧を作り直し SIZES を測り直す。画面に出る文は
  ダウンロード・インストール・更新の言葉で（2026-11-03 利用者）。
  一覧＝動作を確かめた組（おすすめ）。違う版でも `MIN_VERSIONS`（文字で書く＝前の版のままで動く部品だけ据え置く）以上で NG でなければ check の stage は recommended（ok のまま）・install は違う部品だけ取り直す（tools/dist/README.md）。
- `app/bsexport.py`＋`static/js/bsexport.js` — Beat Saber へ直接書き出す窓（曲の情報・書き出し先・プレイリスト・docs/アプリ仕様.md 22 節）。
  中身は `automap/bs_export.py`（NLM の書き出しの写し。写しと違うのは Info.dat の ANP の印＝`_customData._editors` の `Auto Note Plotter`
  だけ・型のライブラリが自分の書き出しを見分ける・NLM の書き出しとの答え合わせは印なし＝`build(mark=False)`）・曲の音量を自動でそろえる測り方は `automap/loudness.py`（NLM の loudness.js の写し）・プレイリストは `automap/playlist.py`（.bplist・customData.anpFolder で書き出し直しを
  置き換える）。確かめは `#bxtest`（=ok・=missing・=unsupported・=done）。
  **難易度の .dat は .nlmf に保存した土台（base）が元＝必須の項目は書き出しの時に足す**（2026-11-15・NLM d8e2349 の写し・`with_light_translation`）:
  v3.2.0 の `lightTranslationEventBoxGroups` が前の NLM の雛形（EMPTY_V3・`new_project._empty_diff`）に無く、BeatSaver が「Must be present」で
  受け付けなかった（ゲームは読める）。雛形を直すだけでは今ある .nlmf は欠けたまま。BeatSaver は上げた Info.dat を書き直す（`151`→`151.0`）＝
  上げた zip と BeatSaver の版の hash はずれる。
  書き出しの後始末が書き出した譜面を hash ごとに控える（`replays.keep_export`→`<out>/.export/maps/<hash>/`・音は `<out>/.export/eggs/<sha1>.egg`
  ＝下のリプレイが遊んだ時の譜面で開くため）。
- `app/replays.py`＋`static/js/replays.js` — 遊んだリプレイ（BeatLeader の .bsor）を **BL のリプレイアプリそのもの**（`app/static/blreplay/`＝
  BeatSaber-Web-Replays・MIT の組み立て済みの物の写し・**手を入れない**＝直しは `tools/blreplay_fetch.py` の PATCHES だけ・写し直しも同じ道具）で
  開く（2026-11-12 利用者「BL のリプレイアプリを使いたい」・docs/アプリ仕様.md 26 節）。BeatSaver に無い譜面は `?mapLink=` で遊んだ時の譜面の zip を
  渡す（書き出しの控え → 今の書き出し先のフォルダ（hash が同じ）→ リプレイの記録のノーツから組み立て）。.bsor を読むのは `automap/bsor.py`
  （標準ライブラリだけ・一覧はフレームを読み飛ばす）。置き場は設定の `bl_replays`・無ければ書き出し先の候補から BSManager の BSInstances／ゲームの UserData。
  窓は「この曲」と「全部の履歴」（2026-11-15・どの曲のリプレイも・ほかの譜面は手元の曲のフォルダの同じ hash か、押した時にサーバーが BeatSaver から zip を取る
  ＝BL のリプレイアプリの BeatSaver から取る道は BL のサーバー経由から始まりこのアプリの中では通らない）。確かめは `#rltest`（=all・=allq も）。
  全部の履歴のカバー画像は見えている行と半ページ先だけ順に頼む（GET `/api/replays/cover`・作業の場所の cache/.replay-covers に控える・
  `KEY_QUERY`）。一覧の★（遊んだ時の譜面を nlm-rating で・POST `/api/replays/stars`・裏で測って pending・cache/.replay-stars.json に版ごと）も
  見えている行と半ページ先だけ。リプレイ（遊んだ時の JD）とアプリの 3D（譜面の JD）の JD はそろえない（利用者と決めた・docs/アプリ仕様.md 26 節）。
  **左下の欄の「リプレイ」**（`static/js/replaypane.js`・「付けた指示」と切り替え・2026-11-15 利用者「プレイ履歴をアプリ内で表示して、全部の
  再生位置を同期させて見たい」・docs/アプリ仕様.md 26 節）: この曲のリプレイを BL のリプレイアプリで欄の iframe に開き、再生位置をそろえる。
  iframe は**アプリと別の番号＝別のオリジン**（`server.viewer_origin`・`ViewerH`＝BL のリプレイアプリ・伝言の受け手・`/blr/` の GET だけ・
  frame-ancestors はアプリの画面だけ）から出す＝同じ番号の iframe はアプリの画面・合言葉に触れるので**同じ番号で埋め込まない**。名前は
  **[::1]**（別のサイト＝ブラウザが別のプロセスで描く＝アプリの帯・3D に待たされない・75 → 143fps・::1 で待てなければ 127.0.0.1）・iframe の
  allow は `autoplay *`（Chromium の許しのリストは [::1] に合わず、▶ でリプレイの音が始まらなかった）。やり取りは
  窓どうしの伝言だけ（`static/blrembed/bridge.js`＝別の番号で出す時だけサーバーが index.html に足す・写した物は変えない・BL が URL の time で
  最初の ▶ の後に開いた位置へ戻す 1 回を飛ばす）。再生中はアプリの毎コマで伝言の時刻を先読みする（`tickFollow`＝届くまでの遅れ＋1 コマ）。同期の間は時刻の元が
  リプレイ（`player.setLink`・`follow`＝アプリの音は鳴らさない・▶・seek はリプレイへ送る）＝**再生中かを見る所は `P.playing` でなく
  `player.busyPlaying()`**（つないだリプレイの再生中も入る）。リプレイの秒＝アプリの時刻＋無音追加。確かめは `#rstest`（=fake・=real）。
- `app/update.py`＋`static/js/update.js` — アプリの更新（NLM の app_update.py と同じ流れ・差し替えは起動用 exe の `--apply-update`）。
  版は `automap/version.py` の VERSION だけ。**公開したらすぐ次の番号に上げ、利用者に関係する直しをしたらその時に CHANGES の頭へ 1 行足す**（2026-11-15 に v1.0.0 を公開して v1.0.1 にした・空のまま公開しようとすると tools/dist/make_public.py が止まる）。update.json・zip の名前と形・差し替えの引数は版をまたぐ約束（tools/dist/README.md）＝変えない。
  確かめは `#uptest`。`app/relocate.py` — 作業フォルダの引っ越し（準備の窓・.nlmf の中の場所も書き換える）。
  急ぎの印・使ってはいけない版は `automap/version.py` の URGENT・NG（足したら消さない）→ update.json の urgent・ng（どの版も読み設定の `update_ng` に控える・強い知らせ・差し替えは `build_embed.py --refresh-manifest`）。
- `automap/__main__.py` — コマンド（`compose --form --style`＝試作5（`--intent` で意思入れ）だけ。試作0 の `regen`・打点の確かめの `rhythm`・
  `--form`・`--style` の無い試作1〜4 の道は除いた）。
- `tools/separate.py` — 音源分離（Demucs・重いので別の環境 `.venv-sep`。曲ごとに1回）。進み具合は Demucs の棒（tqdm）を使わず
  `Progress`（callback）が全体の割合と残りを 1 行で出す（htdemucs_ft は 4 モデル × 2 回ずらし＝棒が 8 回 100% をくり返した・2026-11-11）。
- `tools/library_themes.py` — 型の決め方の元（くり返された動きの型・`build_db.py` と区間の点検が関数をそのまま使う）。コマンドは譜面のフォルダから
  型を集めて JSON に書く＝型のデータベースとの一致のテスト（tests/test_library_db.py）の元。作る側はもう読まない（前の `cache/themes.json`＝「今の型」は除いた）。
- `tools/nlm_project.py`・`tools/nlm_cdp.py` — NLM を見えない状態で動かす（`make`＝曲から .nlmf を作る・`check`＝開けるか・譜面チェック）。
  `nlm_cdp.py` は NLM の `tools/cdp.py` の写し（NLM の場所は環境変数 `NLM_ROOT`）。NLM の版が上がって動かなくなったら写し直す。
- `tools/library_stats.py` — 手元の譜面フォルダ（CustomLevels）の統計（docs/方針.md の表の元）。
- `tools/library_music.py` — 人の譜面が曲の流れ（盛り上がり・くり返し・途切れ・ドラムの変わり目・転調）にどう合わせているかを数える
  （`pick`＝BeatSaver の評価で評価の高い組とほかの手元の組を選ぶ・`measure`＝小節ごとに突き合わせ。docs/方針.md 6.16）。
- 研究に使った台本（`tools/library_repeat.py`・`library_hands.py`・`theme_spread.py`・`library_themes_growth.py`・`compare_edits.py`）は除いた
  （2026-11-09・結果は docs/方針.md・戻し方は docs/除いた物.md）。
- `tools/library_build/` — 型のライブラリ（docs/ライブラリ仕様.md 6 節）: `fetch.py`＝BeatLeader のランク譜面の一覧・BeatSaver の情報と
  zip（展開してそのまま）・手元の譜面の登録（写さない）・★の近似（nlm-rating）を生データの置き場へ（1 秒あける・同じ物は二度取らない・
  止めても続きから）。ScoreSaber だけのランク譜面も `sslist`・`maps --source ss` で取って置く（2026-11-16・使うかは BL の基準の判定の後・
  docs/ライブラリ仕様.md 6.13・データベースのランクの印は BL の一覧で決める＝取って置くだけでは今の答えは変わらない）。`build_db.py`＝生データから SQLite（型の決め方は `library_themes.py`・`library_stats.py` の関数をそのまま呼ぶ）。
  `make_dist.py`＝配布用のライブラリ（`library-dist.sqlite`・docs/ライブラリ仕様.md 6.10）: ランクの譜面だけ・譜面に戻せる物（`swings`・型の
  出た場所）と曲名・作者・hash を入れない。表の形は同じで `library_db` がそのまま読み、区間の点検は `grams` の表（3・4 振りの並びを 32 拍ごとに
  順番を捨てた物）から同じ数を出す。作るたびに元と同じ答えかを確かめる。元の表・型の決め方・区間の点検の数え方を変えたら作り直す。
  `update_rating.py`＝BeatLeader の★の更新に追従する（`prepare --exe` → 比べの表 → `apply`・docs/ライブラリ仕様.md 6.11）。
- `automap/library_db.py` — 型のライブラリを読む口（`export_themes`＝`tools/library_themes.py` が書く形＋足した項目・`diff_stats`）。作る側と
  アプリはこれだけを使う。表の形・型の決め方を変えたら版（`SCHEMA_VERSION`・
  `EXTRACT_VERSION`）を上げて作り直す。
- `automap/library_use.py` — 曲ごとのライブラリの設定（作業ファイルの `library`）→ 型のデータベースの書き出し（compose `--library`）。
  **型は BeatLeader のランク譜面の型のデータベースだけから作る**（2026-11-09 利用者「古い所からは作らず、リリース用の BeatLeader のメインの
  データベースからだけの作成に絞り込んでよい」）: 出どころは `sources=['ranked']` に固定（`normalize`）・使えない（無い・版が合わない・使える型が
  `MIN_THEMES` 未満）時は `Unavailable`＝compose は「型のデータベースが使えない（理由）」を出して止まる（前は手元の譜面から作った
  `cache/themes.json`＝「今の型」に戻していた・除いた）。新しい曲の既定と前の形の設定の読み替え（設定の無い曲＝新しい曲の既定・出どころに
  手元の譜面＝ランク譜面だけに）は軽い部品 `automap/library_setting.py`（サーバーが作業ファイルを読むたびに使う＝`server.load_work`・
  `versions._ver_work`・曲のデータの控えの作り方の版に作る処理の部品を入れないため分けた）。
  年の「自動」（`years: 'auto'`・新しい曲の既定・2026-11-03）は曲ごとに手本の時期を決める（`resolve`・`auto_years`＝曲の名前と種）。使う所は
  曲で resolve してから書き出す（compose は最初に・アプリは窓の数・点検）。自動のまま書き出すと年を絞らない（`concrete`）。docs/方針.md 6.24。
  **年は選んだ年の一覧**（`year_set`・歯抜けあり・2026-11-15・前の範囲 `years: [から, まで]` は normalize が読み替える）。自動の決め方の版
  `auto_v`: 2＝離れた年も入る新しい決め方（新しい曲の既定）・**印無し＝前の決め方（つながった年＝それより前の曲・設定の無い曲 `DEFAULT_V1`）**
  ＝前からある曲の年の組を変えない（作業ファイルに年を書き込むと次の「変えた所だけ」が前の譜面に寄せなくなる）。resolve の後は
  `year_set`＝`auto_years`＝その曲の年の一覧。画面の欄は年を一番上・年ごとのチェック（docs/アプリ仕様.md 12 節）。
- `automap/rating.py` — 作った譜面の★（nlm-rating＝BeatLeader の★の近似）。.nlmf を NLM の書き出しと同じ形にして渡す（`python -m
  automap.rating <.nlmf>`）。場所は `NLM_RATING_EXE` か `app/config.local.json` の `nlm_rating_exe`。v2 の .dat のテンポの変化は `_events` の
  type 100 だけ（`_customData._BPMChanges` は BeatLeader も見ない・入れると★がずれた）。
- **BeatLeader の★は 2026-10 に PPv4 に変わった**（https://beatleader.wiki/en/ranking/update4・docs/ライブラリ仕様.md 6.8）: Pass・Tech・Acc の
  計算と★の物差し（96% の精度での値）・譜面ごとの精度の曲線・短い譜面（75 秒未満）とノーツの少ない譜面（115 未満）の割り引き。PPv3 の★とは
  比べられない。合うのは nlm-rating **v0.2.0 から**（v0.1.0＝PPv3）。★の控えは nlm-rating の版ごと（アプリの `<out>/.rating/` は指紋に版を入れる・
  `fetch.py rate` は版が違えば測り直す＝exe を替えれば自然に測り直る）。本家の Acc はスコアから譜面ごとの倍率（×0.95〜1.10）が掛かるので、
  nlm-rating の★は本家と数 % ずれる（＝ランクされた直後に付く値）。
  **2026-11 に PPv4.1**（nlm-rating **v4.1.0**・版の上 2 つが本家の版・docs/ライブラリ仕様.md 6.11）: ★の低い側が大きく上がり（同じ譜面で中央 ×1.2・難易度の 28% が帯をまたぐ）、
  同じ数字の帯のままだと★〜6 の型が半分以下・★〜4 は空になったので、帯の境目を同じ割合の所（★5・6.5・8.5・10・12）へ動かした（利用者）。
- `automap/rating_scale.py`＋`.json` — **★の物差しの組**: nlm-rating・型のデータベースの★・★から決めた数（NJS の式の係数・★の帯の境目・帯の 1 秒のノーツの参考の値）は同じ物差しでそろえて、
  **アプリの版と一緒に上げる**（2026-11-07 利用者・どれも配布物の中＝更新で丸ごと差し替わる）。そろっていないと `build_embed.py`・`checkset.py` が止まる。json は道具（`update_rating.py`）が書く＝手で直さない。
  ★の帯の数字をコード・画面に直接書かない（`rating_scale.BANDS`・`library_use.BAND_CHOICES`）。前の境目の設定は `migrate_work`（`moved`）で読み替える（`server.load_work`・`versions._ver_work`）。
- `app/workio.py`・`static/js/workio.js` — 付けた指示の読み込み（控え・履歴の版・前の形式の表から選んで足す・置き換える。同じ振りは
  グループごと）と全部外す（docs/アプリ仕様.md 14 節）。読むのは `<out>` の中の決まった場所だけ。確かめは `#wtest=…`。
- ★の帯を変えた時は、その帯らしい型を優先する（`library_use.band_lift`・`style.W_LIFT`・2026-10-26）: よくある型はどの帯にも出て曲の個性に
  一番合うので、合い方だけで選ぶと帯を変えても同じテーマが選ばれ続けた。帯の中の割合÷曲の設定の中の割合（5 曲足して数える＝少ないと
  帯にだけ 2〜3 曲出る型ばかりに寄る）の log を点に足す。帯の束の時だけ。型だけでは★は帯の向きに動かない（★はほぼ密度）。
- `automap/amount.py` — 量の目安（1秒のノーツの数）に自動の打点を小節ごとに同じ倍率で合わせる（compose `--nps-target`・作業ファイルの
  `amount` → `app/library.py`）。両手の数は変えない（利用者・割合は下がってよい）。
- `automap/kime.py` — 珍しい型を「決め」に（docs/ライブラリ仕様.md 4 節）: 型のデータベースの 1回だけの並び（once）を、曲の 1回だけの
  場所に 1 つずつ（決めたノーツとして流れの計算をし直す・決めの外は前の結果に弱く留める）。`--no-kime` で切る。前の譜面に寄せる時は、
  前の版の報告の決めの表を読み、変えていない所はそのまま使う（`kime.carry`）＝報告の決めの表の形（`__main__._kime_lines`・`_kime_row`）は
  作る側も読む（変えたら `kime.parse_row` とテストを直す）。区間だけ作り直した報告の節「決め（残したノーツの中・前の版のまま）」は次の
  作り直しが外の決めを知るための物。
- `automap/section_check.py` — 区間の点検（区間ごとの人の譜面との近さ＝型のデータベースの swings の並びの数・区間どうしの3振りの並びの
  重なり・崩れと警告）。ライブラリの並びの数は絞り込みごとに1回数えてサーバーが覚える（データベースを作り直したらサーバーを起動し直す）。
- `automap/diffs.py` — 難易度の名前・並び・足す（`ensure`＝書き出す印も）・移す（`move`＝中身ごと・NJS・書き出す印・current も）・派生の報告の
  場所（`report_path`＝`<結果>.<難易度>.report.md`）。書き出す印は `graph.out.diffs` と infoGraph の set の節の `data.diffs`（両方そろえる）。
  **印の決まり**（2026-11-03・NLM で開くと基準の Hard が書き出し対象でなかった）: 空（`{}`）＝NLM ではどれも書き出さない（元のプロジェクトは NLM の
  新しいプロジェクトと同じく空）。アプリがノーツを書いた基準（作り直し・展開）は、まだ誰も決めていなければ付ける（`mark_default`・NLM で外した 0 は
  触らない）・派生は作った時に付ける・置き直し（`move`）は決めていない印を決めていないまま移す（前は「外す」と書いた）。
- `automap/derive.py` — 難易度の展開の作る側（compose `--derive-from <基準> --ratio <割合>`・docs/アプリ仕様.md 17 節）。基準の今のノーツから、
  下は弱い打点から間引き（入れ子）・上は候補から足し、置き方は基準に寄せる（重み 0.5）。既定は `default_plan`（割合は1段ごとに ±10% の足し算＝`diffs.STEP_PCT`・config の `expand_step_pct`・★の帯を段の数だけずらす・型の数はくじの候補を曲の時期に置き換えてから数える＝`app/expand._plan_auto` の view・易しい難易度は★の上を戻すより先に易しい譜面の型を足す・2026-11-18 案 3）。
  展開は派生ごとに写しで同時に作り、その難易度の中身・書き出す印・njsCfg の項目だけ本物へ入れ替える（`app/expand.py`・17 節）。間の派生は待たずに
  `--derive-with` で入れ子の相手の打点を見込む。
  **同じ音楽の区間（自動の同じ振り）は派生でもそろえる**（2026-11-11 利用者・docs/アプリ仕様.md 25 節）: 組は基準の報告の行（`--base-report`＝展開は
  写しの隣に報告が無いので渡す・無ければ結果のファイルの隣・それも無ければ選び直した組＝`rep_groups`）から、基準で手本と打点 9 割・置き方 8 割
  以上同じ回だけ（`check_groups`）。その回の打点に自動の同じ振りの印（`mark_groups`）→ 写す側の打点を手本にそろえ（`unify_groups`）・上は組の回の
  どこにも同じ所に足し（`_grow_groups`・どこかの回で足せない所はどの回にも足さない）・両手もどの回も同じ所（`_dbl_units`）・下は同じ振りと同じく
  どの回も同じ所を間引く → **組の回の中と回と回の間の片手の数の偶奇を足す・間引く前に戻す**（`keep_parity`・偶奇が変わると写す側の入りで
  両手の向きのそろい方が合わず NLM の振りの警告が 10 → 30 になった）・自動の組の手本の入りもそろい方を合わせる（`_motif_breath` の model_heads）。
  置き方は `_fix_motifs` が手本の回に写す。前は印を写さず、派生で手本と同じ置き方の回は 14〜65%・上は組の区間に足さなかった（Rain の Expert+ が
  曲の 61% に足せず目安の 54%）。報告の「同じ音楽の区間」の行は派生でそろえた組（`_derive_repeat_line`）。足りなかった訳は `_short_text`
  （1/4 拍の升の上限・足さない範囲・候補を使い切ったか）。
- `automap/njs.py` — NJS を★・BPM・難易度の式で決める（ランク譜面・20 節）。compose が書いた難易度の njsCfg に {njs, offset, auto} を書く（auto と違う＝
  NLM で利用者が決めた値は上書きしない）。好みのずらしは config の `njs_offset`。展開は基準の NJS も同じ決まりで書く（`app/expand.base_njs`・
  NJS の仕組みより前に作った基準は空＝NLM の既定 10 のまま遊ばれた・置き直した基準はアプリの値なら移した先の式で書き直す）。
  **3D で決めた基準の NJS**（`app/njsbase.py`＋preview.js の「譜面に使う」・2026-11-09・docs/アプリ仕様.md 24 節）: 作業ファイルの `njs.base`＝基準に
  そのまま書く・派生は 基準の値＋（派生の式 − 基準の式）（compose `--njs-base`・`--njs-base-formula`）。派生の元にする基準は最後に決めた方＝NLM で
  直した値＞3D で決めた値＞式（`njs.base_value`）。作業ファイルの njs.base は NLM の値に書き換えない（元に戻すが作業ファイル全体を戻すので
  NLM の値を消してしまう）。式の★はその式の速さで測り直す（`njs.settle`＝★は NJS で少し変わる）。確かめは `#njtest`（=on・=lock）。
  **見え始める距離（JD）**（2026-11-10・20 節）: NJS を書く時（`njs.apply`・`put`）に、その NJS で難易度ごとの狙いの JD（`njs.JD_TARGET`＝2023 年以降の
  ランク譜面の中央値・`tools/library_build/jd_table.py` で測り直す）になるオフセットも書く（`fix_jd`・印は `auto_offset`＝offset が違えば NLM で
  決めた値＝触らない・印が無く 0＝まだ誰も決めていない）。ゲームは見え始める所を 4 拍前から数えて 18m を超える間は半分にする＝オフセット 0 の
  ままだと BPM の低い曲で NJS の小さな違いで JD が倍・半分に跳ぶ（ストロボ BPM 101 の NJS 15.1 と 15.2 で 35.9m と 18.1m）。基準の作り直しと
  曲を開いた時（POST `/api/njs/jd`）は、アプリが NJS を書いた難易度（auto の印）の全部を整える（`fix_all`）。3D は NJS を変えると、アプリの
  オフセットなら狙いの JD を保つ（preview.js の `jdTarget`＝`njs.target_jd` と同じ決まり・確かめは `#jdtest=15.1,15.2&song=曲名`）。★はオフセットで変わらない。
- `automap/hooks.py` — 盛り上がりの繰り返し（同じ振りの候補）を探す（docs/アプリ仕様.md 18 節・試し）。曲のデータの `hooks`（app/songdata.py）。
- `app/songcache.py` — 曲のデータ（/api/song）のディスクの控え（`<cache>/<曲>/song_data.<鍵>.json.gz`・鍵＝`server.data_inputs` の入力の更新時刻と
  大きさ・基準の難易度＋作り方の版＝server.py・songdata.py から automap の読み込みをたどったファイルの中身とアプリ・Python の版・2026-11-09）。
  メモリにも 3 曲（`DATA_KEEP`）。**曲のデータを作る所で読むファイルを足したら `data_inputs` にも足す**。コードを直した後にサーバーを起動し直すまでは控えを書かない。
- **起動の見張り**（2026-11-15・docs/アプリ仕様.md 13 節）: 起動した瞬間の Windows の一時的な不調（通信の番号が尽きた・表示設定の切り替え）で画面の
  部品を読めず、上の列だけの黒い画面のまま止まったことが 2 回ある → index.html の頭の見張り（`window.anpBoot`・別のファイルにしない）が読み込み直し、
  main.js は起動の段を `anpBoot.set`・済んだら `anpBoot.done()`、窓のアプリは段を記録に出し同じ段で 60 秒止まったら 1 回読み込み直す。
  **起動の流れに待ちを足したら段も足す**（止まった時にどこか分かるように）。
- `automap/lazy.py`・`automap/written.py` — サーバーは重い部品（numpy・scipy・`automap.__main__`）を使う時まで読まない（`lazy.Module`・NLM で直したかの
  判定と書いた印は `written`＝`__main__` からも同じ物）。**server.py・versions.py・check.py 等の頭で重い部品を直に import しない**（起動の部品が
  17 個 18MB から 130 個 122MB に戻り、PC を起動した直後の起動が 10〜30 秒になる）。
- `automap/new_project.py` — 元のプロジェクトを NLM を使わずに作る（アプリの取り込みの段・NLM の buildProjectText と同じ中身。NLM で作った物と、
  同じ解析から作った物が全く同じ＝`new_project.compare`）。
- `tools/eval_vocal.py` — 歌の打点の寄せ方を、手元の譜面の人が歌に合わせて打った譜面で比べる（一致・拾えた割合）。
- `tools/replay_check.py` — 遊んだ結果（BeatLeader のリプレイ）を作った譜面と突き合わせる（スコア・精度・切った時刻のずれを歌とドラムの打点・区間ごとに）。
  リプレイの読み込みは BeatPlayAnalyzer の bsor.py をファイルから読み込む（場所は `--bsor` か環境変数 `BPA_BSOR`）。
- `app/songdata.py` — 曲のデータ（/api/song の元・大きさ・歌の高さ・打点・区間・曲の流れの表・くり返しの記号・調のずれ・盛り上がりの繰り返しの
  候補を曲の時刻にそろえる）。前は `tools/listen_page.py` の中にあり、アプリより前の聞き比べ・意思入れ・3D のページも作っていた（除いた）。
- **サーバーの出入りの守り**（2026-11-11・セキュリティのスキャン（Claude Security）の F1〜F15・NLM の serve.py と同じ考え・`app/server.py` の
  「出入りの守り」）: Host・Origin を確かめ、画面の部品（/・/static/）の外は**起動ごとの合言葉**（`server.TOKEN`）を頭 `X-Automap-Key` で求める
  （書き換える要求は前からの `X-Automap: 1` も）。画面へは URL の `#k=…` で渡し（`server.access_url`・main と窓のアプリが付ける）、
  `static/js/key.js`（どのモジュールより先に読む普通の script）が同じサーバーへの fetch・XHR に付ける。`<audio>`・`<img>` は頭を付けられない
  ので `window.anpUrl(u)` で `?k=` を足す（サーバーは `KEY_QUERY` の音とカバー画像だけ ?k= を受ける）＝**サーバーの音・画像を src で読む所を足したら
  anpUrl を通し、KEY_QUERY にも足す**。合言葉は `<LOCALAPPDATA>/AutoNotePlotter/session/<番号>.key`（`app/stop.bat`・窓のアプリの二重起動の
  確かめが読む・止める時に消す）。サーバーを別のプロセスで起こす道具は環境変数 `AUTOMAP_TOKEN`（`secrets.token_urlsafe(32)` の形）で決めて渡す
  （tools/dist/checkset.py・check_dist.py）。**URL の `#…test` の確かめの入口は、同じ URL に正しい合言葉がある時だけ動く**（key.js が合言葉の
  無い # を各部品が読む前に消す＝ほかのサイトがアプリの URL へ飛ばして画面自身に書き換えさせる道をふさぐ）。**受け取った名前・場所は
  ファイルに触る（resolve を含む）前に `app/names.py`（plain・rel_parts）で確かめる**（resolve が `\\host\share` を開きに行き NTLM の認証を
  送った）。取り込みの音源は NAS の UNC も使うので断らない（守りは合言葉）。確かめは tests/test_server_http.py。
  **待ち受けは番号を分け合わない**（`server.ExclusiveServer`＝SO_EXCLUSIVEADDRUSE・make_server の既定・2026-11-15 のスキャン F1＝ブラウザで使う形だけ分け合う型で、同じ PC の別のアカウントが同じ番号で待って合言葉を盗めた）。番号が使われていれば main は止める。**手元の譜面フォルダ（第三者の物）の Info.dat の名前も開く前に確かめる**（`replays._beatmaps`＝1 つの名前の .dat でない譜面は使わない・F2）。BL のリプレイアプリを写し直す道具は外から来た名前を `safe_rel` で確かめてから書く（F3）。
  **合言葉を付けられないページへ渡す物は使い捨ての鍵の場所で**（BL のリプレイアプリ＝`/blr/<鍵>/…`・2026-11-12）: `server.TOKEN_PREFIXES` の頭は
  合言葉を求めずに通し（Host・Origin は確かめる）、`server.PREFIX_GET` の受け持ちが鍵を確かめる（鍵は開くたびに作る・その 1 件だけ）。
  アプリの合言葉をそのページに渡さない・開くタブは noopener（同じ番号のページなので、前のページを渡すとアプリの画面に触れる）。
  アプリの中に埋め込む時は別の番号（別のオリジン）から出す（`server.viewer_origin`・2026-11-15・左下の欄のリプレイ）。
- `app/` — 譜面づくりのアプリ（docs/アプリ仕様.md 7 節）。`server.py`＝手元のサーバー（標準ライブラリだけ・127.0.0.1・上の出入りの守り）: 曲の一覧・曲のデータ（`app/songdata.py`）・分けた音（Range に答える）・作業ファイル
  （結果のファイルの隣の `<…>.automap.json`）・作り直し（compose を別のプロセスで動かす）・NLM で開く（`app/config.local.json` の `nlm_exe`・
  git の管理外）。`static/`＝画面（素の ES modules・Node なし）: `js/store.js`（状態・元に戻す/やり直す・作業ファイルの自動保存）・
  `player.js`（4つの音）・`timeline.js`（NLM 風のタイムライン・量のラインのキーフレーム）・`inspector.js`（指示の欄。同じ振りの回を押すと形の全部の回を選んでそろえて直す＝`curForm`・`store.motifForms`・`formRuns`・`formDiff`・確かめは `#ftest`）・`preview.js`（3D）・
  `main.js`。`static/preview3d/`＝NLM の 3D（preview-v4・ArcViewer の移植・GPLv3）の写し（`SOURCE.md`・写した物には手を入れず包む）。
  時間のかかる作業は `server.start_job`（段ごと・/api/job で進み具合）。受け持ちを分けたまとまりは `routes(ctx)` で受け口をつなぐ
  （`server.connect`）: `importer.py`＋`js/importer.js`＝新しい曲の取り込み（docs/アプリ仕様.md 10 節・曲の解析は音を分ける段の頭で裏のプロセスに始めて同時に＝
  `_side_start`・画面へは `/api/job` の `bg`・最初の譜面と同時に曲のデータの重い所を先に作る＝`_Warm`・`songdata.prepare`・段「基本設定を待つ」＝型のライブラリを
  決めるまで最初の譜面を作らない・POST `/api/import/settings`・17 節。NLM が開いただけでは読めない場所＝ドライブ名から始まらない `\\NAS\…` の
  音源は最初の段で `cache/<名前>/source/` へ写して使う＝NLM の決まり・`new_project.local_audio`）・`expand.py`＋`js/expand.js`＝難易度の展開（17 節）・`versions.py`＋`js/versions.js`＝
  別の案と履歴（11 節・`<out>/.history/`・`<out>/.cand/`・作り直しの前後の控えは `BEFORE_GENERATE`/`AFTER_GENERATE`）・
  `library.py`＋`js/library.js`＝曲ごとのライブラリの設定（12 節・絞り込みの欄は `filterPanel(host, {prefix})`＝基本設定の窓と共用・compose の引数は `COMPOSE_EXTRA`。`store.js` の `setWork`／`workBody` が
  `library` を通す＝これが無いと保存で消える）・`rating.py`＋`js/rating.js`＝作った譜面の★・`check.py`＋`js/check.js`＝区間の点検（帯は
  timeline.js の `addLane` で足す。決めの場所は `/api/kime`＝報告の決めの表・既存の帯に印を重ねるのは `addOverlay`）・`repeats.py`＋`js/repeats.js`＝
  同じ音楽の区間（自動の同じ振りの組と各回）を帯「作った譜面」の下の端に（`/api/repeats`＝見ている難易度・版の報告の行を `repeat.parse_groups` で読む・
  重ねると組と回の一覧・押すとその回を選ぶ・確かめは `#rptest`（=n・=click・`&diff=`・`&span=`→`#rptestOut`）・2026-11-11）。帯「作った譜面」の
  ノーツを描く所は `tl.chartNotesBox`（下の端の空き `CHART_FOOT`＝繰り返しの帯の場所）＝重ねる印でノーツの位置を使う時はこれを通す（決めの丸も）・`desktop.py`＝自分用の
  窓のアプリ（docs/アプリ仕様.md 13 節・`app/譜面づくり.bat`・`--shortcut`）・`js/pending.js`＝未反映の意思入れの知らせ（3D の窓の中・
  `/api/versions/pending`＝今の結果のファイルを作った時の作業ファイルと次の作り直しと同じ決まりで比べる・16 節）。作り直しの間は真ん中に
  大きな窓（main.js の generate・「裏で続ける」で隠せる・「やめる」＝`/api/job/cancel`＝compose を止めて結果のファイル・報告を作り直しの前に戻す・16 節）。区間だけ作り直した版の履歴には効いた意思入れ（区間の中だけ今の物＝
  `versions._merge_regions`）を控える（今の物をそのまま控えると、外で変えた指示が次の作り直しで前の譜面に寄せられて効かなかった）。
  `/api/job` は後始末（履歴の控え）が終わるまで running（`job['finishing']`）。
  **基準と派生の難易度**（17 節）: 作業ファイルの `diff`＝基準（無ければ Expert+・`server.base_diff`）。作り直し・履歴・★・区間の点検は基準、
  上の列の「見る」で派生も帯・3D・★に出す（`/api/chart?diff=`）。履歴から戻す・案を選ぶは基準の難易度のノーツ系だけ入れ替える
  （`versions._put_base`＝派生・ライト・書き出す印は今のまま）。作ったクリップの id（指紋）は難易度のキーを含む＝基準を置き直したら付け直す。
  **派生を見ている間は編集できない**（2026-11-03 利用者・`store.locked()`）: `commit`・元に戻す・やり直すは止まる（展開の窓の diff・expand だけ
  `{force: true}`）・画面は main.js の `lockUI`（枠・帯・右の欄と一覧の札・`LOCKABLE` のボタン）・帯の直しは timeline.js。作業ファイルを変える
  操作を足したら commit を通す（通さない直しはロックをすり抜ける）・編集のボタンを足したら `LOCKABLE` に足す。派生の調整は展開の窓（選んだ難易度
  だけ作り直す・行ごとの★の帯・型の頻度・置き方の難しさ・17 節）。
  再生は曲の終わりで頭に戻って続ける（player.js）。右の欄の「盛り上がりの繰り返し」（`js/hooks.js`・18 節）は同じ振りの候補をまとめて付ける。
  確かめは写しの場所で `server.py --port 8766 --out <写し>/out [--cache <写し>/cache]`（本物の out/ を書き換えない・設定も写しを
  `AUTOMAP_CONFIG` で）。**下の `#…test` の URL には合言葉 `&k=<合言葉>` を足す**（`#vtest=hist&song=曲名&k=…`。合言葉は起こす時に
  `AUTOMAP_TOKEN` で決めるか、起動した時に出る URL・`<LOCALAPPDATA>/AutoNotePlotter/session/<番号>.key` から。無いと確かめの入口は消える）・
  別の案と履歴の画面は `#vtest=hist|view|candN|chooseN|edit|unvar|addvar`（`&song=曲名` でその曲を開いてから）・ライブラリの窓は
  `#libtest&song=曲名`（`&undo`）・区間の点検は `#ctest`（`#ctest=秒`・重ねた時の数字は `--dump-dom` の `#ctestOut`）・決めの印は
  `#ktest[=n|click]&song=曲名`（`#ktestOut`）・別の案の「珍しい型まで」は `#vtest=rare`。取り込みの基本設定は `#iwtest`（=wait・=ok）・見る難易度は `#dtest=Expert`（派生を見ている間のロックの画面も）・展開の窓は `#xtest&song=曲名`（`&view=Normal&make=…&freq=…&hard=…&dry`→`#xtestOut`）・繰り返しの候補は `#hktest`（=adopt）。窓のアプリは `desktop.py --selftest`（13 節）・未反映の知らせは `#ptest`（=fold・=nofile・=lib）・作り直しの間の窓は `#gtest`（=noest）・切る音の表が今の曲の物か（曲を切り替えた後も）は `#cktest`（`#cktestOut`）・3D の見え方は `#pvcam=秒`（`&h=高さ&z=大きさ&d=距離&cam=視点`・`#pvcamOut`）・カバー画像の貼り付けは `#pastetest`（`#pastetestOut`）・作り直す時に聞く窓（変えた所だけ／全部）は `#asktest`（=fresh・=lib＝曲の全体の設定を変えた時の注意）。

## .nlmf の形（NLM の保存形式 version 2・NLM の editor-app.js の `_ENC`・`encArr`・`encSec`・`encDiff`・`flatFromSections`・`laneShiftAll` で確かめた）

- 物はタプル。ノーツ＝`[拍, x, y, c, d, _tr, raw?]`（`_tr`＝レーン・raw＝標準外の項目）。チェーン・アーク等は項目の数が違う（`nlmf._enc_fields`）。
- 難易度ごとに `sections`（クリップ）とフラットの配列（`notes` 等・絶対拍）を持つ。**正はクリップの中身**: NLM は開くたびにクリップからフラットを作り直す。
  クリップの中身の拍は**クリップの頭からの拍**で、見えるのは 0 以上・長さ（`len`）未満だけ（範囲の外はトリムで隠れた分＝負の拍もある）。
  フラットにだけある物は、どのクリップの範囲にも無い時だけ NLM が拾い直す。作る側はフラットもクリップの中身と同じにしておく。
- レーンの内部の番号（クリップの `track`・`_tr`・`laneStates` の `'n2'` 等）は **0 が一番上**、一番下（表示の Notes 1）が `notesLanes-1`。
  一番上にレーンを足す時は、全難易度のノーツ系（クリップと、フラットの notes・bombs・walls・arcs・chains）の番号を足した数だけずらす。
  ライト（`lk:'l'`・`lightEvents`）はずらさない。`laneStates` の mute/solo/lock と `editOnly`（単独編集のレーン）も一緒にずらす。上限は10本。
- **ミュートは 3D の表示で隠れるだけ**: 左上の窓・重なりの判定・左右の振りの続きの判定には入る（2026-10-20 利用者の指摘）。
  作った譜面と同じ難易度に別の譜面（元の譜面・別の案）を残さない＝初めて書く時（と `--fresh`）はその難易度のノーツ系を消してから入れる
  （`nlmf.clear_notes`）。結果のファイルを土台に作り直す時は、作ったままのクリップだけ入れ替える（下の決まり）。

## NLM とのやり取りの決まり（2026-10-25・利用者と決めた・`nlmf.classify`・`__main__._keep_plan`）

アプリで方針を決めて作る → NLM で仕上げる（微調整・ライティング）→ またアプリで作り直す、を何度もくり返す前提。
- **作ったクリップの id＝「au」＋中身の指紋 7 文字**（`nlmf.clip_id`。難易度・始まりの拍・長さ・中身の全種類）。読む時に計算し直して比べる
  ＝ファイルだけで判定できる（手元に控えを持つと、ファイルをコピーして別々に直した時に破綻する＝利用者の指摘）。NLM は保存でクリップの
  項目をそのまま書き（`encSec` が `{...s, content}`）、NLM が作るクリップ（新規・貼り付け・分けた後ろ側・つなげた物）の id は「n…」で重ならない。
  **レーンの番号は指紋に入れない**: NLM で一番上にレーンを足すと全部の番号がずれ、全部「直した」に見える。数・後ろの None は正規化して比べる。
- 作ったクリップは**曲の頭（拍 0）から終わりまで隙間なく**置く（ノーツの無い区間も空のクリップ・`_cover_clips`）。作ったクリップのレーンの
  隙間＝NLM で消した所＝**空のまま**（そこには打たない・クリップも置かない）。
- **作り直しは、前の版の作業ファイルと比べて指示を変えていない所を前の譜面に弱く寄せる**（2026-10-26・compose `--prev-intent`・
  docs/アプリ仕様.md 11 節）。寄せる時は打点を前の譜面にそろえ、自由な所の振りの数の偶奇まで前に合わせる（合わないと流れの計算が振りの
  向きの位相を曲の頭から入れ替え、指示を変えずに作り直しても曲の全部が変わった）。意思入れの「そのまま残す」は区間の作ったクリップを
  「固定」と同じに残す。
  同じ振りの手本は、前の譜面に寄せた手本の打点なら前の譜面の置き方を手本にする（`_fix_motifs` の prev・2026-11-09）。
  寄せる所では、同じ振りの入りの前を抜く・足す（`_motif_breath`）をしない（`_anchored_spans`・作り直すたびに入りの前の打点を 1 つずつ抜き
  続けた）・片手と両手も前の譜面に合わせる（`_prev_sync` の sync_hands・組から外した写す側は素の打点に戻り片手・両手が変わった）・
  自由に作る所のつなぎ目のゆとり（前後 ANCHOR_MARGIN 拍）でも同じ振りの打点は寄せる（`_prev_anchor`・そこが手本だと離れた写す側まで変わった）。
  確かめは `tests/test_compose_regen.py`（作り物の曲・休みを足す → 指示を変えずにもう一度 → 外す）。本物の曲ではこだまの写しで、休みの外で
  前のまま 97%・その後の指示を変えない作り直しで変わらない・外すと元の組に戻る（docs/アプリ仕様.md 24 節）。
- 作り直す時: 作ったまま（名前の頭が「自動」・id と指紋が一致）は入れ替える。中身が変わった（手で直した・動かした・分けた前半）・名前に
  「固定」・利用者のクリップ（NLM の id・名前を付け直した物も）・別のレーンの物は残す。ライトは触らない。前の形式（でたらめの id）のファイルは、
  手元のファイル全体の指紋（`out/.state/`）が一致すれば作ったまま、違えば判定できないので残す（報告に出る）。報告に「NLM で直した所」の表。
- 残した範囲（中身のある物）と消した所には打点を作らず、残したノーツから 1/8 拍未満にも打たない。**残したノーツは決めたノーツとして流れに
  入れる**（`_kept_hits`・重み `KEPT_FIX_W` は同じ振りの5倍。出力には入れない）。残したクリップの入りで両手の振りの向きのそろい方が合わない
  時は、同じ振りと同じく入りの前の打点を抜く・足す（`_motif_breath`）＝そうしないと、つなぎ目で同じ向きが続き NLM の警告が出た。
- 利用者が NLM でやること: 直したいクリップは直すだけ（自動で残る）・触っていないが気に入った所は名前に「固定」・要らない所はクリップを消す。
- **選んだ区間だけ作り直す**（compose `--only a,b`・アプリの「この区間だけ作り直す」）: 区間の外の作ったクリップも残し、またぐ物は境目で分けて
  外側を同じ中身の新しいクリップに（id＝指紋＝作ったまま）。外のノーツは決めたノーツとして流れへ・抜く足すは区間の中だけ（docs/アプリ仕様.md 9 節）。流れの計算は区間の前後 16 拍だけ（`automap/window.py`）。
- 手元のファイル全体の指紋（`out/.state/`）で「作ったまま」とみるのは前の形式の時だけ（新しい形式でも使うと、前の作り直しで残した手で直した
  クリップを次の作り直しで入れ替えてしまった）。
- テンポは `bpm`＋`tempoParts`（`[{beat,bpm}]`・拍→秒は区分ごと）。無音追加（`graph.song.offset`＝−無音追加の秒）は拍の位置に関係しない。
  元の音源の秒＝拍の時刻−無音追加。
- 曲の解析の結果は `analysis`（`{v, tempo, structure:{sections, segments, chorus}, names, grid}`）。`grid`（BPM・無音追加・テンポパート・
  Music の配置・音源の名前）が今と違うと NLM は帯を薄くして「解析し直して」と出す。
- **NLM の版が上がると形が変わり得る**（例: 2026-10-19 にリンクの項目 `link`/`linkParent` が増えた）。作る側は入力の .nlmf に倣ってレーンとクリップを
  足すだけにし、他の項目には触れない。NLM の版が上がったら、出力を NLM で開けるかを確かめる。

## 作り方の考え方（試作0 で分かったこと・2026-10-20）

- **減点だけで探すと、一番退屈な譜面が勝つ**（全部下段・上下の向き・同じマスばかりになった）。そこで段・列・向き・真ん中の使い方・同じマスの続き・
  片手の交互に**目標の割合**を持たせ、直近の割合（指数移動平均）が目標より多い種類を選ぶと減点・少ない種類はごほうび、にした（`flow.generate` の割合の減点の表）。
  目標の割合は方針そのもの: 試作0 は元の譜面から測る（`--targets human`）＝比べられるのは流れと配置の上手さだけ。
- 打点の時刻と「片手か両手か」は元の譜面から借りる。同じ時刻の同じ色の重なり（スタック）と、同じ色が 0.07 秒以内に続く物（スライダーの後ろ）は1つの振りにまとめる
  （作り直しではその分のノーツが無い）。
- 流れの計算の揺らぎ（`Style.noise`）は候補ごとに（種・打点の拍・手・振り・マス・向き）から決める（`flow._jitter`・2026-10-26）。前は曲の頭
  からの1本の乱数の列で、1か所の指示で後ろが全部変わった＝乱数の列（random.Random）に戻さない。打点の数が変わる指示の後ろが変わり続ける
  のは振りの向きの位相のずれ（揺らぎではない・docs/アプリ仕様.md 11 節）。
- 決めたノーツを曲の一部に足して計算し直すと、手の割り振りの道が変わり、点数がほぼ同じ別の道のまま戻らず、曲の 6〜8 割が変わった
  （揺らぎの直しの後も）。**外側を1回目の結果に弱く留める（重み 0.2）と、違いは決めの前後 8 拍に収まる**（`kime.anchor`）。意思入れの
  同じ振りがある曲は、もともと曲じゅうの決めたノーツが道を留めていて広がらない。1回だけの並びの型は振りの間の中央値しか持たない＝
  間がばらばらの所に入れると置けない（そろっている所だけ）。真ん中の段の中央2列を含む型は w_center（4.0）が決めの重みより重く置けない。

## 試作1 で分かったこと（2026-10-20）

- 目標の割合で変化を作る（試作0）と、変化が曲と関係ない所でばらばらに起きる＝「適当」に見える。試作1 では割合の重み（`w_target`）を 0 にし、
  変化はテーマの変え方（フレーズ単位）で作る。割合を 0 にすると片手の交互を守る力も消えるので、`w_same_hand` を強くする（1.0）。
- 人の譜面でくり返される型は、振り下ろし側と振り上げ側が交互の物だけを集める＝そのまま続けても振りの交互が崩れない。左手は左右反転して右手の形にそろえる。
- **ドラムの立ち上がりの山は、耳で合わせた無音追加の目盛りより少し遅れる**（曲B で 30ms）。打点を目盛りへ寄せる時はドラムで測ったずれを差し引く
  （1/4 拍と3連符の差はこの BPM で 39ms しかない）。歌の始まりは ±30ms ばらつくので 1/4 拍に寄せる。
- 両手同時のすぐ後（1/4 拍）に次の打点があると、振ったばかりの手で打つことになる → 前後 1/2 拍が空いている所だけ両手同時にする。
- NLM の譜面チェックで出やすい物は、流れの計算の減点で先に避ける: 手拍子形（`flow.handclap`・NLM と同じ幾何）・shradoAngle（内側への斜めの
  振り下ろしの直後に動いて真上）・曲の頭が早すぎる（1.5 秒より前に打たない）。
- **NLM の振りの続きの警告は「置いた時」だけの判定**で、開いただけでは出ない（`_dbgApp.swing()` は空のまま）。同じ決まりは `stats` の `nlm_swing`。
- NLM のページは CSP で自分のサーバー以外へ通信できない。音源などのファイルは操作用のパイプで少しずつ渡す（`nlm_project._send_file`）。

## 試作2 で分かったこと（2026-10-20・緩急）

- 区間の大きさは名前で決めない（落ちサビは「サビ」でも静か）。ドラムと全体の大きさで測る。伴奏は歌のある区間ほど低めに出るので区間どうしの比べに使わない。
- 区間どうしの大きさは 20〜80% の幅でならす（極端に静かな区間で他が押し込まれる）。「とても静か」はならす前の値（σ）で決める。
- 区間の中の緩急は「目立った時だけ」上下させる。区間の中の一番低いフレーズを必ず抑えると、サビが盛り上げと抑えの交互でガタガタになった。
- 抑えた型（calm）で振り上げを中段に下げると、真ん中の2列では視界をふさぐ（visionBlock）。もう片方の手が直前に振り抜けたマスに置くと hitboxStair。
  どちらも流れの計算の減点（`w_center`・`w_stair`）と型の作り方で避ける。

## 試作3 で分かったこと（2026-10-20・上の段）

- 人の譜面でくり返される型は振り上げがほぼ上の段（↑22 等）。そのまま使うと振り上げのたびに腕が一番上まで上がり、両手の交互で時間の順でも上の段が続く
  ＝「上の段をずっと切る・疲れる」（利用者）。型は「軽くする」（`theme.tf_ease`・振り上げの上の段を1つおきに下げる）を通して使い、上の段は盛り上げだけ。
  目安は手元の譜面の振り上げの段（下 13／中 35／上 49%）と上の段の割合（中央値 27%）。
- 両手同時は手拍子形（handclap）に加えて、振りの通り道に相手のノーツが入る形（hitboxPath）も減点で避ける（`flow.hitbox_path`）。
- 左右の手のノーツが同じマスにすぐ続く形（hitboxInline。NJS 16 で 0.09 秒未満）は、速い曲だけでなく遅い曲でも 2D の画面で「後ろに急に現れる」と見える
  （利用者）→ もう片方の手が直前（0.35 秒以内）に置いたマスに置くのを減点（`w_inline`）。NLM の譜面チェックの基準は NJS で変わるので、それより広めに避ける。

## テーマの選び方の今の限界（2026-10-21）

- テーマは区間の名前と並びだけで選んでいて、曲の音を見ていない＝区間の並びが同じ曲は同じテーマになる（曲B〜D で全く同じだった）。
  利用者の感想「メインテーマの印象が弱い・他は当たり障りのないちょうどいい振り（合格点）」はこれと、よく使われる型ほど点を良くしていること・
  流れの計算が危ない形を消す方向にしか働かないことから来ている（docs/方針.md 6.13）。特別感を足す方向は、利用者が遊んだ後に相談して決める。

## 遊んでもらって分かったこと（2026-10-21・歌のタイミング）

- **歌の始まりは目盛りより +12〜28ms 遅く出る**（曲B・曲C・人の譜面 7 曲の全部）。差し引きは円の平均で測る（`rhythm.vocal_lag`。目盛りの近くだけで
  中央値を取るやり方では数 ms しか出なかった）。
- **速い曲で歌を 1/4 拍に一番近い所へ寄せると、隣の目盛りへ外す**（曲C で「歌の所がずれる」）。迷ったら強い位置（拍の頭・半拍）へ寄せる
  （`rhythm.snap_vocals`）。強さは曲の速さで変える（`vocal_prior_ms`。速い曲 45ms・遅い曲 15ms）。決めた根拠は `tools/eval_vocal.py`
  （手元の人の譜面で一致と拾えた割合を比べる）。歌の打点の寄せ方を変える時は、これで前より悪くならないかを確かめる。
- **前の音符と続いていて、区切りの所で大きさがほとんど沈まない歌の音符は位置があやふや**（2026-11-08・docs/方針.md 6.27）: 伸ばした合唱の高さの
  1 オクターブの取り違え・ビブラートの揺れで細切れになる（The Cup of Life の頭で「ずれている感じ」）。1/4 拍の位置に置かず（`snap_vocals` の coarse）、
  寄せた先でドラム・楽器が鳴っていなければ前の音符にまとめる（`merge_phantoms`）。比べは `tools/eval_vocal.py --seg`。代わりに打点は 1 割ほど減る。
- **歌を拍に寄せる**（2026-11-15・`rhythm.vocal_pull`・docs/方針.md 6.34）: 迷った歌の打点（1/4 拍の目盛りの間）を、キック・スネアが鳴っている
  目盛りへ（ノーツは増やさない・1/4 拍まで）。区間の指示「歌を拍に寄せる」（`intent` の `vsnap`＝true 寄せる・false 寄せない）は強く（両隣の
  どちらかで鳴っていれば必ず・両隣まで）・自動（歌が目盛りからばらつく区間＝`loose_spans`）は弱く既定で入る（compose `--no-vocal-pull`）。
  compose は打点の候補（`_song_setup`）の直後に 1 回だけ寄せる＝打点を選ぶ・意思入れ・派生は寄せた候補を読む。強さは手元の人の譜面 148 曲
  （うちランク譜面 88）で決めた（`tools/eval_vocal.py --pull`・寄せ方を変えたらこれで前より悪くならないかを見る）。打点の候補の版 6（歌の打点に
  谷の浅い続きの印 `weak`）。打楽器がどの目盛りでも鳴る所（The Cup of Life の頭）ではほとんど動かない。
- リプレイ（BeatLeader の .bsor）は「切った時刻−ノーツの時刻」で、どの区間・どの打点（歌・ドラム）がずれて感じられたかの目安になる。
  ただし遊ぶ人はノーツを見て切るので、置き場所のずれは小さくしか出ない（1/4 拍ずれても −10ms 程度）。

## 曲の中身の解析で分かったこと（2026-10-22・試し・`automap/music.py`）

- 利用者の評価（人の譜面と続けて遊んで）: 置き場所は良いが、全体の流れが曲に合わない。足りないのは曲に合わせた抑揚とテーマ。今の作り方は `v0.1` の
  タグ。次はまず完全自動で曲の流れを拾うことに挑み、次点で人が別の UI で曲の流れを打ち込む（どちらも同じ「曲の流れの表」を出す形にする）。
- 和音（クロマ）は `log1p(100×振幅)` だと歪んだギターで全部の小節が似る。エネルギーの対数から**曲全体の平均の形を引いて**比べる。
- ドラムの型を拾った打点で作ると、拾い漏れ・強さの揺れで同じ型が別物になる。帯の立ち上がりの強さ（連続の値）を 1/4 拍の4か所で取る。
- 調の名前を当てる（長調・短調の重みの表）と、平行調・属調の取り違えで揺れる。転調は「前にあった小節を半音ずらした形のくり返し」で見て、
  ずらしは半音・全音だけにする（4度・5度・3度のずれでの一致は、同じ調の中の和音の並びでよく起きる）。歌のある所は歌の音名を重く見る
  （歪んだギターの和音だけだと曲C の半音上げが全音上げに見えた）。歌を入れるとメロディを1音上で繰り返す所も拾うので、6小節以上続く物だけ。
- **小節の目盛りを曲全体で1つに固定しない**: 途中に2拍の小節がある曲がある（曲E の Cメロ・曲C の転調の直前）。固定すると後ろのくり返しが
  半小節ずれて「同じ歌のサビ」が別物になり、偽の転調まで出た（利用者が耳で指摘）。`music.bar_starts` で拍ごとにたどり、短い小節を許す。
- 大きさ（dB）は音圧をそろえた曲では区間の中でほぼ一定。抑揚は「どのパートが鳴っている・抜ける」に出る（試作2 が大きさで失敗したのと合う）。
- **盛り上がりの手がかりは利用者の耳から**（曲B・`music.bar_intensity`）: 歌のエコー・コーラス＝歌の左右の広がり（サビ −12dB・Aメロ −28dB）・
  その他の楽器が増える＝鳴っている帯の数・ドラムの密度＝ドラムの大きさとシンバルの響き（打点の数ではない。サビはキックが少なく毎拍そろう）・
  ドラムの打ち方の変わり目＝歌い方が変わる直前の合図・転調の瞬間はギアが上がるがずっとではない・トランペット等の旋律楽器は歌の代わりか
  歌に重ねるかで意味が違う。**ベースは盛り上がりと関係ない（使わない）**。ドラムの「型の記号」はハイハットの刻みが似て全部同じになり役に立たなかった。
- ドラムの値をそろえる物差しは、ドラムが鳴っている小節だけで取る（無音の小節を入れるとふつうの区間どうしの差が潰れる）。
  ドラムの変わり目には中域（スネア・タム）も入れ、しきい値は固定の値にする（曲の中の上位何割で決めると、少しの差で大事な所が落ちる）。
- **音が一回途切れる所は区切り**（利用者・曲E のサビの途中の半拍の途切れ・`music.breaks`）。1/4 拍で測る（半拍だと区切りが途切れをまたいで漏れる）。
- **人の譜面（手元の 144 曲）は盛り上がりを密度と両手で出し、動きの大きさ・上の段では出さない**。同じ音楽には同じ並び（置き場所・向き）の振りを
  くり返し、途切れでは止めて戻りを両手で決め、ドラムの変わり目で並びを変える。評価の高い譜面ほど、くり返しと両手の決めがはっきりしている（6.16）。
- ブラウザの file:// のページは、音を Web Audio で加工できない（無音になる）。聞き比べは `<audio>` を4つ並べて、ずれを直し続ける。

## 試作4 で分かったこと（2026-10-25・曲の流れの表）

- ドラムの変わり目はサビ等の1小節前（溜め）に出やすい。区切りに使う時は、次の小節に別の手がかりがあればそこへ移す（ずれると同じサビが別の記号になる）。
- まとまりの長さは4小節にそろえる・くり返しの記号は転調した小節を元の調へ戻してから付ける（どちらも、しないと同じサビが別の記号になった）。
- 型はまとまりの頭からたどり直す（テーマの番号をまとまりごとに変える）＝同じ記号のまとまりは同じ並びで始まる。
- 密度は v0.1 の拾い方のままで盛り上がりに付いてくる（段階 0→3 で 4 割）。段階で打点を間引くと差が付きすぎた。盛り上がりは両手で足す。
- **テーマの選び方は曲を映していない**（作者の 57 曲で測った・6.18）: 記号の順と性格だけで決まり、どの曲もほぼ同じテーマの束を配る（上位のテーマは
  ほぼ全曲に出る）。1曲のテーマも多すぎる（15〜30 種類）。測った `tools/theme_spread.py` は除いた（docs/除いた物.md・曲どうしの似方は `tools/song_similarity.py`）。
- **曲の個性（試作5・6.19）**: 人の譜面の個性はほぼ作者の好みで、曲の特徴との関係は弱い（±0.25）。向きに沿って大きめに効かせる＝好みの決めごと。
  狙いごとに効く特徴を分ける（混ぜて平均すると曲の差が消えた）・テーマは性格ごとに主・副の2つ・斜めにする変え方は使わない（左右対称の型の
  入れ替えが斜めになり、全曲が斜めに寄った）・テーマの選び方だけでは候補の型の偏りで狙いと逆になるので、流れの計算の目標の割合も弱く入れる。
  比べの物差しは「3振りの並びの重なり」（人の譜面: 違う作者 7%・同じ作者 31%。作った4曲: v0.1 56% → 試作5 27%）。
- **曲の個性と曲の中の変化は両方見る**（6.20）: テーマを絞る・テーマに強く沿わせると、曲どうしは離れるが曲の中が単調になった（利用者「面白くない」）。
  性格ごとに6つのテーマを1小節ごとに回し（同じまとまりの中の同じ音楽の小節は同じテーマ）、テーマに沿う重みは既定に。テーマに沿う重みを
  ゆるくする・小節の音楽の記号だけでテーマを選ぶ、はどちらも曲どうしが似た。変化の物差しは1曲の中の3振りの並びの種類・ばらつき・上位10の割合。
- 試作4 の出力は `out/<曲名>.form-s1.nlmf`（土台は作業用の `out/<曲名>.compose-s1.nlmf`・書き出すフォルダ名に -4・サブタイトル「試作4」＝v0.1 と並べて遊べる）。
  試作1〜4 のコードは除いた（2026-11-09・戻し方は docs/除いた物.md）。

## テスト・実行

- 使わなくなった物（regen・rhythm・試作1〜4 の compose・聞き比べのページ・new_song・set_export 等）の手順と戻し方は `docs/除いた物.md`。
- 環境: Python 3.14 の `.venv`（`py -3.14 -m venv .venv` → `.venv/Scripts/python.exe -m pip install numpy scipy soundfile pytest pytest-xdist psutil`・
  カバレッジを測るなら pytest-cov も）。
  曲の解析（`automap/song_analysis/`）には NLM と同じ版の librosa 1.0.0・scikit-learn 1.9.1（numba 0.68.0・llvmlite 0.50.0 ほか）も入れる
  （版が違うと答えが変わり得る＝NLM は版を上げる時に採点で比べている）。解析の答えを NLM と比べる時は数として比べる（.nlmf は JS が書くので
  175 と 175.0 が混じる＝文字で比べると違って見える）。
  窓のアプリには .venv に pywebview 6.2.1（pythonnet 3.2.1・clr_loader 0.3.1・bottle・proxy_tools も入る・`.venv/Scripts/python.exe -m pip install
  pywebview`）。WebView2（Edge）で動く。テストは pywebview が無くても通る。
  音源分離は別の `.venv-sep`（PyTorch の GPU 版＋Demucs・数GB。作り方は `tools/separate.py` の頭）。
- テスト: `.venv/Scripts/python.exe -m pytest -q`（22 秒ほど・曲の解析の答え合わせを計算する回は 25 秒ほど）。作る処理の約束（振りの交互・
  マスの範囲・両手の重なり・種で決まる・テーマどおり・手拍子形にならない・合成の音から歌の音符が取れる）を確かめる。
  **曲の解析の答え合わせ（NLM と同じ答え・`tests/test_song_analysis.py`）は控えで済ませることがある**（2026-11-09 利用者「リリース前に確認が
  出来ていれば、普段は必要な所だけ流せば良い」）: 答えを変え得る物（写したコード・包みの analyze_song.py・比べる関数の sync_nlm_analysis.py・
  テストのファイル／Python とすべての部品の版／音源の中身・.nlmf の analysis／CPU・OS・計算のスレッドの数）が全部、前回計算して通った時と
  同じなら計算しない（決まった計算＝入力が同じなら答えも同じ）。どれか違う・7 日たった・環境変数 `AUTOMAP_FULL_ANALYSIS=1` なら計算する。
  控えは `.pytest_cache` の `automap/nlm_same/`。済ませたか計算したかは出力の終わりに 1 行ずつ出る。**リリースの前は必ず計算する**
  （`tools/dist/checkset.py release` の最初の段が `AUTOMAP_FULL_ANALYSIS=1` で全部のテストを流し、2 つとも「計算して NLM と同じ」でないと
  止まる）。たくさんの曲の答え合わせ `tools/sync_nlm_analysis.py check` は控えを使わない。答えを変え得る物を足したら（解析が新しく読む
  ファイル・部品）`memo_key` に足す。
  **既定で並べて流す**（`pytest.ini` の `-n auto`＝pytest-xdist）。1 本で流すと 3.5〜4 分。1 本で流すのは `-n 0`（print で追う時など・`--pdb` は
  自動で 1 本）・前回落ちた物だけは `--lf`。決まりは `tests/conftest.py`（2026-11-09 に測って決めた）:
  **働き手の数**は、全部の時は物理コアの 4/3（このPC 16。12 本より 3 秒速い）。それより多いと、一番長い曲の解析（構成・1 本で 20 秒ほど）が
  同じコアのもう片方と取り合って延び、働き手を 1 つずつ起こす分（1 つ 0.09 秒）で最初のテストまでも 3 → 4 秒以上に延びる（前に「論理コアの
  24 は少し遅かった」のはこのため。控えで済ませる回は 20・24 本でも 16 本と 1 秒も違わず、計算する回は遅くなるので 16 のまま）。選んだテストの見込み（前回の時間の合計）が 4 秒未満なら並べない・それより長ければ見込み÷3 秒の本数
  （小さいファイル 1 つに 12 本を起こすと 1 本の時の 2 倍かかった）・テストを 1 つだけ指した時も並べない。決め打ちは `-n 8` か環境変数
  `PYTEST_XDIST_AUTO_NUM_WORKERS`。**配り方**は、前回落ちた物（`.pytest_cache` の `cache/lastfailed`）を一番先に・ほかは前回かかった時間
  （`automap/durations`・全部を流すと今は無いテストを落とす）の長い順に 1 件ずつ。働き手は「走っている 1 件＋次の 1 件」を持つ（部品の決まり）
  ので、長いテストの後ろに控える次の 1 件は短いテストにする（長い物を控えさせると、構成の答え合わせの後ろに 5 秒のテストが並んで全体が延びた）
  ＝全体の長さ≒起動 3〜4 秒＋全部の時間÷働き手の数。通ったテストの `tmp_path` は消す（`pytest.ini` の `tmp_path_retention_policy = failed`・
  全部残すと終わりに 3 回前の一時フォルダ（約 2,700 ファイル）を消すのに毎回 1.4 秒かかった）。働き手の BLAS・numba のスレッドは 1 本
  （取り合いで曲の解析が 1.5 倍遅くなった。増やしても構成の解析は速くならず、eigh の答えのビットが変わる）。
  **長いテストは分けられる所で分ける**（parametrize・曲の解析はテンポと構成・置き方の指示は種類ごと）。
  **★の帯・NJS の式の決まりを確かめるテストは固定の物差し**（`pytest.mark.usefixtures('pinned_scale')`・`tests/conftest.py`）＝物差しを更新してもテストを直さなくてよい。
  **時間に頼るテストは CPU が混んでも通る形で書く**（並べると子のプロセスの起動が延び、展開の「全体で 4.4 秒未満」が落ちた → 作業の時間が
  重なっているかで見る）。新しい git worktree では曲の解析の写しが CRLF になり、git の管理外の tests/data/bs_export/rich*.nlmf も無いので
  7 つ落ちる（本体から写す）。はまりどころ: フォルダ名に日本語があると働き手が起動できない（execnet が起動の文を UTF-8 で送り、子は cp932 で
  読む）→ conftest で `PYTHONIOENCODING=utf-8`。GPU は効かない（流れの計算は答えを 1 ビットも変えない約束の Numba・曲の解析は NLM と同じ
  答えを CPU で出す約束・GPU を使う音源分離はテストに無い）。流れの計算を Numba にして（2026-11-10）テスト全部が 22→14 秒（新しい場所・
  flow_nb.py を直した後の最初の 1 回はコンパイルで 20 秒ほど延びる）。
  **カバレッジ**（どのコードがテストで通ったか・測る時だけ）: .venv に pytest-cov（7.1.0・coverage 7.17.2）。設定は `.coveragerc`（普段のテストは
  読まない）。`AUTOMAP_FULL_ANALYSIS=1 COVERAGE_FILE=<控えの場所>/.coverage .venv/Scripts/python.exe -m pytest --cov --cov-report=html:<出す場所>`
  （40 秒ほど）。並べた働き手の分も、テストが起こす子のプロセス（作業の場所をリポジトリの直下にして起こす Python）の分も入る（coverage の
  `patch = subprocess`）。写した曲の解析は報告から外してある（別に数える）。**Numba でコンパイルした関数は追えない**
  （`flow_nb.py` が 23% と出る）＝流れの計算は `NUMBA_DISABLE_JIT=1` で tests/test_flow_nb.py・test_flow_same.py だけ測る（1 分 40 秒・
  2026-11-10 に 98.6%・`-p no:cacheprovider` で前回の時間の控えを汚さない）。測った記録は **`docs/カバレッジ.md`**（測ったら節を足す）。
- 新しい曲はアプリの「＋ 曲を取り込む」（音を分ける → 曲の解析 → 元のプロジェクト → 基本設定 → 最初の譜面・docs/アプリ仕様.md 10 節）。
  Beat Saber への書き出し（カバー・書き出すフォルダ・試聴の区間）はアプリの「Beat Saber に書き出す」（22 節）。前の `tools/new_song.py`・
  `tools/set_export.py` は除いた。遊んだ後は `.venv/Scripts/python.exe -B tools/replay_check.py <リプレイのフォルダ> <曲名> --nlmf … --stems …`。
- **試作5（今の作り方・アプリと同じ）**: `.venv/Scripts/python.exe -m automap compose out/<曲>.intent-s1.nlmf --stems cache/<曲> --form --style`
  （`--form --style` は必ず付ける・無い試作1〜4 の道と比べの切り替え `--tension`・`--palette`・`--switch`・`--split`・`--follow` は除いた＝
  性格ごとのテーマ 6・小節ごと・テーマに沿う重み 1.2・0.6 に固定）。結果のファイルを土台に作り直すなら入力と `--out` に同じ結果のファイル。
  `--variant K`（別の案「案 K」＝
  小節ごとのテーマを並びの中で 1+(K−1)%5 個ずらし、案 6 からはその種で選び直した並びから。`--only` の区間・無ければ全部。意思入れの
  区間の指示 `set.variant` と同じ決まり＝`intent.variant_spec`。曲全体の種は変えない。種だけを変えても案どうしが 7〜9 割同じことがあった）。
  **流れの計算の揺らぎは曲全体で1本の乱数の列**＝どこかの打点が増減すると、その後ろの譜面がほぼ全部変わる（docs/アプリ仕様.md 11 節）。比べの物差しは docs/方針.md 6.19・6.20。
- 意思入れ: アプリが作業ファイルから表を書いて（`server.intent_table`）`... compose out/<曲>.intent-s1.nlmf --stems cache/<曲> --form --style
  --intent <表> --out out/<曲>.intent-s1.nlmf`。**元にする音（楽器など）の打点がほとんど無い区間は元のまま**（報告に出る）＝分けた音で拾えない音もある。
  「ベース」は打点の元にだけ使う（盛り上がりには使わない）。ベースの立ち上がりは目盛りより 7〜45ms 遅れて出るので、歌と同じく測って差し引く。
  **同じ振り**は打点の並びと置き方を手本の区間から写す（docs/意思入れ.md 10 節）。手はそれぞれ振りの向きを交互にするので、両手の向きの
  そろい方は片手の打点の数の偶奇で決まり、手の割り振りでは変えられない＝型に合わない所は入りの前の打点を抜く・足す。ビームサーチは
  決めた所に着いてからでは手遅れなので先読みする（`flow_nb._look_tables`・後ろから1回たどる。割り振りを並べて切り詰めると逆効果だった）。
  長い休みの後で振りの順を戻して合わせると NLM の doubleDirectional。アレンジ＝2回目・4回目…はノーツを増やした形（強い所を両手。
  両手どうしの間の片手は偶数個）。アレンジの量（`motif.extra` −1〜+2）で2つ目の形の数を変える。**形ごとの指示**: その形の区間の中に
  収まる指示はその形の全部に効く（`intent.form_set`。同じ振りの区間に付いた指示より別に付けた指示が勝つ）＝写される側の区間の指示は
  写した時に消えるので、形の手本に効かせ直してから写す（区間の指示の処理は `intent._apply_set`）。画面の形の名前（A1・B2）は
  `store.motifForms`（作る側と同じ決まり）。
- **アプリ**: `app/start.bat`（＝`.venv/Scripts/python.exe app/server.py`）→ ブラウザで合言葉付きの http://127.0.0.1:8765/#k=… が開く
  （ブックマーク・手で打った合言葉の無い URL では使えない＝画面に開き直しの案内）。止めるのは `app/stop.bat`（合言葉のファイルを読んで
  `/api/shutdown` を送る）か画面の「終わる」。bat は行の終わりを CRLF に（LF だと日本語の行を cmd が読み違えた・`.gitattributes`）。確かめは見えない Edge で
  `http://127.0.0.1:<番号>/#test&k=<合言葉>`（区間を選んで指示と量のラインの点を付けた所を写す・作業ファイルには保存しない）を `--virtual-time-budget=20000
  --screenshot` で画像に（ES modules と 3D は file:// では動かないので必ずサーバー越し）。作り直しの確かめは Python から `/api/generate` を
  呼ぶ（bash の curl は日本語の本文を UTF-8 で送らない）。
- アプリのはまりどころ: `server.py` を直したらサーバーを起動し直す（読み込み直さない。画面のファイルと作り直しの compose は毎回読む）。
  **作業ファイルに項目を足す時**: 画面の自動保存は store.js の `workBody`／`setWork` に通した項目しか書かない（通さないと次の保存で消える）・
  譜面に関係ない項目は `versions.WORK_ONLY` にも入れる（入れないと「曲の全体の設定」に数えられ、変えただけで次の作り直しが前の譜面に寄せなくなる）・
  サーバーだけが書く項目（`archived`）は `server.SERVER_ONLY`（送られた値を無視して残す）。
  **色**は app.css の :root の変数（`--accent`＝緑 #10b981・`--on-accent`＝緑の地の上の字・`--accent-text`・`--accent-soft`・上の列 `--topbar`＝BLNEXT と
  同じ・2026-11-09）だけを使い、紫などを直に書かない（薄い地は `color-mix(in srgb,var(--accent) N%,transparent)`）。
  **上の列の ★・結果のファイル・再生の操作（#play・#time・#stems・曲の音量）は preview.js の init() が 3D の中へ DOM ごと移す**（index.html の上の列に
  残っているのは移す元）。読み込み中の札は main.js の `busy(字)`（ほかの受け持ちは `app.busy`）。曲を開くのは `openSong`（後から選んだ曲が勝つ `OPEN.seq`）。
  曲を選ぶ窓は js/songpick.js（`automap-recent`・Ctrl+O・見えない `#song` は前からの口・名前などの控え `<out>/.songlist.json`）。
  確かめ: 曲を選ぶ窓 `#sptest`（=arcview・=q=字）・付けた指示と 3D の境目 `#bstest=割合`・帯の拡大率 `#zmtest`（=look）・量のラインの全部消す `#lctest`・
  展開の窓 `#xtest` の `&prep`・`&loading`・`&done`・`&pcts=…`・`&go`（写しの場所だけ）・書き出しの窓 `#bxtest`（=run・=edit・=fail・=cover・=paste も）。
  画面の大きさはブラウザの拡大ではなく「表示の大きさ」（`--u`・canvas の字と帯の高さも `UI.s` で掛ける。CSS の zoom は canvas のマウスの
  位置がずれるので使わない）。切る音は <audio> の再生位置と Web Audio の時計の差をならし、出口の遅れ（outputLatency）を先に引く。予約は 1.5 秒先まで（描き直しが止まっても鳴る）・止めた・位置を変えた時は出口ごと付け替えて取り消す（`clickCancel`）。画面の覚え（`lsGet`・`lsSet`）はアプリの設定の `ui_prefs`（`/api/prefs`）にも持つ（ブラウザの覚えは番号ごと＝窓のアプリが別の番号で開くと消えた）。
- 型のライブラリ: `.venv/Scripts/python.exe -I tools/library_build/fetch.py all --skip-local`（取る）→ `... build_db.py`（作る・1 分足らず）→
  `... make_dist.py`（配布用・元と同じ答えかも確かめる）→
  `automap.library_db.export_themes(filters, out_path)`。場所は `app/config.local.json` の `library_root`（生データ）・`library_db`（データベース）・
  `custom_levels`・`nlm_rating_exe`。一致のテスト（`tests/test_library_db.py`）は、データベースを作った後に手元の譜面が変わると飛ぶ（作り直す）。
  はまりどころ: Windows の `multiprocessing` は子が台本を読み直すので、Pool を使う台本は `if __name__ == '__main__'` の守りが要る
  （守りの無い試しの台本で子が増え続けた）。`python -I` では台本のフォルダが `sys.path` に入らないので自分で足す。
  作る側はランク譜面だけを使う（2026-11-09・前の「今の型」＝`cache/themes.json` は除いた）。データベースには統計・比べの道具のために
  手元の譜面も登録する。手元の譜面には自分で書き出した自動の譜面も入っている → ライブラリでは既定で除く（`include_own=True` で入れる）。
  見分けは確かな印で（2026-11-09・名前の型だけではアプリの書き出しが人の譜面として入っていた・`build_db.own_reasons`・docs/ライブラリ仕様.md 6.3）:
  Info.dat の ANP の印・プレイリストの ANP の行・作業の場所の .nlmf の書き出すフォルダ名・書き出しの記録・設定の `library_own`（フォルダ名の型・
  「!」の型は何が当たっても除かない＝手で打った譜面）。作る前の一覧は `build_db.py --list-own`。`library_themes.py` のコマンドには入る。
  **つなぐ時の注意は docs/ライブラリ仕様.md 6.7**: ランク譜面だけにするのは `sources=['ranked']`（省略は手元のランクでない譜面と混ざる）・
  ランクかどうかは版の hash で見る（`maps.ranked`・難易度ごとは `diffs.bl_ranked`）・ランクの一覧は取った日の物（取り直して作り直す）。
- 人の譜面との比べ: `tools/library_music.py pick|measure`（6.16）・曲どうしの似方: `tools/song_similarity.py`（6.22）。
  多くの曲の音を分けるのは `tools/separate.py --list <一覧>`（モデルの読み込み1回・済んだ曲は飛ばす・探す用は `--shifts 1` で速く）。
- NLM で確かめる: NLM の `.venv-build` の Python で `tools/nlm_project.py check <.nlmf>`（環境変数 `NLM_ROOT`＝NLM の場所・`PYTHONDONTWRITEBYTECODE=1`
  ＝NLM のフォルダに何も書かない）。曲から .nlmf を作るのは `make`（1曲 1.5 分）。**make を3つ並べて動かすと、ページの読み込みが途中で切れたり
  解析が10分で終わらなかったりして失敗する曲が出た**（53 曲で3曲）→ 失敗した曲は1つずつやり直す（全部成功した）。
- `cache/`（分けた音・打点の候補・テーマ）と `out/` は git の管理外（曲・人の譜面から作った物）。
- テスト素材に他人の譜面・曲を入れてコミットしない（再配布になる）。

## 決めていないこと

- ライセンスは GPLv3 でよい（2026-10-25 利用者。NLM の 3D・曲の解析を写すため。BeatLeader の解析・bsmap から持ってくる分は MIT・Demucs は MIT）。
  名前は Auto Note Plotter（ANP）に決めた（2026-11-03）。`tools/separate.py` と音を分けるパックを入れる道具だけ MIT（PyTorch の
  NVIDIA・Intel の部品と組み合わせるため・本体の GPLv3 のコードを読み込ませない）。
- NAS への登録（後で利用者が管理者アカウントで作る）・GitHub への公開（利用者の指示がある時だけ）。
- 利用者の決めごと（docs/方針.md の「決めてほしいこと」）。
