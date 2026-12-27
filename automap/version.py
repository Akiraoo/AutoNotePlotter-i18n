# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""Auto Note Plotter の版（docs/アプリ仕様.md 21 節・2026-11-03）。版の番号の出どころはここだけ。

- VERSION: 今の版（v〇.〇.〇）。配布物を作る tools/dist/build_embed.py が build-info.json・配布 zip の名前・update.json に入れる。
  アプリの更新（app/update.py）は、これと GitHub の最新リリースの update.json の版を比べる。
- CHANGES: 版ごとの変更点（新しい順・利用者に見せる短い文）。update.json の notes になり、更新の窓で「今の版より新しい版」の分を見せる。
  版を上げる時は VERSION を変え、CHANGES の頭にその版の行を足す（build_embed.py は頭の版が VERSION と違うと止まる）。
  **版は公開したらすぐ次の番号に上げ、その番号で開発する**（2026-11-15 利用者・blnext と同じ・v1.0.0 の公開の後に v1.0.1 にした）: 上げる時は
  CHANGES の頭に空の行（その版・[]）を足す。利用者に関係する直しをしたら、その時にここへ 1 行足す（公開の時に書き漏らさないため）。空のまま
  公開しようとすると tools/dist/make_public.py が止まる（docs/リリースノート.md にその版の節が無い時も）。普段のテスト・確かめの配布物は空でも通す。
  上げないと、普段使いのアプリが公開版と同じ番号で中身が違い、記録・不具合の報告で見分けられない。
  1 行は日本語の文か、('日本語の文', '英語の文') の組（2026-12-05・多言語）。組にした版は update.json の notes に en（英語の並び）も入り、
  更新の窓は日本語以外の言語の時に en を出す（英語の無い行・en の無い版は日本語）。これからの版は組で書く。古い版のアプリは ja だけ読む。
  並びは note_texts・has_en で取り出す（tools/dist/build_embed.py の release_notes）。

- URGENT・NG: リリースした後に問題が分かった時の印（2026-11-03 利用者と決めた・docs/アプリ仕様.md 21 節）。build_embed.py が update.json の
  urgent・ng に書き、どの版のアプリも確かめのたびに読む（app/update.py）。**足した物は消さない**（update.json は最新のリリースの 1 つだけが
  読まれる＝新しいリリースにも前の NG を書き続ける）。リリースを作り直さずに足す時は、ここを直して
  `build_embed.py --refresh-manifest <最新のリリースの update.json>` で作り直した update.json を最新のリリースに差し替える（tools/dist/README.md）。

★版をまたぐ約束（app/update.py の頭）: 版の形は v〇.〇.〇（数字 3 つ・後ろに何も付けない）。古い版のアプリはこの形の版しか読めない。
  tools/dist/build_embed.py の --version（確かめ用）は配布物の中のこのファイルの VERSION の行を書き換える＝その行の形（行の頭の VERSION ＝ 引用符で囲んだ版）を変えない。
"""

VERSION = 'v2.1.1'

CHANGES = [
    ('v2.1.1', [   # 作っている途中（公開する時までに、利用者に関係する直しを 1 行ずつ）
        ('曲の終わりの、無音・小さな音・もうノーツの無い所を切れるようにしました（下の帯「全体」の左の「✂ 終わりを詰める」）。音が小さくなった所・'
         '最後のノーツの後・手で決めた所から選べ、フェードアウトを付けて試聴できます。再生と Beat Saber に書き出す曲が短くなり、元の音源のファイルは'
         '変えません（いつでも元の長さに戻せます）。NLM の「終わりを詰める」と同じ形なので、どちらで詰めても、もう片方でも詰めて見えます',
         'You can now cut the silence, the quiet sound or the part with no more notes off the end of a song (“✂ Trim song end”, to the left of the '
         '“Overview” at the bottom of the timeline). Choose where it gets quiet, a time after the last note, or a point set by hand, add a fade-out, and hear '
         'it before you decide. Playback and the song exported to Beat Saber become shorter; the original audio file is not changed, and you can restore '
         'the original length at any time. It is stored the same way as “Trim song end” in NLM, so a trim made in one app also shows in the other'),
        ('画面の言語に中国語（简体中文・繁體中文）を足しました（訳: Akiraoo さん）。新しく増えた文など、まだ訳の無い所は英語で出ます',
         'Added Chinese (Simplified and Traditional) to the display languages (translated by Akiraoo). Texts not translated yet are shown in English'),
        ('型の元にするランク譜面を少し見直しました（約 3%）。今ある曲も、次の作り直しで譜面が少し変わることがあります',
         'Adjusted the ranked maps used as pattern sources a little (about 3%). Existing songs may change slightly the next time you regenerate them'),
        ('同梱の Python（3.14.11）と部品を、安全の直しを含む新しい版にしました。使い方と譜面の作り方は変わりません',
         'Updated the bundled Python (3.14.11) and components to newer versions that include security fixes. Nothing changes in how you use the app or in how maps are made'),
    ]),
    ('v2.1.0', [   # 2026-12-15 に公開した（重ねた歌・手ごとの最初のノーツ・部品を NLM と共通で使う準備）
        ('声を重ねて歌う所（ハモり・重ね録り・合唱のサビなど）でも、歌に合わせてノーツを置くようにしました（前は歌を拾えず、ドラムの拍に'
         '置いていました）。リズムをそろえる時も、はっきりした歌のノーツを消しません。今ある曲も次の作り直しで譜面が変わり、ノーツが増えて'
         '難しくなる曲があります',
         'Notes now follow the vocals where voices are layered (harmonies, overdubs, choruses sung by several voices); before, those vocals were missed '
         'and the notes followed the drums instead. Evening out the rhythm no longer removes clear vocal notes either. Existing songs change '
         'the next time you regenerate them, and some get more notes and become harder'),
        ('左右の手それぞれの曲の最初のノーツを振り下ろしの向きにし、両手が交差した形で始まらないようにしました（振り上げから始まると'
         '切り損ねやすかったため）。今ある曲は「全部作り直す」で直ります（「変えた所だけ作り直す」は前の譜面に合わせるので、前の始まり方が'
         '残ることがあります）',
         "Each hand's first note in a song now swings downward, and the hands no longer start crossed (starting with an upswing made the "
         'first notes easy to miss). Existing songs get this with “Regenerate all” (“Regenerate changed parts only” follows the previous map, '
         'so the old start may remain)'),
        ('テンポが途中で揺れている曲を取り込んだ時に知らせるようにしました（ANP は 1 つの BPM で作るので、途中からノーツが音と合わなくなる'
         'ことがあります・取り込みは止めません）',
         "When an imported song's tempo drifts, the app now tells you (ANP builds a chart with a single BPM, so the notes can drift away "
         'from the music partway through; the import still goes on)'),
        ('古いソフトでタグを付けた MP3 の曲名・アーティストが文字化けしていたのを直しました（Shift_JIS のタグを読み直します）',
         'Fixed garbled titles and artists of MP3 files tagged by older software (Japanese Shift_JIS tags are now read correctly)'),
        ('曲を 4 つの音に分ける部品を、これから NLM（Non-Linear Mapper）と 1 つだけ置いて一緒に使えるように、ANP の側の準備を先に'
         '入れました（NLM がこの仕組みに対応した版を出すと使えるようになります・今の NLM では何も変わりません）。準備の窓から部品を'
         '消せるようにもしました',
         'ANP now has its side ready for sharing the component that splits songs into four parts with NLM (Non-Linear Mapper) in the future, '
         'with only one copy on your PC (it takes effect once NLM releases a version that supports it; nothing changes with the current NLM). '
         'You can also remove the component from the setup window'),
    ]),
    ('v2.0.0', [   # 2026-12-09 に公開した（多言語対応・振りにくさの段・ドラムで両手・くり返しのセット・手本の箱）
        ('画面を英語にできるようにしました。最初の言語は Windows の表示言語で決まり（日本語の Windows は日本語・それ以外は英語）、'
         '「準備と設定」の「6. 言語」で切り替えられます。訳す人が作った言語パック（JSON のファイル 1 つ）をインストールすると、ほかの言語も選べます',
         'The screen can now be shown in English. The first language follows the Windows display language (Japanese on a Japanese Windows, '
         'English otherwise), and you can switch it in “Setup” → “6. Language”. Installing a language pack made by a translator (a single JSON '
         'file) makes other languages available as well'),
        ('日本語を打てない人のために、NLM のクリップ・マーカーの名前に書く日本語の字に英数字の別名を足しました（「固定」＝#keep・「ここから」＝#fromhere・'
         '「ドラム」＝#drums・「歌」＝#vocals・コメントの頭の「※」＝//）。作り直しの報告・作業の記録など、一部の文は日本語のままです',
         'For people who cannot type Japanese, the Japanese words written in NLM clip and marker names now have ASCII aliases (「固定」 = #keep, '
         '「ここから」 = #fromhere, 「ドラム」 = #drums, 「歌」 = #vocals, 「※」 at the start of a comment = //). Some texts, such as the report '
         'after regenerating and the work logs, are still in Japanese'),
        ('マーカーの名前の「ドラム」「歌」は、名前がその言葉だけか、空白・記号で区切った一語の時だけ印として読むようにしました（「ドラムソロ」は印にならない・印にしたい時は「サビ ドラム」のように区切って書く）',
         'The words 「ドラム」 (drums) and 「歌」 (vocals) in marker names are now read as marks only when the name is just that word or the word is '
         'separated by spaces or symbols (「ドラムソロ」 is not a mark; to make it a mark, separate it as in 「サビ ドラム」)'),
        ('曲の中ですぐ後ろにくり返す所（同じフレーズの 2 回目など）を見つけ、2 回目を 1 回目の左右逆（手を入れ替えた鏡写し）で置くようにしました'
         '（くり返しのセット）。2 回目の終わりだけアレンジが違う所は合う所までを左右逆にします。今ある曲は次の作り直しで「作り方が新しくなった」と出て、'
         '曲の全部が作り直されます',
         'Finds places where the music repeats right away (such as the second time of the same phrase) and places the second time as a mirror of the '
         'first (hands swapped) (repeat sets). When only the end of the second time is arranged differently, it mirrors up to where they match. '
         'Existing songs show “The generation method has been updated” on the next regeneration, and the whole song is regenerated'),
        ('区間の指示「量 +1・+2」でノーツを増やせなかった時に、訳（歌の音符が足りない など）と増やし方（元にする音にドラム・ベース・その他の楽器を足す）を、'
         '付けた指示の一覧・帯・指示の欄に出すようにしました。全体の量のラインは、量の指示を付けた区間にも掛かるようになりました',
         'When the section instruction “Density +1/+2” could not add notes, the reason (e.g. not enough vocal notes) and how to add more (add drums, '
         'bass or other instruments to the source sounds) are now shown in the Instructions list, the tracks and the instruction panel. The overall '
         'density line now also applies to sections with a density instruction'),
        ('区間の指示「振りの速さの上限 −1」の区間では、すぐ隣（0.2 秒以内）に打点のある両手同時を片手にするようにしました'
         '（打つタイミングは変わらず、ノーツが少し減ります・両手の指示を付けた区間は両手のまま）。それでも守れなかった所は報告に出ます',
         'In sections with the instruction “Speed limit −1”, doubles with another hit right next to them (within 0.2 s) are now made '
         'single-handed (the hit timing stays the same and there are slightly fewer notes; sections with a doubles instruction keep doubles). Places '
         'that still break the limit are listed in the report'),
        ('難易度の展開で作る難易度でも、くり返しの 2 回目が 1 回目の左右逆になるようにしました（1 回目と 2 回目の同じ所を間引く・足す）',
         'Difficulties made with “Create difficulties” also mirror the second time of a repeat (notes are thinned out or added at the same places in '
         'the first and second time)'),
        ('再生中に目盛り・帯をクリックして位置を動かした時、歌・ドラムなどの音がずれたり途切れ続けたりして、ノーツと合わなくなることがあったのを直しました'
         '（切る音が早く鳴るのも直しました）',
         'Fixed vocals, drums and other stems sometimes drifting or cutting out (no longer matching the notes) after clicking the ruler or a track to '
         'move the position during playback (also fixed hit sounds playing early)'),
        ('振りにくさ +3 の説明の字を実際の数に合わせました（上の段の振り下ろしはごく少し・横の振りは振りの 1〜3%）',
         'The description of tech level +3 now matches the actual numbers (very few top-row downswings; side swings are 1–3% of swings)'),
        ('基準の難易度を作り直した後、展開した難易度が前の作り方のまま残っている時に知らせるようにしました（未反映の知らせ・展開の窓の札・'
         '書き出しの窓の注意）。「難易度を展開」で作り直すとそろいます',
         'After regenerating the base difficulty, you are now told when derived difficulties are still made the old way (the pending-changes notice, a '
         'tag in the Create difficulties window and a note in the export window). Regenerating them with “Create difficulties” brings them in line'),
        ('前の版で付けた指示のうち今の版で除いた物（型の幅・型の変わり方・腕の高さの上げる側・★の帯）は、消さずに「除いた指示（今は効かない）」の'
         '札で見えるようにしました。「ここから」のマーカーや「この区間だけ作り直す」の後に、曲の一部が前の作り方のまま残っている事も知らせます',
         'Instructions from earlier versions that this version removed (pattern range, pattern variety, the raising side of arm height, ★ band) are '
         'not deleted but shown with a “Removed instructions (no effect now)” tag. You are also told when part of the song is still made the old way '
         'after a “#fromhere” marker or “Regenerate this section”'),
        ('ノーツの置き方を新しい作りにしました: 手本の譜面のうち、メロディ・ほかの楽器・ドラムの運びが近い所の置き方から型を選び（手本の箱）、'
         '曲ごとに決めたドラムの音（ほとんどの曲はスネア）が鳴っている所に両手を置きます。今ある曲は次の作り直しで曲の全部が新しい作りになります',
         'New way of placing notes: patterns are chosen from how reference maps place notes where the melody, other instruments and drums move in a '
         'similar way (reference pattern table), and doubles are placed where the drum sound chosen for each song (the snare for most songs) plays. '
         'Existing songs are made entirely the new way on the next regeneration'),
        ('量の目安でノーツを増やす時は、両手も同じ割合で増やすようにしました（減らす時と、量の目安が「自動」の曲は今のまま）',
         'When the target density adds notes, doubles are now increased by the same ratio (lowering the density, and songs whose target density '
         'is “Auto”, work as before)'),
        ('新しい作りに使う手本の表（手本の箱の表）をアプリに同梱しました（ダウンロードが約 23MB・インストール後が約 132MB 増えます）。'
         '「準備と設定」の「4. 型のライブラリ」と「量と難しさ」の窓の頭に表の様子が出て、無い・版が合わない時は知らせます',
         'The reference pattern table used by the new way of making maps is now bundled with the app (the download grows by about 23 MB and the '
         'installed size by about 132 MB). Its status is shown in “4. Pattern library” of Setup and at the top of the Density & difficulty window, '
         'which tell you when it is missing or the wrong version'),
        ('「ライブラリ」の窓を「量と難しさ」にしました（量の目安と振りにくさだけ）。年・難易度・型の頻度・外れの割合の欄を外し、型を取る譜面と'
         '型の珍しさは振りにくさの段で決まります（段 0 は今までの既定と同じ・年は全部）。前に選んでいた年・型の頻度などは読む時に外れ、外れの割合はどの人も 10% になります。'
         '取り込みの基本設定も「量と難しさ」に、難易度の展開の行は量と振りにくさだけになり、型が少ない時に作る前に聞いていた窓も無くなりました',
         'The “Library” window is now “Density & difficulty” (target density and tech level only). The year, difficulty, pattern frequency and wildcard '
         'ratio fields were removed; which maps patterns come from and how rare they are is decided by the tech level (level 0 is the same as the old '
         'default, all years). Previously chosen years, pattern frequencies, etc. are dropped when loaded, and the wildcard ratio is now 10% for everyone. The basic settings of Import song are also '
         '“Density & difficulty”, each row of Create difficulties has only density and tech level, and the question asked before making maps with few '
         'patterns is gone'),
        ('区間の指示の「元にする音」「量」で打点を選び直した区間にも、指示の無い所と同じ決め方で両手が入るようにしました（前は片手だけになっていた。'
         '「両手」「スネア」「キック」の指示がある区間はそちらが決めます）',
         'Sections whose hit timings were re-picked with the “Source sounds” or “Density” instructions now get doubles decided the same way as sections '
         'without instructions (before, they were single-handed only; sections with a “Doubles”, “Hit on snare” or “Kick accents” instruction '
         'follow that instruction)'),
        ('区間の指示の「型の変わり方」と「腕の高さ」の上げる側、マーカーの★・静の効きを除きました（効きが小さかったため。前に付けた物は読む時に'
         '外れます。マーカーの名前の★・静は区間の名前に入らないまま）。腕の高さは「下げる」だけのボタンになりました',
         'Removed the section instructions “Pattern variety” and the raising side of “Arm height”, and the effect of the ★ and 静 markers (their effect '
         'was small; ones added before are dropped when loaded, and ★ and 静 in marker names still do not go into section names). Arm height now has a '
         '“Lower” button only'),
        ('区間の指示の「型の幅」と、別の案の「ごく珍しい型まで広げて」を除きました（効き方がはっきりしなかったため。前に付けた物は読む時に外れ、'
         '作り直しても効きません）',
         'Removed the section instruction “Pattern range” and the alternative “Widen to very rare patterns” (their effect was unclear; ones added '
         'before are dropped when loaded and have no effect when regenerating)'),
        ('コメントだけの区間の指示で、同じ音楽の区間のくり返し・続けて左右反転が止まり譜面が変わっていたのを直しました。'
         '休みの区間の終わりにノーツが 1 つ足されることがあったのも直しました',
         'Fixed comment-only section instructions stopping the repeat of same-music sections and consecutive mirroring, which changed the map. Also '
         'fixed a note sometimes being added at the end of a rest section'),
        ('置き方の作り方が前に作った時と変わった曲は、「変えた所だけ」でも曲の全部を今の作り方で作り直すようにしました（前の譜面と'
         '混ざらないように）。まだ前の作り方の曲は、未反映の知らせと作り直す時の窓に「作り方が新しくなった」と出ます',
         'Songs whose way of placing notes changed since they were last made are now regenerated entirely the current way even with “Changed parts '
         'only” (so that they are not mixed with the previous map). Songs still made the old way show “The generation method has been updated” in the '
         'pending-changes notice and in the regenerate window'),
        ('全部作り直した直後に「変えた所だけ」で作り直すと、自動の同じ振りの写す側から曲の後ろの手が入れ替わることがあったのを直しました'
         '（全部作り直す時に、写す側を手本の今の置き方にそろえます）',
         'Fixed hands in the later part of a song sometimes swapping on the copying side of automatic same swings when using “Regenerate changed parts only” '
         'right after “Regenerate all” (Regenerate all now aligns the copying side with the current placement of its model)'),
        ('「この区間だけ作り直す」の後に「変えた所だけ」で作り直すと、区間の外の続けて左右反転と短い往復が曲の全部から消え、譜面の 4 割ほどが'
         '変わっていたのを直しました',
         'Fixed consecutive mirroring and short back-and-forth patterns outside the section disappearing from the whole song (changing about 40% of '
         'the map) when using “Regenerate changed parts only” after “Regenerate this section”'),
        ('振りにくさの段に、横の振りと両手同時の斜めのずれも入れました（+2 から両手同時の斜めのずれを少し、+3 で横の振りも少し）。'
         '振りにくさの欄の下に、段ごとに何が減って何が入るかの表を出します（量と難しさの窓・取り込みの基本設定・難易度の展開の窓）',
         'Tech levels now also cover side swings and skewed doubles (from +2 a few skewed doubles, and at +3 a few side swings '
         'as well). Below the tech level field, a table shows what each level removes and adds (Density & difficulty window, basic '
         'settings of Import song, Create difficulties window)'),
        ('★の隣に内訳（Pass・Tech・Acc）を出すようにしました（3D の右上の★と、難易度の展開の窓の表）',
         'The breakdown (Pass, Tech, Acc) is now shown next to ★ (the ★ at the top right of the 3D view and the table in the Create difficulties '
         'window)'),
        ('★を測っている間、★の欄が消えていたのを直しました（「測っている…」と出ます）',
         'Fixed the ★ field disappearing while ★ is being measured (it now shows “measuring…”)'),
        ('「振りにくさ」（−2 かなり素直〜+3 よく動く）を選べるようにしました（曲全体は量と難しさの窓・難易度の展開の派生ごと・区間の指示。'
         '移動・曲がり・上の段・両手の高さの違いの出し方が変わります）。前の「置き方の難しさ」と★の帯の欄の代わりで、前の設定は読み替えます',
         'You can now choose the “Tech level” (from −2 Very simple to +3 Very lively) for the whole song in the Density & difficulty window, per '
         'derived difficulty in Create difficulties, and as a section instruction. It changes how movement, bends, the top row and height differences '
         'in doubles are used. It replaces the former “Placement difficulty” and ★ band fields; previous settings are converted'),
        ('区間の指示に「手の開き」（狭く／広く）を足しました（両手が同時に左右の外へ開く所を減らす・増やす）',
         'Added the section instruction “Hands apart” (narrow / wide) to reduce or increase places where both hands open outward at the same time'),
        ('上の段で振り下ろす置き方・上の段が同じ手で続く置き方を避けるようにしました（決めの型も）。曲ごとのマスの使い方の癖を強めて、'
         '曲どうしが似にくくしました',
         "Top-row downswings and the same hand staying in the top row are now avoided (in signature moves too). Each song's habits in using the "
         'grid are stronger, so songs look less alike'),
        ('小節ごとに型が替わる時、前の型を 1 周の途中までしか使っていなければ、次の小節（2 小節先まで）で続けて最後まで使うようにしました',
         'When the pattern changes from one bar to the next and the previous pattern was used only partway through its cycle, it now continues to the '
         'end in the following bars (up to 2 bars ahead)'),
        ('同じまとまりの中では、隣の小節で同じ手のノーツの位置が大きく飛ばないように、前の小節の位置に弱く寄せるようにしました',
         'Within the same part of a song, notes for the same hand are now gently pulled toward their positions in the previous bar so they do not jump '
         'far between neighboring bars'),
        ('型を★の帯で絞らず、★全部から選ぶようにしました（★の帯の欄を外しました・前に★の帯を選んでいた曲も次の作り直しから'
         '★全部・難易度の展開の派生も同じ）',
         'Patterns are no longer narrowed down by ★ band but chosen from all ★ (the ★ band field was removed; songs that had a ★ band selected use all '
         '★ from the next regeneration, and so do derived difficulties)'),
        ('区間の指示（元にする音・量）で選んだ打点が、振りの向きを合わせる自動の調整で抜かれていたのを直しました'
         '（指示の打点は残し、代わりにその前の自動の打点を抜きます）',
         'Fixed hit timings picked by section instructions (source sounds, density) being removed by the automatic adjustment that aligns swing '
         'directions (instruction hits are kept and the automatic hit before them is removed instead)'),
        ('区間の指示の「元にする音・量」は、音の強さをその区間の中で比べるようにしました（静かな所で鳴っている音も拾います）',
         'The section instructions “Source sounds / Density” now compare sound strength within that section (sounds in quiet parts are picked up too)'),
        ('区間の指示の「元にする音」を重ねて選べるようにしました（歌＋ドラム＋ベースなど・「歌＋ドラム」のボタンもそのまま）',
         'You can now combine several “Source sounds” options in a section instruction (e.g. vocals + drums + bass; the “Vocals + Drums” button '
         'remains)'),
        ('付けた指示は、帯「意思入れ」で端をドラッグして長さを、真ん中をドラッグして位置を変えられます（拍の頭にそろう・Alt で小節の頭）',
         'Instructions can be resized by dragging their edges and moved by dragging their middle on the “Intent” track (snaps to beats; Alt snaps to '
         'bar starts)'),
        ('ふつうの指示どうしは重ねて付けられなくしました（帯「意思入れ」は上の段＝ふつうの指示・下の段＝同じ振り。前に重ねた指示には印が出ます）',
         'Normal instructions can no longer overlap each other (on the “Intent” track, the upper row is for normal instructions and the lower row for '
         'same swings; overlapping instructions made before are marked)'),
        ('帯をスクロールした時に、ドラム・ベースなどの細い線の形が少しずつ変わって見えたのを直しました（表示を画面の点の目盛りにそろえて描く）',
         'Fixed the thin lines of drums, bass, etc. appearing to change shape slightly while scrolling the tracks (they are now drawn aligned to '
         'screen pixels)'),
        ('つながっているドライブのどれかが応答しない時に、Beat Saber に書き出す窓が「読んでいます…」のまま開かなかったのを直しました'
         '（応答しないドライブは候補から外し、そのドライブを選んでいる時はそう知らせます）',
         'Fixed the Export to Beat Saber window staying at “Loading…” and not opening when one of the connected drives did not respond (unresponsive '
         'drives are left out of the choices, and you are told when the selected one does not respond)'),
        ('難易度の展開: 「作り直す」の「全部」をチェックボックスにしました（全部付いている時に押すと全部外れる＝特定の難易度だけ作り直しやすく）',
         'Create difficulties: “All” under “Regenerate” is now a checkbox (clicking it when everything is checked unchecks everything, making it '
         'easier to regenerate only certain difficulties)'),
        ('難易度の展開: 結果の表の「崩れ」「NLM の警告」の数字にマウスを重ねると中身と場所が、押すと場所の一覧が出ます'
         '（「見る」でその難易度のその所へ移る）',
         'Create difficulties: hovering over the “Parity breaks” and “NLM warnings” numbers in the results table shows what and where, and clicking them '
         'lists the places (“View” jumps to that place in that difficulty)'),
        ('チュートリアル（9 章）と README に、BeatSaver に上げる時の申告の案内を足しました（書き出した譜面に入る印・アップロード画面で選ぶ所）',
         'Added guidance on declaring when uploading to BeatSaver to the tutorial (chapter 9) and the README (the mark included in exported maps and '
         'what to choose on the upload screen)'),
        ('切りやすさの決まり: 既定で、真横（← →）に切る振りと、両手同時の 2 本の向きが 45°・135° ずれる組（↓ と ↘ など）を入れないようにしました'
         '（型にある横は隣の斜めに変えて使う）。振りにくさの段（+2・+3）で曲全体を、区間の指示「横の振り」「両手の向き」でその所だけ変えられます',
         'Ease-of-swing rules: by default, purely sideways swings (← →) and doubles whose two directions differ by 45° or 135° (such as ↓ and ↘) are '
         'no longer placed (side swings in patterns are changed to the neighboring diagonal). You can change this for the whole song with tech '
         'levels (+2, +3) or for one place with the section instructions “Side swings” and “Double angles”'),
        ('曲のくり返しの見分け（同じ音楽の小節）を、今の歌の拾い方から作り直すようにしました（前に取り込んだ曲の一部は、古い歌の拾い方から作った物の'
         'ままでした）。PC のコアの数で曲の中身が変わらないようにもしました。次の作り直しで、どの曲も 1 回だけ曲の中身を計算し直します',
         'Repeat detection in songs (bars with the same music) is now rebuilt from the current way of picking up vocals (some previously imported '
         'songs still used the old way). The song analysis also no longer depends on the number of CPU cores. Every song recalculates its analysis '
         'once on the next regeneration'),
        ('リプレイの画面で Ctrl+Alt+I を押した時などに、外のサイトから開発用の道具を読み込まないようにしました',
         'The replay screen no longer loads developer tools from an external site when you press Ctrl+Alt+I, etc.'),
        ('中の部品を新しい版にしました（numba 0.68.1・音を分ける部品のインストールに使う pip 26.3 など）。作る譜面は変わりません',
         'Updated internal components (numba 0.68.1, pip 26.3 used to install the stem separation component, etc.). Generated maps do not change'),
        ('音を分ける部品の filelock を 4.3.3 にしました（4.2.7 に見つかった既知の脆弱性の直し・音を分ける時には使わない所）。前の版でインストールした人には'
         '「準備と設定」でおすすめの更新として知らせます（今のままでも使えます・ダウンロードは約 2MB）',
         'Updated filelock in the stem separation component to 4.3.3 (fixes known vulnerabilities found in 4.2.7, in parts not used when separating '
         'stems). If you installed the component with an earlier version, “Setup” tells you about a recommended update (it still works as is; about '
         '2 MB to download)'),
        ('左下の欄のリプレイ: アプリの窓を隠している間（最小化・ほかの窓の後ろ）に出た「BL のリプレイアプリが 25 秒たっても読み込めていません」の'
         '知らせが、窓を前に出して読み込めた後も残っていたのを直しました',
         'Replay panel (bottom left): the notice “The BL replay app has not loaded after 25 seconds”, shown while the app window is hidden '
         '(minimized or behind other windows), stayed on screen even after the window came back and the replay loaded. Fixed'),
        ('アプリの設定の読み書きが重なった時の不具合を直しました。ごくまれに、その一瞬だけ設定が空に見えて、左下の欄のリプレイが'
         '「リプレイが見つかりません」で開けない・画面の覚え（3D の視点など）が消える・設定を保存できない、といった事が起きていました'
         '（2 つの保存がちょうど重なると、設定のファイルが壊れるおそれもありました）',
         'Fixed problems when the app reads and writes its settings at the same moment. Very rarely, the settings looked empty for an '
         'instant, so the replay panel (bottom left) failed with “Replay not found”, remembered screen settings (such as the 3D view) were '
         'lost, or settings could not be saved (two saves at exactly the same moment could also corrupt the settings file)'),
        ('アプリがもう動いている時にもう一度起動すると、2 つ目は開かずに、動いている方の窓を前に出すようにしました（前は「もう1つ開きますか？」と聞き、'
         '2 つ開くと同じ設定と作業フォルダを同時に書いて、片方の変更が消えることがありました）',
         'Starting the app again while it is already running no longer opens a second one; the window of the running app comes to the front '
         'instead (before, it asked “Open another one?”, and with two open, both wrote the same settings and work folder at the same time, so '
         'changes made in one of them could be lost)'),
    ]),
    ('v1.1.0', [   # 2026-11-22 に公開した（利用者「1.1.0 で公開したい」・前は v1.0.1 として直しを溜めていた）
        'Beat Saber に書き出した譜面を BeatSaver に上げると受け付けられなかったのを直しました（難易度のファイルに必須の項目が足りなかった）',
        '型の選び方を「くじ」にしました（元の音源を種にしたくじ＝同じ曲なら同じ結果・盛り上がる所ほど珍しい型・外れの割合はライブラリの窓で）。'
        '取り込みの最初の譜面・難易度の展開の派生・区間の「ごく珍しい型まで」「★の帯」・決めも同じくじで選び、派生にも「決め」が入ります',
        '更新した後の最初の作り直しは、指示を変えていなくても置き方が 2〜3 割ほど変わります（型の選び方が変わったため・打点は変わりません）',
        '型のライブラリに ScoreSaber だけのランク譜面も入れました（型の出どころは BeatLeader＋ScoreSaber のランク譜面）',
        '型の頻度を 5 段（定番・よくある・やや珍しい・珍しい・ごく珍しい）から選べるようにしました（難易度の展開の派生ごとにも）',
        '難易度の展開: 派生ごとの★の帯に「全部」を足しました。派生の型の範囲の既定は、くじで実際に使える型の数で決めます'
        '（易しい難易度は、★の高い譜面の型を借りる前に易しい譜面の型を使います）',
        '型が少ない設定で作る時は、作る前に知らせて「このまま作る」かを聞きます（同じ設定の間は一度だけ）',
        'Beat Saber への書き出し: 書き出す印の無い難易度もチェックすれば書き出せます（前は止まった）。同じ名前のフォルダがもうある時に知らせます。'
        '曲のフォルダを選び直すとプレイリストの一覧も出し直します',
        'Shift＋1〜4（パートのボタンは Shift＋クリック）で、そのパートだけ鳴らせるようにしました（前は効かなかった）',
        '作り直す時に聞く窓で、「変えた所だけ」でも全部が変わる時はその訳を出します。更新の窓に要る空き容量を出します。帯の名前にマウスを乗せると説明が出ます',
        '画面の説明の字の間違いを直しました（量のラインの範囲・型の頻度・NJS・派生を見ている間の説明など）。区間の「珍しい型まで」は「ごく珍しい型まで」に名前をそろえました',
        '履歴の窓で、名前の長い版（難易度を展開した版など）があると、右端の「☆」「消す」が窓の外に隠れたのを直しました',
    ]),
    ('v1.0.0', [
        '最初の公開版',
        'アプリの更新の仕組み（起動時に新しい版を確かめる・「更新」の窓から更新する）',
    ]),
]

def note_texts(items, lang='ja'):
    """CHANGES の 1 つの版の行の並び → その言語の文の並び（行は日本語の文か (日本語, 英語) の組。英語の無い行は日本語）"""
    i = 1 if lang == 'en' else 0
    return [x if isinstance(x, str) else (x[i] if len(x) > i and x[i] else x[0]) for x in items]


def has_en(items):
    """その版の行に英語があるか（update.json の notes に en を入れるか）"""
    return any(not isinstance(x, str) and len(x) > 1 and x[1] for x in items)


# 急ぎの更新: {版: 利用者に見せる理由（一言）}。今の版からこの版を越えて更新する人には強い知らせ（「この版は飛ばす」を出さない）。
# 例 {'v1.0.1': '音を分ける部品の脆弱性を直しました'}。理由は日本語の文か ('日本語', '英語') の組（2026-12-06・多言語）＝組なら update.json の
# urgent_en に英語も入り、日本語でない画面は英語を出す（urgent は前の版のアプリも読む＝日本語の文のまま・urgent_en は前の版は読まない）
URGENT = {}

# 使ってはいけない版（リリースした後に問題が分かった物）。
# - app: アプリの版（この版のアプリは起動のたびに強い知らせで更新をすすめる）。例 ['v1.0.0']
# - parts: 音を分ける部品（tools/sep_install.py の一覧の名前 → 版の決まり）。入っていれば、更新するまで新しい曲を取り込めない。
#   '2.11.0'＝その版の全部の種類（+cu128・+cpu…）・'2.11.0+cu126'＝その種類だけ・'<2.11.0' 等（==・!=・<・<=・>・>=）。
#   確かめた組（そのアプリの版の一覧）そのものが当たる版は「アプリの更新が必要です」になる＝直した版のアプリも一緒に出す。例 {'torch': ['2.11.0']}
# - why: 利用者に見せる理由（一言）。日本語の文か ('日本語', '英語') の組（2026-12-06・組なら update.json の ng に why_en も入り、日本語でない
#   画面は英語を出す・why は前の版のアプリも読む＝日本語の文のまま）
NG = {'app': [], 'parts': {}, 'why': ''}
