# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""コマンド（compose だけ。試作0 の regen・打点の確かめ用の rhythm は除いた・docs/除いた物.md）。

python -m automap compose <プロジェクト.nlmf> --stems <分けた音のフォルダ> --form --style [--intent 意思入れの表] [--seed N]
  試作5＋意思入れ（アプリと配布物の作り直し・取り込み・難易度の展開はいつもこれ）。--form と --style は必ず付ける（無い試作1〜4 の道は
  除いた・docs/除いた物.md）。分けた音から測った「曲の流れの表」（form.py・music.py）のまとまり（くり返しの記号）ごとに、盛り上がりの
  段階で密度と両手を決めて打点を選び（rhythm.py）・途切れは空けて戻りを両手に、テーマを曲の個性（テンポ・歌のリズムの細かさと裏拍・歌の
  音の長さと跳び・ドラム・style.py）で傾けて性格ごとに 6 つ選んで小節ごとに回し（form.mix_guides）、流れの計算で置く（flow.py）。
  歌の打点は歌の高さで段を少し選ぶ。出力は --out（無ければ out/<曲名>.intent-s<種>.nlmf・--intent が無ければ style-s<種>）と .report.md。
  マーカーの名前の書き込み（区間は切らない）: ★＝そのまとまりを盛り上げる・静＝抑える・ドラム＝次のマーカーまで歌でなくドラムと楽器に打つ。
  「※」で始まる名前は人のコメント（区間を切らず、報告に一覧を出す）。
  「ここから」＝結果のファイルを土台にした時、その拍より前は結果のファイルのまま残し（人が直したノーツ・ボム・アーク等）、後ろだけ作り直す。
  作り直しは残した所の最後の振り（手・向き・位置）を引き継いで続ける。
  --intent <意思入れの表>: 利用者がアプリで付けた意思入れ（docs/意思入れ.md・intent.py）を効かせる。
  別の案「案 k」（--style と一緒に）: 区間と重なる小節のテーマを、曲のテーマの並びの中でずらして選ぶ（intent.variant_spec）。意思入れの区間の
  指示 set.variant＝k（アプリの「これにする」が付ける）と --variant K（--only の区間・無ければ全部・表の「案」より後に効く）の2つの口。
  珍しい型まで（--style と一緒に）: 区間と重なる小節のテーマを、テーマに使う型のしきい値を「珍しい」まで下げた型の束（少ない曲にしか
  出ない型も・theme.load_themes(…, freq='珍しい')）で選び直す。意思入れの区間の指示 set.rare と --rare（--only の区間・無ければ全部）。
  案 k と一緒なら、広げた束の中で案 k のずらし方。曲全体のテーマの束と種は変えない。
  ★の帯（区間の指示 set.band・--band）は 2026-11-26 に除いた（振りにくさの段 --tough・set.tough に置き換え・来ても効かない＝報告に 1 行・
  docs/除いた物.md）。
  同じ振りの形の案 k・珍しい型まで（意思入れの形の設定＝intent.form_specs）: その形の型（テーマ）を同じ決まりで選び直す
  （_form_pick。A＝手本の形・B＝アレンジの形は別々。B に設定が無ければ A の型の左右入れ替え＝今まで通り）。小節のテーマには効かせない。
  決め（kime.py）: 型のデータベースの 1回だけの並び（once）の珍しい型を、途切れの前・区間の変わり目の直前などの
  1回だけの場所に1つずつ入れる（決めたノーツとして流れの計算をし直す・決めの前後の外は今の結果に弱く留める）。--no-kime で切る。
  意思入れの区間の指示 set.kime（1＝入れる・−1＝入れない）・珍しい型までの区間（と --only と一緒の --rare）は入れる側。
  型の出どころ（--library）: BeatLeader のランク譜面の型のデータベースの絞り込み（無ければ新しい曲の既定 library_use.DEFAULT）。
  データベースが使えない時は「型のデータベースが使えない（理由）」を出して止まる（前の今の型 cache/themes.json と --themes は除いた）。
  前の譜面に寄せる（--prev-intent <前の作り直しの時の意思入れの表>・結果のファイルを土台にした時だけ）: 今の表と比べて指示が変わった所
  （intent.changed_ranges）と前後 2 拍だけ自由に作り、ほかの打点は前の結果の作ったノーツの置き方に弱く寄せる（重み --anchor-w）
  ＝変えた区間とつなぎ目だけが変わる。アプリは履歴の版の作業ファイルから渡し、全体の設定を変えた時・前の版が分からない時は
  --no-anchor <理由>。意思入れの「そのまま残す」の区間は、前の譜面のノーツを NLM の「固定」と同じに残す（_keep_plan の keep）。
  前の譜面に寄せる時、決めは指示を変えていない所の物を前の版のまま使い（場所と型・kime.carry）、新しく選ぶのは変わった所だけ。
  前の版の決めは、書き換える前の結果のファイルの報告の表（無ければ --prev-intent の隣の <…>.report.md＝アプリの履歴の版の報告）から
  読む（_prev_kimes）。区間だけ作り直した報告には、作り直さなかった所の決めを節「決め（残したノーツの中・前の版のまま）」に書く。

結果のファイルは作業用のファイル: 結果のファイルがあれば、作り直す時はそれを土台にして設定（無音追加・NJS・マーカーの ★ 等）を
引き継ぐ。こちらで書いた後に NLM で保存し直されていたら、上書きの前に out/old/ へ控えを取る（こちらで書いた時のファイルの指紋は out/.state/）。
--fresh は結果のファイルがあっても入力を土台にする（元のファイルを直した時）。
compose が結果のファイルを土台に作り直す時の NLM とのやり取り（クリップの id＝中身の指紋・nlmf.classify）: 作ったまま（id と指紋が一致）の
クリップだけを作り直し、NLM で直した物（中身が変わった・名前に「固定」・利用者のクリップ・別のレーン）は残す。作ったクリップは曲の頭から
終わりまで隙間なく置くので、作ったクリップのレーンの隙間＝NLM で消した所は空のまま。残したノーツは流れの計算に「決めたノーツ」として入れて
前後をつなぐ（出力には入れない）。
"""
import os

if __name__ == '__main__':   # 作り直しのプロセス（python -m automap）: 流れの計算（Numba・automap/flow_nb.py）のコンパイル済みの控えを
    # CPU の種類によらず使う（配布物に入れた控えをどの PC でも読む）。曲の解析（librosa の Numba）はこのプロセスでは動かない
    os.environ.setdefault('NUMBA_CPU_NAME', 'generic')

import argparse
import bisect
import copy
import json
import math
import shutil
import sys
import time
from pathlib import Path

from automap.i18n import T   # 画面に出る文（作り直しの止まった訳・進み具合の行。報告の行は訳さない・docs/開発メモ/多言語.md）
from . import audio, drummap, echo, flow, form, groove, handoff, intent, kime, loops, make_mark, music, namewords, nest, nlmf, repeat, rhythm, stats, style, tail, theme, window

ROOT = Path(__file__).resolve().parent.parent
CLIP_COLOR = '#e0a040'
PALETTE = 6   # 性格ごとのテーマの数（試作5・前の --palette の既定。比べの切り替え --palette・--switch・--split・--follow は除いた）


# こちらで書いた印（out/.state/）: 軽い部品に分けた（アプリのサーバーがこの重いモジュールを読まずに使う・automap/written.py）
from .written import _sha, _state_path, _edited_since_written, _save  # noqa: E402,F401


def _open_project(a, out):
    """(プロジェクト, 土台にしたファイル, 知らせ)。結果のファイルがあればそれを土台にする（--fresh の時は入力）。
    結果のファイルが NLM で直されていれば、上書きの前に控えを取る"""
    src, notes = Path(a.input), []
    if out.exists() and not getattr(a, 'fresh', False):
        src = out
        notes.append('結果のファイルを土台にした（設定・マーカーを引き継ぎ）')
    if _edited_since_written(out):
        bk = out.parent / 'old' / f'{out.stem}.{time.strftime("%Y%m%d-%H%M%S")}{out.suffix}'
        bk.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out, bk)
        notes.append(f'NLM で直された結果の控え: old/{bk.name}')
    return nlmf.load(src), src, '。'.join(notes) or None


def _out_for(a, name):
    out = Path(a.out) if a.out else ROOT / 'out' / name
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def _marker_bounds(proj, end):
    """曲の頭（拍 0）から end までをマーカーで区切る → [(始まり, 終わり, 名前)]。頭のマーカーより前は最初の区間に含める"""
    marks = sorted((m for m in proj.get('markers') or [] if isinstance(m, dict) and isinstance(m.get('beat'), (int, float))),
                   key=lambda m: m['beat'])
    head = [m for m in marks if m['beat'] <= 1e-9]
    inner = [m for m in marks if 1e-9 < m['beat'] < end - 1e-9]
    name0 = head[-1].get('name') if head else (inner[0].get('name') if inner else '')
    if not head and inner:
        inner = inner[1:]
    bounds, at, name = [], 0.0, name0 or ''
    for m in inner:
        if m['beat'] > at + 1e-6:
            bounds.append((at, m['beat'], name))
            at, name = m['beat'], m.get('name') or ''
        else:
            name = m.get('name') or ''
    bounds.append((at, end, name))
    return bounds


def _subtract(ranges, cuts):
    out = []
    for a, b in ranges:
        pieces = [(a, b)]
        for c0, c1 in cuts:
            nxt = []
            for p0, p1 in pieces:
                if c1 <= p0 + 1e-9 or c0 >= p1 - 1e-9:
                    nxt.append((p0, p1))
                    continue
                if c0 > p0 + 1e-9:
                    nxt.append((p0, c0))
                if c1 < p1 - 1e-9:
                    nxt.append((c1, p1))
            pieces = nxt
        out += [(p0, p1) for p0, p1 in pieces if p1 - p0 > 1e-3]
    return out


def _cover_clips(proj, notes, end, exclude=(), extra=None, prefix=None):
    """曲の頭（拍 0）から end まで、マーカーの区間ごとに隙間なくクリップを作る（ノーツの無い区間も空のクリップ。隙間＝NLM で消した所と
    見分けるため）。exclude（残したクリップ・消した所）の範囲は除いて分ける。extra は nlmf.items_before の形（範囲の中の物だけ入る）。
    名前は「<頭> <マーカーの名前>」（頭＝画面の言語の namewords.app_label・日本語は「自動」）。マーカーの名前の固定の字（「固定」・#keep）は
    外す（写すと次の作り直しで作ったクリップが「固定」扱いで残った・namewords.drop_keep）"""
    prefix = namewords.app_label() if prefix is None else prefix
    out = []
    for b, e, name in _marker_bounds(proj, end):
        name = namewords.drop_keep(name)
        for p0, p1 in _subtract([(b, e)], exclude):
            cl = {'beat': p0, 'len': p1 - p0, 'label': f'{prefix} {name}'.strip(), 'colHex': CLIP_COLOR,
                  'notes': [n for n in notes if p0 - 1e-9 <= n['beat'] < p1 - 1e-9]}
            if extra:
                cl['extra'] = extra
            out.append(cl)
    return out


KEPT_FIX_W = 20.0   # 残したノーツを決めたノーツとして流れに入れる重み（同じ振りの 4 の 5 倍。合わないと本物の譜面の振りが崩れる）
KEEP_REASON = {'fixed': '固定（名前に「固定」）', 'edited': '手で直した（中身が変わった）', 'user': '利用者のクリップ',
               'legacy': '前の形式で判定できない（--fresh で作り直すか、アプリの画面で捨てる）', 'cut': '「ここから」より前',
               'outside': '選んだ区間の外（そのまま）', 'keep': '「そのまま残す」の区間（前の譜面のまま）'}


def _keep_plan(proj, dkey, as_written, end, cut=None, only=None, keep=()):
    """結果のファイルを土台に作り直す時、何を残し何を作り直すか → dict:
    remove（作り直す＝消すクリップ）・kept [(クリップ, 理由)]・holes（消した所＝空のまま）・lane（作ったクリップのレーン）・
    exclude（新しいクリップを置かない範囲＝同じレーンの残したクリップ＋消した所）・blocked（打点を作らない範囲）・
    kept_notes（残したクリップの見えているノーツ・絶対拍）・carry（「ここから」をまたぐ作り直すクリップの前の部分＝新しいクリップへ移す）・
    split（区間の境目で分けた作ったクリップの残す側＝同じ中身の新しいクリップ）。
    only＝(拍の始まり, 終わり): 区間の外の作ったクリップは残し（理由 outside）、またぐ物は区間の境目で分けて外側をそのまま残す。
    keep＝意思入れの「そのまま残す」の区間 [(拍の始まり, 終わり)]: 区間の外と同じに、その中の作ったクリップの中身を残す（理由 keep・
    NLM の「固定」と同じ強さ。またぐ物は境目で分ける）"""
    cls, new_fmt, lane = nlmf.classify(proj, dkey, as_written)
    holes = nlmf.coverage_holes(proj, dkey, lane, end) if (lane is not None and new_fmt) else []
    remove, kept, span, split, split_ids = [], [], [], [], set()
    o0, o1 = only if only else (None, None)
    keep = intent.merge_spans([(float(a), float(b)) for a, b in keep or () if b - a > 1e-6])
    out_r = [(-1e9, o0), (o1, 1e9)] if only else []
    union = intent.merge_spans(out_r + keep)   # 残す範囲（区間の外・そのまま残す）を重ねてまとめた物
    for s, st in cls:
        b0, b1 = s.get('beat') or 0, (s.get('beat') or 0) + (s.get('len') or 0)
        if st == 'app':
            if cut is not None and b1 <= cut + 1e-9:
                kept.append((s, 'cut'))
                continue
            if any(a - 1e-9 <= b0 and b1 <= b + 1e-9 for a, b in union):
                kept.append((s, 'outside' if any(a < b1 - 1e-9 and b0 < b - 1e-9 for a, b in out_r) else 'keep'))
                continue
            remove.append(s)
            if cut is not None and b0 < cut - 1e-9:
                span.append(s['id'])
            for a, b in union:   # 残す範囲にかかる: その部分は同じ中身・同じ名前の新しいクリップで残す
                p0, p1 = max(a, b0), min(b, b1)
                if p1 - p0 > 1e-6:
                    split_ids.add(s['id'])
                    split.append({'beat': p0, 'len': p1 - p0, 'label': s.get('label') or namewords.app_label(), 'colHex': s.get('colHex') or CLIP_COLOR,
                                  'notes': [], 'extra': nlmf.items_between(s, p0, p1)})
        else:
            kept.append((s, st))
    has_items = lambda s: any(t and isinstance(t, list) and t[0] is not None and 0 <= t[0] < (s.get('len') or 0)
                              for k in nlmf.N_KEYS for t in (s.get('content') or {}).get(k) or [])
    rng = lambda s: ((s.get('beat') or 0), (s.get('beat') or 0) + (s.get('len') or 0))
    blocked = [rng(s) for s, st in kept if st != 'user' or has_items(s)] + holes
    exclude = [rng(s) for s, _ in kept if (s.get('track') or 0) == lane] + holes
    outside = [(0.0, o0), (o1, max(end, o1))] if only else []
    blocked += outside + keep
    exclude += outside + keep
    ids = {s.get('id') for s, _ in kept}
    kept_by = lambda b: any(a - 1e-9 <= b < c - 1e-9 for a, c in union)
    kept_notes = [n for n in nlmf.clip_notes(proj, dkey, include_muted=True)
                  if n['clip'] in ids or (n['clip'] in split_ids and kept_by(n['beat']))]
    rm = {s.get('id') for s in remove}
    in_keep = lambda b: any(a - 1e-9 <= b < c - 1e-9 for a, c in keep)
    carry = nlmf.items_before(proj, dkey, cut, ids=set(span)) if span else None
    return {'remove': remove, 'kept': kept, 'holes': holes, 'lane': lane, 'exclude': exclude, 'blocked': blocked,
            'kept_notes': kept_notes, 'carry': carry, 'new_fmt': new_fmt, 'split': split, 'only': only, 'keep': keep,
            'keep_notes': sum(1 for n in kept_notes if in_keep(n['beat']) and (n['clip'] in rm or n['clip'] in ids)),
            'prev_notes': [n for n in nlmf.clip_notes(proj, dkey, include_muted=True) if n['clip'] in rm and not kept_by(n['beat'])]}


def _kept_hits(notes, secs, tempo, after=None):
    """残したノーツ → 流れの計算に入れる打点（kept＝出力には入れない・fix＝その置き方に決める）。同じ色が 0.07 秒以内に続く物
    （スライダーの後ろ・重なり）は1つの振り"""
    by, last = {}, {}
    for n in sorted(notes, key=lambda n: (n['beat'], n['c'])):
        if (after is not None and n['beat'] < after - 1e-9) or n['c'] not in (0, 1):
            continue
        t = tempo.sec(n['beat'])
        if n['c'] in last and t - last[n['c']] < 0.07:
            continue
        last[n['c']] = t
        by.setdefault(round(n['beat'], 4), {})[n['c']] = (n['x'], n['y'], n['d'])
    out = []
    for b, f in sorted(by.items()):
        si = next((i for i, s in enumerate(secs) if s.b0 - 1e-6 <= b < s.b1 - 1e-6), max(0, len(secs) - 1))
        h = rhythm.Hit(b, len(f), si, 0, 'kept', 1.0)
        h.kept, h.fix = True, f
        out.append(h)
    return out


def _song_setup(proj, stems):
    """プロジェクトと分けた音 → (BPM, 無音追加 ms, 曲の終わりの拍, 打点の候補, 寄せの情報)"""
    bpm = float(proj['bpm'])
    if proj.get('tempoParts'):
        sys.exit(T('srv.song.tempoParts', 'テンポパートのある曲はまだ扱えない'))
    off = ((proj.get('graph') or {}).get('song') or {}).get('offset') or 0
    lead = round(-off * 1000) if off < 0 else 0
    import json
    secs = json.loads((Path(stems) / 'separate.json').read_text(encoding='utf-8'))['seconds']
    end = (secs + lead / 1000) * bpm / 60
    ons, info = rhythm.analyze(stems, bpm, lead)
    return bpm, lead, end, ons, info


def _put_new_lane(proj, dkey, notes, keep, end):
    """作ったノーツを一番上の新しいレーンへ（その難易度のノーツ系は先に消す・結果のファイルが無い／--fresh の時）。曲の頭から end まで
    隙間なくクリップを置く（_cover_clips）。keep（nlmf.items_before の戻り値・「ここから」より前）はクリップの中に残す。
    前は打点の確かめ用の rhythm コマンドの複数のレーンも置いていた（除いた）"""
    nlmf.clear_notes(proj, dkey)
    nlmf.put_note_lane(proj, {dkey: _cover_clips(proj, sorted(notes, key=lambda n: n['beat']), end, extra=keep or None)})


AR = {0: '↑', 1: '↓', 2: '←', 3: '→', 4: '↖', 5: '↗', 6: '↙', 7: '↘', 8: '・'}


def _cyc_text(cyc):
    return ' '.join(f'{AR[d]}{x}{y}' for x, y, d in cyc)


def _bar_theme(bgd, bars, beat, variety=None):
    """小節ごとのテーマ（bgd＝form.mix_guides 等）から、その打点のテーマ。意思入れの型の変わり方（variety {'v', 'b0'}）:
    −1＝区間の最初の小節のテーマをずっと使う（覚えやすい）・+1＝小節の後ろ半分（2拍目から）は次の小節（無ければ前の小節）のテーマに替える"""
    bi = max(0, bisect.bisect_right(bars, beat + 1e-6) - 1)
    if variety and variety.get('v', 0) < 0:
        bi = max(0, bisect.bisect_right(bars, variety['b0'] + 1e-6) - 1)
    g = bgd.get(bi)
    if variety and variety.get('v', 0) > 0 and g and beat - bars[bi] >= 2 - 1e-6:
        alt = next((bgd[j] for j in (bi + 1, bi - 1) if j in bgd and bgd[j][0] != g[0]), None)
        if alt:
            g = alt
    return g


def _variant_guides(bgd, blocks, mu, seq, n, only=None):
    """別の案（compose --variant N）: 小節ごとのテーマ（bgd）を、記号ごとのテーマの並び（form.mix_guides）の中で n 個ずらした物に
    替える（only＝(拍の始まり, 終わり) と重なる小節だけ・無ければ全部）。曲の個性で選んだテーマの束はそのまま＝曲らしさを保って、区間の中の
    置き方だけ変える。種（--seed）を変えるだけだと、変わり方が曲・区間によってまちまち（曲C のサビでは案どうしの 7〜9 割のノーツが
    同じ・テーマの選び方の揺らぎが小さい）。ずらすと、どの区間でも案どうし・今の譜面と大きく違う（同じノーツは 1〜5 割）"""
    rot = lambda ts: ts[n % len(ts):] + ts[:n % len(ts)] if ts else ts
    alt = form.mix_guides(blocks, mu, {b: rot(ts) for b, ts in seq.items()})
    bars = mu['bars']
    return {i: (alt[i] if i in alt and i < len(bars) and _bar_in(bars, i, only) else g) for i, g in bgd.items()}


def _bar_in(bars, i, only):
    """小節 i が区間 only＝(拍の始まり, 終わり) と重なるか（None＝曲の全部）"""
    end = bars[i + 1] if i + 1 < len(bars) else bars[i] + 4
    return only is None or (bars[i] < only[1] - 1e-6 and end > only[0] + 1e-6)


def _library(a):
    """型の出どころ（--library＝曲ごとのライブラリの設定＝型のデータベース automap/library_db の絞り込み）→ 生の中身（片手の型・両手の組・
    ★・頻度・難しさ・1回だけの並び once 等）。データベースが使えなければ「型のデータベースが使えない（理由）」を出して止まる"""
    from . import library_use
    try:
        pick = getattr(a, 'pick', 'fit')   # くじの時は使える型をくじの候補で数える（前の選び方は前と同じ呼び方）
        return library_use.export(a.library, pick=pick) if pick == 'lottery' else library_use.export(a.library)
    except library_use.Unavailable as e:
        sys.exit(T('compose.noLibrary', '{err}。作り直しを止めた（型はランク譜面（BeatLeader・ScoreSaber）の型のデータベースから作る・「準備と設定」で型のライブラリを確かめる）', err=e))


def _library_desc(a, lib):
    """報告の「型の出どころ」の文"""
    from . import library_use
    return library_use.describe(lib)


def _rare(v):
    """テーマを選び直す区間（_variant_ranges の要素）の型の幅（5 つ目の項目＝intent.rare_of の値: True＝ごく珍しい型まで・段の名前＝
    その段まで・2026-11-24）。無い・切＝False（案だけ＝前と同じ形）"""
    return (v[4] or False) if len(v) > 4 else False


def _vr(b0, b1, k, why, rare):
    """_variant_ranges の要素（案だけ 4 つ・珍しい型まで 5 つ）。rare＝True（ごく珍しい型まで）か段の名前"""
    rare = rare if isinstance(rare, str) else bool(rare)
    return (b0, b1, k, why, rare) if rare else (b0, b1, k, why)


def _variant_ranges(it, cli_k, only, cli_rare=False):
    """テーマを選び直す区間（「案 k」・「珍しい型まで」）→ [(拍の始まり, 終わり（None＝曲の全部）, k（0＝案なし）, 出どころ
    [, True＝珍しい型まで])]。意思入れの表（表の順）の後に、compose の --variant K・--rare（--only の区間・無ければ曲の全部）＝後の物が
    勝つ（同じ区間でまた別の案を作れる）。★の帯（set.band・--band）は 2026-11-26 に除いた"""
    out = [_vr(b0, b1, k, '意思入れ', rare) for b0, b1, k, rare in intent.theme_ranges(it)]
    if cli_k:   # --rare（珍しい型まで広げて作る）は 2026-11-28 に除いた（来ても効かない・報告の「除いた指示」の行）
        b0, b1 = only if only else (None, None)
        out.append(_vr(b0, b1, cli_k, '--variant', False))
    return out


class _VariantBox:
    """別の案・区間の案 k のメロディの箱（--melody-box）: fn(k)＝melody.apply を step=k で（同じ箱から案ごとに別の型・同じ k なら同じ答え）
    → (bgd, 報告の元, {小節: 型}, 珍しさ)。呼ぶと (bgd, {小節: 型}, 報告の元)。got＝_apply_variants が箱から引き直した小節
    {小節: (型, 小節の記録)}・rar＝引き直した型の珍しさ"""

    def __init__(self, fn):
        self.fn, self.memo, self.got, self.rar = fn, {}, {}, {}

    def __call__(self, k):
        if k not in self.memo:
            bk, rk, ok, rr = self.fn(k)
            self.memo[k] = (bk, ok, rk)
            self.rar.update(rr)
        return self.memo[k]


def _box_avoid(it):
    """メロディの箱を引く小節（melody.draw_bars）が避ける利用者の指示の区間: 打点を変える指示（intent.hit_ranges・両手は箱の形に入れて
    いない時は除く）と歌を拍に寄せる指示・自動の休み"""
    from . import melody
    keys = tuple(k for k in intent.HIT_KEYS if k != 'hands' or melody.BOX_HANDS) + ('vsnap',)
    return intent.hit_ranges(it, keys) + [(float(x), float(y)) for x, y in (it or {}).get('_rest') or []]


# 同じ振り（意思入れ・自動の同じ音楽の区間）の打点にメロディの箱の型を渡すか（_motif_box）。一度切った（渡すと間の後に同じ向きで入る NLM の
# 振りの警告が増えた）が、根は流れの計算が間（reset_gap 1.5 秒）の後の振りの順のやり直しを W_RESET で許していた事（同じ振りの回の出口・
# 間の後の強い拍）＝新しい作りでは同じ振りの写す側の外（手本の回も）のやり直しを重くして入れた（RESET_BOX_W・2026-11-28・6 曲×種 9 で
# 警告 54 → 30・箱で置いた小節 51.5% → 67.6%・手本どおり 0.948 → 0.949）
MOTIF_BOX = True
MOTIF_BOX_GID = 700000
# メロディの箱を振りにくさの段で絞る（2026-11-28・melody.apply の tough・docs/方針.md 6.45）: 表に配置の段（lv）があれば、小節の打点の段以下の
# 配置だけを箱に入れる。False＝絞らない（前の作り・比べ用）
BOX_TOUGH = True   # 同じ振りの打点を手本の回の小節の箱の型にした時のテーマの番号（＋番号×1000＋手本の回の頭からの小節）


def _motif_models(hits):
    """同じ振り（意思入れ・自動）のグループ → [手本の回（1 回目・アレンジでない形）の頭の拍, 最後の打点の拍]"""
    out = {}
    for h in hits:
        m = getattr(h, 'motif', None)
        if m and m.get('occ') == 0 and m.get('variant') != 'b':
            e = out.setdefault(m.get('group'), [m['b0'], h.beat])
            e[1] = max(e[1], h.beat)
    return out


def _motif_box(h, m, models, fbox, bgd, bars, fspec):
    """同じ振りの打点の型を、手本の回の同じ所の小節のメロディの箱の型に（2026-11-28・前は区間の頭のくじのテーマで、U&I の箱の小節 105 の
    うち 21 が箱を使っていなかった）→ (テーマの番号, 型, 箱で置いた小節（手本の回の打点だけ・ほかは None）) か None（今まで通り）。
    写す側（2 回目から・アレンジの形・左右反転の回）は手本の回の同じ所（回の頭からの拍）の小節の型＝置き方は _fix_motifs が手本に合わせる。
    型の切り替わり（テーマの番号）も手本の回と同じ所。形の設定（案 k・珍しい型まで）のある形・手本の回の小節が箱でない所は None"""
    g = m.get('group')
    fm = 'B' if m.get('variant') == 'b' else 'A'
    if (g, fm) in fspec or (fm == 'B' and (g, 'A') in fspec) or g not in models:
        return None
    mb0, mlast = models[g]
    mbeat = min(mb0 + (h.beat - m['b0']), mlast)
    bi = max(0, flow.bar_index(bars, mbeat))
    if bi not in fbox:
        return None
    th, info = fbox[bi]
    if round(mbeat, 4) in info['skip']:   # 箱を 1 打点ずらして決めた小節の頭の打点＝型の外（写す側も同じ所）
        return -1, None, None
    if fm == 'A':
        cyc = bgd[bi][1]
    else:   # アレンジの形は手本の形の型の左右入れ替え（今まで通り）
        ta, tb = theme.transform(th, 'swap')
        cyc = {0: theme.mirror(tb), 1: ta}
    if m.get('mirror'):   # 左右反転の回は手を入れ替える
        cyc = {0: theme.mirror(cyc[1]), 1: theme.mirror(cyc[0])}
    own = bi if fm == 'A' and m.get('occ') == 0 else None
    return MOTIF_BOX_GID + m['idx'] * 1000 + (bi - max(0, flow.bar_index(bars, mb0))), cyc, own


def _apply_variants(bgd, blocks, mu, vranges, pal_of, box=None):
    """区間の「案 k」・「珍しい型まで」を小節ごとのテーマ（bgd）に効かせる（重なる小節は後の区間が勝つ。案・珍しい型までは小節ごとに
    別々に）。案 k は intent.variant_spec の (ずらし n, 種 s): 種 s のテーマの並び（pal_of(s)＝style.pick を種 s で・
    (性格ごとの並び, 記号ごとの並び)）の中で n 個ずらしたテーマを、区間と重なる小節だけに使う。珍しい型までの小節は pal_of(s, True)
    （広げた型の束で選んだ並び・案が無ければ種 1 でずらし 0）。
    曲全体の種・テーマの束は変えない（変えると区間の指示としては同じ物を作り直せない）。
    box（メロディの箱・_VariantBox）: 案 k（型の幅の無い小節）で箱の型にできる小節は、箱から案 k の型を引き直す（box.got に控える・
    2026-11-28・前は箱を捨てて前のくじに戻った）。箱が使えない小節・型の幅の小節は今の決まり。
    → (bgd, [(b0, b1, k, n, s, 出どころ, 小節の数, 珍しい型まで, None[, 箱から引き直した小節の数])])（9 つ目は前の★の帯の場所・
    2026-11-26 から いつも None・10 個目は box がある時だけ）"""
    rep, eff = [], {}
    bars = mu['bars']
    for v in vranges:
        b0, b1, k, why = v[:4]
        rare = _rare(v)
        only = None if b0 is None else (b0, b1)
        inb = [i for i in bgd if i < len(bars) and _bar_in(bars, i, only)]
        for i in inb:
            e = eff.setdefault(i, [0, False])
            if k:
                e[0] = k
            if rare:
                e[1] = rare   # True（ごく珍しい型まで）か段の名前（2026-11-24）
        n, s = intent.variant_spec(k) if k else (0, 1)
        rep.append((b0, b1, k, n, s, why, len(inb), rare, None))
    alt, out = {}, dict(bgd)
    for i, (k, rare) in eff.items():
        if box is not None and k and not rare:   # メロディの箱の小節: 箱から案 k の型を引き直す
            bk, ok, rk = box(k)
            if i in ok:
                out[i] = bk[i]
                box.got[i] = (ok[i], rk['bar'][i])
                continue
        key = (k, rare)
        if key not in alt:
            n, s = intent.variant_spec(k) if k else (0, 1)
            _, seq = pal_of(s, rare) if rare else pal_of(s)
            alt[key] = _variant_guides(bgd, blocks, mu, seq, n)
        out[i] = alt[key].get(i, out[i])
    if box is not None:
        rep = [r + (sum(1 for i in box.got if i < len(bars) and _bar_in(bars, i, None if r[0] is None else (r[0], r[1]))),) for r in rep]
    return out, rep


def _form_pick(g, fm, name, chosen, fspec, pal_of, rep):
    """同じ振りの形 (グループ g, 'A'|'B') のテーマ（形の設定 fspec に案 k・珍しい型までがある時）。小節のテーマの「案 k」と同じ決まり:
    intent.variant_spec の (ずらし n, 種 s) で、pal_of(s, 珍しい型まで)（小節のテーマと同じ口）の記号 name のテーマの並び（まとまりの
    頭からの並び）を n 個ずらした頭＝並びの n 番目。指示が無い形は手本の区間の記号の頭のテーマ（chosen・今まで通り）"""
    sp = fspec.get((g, fm))
    base = chosen[name]
    if not sp:
        return base
    n, s = intent.variant_spec(sp['k']) if sp['k'] else (0, 1)
    _, sq = pal_of(s, sp['rare']) if sp['rare'] else pal_of(s)
    ts = sq.get(name) or [base]
    th = ts[n % len(ts)]
    rep.append({'g': g, 'form': fm, 'sp': sp, 'th': th, 'base': base, 'n': n, 's': s})
    return th


def _motif_form_theme(m, name, chosen, fspec, pal_of, cache, rep):
    """同じ振りの打点の印 m（intent.apply の hit.motif）→ その形のテーマ（cache＝(グループ, 'A'|'B') → テーマ・rep＝報告の元）。
    A（手本の形）: 形の設定があれば _form_pick で選び直し、無ければ今まで通り（グループで最初の打点の区間の記号の頭のテーマ）。
    B（アレンジの形）: 自分の設定があればそれで選び直し（記号は B の最初の打点の区間）、無ければ A のテーマ（呼ぶ側が左右を入れ替える＝
    今まで通り・A を変えると B も変わる）。name＝今の打点の区間の記号（その形で最初に呼ばれた時だけ使う）"""
    g = m.get('group')
    fm = 'B' if m.get('variant') == 'b' else 'A'
    if (g, 'A') not in cache:   # ふつうは手本（A の1回目）の打点が最初。B が先に来ても A を先に決める（今までと同じ記号で）
        cache[(g, 'A')] = _form_pick(g, 'A', name, chosen, fspec, pal_of, rep)
    if fm == 'B' and (g, 'B') not in cache:
        if (g, 'B') in fspec:
            cache[(g, 'B')] = _form_pick(g, 'B', name, chosen, fspec, pal_of, rep)
        else:
            cache[(g, 'B')] = cache[(g, 'A')]
            if (g, 'A') in fspec:
                rep.append({'g': g, 'form': 'B', 'follow': True})
    return cache[(g, fm)]


def _form_theme_lines(rep, it):
    """報告の「- 同じ振りの形のテーマ: …」の行と、形の回ごとに設定が違う時の知らせ（どちらも無ければ空の並び）"""
    out, parts = [], []
    for r in rep:
        name = f'{r["g"]} {r["form"]}'
        if r.get('follow'):
            parts.append(f'{name} は A の型の左右入れ替え（今まで通り）')
            continue
        sp = r['sp']
        how = []
        if sp['k']:
            how.append(f'案 {sp["k"]}（ずらし {r.get("n", "-")}・種 {r.get("s", "-")}）')
        if sp['rare']:
            how.append(intent.rare_text(sp['rare']))
        th, base = r['th'], r['base']
        tx = lambda t: f'右 {_cyc_text(t.a)} ／ 左 {_cyc_text(t.b)}（{t.maps}・{t.src}）'
        parts.append(f'{name} は {tx(th)}＝{"・".join(how)} の並びから' + ('（既定と同じ型になった）' if th.key() == base.key() else f'（既定は {tx(base)}）')
                     + ('（アレンジの形なので左右を入れ替えて使う）' if r['form'] == 'B' else ''))
    if parts:
        out.append('- 同じ振りの形のテーマ: ' + '。'.join(parts))
    mixed = intent.form_mixed(it) if it else {}
    if mixed:
        out.append('- 同じ振りの形の設定が回ごとに違う: ' + '・'.join(
            f'{g} {fm} の拍 ' + '・'.join(f'{b0:g}' for b0, _ in lst) + ' に ' + '・'.join(sorted({k for _, ks in lst for k in ks})) + ' が無い'
            for (g, fm), lst in mixed.items()) + '（付いている回の物を形の全部に効かせた・同じ種類なら後の回の物。アレンジの形の量・元にする音は'
            '「アレンジの量」と手本の形で決まる）')
    return out


def _rare_lib(a, lib):
    """「珍しい型まで」の型の束の元（生の中身）: 曲のライブラリの設定が型の頻度を「定番まで」「よくあるまで」に絞っていれば、「珍しいまで」で
    書き出し直す（絞った書き出しには珍しい型が入っていない）。ほかは曲の型の出どころのまま（しきい値だけ theme.load_themes の freq で下げる）"""
    f = (lib.get('library') or {}).get('filters') or {}
    if f.get('freq') in ('定番', 'よくある'):
        from . import library_use
        g = dict(library_use.filters_of(a.library), freq='珍しい')
        try:
            return library_use.export(g)
        except library_use.Unavailable:   # 書き出し直せない時は曲の型の束のまま（しきい値だけ下げる）
            pass
    return lib


def _theme_of(g, cands):
    """小節のテーマ（(番号, {0: 左手の型, 1: 右手の型}, 変え方)）→ そのテーマ（cands の中で同じ変え方で同じ右手の型になる物・無ければ None）"""
    if not g:
        return None
    return next((t for t in cands if theme.transform(t, g[2])[0] == g[1][1]), None)


def _fix_motifs(hits, events, gen, prev=False):
    """同じ振り: 1回目の計算で決まった手本の区間のノーツを、ほかの区間の打点の Event.fix に入れる → {まとまり: 区間の拍の頭の一覧}。
    まとまり（motif['key']）は、そのまま＝グループ・アレンジ＝1回目・3回目…と2回目・4回目…（打点を足した形）の2つ。
    prev（前の譜面に寄せる作り直し・--prev-intent）: 前の譜面に寄せた手本の打点（Event.anchored＝自由に作る所の外）は、1回目の計算ではなく
    前の譜面の置き方（寄せた相手＝Event.fix）を手本にする。1回目の計算は写す側が自由だった前の版の 1回目と違う（写す側も前の譜面に弱く
    寄せる）ので、弱い寄せだけでは手本の置き方が前の版とずれ、写す側ごと変わった（作り物の曲で 4 ノーツ）"""
    at = {}
    for n in gen:
        at.setdefault(round(n['beat'], 4), {})[n['c']] = (n['x'], n['y'], n['d'])
    model, groups = {}, {}
    for h, ev in zip(hits, events):
        m = getattr(h, 'motif', None)
        if m and m.get('occ') == 0:
            got = dict(ev.fix) if prev and getattr(ev, 'anchored', False) and ev.fix else at.get(round(h.beat, 4), {})
            model.setdefault(m.get('key'), {})[round(h.beat - m['b0'], 4)] = got
    for h, ev in zip(hits, events):
        m = getattr(h, 'motif', None)
        if not m or 'occ' not in m:
            continue
        groups.setdefault(m.get('key'), set()).add(m['b0'])
        got = (model.get(m.get('key')) or {}).get(round(h.beat - m['b0'], 4))   # 手本の区間も1回目の置き方に留める
        if got and m.get('mirror'):   # 左右反転の回（自動の同じ振り・automap/repeat.py）: 手を入れ替え・列を 3−x・向きを左右逆
            got = {1 - c: (3 - x, y, flow.MIRROR_D.get(d, d)) for c, (x, y, d) in got.items()}
        if got:
            ev.fix, ev.fix_w, ev.anchored = got, None, False   # 前の譜面に寄せた打点（重み 0.2）も同じ振りの重みに
    return {g: sorted(b) for g, b in groups.items() if len(b) > 1}


def _model_drift(hits, events, gen):
    """同じ振りの手本の回（occ 0）のノーツが、決めた置き方（_fix_motifs の Event.fix）どおりに置けなかったか。
    手本の置き方は 1 回目の計算から取るが、その後に写す側の入りの前で打点を抜く・足す（_motif_breath）と、そこより後ろの手本の回の
    振りの向きの位相も入れ替わり、手本が決めた置き方から外れる（写す側は古い置き方を写したまま）。そのままだと、全部作り直した譜面の
    手本と写す側が違い、次の「変えた所だけ」が今の譜面の手本から写し直して曲の後ろの手を入れ替えた（BURN の写しで前のまま 63.5%・
    前の作り 90.6%・2026-11-28）"""
    at = {}
    for n in gen:
        at.setdefault(round(n['beat'], 4), {})[n['c']] = (n['x'], n['y'], n['d'])
    return any(at.get(round(ev.beat, 4), {}).get(c) != v for h, ev in zip(hits, events)
               if (getattr(h, 'motif', None) or {}).get('occ') == 0 and ev.fix and not getattr(h, 'kept', False)
               for c, v in ev.fix.items())


BREATH_BACK = 4.0   # 同じ振りの入りの直前が区間の指示の打点の時、代わりに抜く自動の打点を探す範囲（入りの前の拍・1 小節）


def _motif_breath(hits, events, gen, ons, models=False, allow=None, block=(), soften=None, model_heads=False, grp_cut=False):
    """同じ振りの区間の入りで、両手の振りの向きのそろい方（両手の最後の振りが同じ向きか）が手本と合わない所は、直前の打点を1つ抜くか
    （1拍以内の片手の打点＝掛け声の前の溜めになる）、空きが1拍以上あれば入りの前に1つ足す（拍の頭か裏の強い音）→ (抜いた拍, 足した拍)。
    手はそれぞれ振り下ろし・振り上げを交互にするので、両手の打点ではそろい方は変わらず（片方ずつ逆の向きの両手になる）、
    片手の打点のたびに入れ替わる＝どの手に割り振っても変えられない（曲C の 4 か所）。抜く・足すと、その後ろのそろい方が全部入れ替わる
    ので、曲の頭から順にたどる。長い間（reset_gap 秒）でも入れ替わったままとみる（そこで振りの順を戻すと NLM の譜面チェックの
    doubleDirectional が出た＝休みの後で同じ向き）。今のそろい方は gen（流れの計算の結果）から読む。
    NLM で直して残したクリップの入り（作ったノーツの後に残したノーツが始まる所）も同じように合わせる（向きは残したノーツそのものから）。
    allow＝(拍の始まり, 終わり): 選んだ区間だけ作り直す時。その外の打点は抜かず、外には足さない（外は今の譜面のまま）。
    block＝打点を作らない範囲（残したクリップ・そのまま残す区間・消した所＝_keep_plan の blocked）には足さない（足しても出力に入らず、
    そこで振りの向きが合わなくなった）。
    区間の指示で選び直した打点（hit.picked・intent._apply_set）は抜かない・片手にしない（2026-11-23）: 直前が指示の打点なら、入りの前
    BREATH_BACK 拍の中の一番近い自動の片手の打点（前の入りより後ろ）を代わりに抜く。前は指示の打点を抜き、偽顔の拍 78〜80 のベースの
    打点が 1 つになった（利用者「ベースのタイミングが拾えていない」）。
    soften（派生の時だけ・リスト）: 抜けず足せない時（直前が1拍以内の両手）は、その両手を片手にする（片方の手の振りが1つ減る＝そろい方が
    入れ替わる）。片手にした拍は soften に足す（派生の桃源郷の Expert で、同じ振りの入りの1拍前の両手のせいで片手の向きが手本と逆になり、
    NLM の振りの警告が出た）。
    model_heads（派生と、新しい作り＝手本の箱の基準）: 自動の同じ振りの手本の回の入りも同じように合わせる。手本の置き方は1回目の計算に決めて
    あるので、その前にある写す側の入りで抜く・足すと、後ろの手本の入りでそろい方が合わなくなった（派生で自動の同じ振りをそろえたら、Rain の
    Expert+ で手本の入りに NLM の振りの警告が 3 つ・2026-11-11）。利用者の同じ振りの手本には効かせない（ハロの Easy で「さあ進め」の回の中の
    警告が 3 → 6）。新しい作りの基準でも使う（2026-11-28・合わないまま RESET_BOX_W の重いやり直しを避けて、手本の区間を丸ごと片手で振った・
    _reset_rule の RESET_BOX_HEAD と組・docs/方針.md 6.49）
    grp_cut（くり返しのセットの時だけ・2026-11-30）: 入りの直前（1 拍以内）がほかの自動の組の手本の回の終わりの片手の打点で、抜く・足すが
    できない時は、その組のどの回でも同じ所の片手の打点を抜く（組の回どうしの形はそのまま・写す側の回の分は後ろで抜く＝そこから後ろの
    そろい方を入れ替える）。組がすき間なく続く所（こだまの拍 116〜180 の組の手本のすぐ後ろが拍 180 からの組の写す側）で、写す側の回の入りの
    そろい方が手本と合わず、写す側の回を丸ごと置けなかった（手本どおり 52%）"""
    ok_b = lambda b: (allow is None or allow[0] - 1e-9 <= b < allow[1] - 1e-9) and not any(r0 - 1e-9 <= b < r1 - 1e-9 for r0, r1 in block)
    at = {}
    for n in gen:
        at.setdefault(round(n['beat'], 4), {})[n['c']] = flow.parity_of(n['c'], n['d'])
    for h in hits:   # 残したノーツは本物の向き（流れの計算が合わせられなかった時も）
        if getattr(h, 'kept', False):
            at[round(h.beat, 4)] = {c: flow.parity_of(c, v[2]) for c, v in h.fix.items()}
    first = {}   # グループ → {手: 手本で最初の振りの向き（F/B）}
    for h in hits:
        m = getattr(h, 'motif', None)
        if m and m.get('occ') == 0:
            f = first.setdefault(m.get('key'), {})
            for c, q in at.get(round(h.beat, 4), {}).items():
                f.setdefault(c, q)
    need = {g: (f[0] == f[1]) for g, f in first.items() if len(f) == 2 and None not in f.values()}
    heads = {}
    for i, h in enumerate(hits):
        m = getattr(h, 'motif', None)
        if m and (m.get('occ') or (model_heads and m.get('auto') and 'occ' in m)) and m.get('key') in need:
            heads.setdefault((m['key'], m['b0']), i)
    if models:   # 両手から入る手本（アレンジの形）は、入りで両手の向きがそろっているように（片手は上・片手は下の両手にしない）
        heads, need = {}, {}
        for i, h in enumerate(hits):
            m = getattr(h, 'motif', None)
            if m and m.get('occ') == 0 and (m['key'], m['b0']) not in heads and not getattr(h, 'kept', False):
                heads[(m['key'], m['b0'])] = i
                if h.hands == 2:
                    need[m['key']] = True
        heads = {k: i for k, i in heads.items() if k[0] in need}
    else:   # 残したクリップの入り: 残したノーツの続きの最初の振り（手ごと）で、両手の向きのそろい方を決める
        for i, h in enumerate(hits):
            if getattr(h, 'kept', False) and i > 0 and not getattr(hits[i - 1], 'kept', False):
                f, j = {}, i
                while j < len(hits) and getattr(hits[j], 'kept', False):
                    for c, v in hits[j].fix.items():
                        f.setdefault(c, flow.parity_of(c, v[2]))
                    j += 1
                if len(f) == 2 and None not in f.values():
                    need[('kept', i)] = f[0] == f[1]
                    heads[(('kept', i), h.beat)] = i
    head_at = {i: g for (g, _), i in heads.items()}
    strength = {}
    for k in ('kick', 'snare', 'vocal', 'other'):
        for o in ons.get(k, []):
            strength[round(o.beat, 4)] = max(strength.get(round(o.beat, 4), 0.0), o.s)
    pk = lambda x: getattr(x, 'picked', None)   # 区間の指示で選び直した打点（intent._apply_set）は抜かない・片手にしない

    def behind(i, prev, last_head):
        """直前が指示の打点の時に代わりに抜く打点 → 番号か None: 入りの前 BREATH_BACK 拍の中で、前の入りより後ろの一番近い自動の片手の打点"""
        for k in range(prev - 1, last_head, -1):
            x = hits[k]
            if x.beat < hits[i].beat - BREATH_BACK - 1e-6:
                return None
            if k not in cut and x.hands == 1 and not getattr(x, 'motif', None) and x.src not in ('lead', 'kept') \
                    and not getattr(x, 'kept', False) and not pk(x) and ok_b(x.beat):
                return k
        return None
    cut, add, last, flip, prev, last_head = set(), [], {}, False, None, -1
    occ_at, later = {}, set()   # grp_cut: 自動の組 → {回の頭: {回の頭からの位置: 打点の番号}}・後ろで抜く打点（写す側の回の分）
    if grp_cut:
        for j, x in enumerate(hits):
            m = getattr(x, 'motif', None)
            if m and m.get('auto') and 'occ' in m:
                occ_at.setdefault(m['key'], {}).setdefault(float(m['b0']), {})[round((x.beat - float(m['b0'])) * 48)] = j

    def same_occ(k):
        """自動の組の手本の回の片手の打点 k → どの回でも同じ所の片手の打点の番号（k を含む）か None（どれかの回で抜けない時）"""
        m = getattr(hits[k], 'motif', None)
        if not (m and m.get('auto') and m.get('occ') == 0):
            return None
        q = round((hits[k].beat - float(m['b0'])) * 48)
        out = []
        for mp in occ_at.get(m['key'], {}).values():
            j = mp.get(q)
            if j is None:
                return None
            x = hits[j]
            if x.hands != 1 or getattr(x, 'kept', False) or pk(x) or x.src in ('lead', 'kept') or not ok_b(x.beat) or j in head_at or j in cut \
                    or j < k:
                return None
            out.append(j)
        return out if len(out) >= 2 else None
    for i, (h, ev) in enumerate(zip(hits, events)):
        if i in later:   # 写す側の回の同じ所（手本の回の終わりで抜いた打点の写し）: ここから後ろのそろい方が入れ替わる
            cut.add(i)
            flip = not flip
        if i in head_at and len(last) == 2 and prev is not None:
            rel = (last[0] == last[1]) != flip
            gap = h.beat - hits[prev].beat
            if rel != need[head_at[i]]:
                if gap <= 1.01 and hits[prev].hands == 1 and not getattr(hits[prev], 'motif', None) and hits[prev].src not in ('lead', 'kept') \
                        and not pk(hits[prev]) and ok_b(hits[prev].beat):
                    cut.add(prev)
                    flip = not flip
                elif soften is not None and gap <= 1.01 and hits[prev].hands == 2 and not getattr(hits[prev], 'motif', None) \
                        and not getattr(hits[prev], 'kept', False) and not pk(hits[prev]) and ok_b(hits[prev].beat):
                    hits[prev].hands = events[prev].hands = 1
                    hits[prev].force_dbl = False
                    soften.append(hits[prev].beat)
                    flip = not flip
                elif gap >= 1.5 - 1e-6 and any(ok_b(b) for b in (h.beat - 1.0, h.beat - 0.5) if b - hits[prev].beat >= 0.5 - 1e-6):
                    spb = (ev.sec - events[prev].sec) / gap
                    pos = max((b for b in (h.beat - 1.0, h.beat - 0.5) if b - hits[prev].beat >= 0.5 - 1e-6 and ok_b(b)),
                              key=lambda b: (strength.get(round(b, 4), 0.0), b == h.beat - 1.0))
                    add.append((i, pos, ev.sec - (h.beat - pos) * spb))
                    flip = not flip
                elif gap <= 1.01 and pk(hits[prev]):   # 直前が指示の打点: その前の自動の片手の打点を抜く（間の片手の数の偶奇は同じに変わる）
                    j = behind(i, prev, last_head)
                    if j is not None:
                        cut.add(j)
                        flip = not flip
                elif grp_cut and gap <= 1.01 and (js := same_occ(prev)):   # 直前がほかの自動の組の手本の回の片手: どの回でも同じ所を抜く
                    cut.add(prev)
                    flip = not flip
                    later.update(j for j in js if j != prev)
        if i in head_at:
            last_head = i
        for c, q in at.get(round(h.beat, 4), {}).items():
            if q is not None:
                last[c] = q
        prev = i
    cut_beats = sorted(hits[j].beat for j in cut)
    add_beats = sorted(b for _, b, _ in add)
    ops = [(j, None) for j in cut] + [(i, (b, t)) for i, b, t in add]
    for j, new in sorted(ops, key=lambda o: (o[0], o[1] is None), reverse=True):
        if new is None:
            del hits[j], events[j]
        else:
            b, t = new
            hd = hits[j]
            q = rhythm.Hit(b, 1, hd.sec_i, hd.phr_i, 'lead', strength.get(round(b, 4), 0.3))
            hits.insert(j, q)
            events.insert(j, flow.Event(b, t, 1, events[j].gid, events[j].cyc))
    return cut_beats, add_beats


def _kept_miss(hits, gen):
    """残したノーツのうち、流れの計算がその置き方にできなかった物の数（＝つなぎ目で振りの向きが合っていない）"""
    at = {}
    for n in gen:
        at.setdefault(round(n['beat'], 4), {})[n['c']] = (n['x'], n['y'], n['d'])
    return sum(1 for h in hits if getattr(h, 'kept', False)
               for c, v in h.fix.items() if at.get(round(h.beat, 4), {}).get(c) != v)


def _motif_match(hits, events, gen, groups):
    """手本どおりに置けたノーツの数 → ({グループ: (区間の拍の頭, 合った数, 狙った数)}, 合わないノーツがあった区間の拍の頭)"""
    at = {}
    for n in gen:
        at.setdefault(round(n['beat'], 4), {})[n['c']] = (n['x'], n['y'], n['d'])
    out, bad = {}, set()
    for h, ev in zip(hits, events):
        m = getattr(h, 'motif', None)
        if m and ev.fix and m.get('key') in groups:
            b0s, ok, n = out.get(m['key'], (groups[m['key']], 0, 0))
            got = at.get(round(h.beat, 4), {})
            k = sum(got.get(c) == v for c, v in ev.fix.items())
            out[m['key']] = (b0s, ok + k, n + len(ev.fix))
            if k < len(ev.fix) and m.get('occ'):
                bad.add(m['b0'])
    return out, sorted(bad)


def _prev_plan(a, plan, it, mu, end, only, tempo):
    """前の譜面に寄せるか・どこを自由に作るか → {at: {拍: {手: (x, y, d)}}（寄せる相手＝前の結果の作ったノーツ）, free: [(b0, b1)]
    （指示が変わった所）, what: [何が変わったか], why: 寄せない理由}。--prev-intent が無ければ {}（今まで通り・報告にも出さない）。
    寄せない: --no-anchor（画面の「前の譜面に寄せない」・前の版が分からない等）・結果のファイルが無い・全体の設定（自動の休み）を変えた・
    曲の全部の案（--variant・--rare を --only 無しで）"""
    if getattr(a, 'no_anchor', None):
        return {'why': a.no_anchor}
    if not getattr(a, 'prev_intent', None):
        return {}
    if not plan:
        return {'why': '--fresh（入力を土台にした）' if getattr(a, 'fresh', False) else '結果のファイルが無い（前の譜面が無い）'}
    cli = bool(getattr(a, 'variant', 0) or getattr(a, 'rare', False))
    if cli and not only:
        return {'why': '曲の全部の案（--variant・--rare）'}
    prev = intent.load(a.prev_intent)
    cur = it or {'ranges': [], 'line': [], 'auto_rest': {'on': False, 'b': None}}
    free, glob, what = intent.changed_ranges(prev, cur, (mu or {}).get('bars') or (), end)
    if glob:
        return {'why': '全体の設定（自動の休み）を変えた', 'what': what}
    if cli:   # 別の案（--only --variant・--rare）: 選んだ区間は自由に（区間の外はもともと今の譜面のまま）
        free = intent.merge_spans(free + [tuple(only)])
        what.append('別の案の区間')
    at, last = {}, {}
    for n in sorted(plan['prev_notes'], key=lambda n: (n['beat'], n['c'])):   # 同じ色が 0.07 秒以内に続く物は1つの振り（_kept_hits と同じ）
        if n['c'] not in (0, 1):
            continue
        t = tempo.sec(n['beat'])
        if n['c'] in last and t - last[n['c']] < 0.07:
            continue
        last[n['c']] = t
        at.setdefault(round(n['beat'], 4), {})[n['c']] = (n['x'], n['y'], n['d'])
    if not at:
        return {'why': '前の譜面に作り直すノーツが無い', 'what': what}
    return {'at': at, 'free': free, 'what': what, 'n': 0}


SYNC_MAX = 0.03   # 寄せる所の打点を前の譜面にそろえる時の、違う打点の割合の上限（越えたら前の譜面が古い＝そろえない）


def _prev_sync(hits, anc, ons, margin):
    """前の譜面に寄せる前に打点をそろえる → 打点。anc に何をしたかを書く（sync_cut・sync_add・fix）。
    ① 寄せる所（自由に作る所の前後 margin 拍の外）の打点を前の譜面の打点にそろえる: 同じ振りの入りの前で抜いた・足した打点
    （_motif_breath）は 1回目の計算の後に決まるので、そろえないと途中の計算で打点の数が前の譜面と奇数だけ違い、振りの向きの位相を
    曲の頭から入れ替えた（指示を変えずに作り直しても曲の全部が変わった）。違いが多い（SYNC_MAX）時は前の譜面が古いとみてそろえない。
    ② 自由に作る所（前後 margin 拍を含む）の振りの数（片手 1・両手 2）の偶奇を前の譜面に合わせる: 手はそれぞれ振りの向きを交互にする
    ので、振りの数が奇数だけ違うと、どちらかの手の位相が入れ替わったまま戻らない（前に寄せる重みがあると、入れ替える所を自由な所の
    外＝曲の頭の方に選ぶこともあった）。合わない時は、自由な所の終わりの近くの弱い片手の打点を1つ抜く（無ければ1つ足す）。
    前か後ろに寄せる打点が無い所（曲の頭・終わり）は位相が自由なので合わせない。
    ①では片手・両手も前の譜面に合わせる（sync_hands）: 同じ音楽の区間の組から外した小節の写す側は、写しでない素の打点に戻り
    片手・両手が前の譜面（手本の写し）と違う（作り物の曲の拍 42 が片手 → 両手・こだまの拍 154・158 が両手 → 片手）。拍だけそろえると
    振りの数が変わり、その後ろの振りの向きの位相が入れ替わった（2026-11-10）。
    ⓪ 区間の指示で選び直した打点（hit.picked）が前の譜面に無い区間は、自由に作る所に足す（anc['healed']・2026-11-23）: 前の作りが指示の
    打点を同じ振りの入りの前・偶奇合わせで抜いていた（偽顔の拍 78〜80）。そのままだと指示を変えない作り直しのたびに①で抜き直し、直っても
    指示を付け直すまで譜面に出なかった。前の譜面が指示どおりなら何もしない（同じ指示なら同じ打点を選ぶ）"""
    at = anc['at']
    spans = intent.merge_spans([(x - margin, y + margin) for x, y in anc['free']])
    inside = lambda b: any(x - 1e-6 <= b < y - 1e-6 for x, y in spans)
    miss = sorted({tuple(h.picked) for h in hits if getattr(h, 'picked', None) and not inside(h.beat) and round(h.beat, 4) not in at})
    if miss:
        anc['free'] = intent.merge_spans(list(anc['free']) + miss)
        anc['healed'] = miss
        anc.setdefault('what', []).append('前の譜面で指示の打点が抜けていた区間 ' + '・'.join(f'{x:g}〜{y:g}' for x, y in miss))
        spans = intent.merge_spans([(x - margin, y + margin) for x, y in anc['free']])
    fixed = lambda h: getattr(h, 'kept', False) or getattr(h, 'motif', None)
    # くり返しのセット（--rep-sets・2026-11-30）: 自動の同じ振りの組の打点も、前の譜面に無ければ抜く（組がすき間なく続く所の写す側の入りで、
    # 前の版が手本の回の終わりをどの回でも抜いた＝_motif_breath の grp_cut・寄せる所では抜き直せず、写す側の回が置けずに守りが印を外して曲の
    # 2 割が動いた）。利用者の同じ振りは今まで通り抜かない
    gone_ok = lambda h: REP_SETS and (getattr(h, 'motif', None) or {}).get('auto') and not getattr(h, 'kept', False)
    have = {round(h.beat, 4) for h in hits}
    drop = [h for h in hits if not inside(h.beat) and (not fixed(h) or gone_ok(h)) and round(h.beat, 4) not in at]
    add_b = sorted(b for b in at if not inside(b) and b not in have)
    n_anch = sum(1 for h in hits if not inside(h.beat) and not getattr(h, 'kept', False))
    hand = [h for h in hits if not inside(h.beat) and not fixed(h) and round(h.beat, 4) in at and len(at[round(h.beat, 4)]) != h.hands
            and not getattr(h, 'speed_single', False)]   # 速さの上限で片手にした両手同時は両手に戻さない
    # くり返しのセット: 組を分けた・戻した組の回と組み直したセットの続きの所（anc['regroup']）の違いは上限に数えない（2026-11-30・そろえるのは
    # 今まで通り全部）。そこは写しでない素の打点・組み直した打点に戻るので前の譜面と違って当たり前＝数えると前の譜面が古いとみて曲の全部を
    # そろえず、4 拍の指示 1 つで外の 2〜4 割が変わった。数えない所は報告に書いて次の作り直しも同じに（REGROUP_LINE）＝前は次の指示を変えない
    # 作り直しで素の打点との違いが上限を超え、そこで 2 割が動いた（ずれる回が後ろへ移っただけ）
    rg = anc.get('regroup') or () if REP_SETS else ()
    nc = lambda b: not any(x - 1e-6 <= b < y - 1e-6 for x, y in rg)
    n_diff = (sum(1 for h in drop if nc(h.beat)) + sum(1 for b in add_b if nc(b)) + sum(1 for h in hand if nc(h.beat))) if rg else \
        len(drop) + len(add_b) + len(hand)
    if n_diff > max(4, SYNC_MAX * n_anch):
        anc['sync_skip'] = len(drop) + len(add_b) + len(hand)
    else:
        for h in hand:
            h.hands = len(at[round(h.beat, 4)])
            if h.hands == 1:
                h.force_dbl = False
        anc['sync_hands'] = sorted(h.beat for h in hand)
        hits = [h for h in hits if h not in drop]
        for b in add_b:
            nx = next((h for h in hits if h.beat > b), hits[-1] if hits else None)
            q = rhythm.Hit(b, len(at[b]), nx.sec_i if nx else 0, nx.phr_i if nx else 0, 'lead', 0.3)
            hits.append(q)
        hits.sort(key=lambda h: h.beat)
        anc['sync_cut'], anc['sync_add'] = sorted(h.beat for h in drop), add_b
    anc['fix'] = []
    _prev_parity(hits, None, anc, ons, margin)
    return hits


REGROUP_LINE = '- 寄せる所の打点の違いを数えない所（組を分けた所・次の作り直しも同じ・docs/方針.md 6.50）: '   # 次の作り直しが読む（_regroup_parse）


def _regroup_line(anc):
    rg = intent.merge_spans(list(anc.get('regroup') or ())) if REP_SETS else []
    return (REGROUP_LINE + '・'.join(f'{float(x)!r}〜{float(y)!r}' for x, y in rg)) if rg else ''


def _regroup_parse(md):
    """前の版の報告の REGROUP_LINE → [(拍, 拍)]（無ければ []）"""
    for ln in (md or '').splitlines():
        if ln.startswith(REGROUP_LINE):
            try:
                return [tuple(float(v) for v in s.split('〜')) for s in ln[len(REGROUP_LINE):].split('・') if s]
            except ValueError:
                return []
    return []


def _prev_parity(hits, events, anc, ons, margin):
    """自由に作る所（前後 margin 拍を含む）の振りの数（片手 1・両手 2）の偶奇を前の譜面に合わせる（_prev_sync の②）→ 変えた数。
    events があれば同じ所を一緒に抜く・足す（hits と events は同じ並び）。同じ振りの入りで打点を抜く・足す（_motif_breath）と偶奇が
    変わるので、その後にもう一度呼ぶ。合わせた所は anc['fix'] に足す"""
    at = anc['at']
    spans = intent.merge_spans([(x - margin, y + margin) for x, y in anc['free']])
    # 区間の指示で選び直した打点（hit.picked）も抜かない（2026-11-23・偽顔の拍 78.5 のベースを抜いた）＝抜くのは自由な所のほかの打点
    fixed = lambda h: getattr(h, 'kept', False) or getattr(h, 'motif', None) or h.src == 'lead' or getattr(h, 'picked', None)
    strength = {}
    for k in ('kick', 'snare', 'vocal', 'other'):
        for o in ons.get(k, []):
            strength[round(o.beat, 4)] = max(strength.get(round(o.beat, 4), 0.0), o.s)
    n = 0
    for x, y in spans:
        if not any(b < x - 1e-6 for b in at) or not any(b >= y - 1e-6 for b in at):
            continue
        n_new = sum(h.hands for h in hits if x - 1e-6 <= h.beat < y - 1e-6 and not getattr(h, 'kept', False))
        n_old = sum(len(f) for b, f in at.items() if x - 1e-6 <= b < y - 1e-6)
        if (n_new - n_old) % 2 == 0:
            continue
        end = y - margin   # 自由に作る所の終わり（この近くで合わせる＝つなぎ目）
        cut = [h for h in hits if x - 1e-6 <= h.beat < y - 1e-6 and h.hands == 1 and not fixed(h)
               and not getattr(h, 'force_dbl', False) and not getattr(h, 'force_strong', False)]
        n += 1
        if cut:
            h = min(cut, key=lambda h: (not (end - 2 - 1e-6 <= h.beat < y - 1e-6), h.s + strength.get(round(h.beat, 4), 0.0), -h.beat))
            j = hits.index(h)
            del hits[j]
            if events is not None:
                del events[j]
            anc['fix'].append(('抜いた', h.beat))
            continue
        bs = sorted(h.beat for h in hits)
        cand = [b for b, v in strength.items() if x - 1e-6 <= b < y - 1e-6 and abs(b * 2 - round(b * 2)) < 1e-6
                and all(abs(b - q) >= 0.5 - 1e-6 for q in bs)]
        if not cand:
            anc['fix'].append(('合わせられない', x))
            continue
        b = max(cand, key=lambda b: (strength[b], b))
        j = next((i for i, h in enumerate(hits) if h.beat > b), len(hits) - 1)
        nx = hits[j]
        hits.insert(j, rhythm.Hit(b, 1, nx.sec_i, nx.phr_i, 'lead', strength[b]))
        if events is not None:
            e1 = events[j]
            e0 = events[j - 1] if j > 0 else None
            t = e1.sec - (e1.beat - b) * ((e1.sec - e0.sec) / (e1.beat - e0.beat) if e0 and e1.beat > e0.beat else 0.5)
            events.insert(j, flow.Event(b, t, 1, e1.gid, e1.cyc))
        anc['fix'].append(('足した', b))
    return n


def _prev_anchor(hits, events, at, free, weight, margin):
    """前の結果の置き方（at）に弱く寄せる（Event.fix・重み weight・Event.anchored＝寄せた印）→ 寄せた打点の数。自由に作る所（free の
    前後 margin 拍）・ほかの決めたノーツがある打点・残したノーツの打点は寄せない。同じ振りの打点は寄せる（1回目の計算を前の譜面に
    近づける＝手本の置き方も前の譜面から取れる。_fix_motifs が同じ振りの重みで決め直す。寄せないと、同じ振りの決めが入る前の計算で
    手の割り振りが曲の頭から変わった）。
    自由に作る所の前後 margin 拍（つなぎ目のゆとり）にある同じ振りの打点は寄せる（2026-11-10）: そこが手本だと写す側（離れた所）まで
    変わった（作り物の曲で休みの小節の次から始まる組の手本の頭 拍 14〜16 → 写す側 46〜48。利用者「ミラー側へコピーする必要はない」）"""
    spans = [(x - margin, y + margin) for x, y in free]
    n = 0
    for h, ev in zip(hits, events):
        if ev.fix or getattr(h, 'kept', False):
            continue
        if any(x - 1e-6 <= ev.beat < y - 1e-6 for x, y in (free if getattr(h, 'motif', None) else spans)):
            continue
        f = at.get(round(ev.beat, 4))
        if f:
            ev.fix, ev.fix_w, ev.anchored = dict(f), weight, True
            n += 1
    return n


def _prev_groups(a, out, it, mu, end, only):
    """前の譜面に寄せる作り直し（--prev-intent）で、前の版のくり返しの組を引き継ぐための元 → {groups（repeat.parse_line・None＝分からない）,
    chains（echo.parse_table・None＝分からない）, touch（指示が変わった所）} か None（寄せない時）。読むのは前の版の報告（_prev_kimes と同じ所）。
    作業中（2026-11-09・棚上げの 2）: 区間の指示を 1 つ足すと、自動の同じ振り（repeat.find は利用者の区間を避ける）と続けて左右反転
    （echo.unify の続きの選び方）が曲の全部で組み直しになり、変えた所の外も変わった。
    選んだ区間だけ（--only）も引き継ぐ（2026-11-28）: 前は曲の全部で選び直した組・続けで区間の中を作り、報告にも区間の中の続け・往復しか
    書かず、次の作り直しがそれを曲の全部の引き継ぎとして読んで区間の外の続け・往復を外した。区間の外の指示の変化は効かない（外は今の
    譜面のまま）ので、変わった所は区間の中だけに切る。区間だけ・「ここから」の前の形の報告（_PART_LINE の行が無い＝作り直さなかった所の
    続け・往復が載っていない）の続け・往復は分からない（None＝曲の全部で選び直す）"""
    if not getattr(a, 'prev_intent', None) or getattr(a, 'no_anchor', None) or getattr(a, 'fresh', False):
        return None
    if getattr(a, 'variant', 0) or getattr(a, 'rare', False):
        return None
    cur = it or {'ranges': [], 'line': [], 'auto_rest': {'on': False, 'b': None}}
    prev = intent.load(a.prev_intent)
    bars = (mu or {}).get('bars') or ()
    # 振りにくさの差だけの変化は組を分けない（2026-11-26・置き方の段だけ＝組の全部の回に同じ段＝_group_tough。分けると写す側が素の打点に
    # 戻って曲の 3 割が変わり、組も 3.5 → 2.3 に減った）。段が変わった所は tough（その組の全部の回を自由に作る＝_tough_free）
    (pw, pt), (cw, ct) = intent.split_tough(prev), intent.split_tough(cur)
    free, glob, _ = intent.changed_ranges(pw, cw, bars, end)
    if glob:
        return None
    tough = intent.changed_ranges(pt, ct, bars, end)[0]
    if only:
        free, tough = _clip_spans(free, only), _clip_spans(tough, only)
    md = _prev_md(a, out, None)
    if md is None:
        return None
    whole = _whole_report(md)
    return {'groups': repeat.parse_line(md), 'chains': echo.parse_table(md) if whole else None,
            'loops': loops.parse_line(md) if whole else None, 'touch': list(free), 'tough': tough,
            'sets': _sets_carry_parse(md) if REP_SETS else None,   # くり返しのセットの元（行は区間だけ・「ここから」の報告にも曲の全部）
            'regroup': _regroup_parse(md) if REP_SETS else []}   # 前の版で寄せる所の打点の違いを数えなかった所（REGROUP_LINE）


def _clip_spans(spans, part):
    """[(拍, 拍)] を part＝(始まり, 終わり) の中に切る（外の物は除く）"""
    return [(max(x, part[0]), min(y, part[1])) for x, y in spans if x < part[1] - 1e-6 and y > part[0] + 1e-6]


# 区間だけ・「ここから」の報告の印の行（次の作り直しが読む＝_whole_report。この行が無い区間だけの報告は前の形＝作り直さなかった所の
# 続けて左右反転・短い往復が載っていない）。形を変えたら _whole_report とテストも直す
_PART_LINE = '- 作り直さなかった所の続けて左右反転・短い往復は前の版の報告から書き写した'


def _whole_report(md):
    """報告の続けて左右反転の表・短い往復の行が曲の全部の物か（全部を作り直した報告・区間だけの報告で _PART_LINE の行がある）"""
    return kime.partial_of(md) is None or _PART_LINE in md


def _part_of(only, cut):
    """作り直した所（区間だけ＝(a, b)・「ここから」＝(拍, 無限)・全部＝None）"""
    return tuple(only) if only else (cut, float('inf')) if cut is not None else None


def _part_carry(md, part, ec_plan, lp_plan, touch=()):
    """区間だけ・「ここから」の作り直しで、作り直さなかった所（part の外）にかかる前の版の続けて左右反転の続き・短い往復の区間を前の版の
    報告から → {rows: echo.table の extra, spans: 往復の区間（今の物と合わせた全部）, ok: 前の版の報告が曲の全部の物だったか}。
    part の中に収まる物・今の続け・区間と重なる物・指示が変わった所（touch）にかかる物は今の作り直しの物だけ（part をまたぐ前の続きは
    残す＝外のセットは前の譜面のまま・区間の中のセットは前の譜面に寄せてある）"""
    if md is None:
        return None
    inner = lambda b0, b1: b0 >= part[0] - 1e-6 and b1 <= part[1] + 1e-6
    ov = lambda b0, b1, xs: any(b0 < y - 1e-6 and b1 > x + 1e-6 for x, y in xs)
    cur = [(s, s + U * k) for s, U, k in ((ec_plan or {}).get('chains') or [])]
    rows = [(c, r) for c, r in echo.parse_rows(md) for sp in [(c[0], c[0] + c[1] * c[2])]
            if not inner(*sp) and not ov(*sp, cur) and not ov(*sp, touch)]
    spans = None
    if lp_plan is not None:
        mine = list(lp_plan['spans'])
        spans = sorted(mine + [s for s in (loops.parse_line(md) or []) if not inner(*s) and not ov(*s, mine) and not ov(*s, touch)])
    return {'rows': rows, 'spans': spans, 'ok': _whole_report(md)}


def _group_tough(hits, groups, it):
    """自動の同じ振りの組の回にかかる振りにくさの差を、組の全部の回の同じ所に（h.tough_g・_mark_tough が区間の差の代わりに読む）。
    同じ音楽は同じ振り＝写す側は手本の置き方の写しなので、写す側だけに付けた段は効かず、手本だけに付けた段は写す側にも出る → 回のどれかに
    付いた差を組の全部の回に（回どうしで違えば大きい方・同じ大きさなら + の方）。組にかからない打点・差の無い組は触らない"""
    if not groups or not any(intent.tough_of(r.get('set')) is not None for r in ((it or {}).get('ranges') or [])):
        return 0
    n = 0
    for g in groups:
        occ = g['occ']
        for k, (b0, b1) in enumerate(occ):
            for h in hits:
                if not (b0 - 1e-6 <= h.beat < b1 - 1e-6):
                    continue
                r = h.beat - b0
                vs = [v for o0, o1 in occ if o0 + r < o1 - 1e-6 for v in [intent.tough_at(it, o0 + r)] if v]
                if vs:
                    h.tough_g = max(vs, key=lambda v: (abs(v), v))
                    n += 1
    return n


def _sets_tough(hits, groups, it):
    """くり返しのセット: 左右逆の組（役 mir）の前の単位と後ろの単位の同じ所、同じ音楽の区間の組の回どうしの同じ所の振りにくさの差を、
    つながった所の全部に（h.tough_g・回どうしで違えば大きい方・同じ大きさなら + の方＝_group_tough と同じ決まり・2026-11-30）。
    後ろの単位は前の単位の左右逆に寄せるので、後ろの単位だけに付けた段は前の単位に出ず、左右逆の形が段の狙いと合わなかった。
    差の無い所・セットにかからない打点（ひとりの打点）は触らない → 付けた打点の数"""
    if not _SETS.get('plans') or not any(intent.tough_of(r.get('set')) is not None for r in ((it or {}).get('ranges') or [])):
        return 0
    pos = {round(h.beat * 48): h for h in hits if not getattr(h, 'kept', False)}
    par = {}

    def root(x):
        while par.get(x, x) != x:
            par[x] = par.get(par[x], par[x])
            x = par[x]
        return x

    def link(p, q):
        if p in pos and q in pos:
            rp, rq = root(p), root(q)
            if rp != rq:
                par[rq] = rp
    for g in groups or []:   # 組の回どうしの同じ所
        occ = [(float(o0), float(o1)) for o0, o1 in g['occ']]
        b0, b1 = occ[0]
        for p in [p for p in pos if b0 * 48 - 0.5 <= p < b1 * 48 - 0.5]:
            for o0, o1 in occ[1:]:
                q = p + round((o0 - b0) * 48)
                if q < o1 * 48 - 0.5:
                    link(p, q)
    for P in _SETS['plans']:   # 左右逆の組の前の単位と後ろの単位の同じ所（手本の座標・組の回・回の境目をまたいだ続きの写す側の回へも）
        m0 = P['occ'][0][0]
        offs = [float(o0) - m0 for o0, o1 in P['occ']] + [d for x0, x1, d in (P.get('maps') or ())]
        for a_, U_, sc, why, det, depth, mode in P['pairs']:
            if mode == 'skip' or not isinstance(det, dict) or det.get('role') != 'mir':
                continue
            L = U_ - nest.pcut(det)
            for d in offs:
                for p in [p for p in pos if (a_ + d) * 48 - 0.5 <= p < (a_ + d + L) * 48 - 0.5]:
                    link(p, p + round(U_ * 48))
    val = {}
    for p, h in pos.items():
        v = getattr(h, 'tough_g', None)
        v = v if v is not None else intent.tough_at(it, h.beat)
        if v:
            r = root(p)
            if r not in val or (abs(v), v) > (abs(val[r]), val[r]):
                val[r] = v
    size = {}
    for p in pos:
        size[root(p)] = size.get(root(p), 0) + 1
    n = 0
    for p, h in pos.items():   # つながった所（2 打点以上）だけ・ひとりの打点は今まで通り（区間の差）
        r = root(p)
        if r in val and size[r] >= 2:
            h.tough_g = val[r]
            n += 1
    return n


def _tough_free(anc, pg, groups):
    """前の譜面に寄せる時、振りにくさの差が変わった所にかかる自動の同じ振りの組の全部の回を自由に作る所に足す（手本の回を作り直さないと
    写す側に付けた段が効かない＝_group_tough）→ 足した回の数"""
    if not (anc.get('at') and pg and pg.get('tough') and groups):
        return 0
    ov = lambda x, y: x[0] < y[1] - 1e-6 and y[0] < x[1] - 1e-6
    add = [tuple(o) for g in groups if any(ov(o, s) for o in g['occ'] for s in pg['tough']) for o in g['occ']]
    if add:
        anc['free'] = intent.merge_spans(list(anc['free']) + add)
        anc.setdefault('what', []).append('振りにくさを変えた組の回 ' + '・'.join(f'{x:g}〜{y:g}' for x, y in add))
    return len(add)


def _carry_groups_line(pg, rgroups, echo_rep, lp_plan):
    """報告の「前の版のくり返しの組を引き継いだ」の行（前の譜面に寄せて前の版の組が分かった時だけ・作業中）"""
    if not pg:
        return ''
    parts = []
    if pg.get('groups') is not None:
        parts.append(f'同じ音楽の区間 {len(pg["groups"])} 組 → {len(rgroups or [])} 組')
    if pg.get('chains') is not None and echo_rep is not None:
        parts.append(f'続けて左右反転の続き {len(pg["chains"])} → {len(echo_rep.get("chains") or [])}')
    if pg.get('loops') is not None and lp_plan:
        parts.append(f'往復の区間 {len(pg["loops"])} のうち {lp_plan.get("kept", 0)} をそのまま・全部で {len(lp_plan["spans"])}')
    if not parts:
        return ''
    drop, grown = pg.get('dropped') or [], pg.get('grown') or []
    eg = (echo_rep or {}).get('regrown') or []
    return ('- 前の版のくり返しの組を引き継いだ（指示が変わった所にかかる組だけ組み直す）: ' + '・'.join(parts)
            + (f'。組から外した小節 拍 {"・".join(f"{a:g}〜{b:g}" for a, b in intent.merge_spans(drop))}' if drop else '')
            + (f'。指示が無くなった所で組を元の形に戻した小節 拍 {"・".join(f"{a:g}〜{b:g}" for a, b in intent.merge_spans(grown))}' if grown else '')
            + (f'。元の形に戻した続けて左右反転の続き 拍 {"・".join(f"{s:g}〜{s + U * k:g}" for s, U, k in eg)}' if eg else ''))


def _anchored_spans(free, margin):
    """前の譜面に寄せる所（自由に作る所 free の前後 margin 拍の外）→ [(拍, 拍)]。そこは打点を前の譜面にそろえてある（_prev_sync）ので、
    同じ振りの入りの前を抜く・足す（_motif_breath）をしない（試し）。しないと作り直すたびに入りの前の打点を 1 つずつ抜き続け、こだまの写しで
    拍 249〜267 が毎回変わった（抜いた拍 267.25 → 267 …）"""
    out, lo = [], -1e9
    for x, y in intent.merge_spans([(x - margin, y + margin) for x, y in free]):
        if x > lo:
            out.append((lo, x))
        lo = max(lo, y)
    out.append((lo, 1e9))
    return out


def _fresh_like(events):
    """前の譜面に寄せた打点（Event.anchored）の決めを外した打点の写し（同じ並び・ほかの印はそのまま）。短い往復（loops.plan）を、前の譜面に
    寄せない作り（1 回目）と同じ印の状態で選ぶため。そのままだと寄せた打点（決めたノーツとみる）と受け渡しの carry（前の譜面の同じ手の続き＝
    使いたい手）で往復を置ける所が無くなり、新しく作った譜面を指示を変えずに初めて作り直すと往復の所が変わった（作り物の曲で 4 ノーツ）"""
    out = []
    for ev in events:
        g = copy.copy(ev)
        if getattr(ev, 'anchored', False):
            g.fix, g.fix_w, g.anchored = None, None, False
        out.append(g)
    return out


def _anchor_line(anc, a):
    """報告の「前の譜面に寄せた」の行（--prev-intent・--no-anchor が無ければ空）"""
    if not anc:
        return ''
    if anc.get('why'):
        return f'- 前の譜面に寄せなかった（{anc["why"]}）。全部を新しく作った'
    fs = '・'.join(f'{x:g}〜{y:g}' for x, y in anc['free'])
    return (f'- 前の譜面に寄せた（重み {a.anchor_w:g}・寄せた打点 {anc.get("n", 0)}）。自由に作った所: '
            + (f'拍 {fs}（前後 {kime.ANCHOR_MARGIN:g} 拍も）＝' + '・'.join(anc.get('what') or []) if anc['free'] else '無し（指示は前の作り直しと同じ）')
            + (f'。新しい決めの前後 {anc["released"]} 打点は寄せない' if anc.get('released') else '')
            + (f'。寄せる所の打点を前の譜面にそろえた（抜いた 拍 {"・".join(format(b, "g") for b in anc["sync_cut"]) or "なし"}・'
               f'足した 拍 {"・".join(format(b, "g") for b in anc["sync_add"]) or "なし"}'
               + (f'・片手と両手を合わせた 拍 {"・".join(format(b, "g") for b in anc["sync_hands"])}' if anc.get('sync_hands') else '') + '）'
               if anc.get('sync_cut') or anc.get('sync_add') or anc.get('sync_hands') else '')
            + (f'。前の譜面と打点が {anc["sync_skip"]} 違うので打点はそろえない（前の譜面が古い）' if anc.get('sync_skip') else '')
            + ('。振りの数の偶奇を合わせた: ' + '・'.join(f'拍 {b:g} を{w}' if w != '合わせられない' else f'拍 {b:g}〜は合わせられない'
                                                    for w, b in anc['fix']) if anc.get('fix') else ''))


def _keep_line(keeps, plan):
    """報告の「そのまま残す」の行"""
    if not keeps:
        return ''
    fs = '・'.join(f'{x:g}〜{y:g}' for x, y in intent.merge_spans(keeps))
    if not plan:
        return f'- そのまま残す（拍 {fs}）は効かない: 結果のファイルが無い（前の譜面が無い）'
    return f'- そのまま残す: 拍 {fs} は前の譜面のまま（ノーツ {plan.get("keep_notes", 0)}・NLM の「固定」と同じ）'


LEFT_FAST_W = 1.0   # 片手だけで速く続ける振りを左手に置く減点の重み（右利きの譜面を基本に・docs/方針.md 6.25）
HAND_TECH_K = 0.3   # 角度・移動の減点の左右の倍率の差（左手 1＋k・右手 1−k・技術的に難しい振りを右手に・6.25）
# 切りやすさの決まり（2026-11-26 利用者「基本は切りやすく・意図的に難しくできる」・flow.Style.w_no_side・w_pair_skew）: 曲全体の既定は
# 横の振りを入れない（型・決めの横は隣の斜めに＝決めの重み kime.KIME_W 2.5・同じ振りの w_fix 4 より強く・残したノーツ 20 よりは弱い＝
# NLM で手で入れた横は残る）・両手同時の 45°・135° のずれを避ける（手拍子形 w_handclap と同じ強さ）。振りにくさの段が打点ごとに軽くする
# （flow.TOUGH の kskew・kside: +2 から斜めのずれを少し・+3 で横も・同じ日に「置き方の決まり」の 2 つのチェックから置き換えた・docs/方針.md 6.41）。
# --allow-side・--allow-skew は曲全体で外す（比べ・テスト用に残す・アプリは渡さない）。
# 横は 6 だと、同じ振りの写しで横を狙う両手同時の打点で「隣の斜め＝もう片方の手と 45° ずれて 8」「縦＝狙いから 90° で 8」より安く、
# 桃源郷で 2 つ残った → 10（3 曲で横・ずれ 0・振りの交互の崩れ・NLM の振りの警告は増えない・2026-11-26）
NO_SIDE_W = 10.0
PAIR_SKEW_W = 8.0
# 手ごとの曲の最初のノーツ（2026-12-13・flow.Style.w_first_lift・w_first_cross・docs/開発メモ/流れの計算.md）: 振り上げ側（↑↖↗）にしない・
# もう片方の手（もう振った手）の位置をまたがない（手が交差した始まり）。利用者のリプレイで最初のノーツの振り上げは 15 回中 9 回が悪い切り・
# 交差した始まりで青を赤で切ってやり直した。振り上げは前からある w_first_up（0.5）に足す。100＝派生の頭の偶奇（derive.parity_head）と組で
# どの難易度でも振り下ろしになる強さ（20 では派生の 9 譜面に振り上げが残り、同じ振り・左右反転を崩さずに直るのは 100 だけ・14 曲）。
# 残したノーツ（重い決め flow.FIRST_KEEP_W 以上）は動かさない。曲の頭だけ（手がまだ振っていない打点・長い休みの後は入れない）
FIRST_LIFT_W = 100.0
FIRST_CROSS_W = 10.0


SINGLE_HEAD = '- 速さの上限のために片手にした両手同時（打点は変えない）: '


def _speed_singles(hits, it, tempo):
    """振りの速さの上限 −1（打点の min_gap が intent.MIN_GAP[-1]）の両手同時で、前か後ろの打点が上限より近い物を片手にする → 片手にした拍の並び
    （2026-11-30 利用者「速い打点と隣り合う両手同時を片手にする」・打点＝打つタイミングは抜かない・足さない＝リズムはそのまま・ノーツは両手だった分だけ減る）。
    両手を決める指示（intent.HANDS_SET＝両手・スネア・キック）の区間と残したノーツは今まで通り。同じ振りの形・自動のくり返しに写った打点も
    min_gap を持つので同じ扱い。片手にした打点には印（speed_single）＝前の譜面に寄せる時の片手／両手合わせ（_prev_sync）が両手に戻さない"""
    lim = intent.MIN_GAP[-1]
    keep = intent.hit_ranges(it, intent.HANDS_SET)
    hs = sorted(hits, key=lambda h: h.beat)
    sec = [tempo.sec(h.beat) for h in hs]
    out = []
    for i, h in enumerate(hs):
        mg = getattr(h, 'min_gap', None)
        if h.hands != 2 or not mg or mg < lim - 1e-9 or getattr(h, 'kept', False) or h.src == 'kept':
            continue
        if any(x - 1e-6 <= h.beat < y - 1e-6 for x, y in keep):
            continue
        if (i > 0 and sec[i] - sec[i - 1] < mg - 1e-3) or (i + 1 < len(hs) and sec[i + 1] - sec[i] < mg - 1e-3):
            h.hands, h.force_dbl = 1, False
            h.speed_single = True
            out.append(h.beat)
    return out


def _speed_lines(notes, tempo, it):
    """報告の行「振りの速さの上限を守れなかった所」: 区間の指示「振りの速さの上限 −1」（intent.MIN_GAP の −1）の区間で、同じ手の振り（0.07 秒以内の
    続きは 1 つ）が上限より速く続いた所と訳（両手同時の前・後・打点が詰まっていて交互でも速い・交互にできたのに同じ手）。区間が無ければ []"""
    lim = intent.MIN_GAP[-1]
    spans = [(float(r['b0']), float(r['b1'])) for r in (it or {}).get('ranges') or [] if (r.get('set') or {}).get('speed') == -1
             and not (r.get('set') or {}).get('rest')]
    if not spans:
        return []
    ev = {}
    for n in notes:
        if n.get('c') in (0, 1):
            ev.setdefault(round(n['beat'], 4), set()).add(n['c'])
    evs = [(tempo.sec(b), b, hs) for b, hs in sorted(ev.items())]
    last, out = {}, []
    for i, (t, b, hs) in enumerate(evs):
        for h in sorted(hs):
            p = last.get(h)
            last[h] = t
            if p is None or t - p < 0.07 or t - p >= lim - 1e-3 or not any(x - 1e-6 <= b < y - 1e-6 for x, y in spans):
                continue
            pv = evs[i - 1] if i > 0 else None
            nx = evs[i + 1] if i + 1 < len(evs) else None
            if len(hs) == 2:
                why = '両手同時の前の片手から近い'
            elif pv and len(pv[2]) == 2 and t - pv[0] < lim:
                why = '直前が両手同時'
            elif nx and len(nx[2]) == 2 and nx[0] - t < lim:
                why = '直後が両手同時'
            elif i >= 2 and t - evs[i - 2][0] < lim:
                why = '打点が詰まっていて交互でも速い'
            else:
                why = '交互にできたのに同じ手'
            out.append((b, '左' if h == 0 else '右', t - p, why))
    if not out:
        return [SPEED_HEAD + f'無し（上限 {lim:g} 秒の区間 {len(spans)}）']
    cnt = {}
    for *_, w in out:
        cnt[w] = cnt.get(w, 0) + 1
    return [SPEED_HEAD + f'{len(out)}（上限 {lim:g} 秒・' + '・'.join(f'{k} {v}' for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])) + '）: '
            + '・'.join(f'拍 {b:g}（{h}手 {g:.2f} 秒・{w}）' for b, h, g, w in out[:40]) + ('・…' if len(out) > 40 else '')]


def _ease_lines(notes, a):
    """報告の節「切りやすさの決まり」: 決まり（振りにくさの段が受け持つ・--allow-side・--allow-skew の時は曲全体）と、この難易度の譜面の
    横の振り・両手同時の斜めのずれ（45°・135°）の数（NLM で手で入れて残したノーツ・区間の指示で入れた所も数える）"""
    by = {}
    for n in notes:
        if n.get('c') in (0, 1):
            by.setdefault(round(n['beat'], 4), {})[n['c']] = n['d']
    side = sum(1 for n in notes if n.get('c') in (0, 1) and n.get('d') in (2, 3))
    pairs = [v for v in by.values() if len(v) == 2]
    skew = sum(1 for v in pairs if flow.skew_pair(v[0], v[1]))
    rule = (f'横の振りを{"入れる（--allow-side）" if getattr(a, "allow_side", False) else "入れない（振りにくさ +3 の所は少し入る・型・決めの横は同じ振りの側の隣の斜めに）"}・'
            f'両手同時の 45°・135° のずれを{"許す（--allow-skew）" if getattr(a, "allow_skew", False) else "避ける（振りにくさ +2 から少し許す）"}')
    return ['', '## 切りやすさの決まり', '', f'- 決まり: {rule}（区間の指示「横の振り」「両手の向き」が勝つ）',
            f'- この難易度の譜面: 横の振り {side}・両手同時の斜めのずれ {skew}（両手同時 {len(pairs)} 組の中・NLM で手で入れた所も数える）',
            _first_line(notes)]


FIRST_ARROW = {0: '↑', 1: '↓', 2: '←', 3: '→', 4: '↖', 5: '↗', 6: '↙', 7: '↘', 8: '・'}


def first_notes(notes):
    """手ごとの曲の最初のノーツ → {手: ノーツ}（赤青だけ・同じ拍に同じ手が重なる時は列の小さい方）"""
    out = {}
    for n in sorted((n for n in notes if n.get('c') in (0, 1)), key=lambda n: (n['beat'], n['x'], n['y'])):
        out.setdefault(n['c'], n)
    return out


def first_bad(c, n, ox=None):
    """手の最初のノーツの崩れやすい所（振り上げ＝↑↖↗・もう片方の手のその時の位置 ox（列・まだ振っていなければ None）をまたぐ）の字の並び"""
    out = []
    if n['d'] in (0, 4, 5):
        out.append('振り上げ')
    if ox is not None and ((n['x'] > ox) if c == 0 else (n['x'] < ox)):
        out.append('手が交差')
    return out


def _first_lift_hands(at):
    """寄せる相手の置き方 {拍: {手: (x, y, d)}} → flow.Style.first_lift_hands（手の最初の振りが振り上げ側の手は 0＝寄せる相手に合わせる）"""
    out = [1.0, 1.0]
    for c in (0, 1):
        b = min((b for b, f in at.items() if c in f), default=None)
        if b is not None and flow.parity_of(c, at[b][c][2]) == flow.B:
            out[c] = 0.0
    return tuple(out)


def _first_line(notes):
    """報告の行: 手ごとの曲の最初のノーツ（決まり＝振り下ろし側・手が交差しない・FIRST_LIFT_W・FIRST_CROSS_W）。NLM で手で入れて残した所も数える"""
    fs = first_notes(notes)
    parts = []
    for c, nm in ((0, '左'), (1, '右')):
        n = fs.get(c)
        if n:
            prev = [m for m in notes if m.get('c') == 1 - c and m['beat'] < n['beat'] - 1e-6]
            bad = first_bad(c, n, max(prev, key=lambda m: m['beat'])['x'] if prev else None)
            parts.append(f'{nm} {FIRST_ARROW.get(n["d"], "?")} 列 {n["x"]} 段 {n["y"]}（拍 {n["beat"]:g}）' + (f'＝{"・".join(bad)}' if bad else ''))
    return '- 手ごとの曲の最初のノーツ（振り下ろし側・手が交差しない）: ' + ('・'.join(parts) if parts else '無し')


# 前の小節の居場所（2026-11-26 利用者「サビなどの中のノーツ配置に一貫性が乏しい」→「前の小節に寄せる案は OK」・flow.Style.w_home・
# docs/方針.md 6.36）: 同じまとまり（form の 4 小節のまとまり）の中の隣の小節は、同じ手の居場所（マスの重心）を前の小節に弱く寄せる
# （前の小節のその手の振りが Style.home_min＝2 以上の時だけ）。6 曲 × 種 3 で隣の小節の段の相関 −0.05 → +0.18（人のランク譜面 +0.09・
# 手本の K&Q +0.17）・曲の中の変化・曲どうしの重なり・くり返しの数・NLM の警告は種の揺れの範囲（左右反転できた割合は 84 → 83% と少し
# 下がる）。4 では反転が 86 → 78% に落ちた。前の譜面に寄せる作り直しでは前の版の作り方で寄せる所を決める（_plan_of）。--no-home で切る
HOME_W = 2.0
# 前の小節の居場所に寄せた曲（前の版も曲の全部で寄せた）を前の譜面に寄せて作り直す時の寄せる重み（--anchor-w が無い時・kime.ANCHOR_W 0.2 の
# 2 倍）。隣の小節どうしがつながるので、0.2 のままだと休みを 1 つ足した時に外が前のままの割合が 94 → 92%（最小 82 → 62%・6 曲 × 種 3）に
# 下がった。0.4 で 95%（最小 88%）・休みを外すと元に戻る割合 92 → 93%（寄せない今の作りと同じくらい）
HOME_ANCHOR_W = 0.4
# 型を使い切る（2026-11-26 利用者「型は最後まで使い切ろう」・flow.Style.cont_bars・docs/方針.md 6.37）: 小節ごとのテーマが替わっても、手の型の
# 1 周の途中なら 2 小節先まで・同じまとまりの中は前の小節のテーマの型で続ける。6 曲 × 種 3 で 1 周を使い切った入り 27 → 44%・6 振り以上の型の
# 後半が出た割合 8 → 39%（同じ音楽の区間・続けて左右反転・決めの数は同じ）。--no-theme-cont で切る
CONT_BARS = 2.0
# 振りにくい置き方を避ける既定（2026-11-26 利用者・docs/方針.md 6.38）: 利用者のリプレイで上の段の振り下ろしは 1 振り −9.4 点・上の段が同じ手で
# 続くのは −4.1 点（115 点満点）・作った譜面は人の 4 倍あった。上の段の振り下ろしの減点（flow.Style.row_cost の振り下ろしの上の段 0.2 に足す）・
# 上の段が同じ手で続く減点（w_top_again）の倍率。この 2 つだけだと曲どうしの 3 振りの並びの重なりが上がる（上の段を避けると下の段の同じ
# 並びが増える）＝曲ごとのマスの癖を強く散らす（style.targets の habit_k・前は style.HABIT_K 10）と組で使う（散らしだけだと上の段の振り下ろしが
# 増える）。上の隅の振り上げ（リプレイで落ちない）・左右に開く同時（点にほとんど出ない）・右手の外の列の下段は避けない（利用者）。--no-ease で切る
EASE_TOP_DOWN = 3.0
EASE_TOP_AGAIN = 2.0
EASE_HABIT_K = 2.5
# 箱の型どおり ×K（--box-follow）の時も、置き方の指示と振りにくさの段 +2・+3 の斜めのずれを ×K の前と同じ効き方に（2026-11-30・docs/方針.md 6.51）。
# False＝前の作り（比べ用）
BOX_FOLLOW_KEEP = True
# 腕の高さ −1（上の段を減らす）の重みに足す倍（2026-11-30・前から弱い＝上の段 −0.05〜−0.07 → 2 で −0.16・6/6・NLM の振りの警告は増えない）。
# 箱の型どおりの時だけ（--box-follow 無しは前と 1 ビットも同じ）・1＝前の重み
HEIGHT_K = 2.0
# 区間の指示「振りの速さの上限 −1」の打点の、同じ手が上限より速く続く減点の倍（flow.Style.w_fast_set・2026-11-30 利用者「減点を強くして、手を交互に
# させる。ノーツの数は変えない」）。打点は変えない＝両手同時の前後・打点が詰まった所は守れない（報告の「振りの速さの上限を守れなかった所」）
SPEED_W = 4.0
SPEED_HEAD = '- 振りの速さの上限を守れなかった所（同じ手が上限より速く続く・打点は変えない）: '


def _bar_blocks(mu, blocks):
    """小節ごとのまとまりの番号（form のまとまり・どれにも入らない小節は −1）"""
    blk = [-1] * len(mu['bars'])
    for k, b in enumerate(blocks):
        for i in range(b.i0, b.i1):
            if 0 <= i < len(blk):
                blk[i] = k
    return blk


def _home_bars(mu, blocks):
    """前の小節の居場所に寄せる小節 → (小節の頭の拍の並び, 小節ごとの「前の小節に寄せてよい」印＝前の小節と同じまとまりの中)"""
    bars = list(mu['bars'])
    blk = _bar_blocks(mu, blocks)
    link = [False] + [blk[i] >= 0 and blk[i] == blk[i - 1] for i in range(1, len(bars))]
    return bars, link


def _inside(hp, b):
    """_plan_of の答え hp でこの拍の打点に効かせるか（mode 'all'＝どこも・'in'＝spans の中だけ）"""
    return (hp or {}).get('mode', 'all') == 'all' or any(x - 1e-6 <= b < y - 1e-6 for x, y in (hp or {}).get('spans') or [])


def _mark_bars(events, hits, hb, hp=None, blk=None, cp=None):
    """流れの計算の前に、打点に小節の印を付ける。毎回付け直す（同じ振りの入りの合わせ・前の譜面にそろえる所で打点が足される・決めが入る）。
    前の小節の居場所（hp＝_plan_of の答え・None＝寄せない）: flow.Event.bar・home・home_w（'in' は spans の中の打点だけ寄せる＝外は居場所を
    数えるだけ）。型を使い切る（cp＝同じ形の答え・None＝続けない）: flow.Event.bar_theme（テーマの番号が form.BAR_GID＋小節＝小節のテーマ
    の時の (小節, まとまり)）・cont_off（'in' の外の打点では続けない）"""
    starts, link = hb
    for h, ev in zip(hits, events):
        bi = flow.bar_index(starts, ev.beat)
        ev.bar = bi if bi >= 0 else None
        ev.home = bool(link[bi]) if 0 <= bi < len(link) else False
        if hp is not None:
            ev.home_w = 0.0 if (not _inside(hp, ev.beat) or _home_off(h, ev)) else None
        if cp is not None:
            tb = ev.gid - form.BAR_GID
            ev.bar_theme = (tb, blk[tb]) if 0 <= tb < len(blk) else None
            ev.cont_off = not _inside(cp, ev.beat)


def _home_off(h, ev):
    """この打点では前の小節の居場所に寄せない（居場所は数える）か。くり返しのセット（--rep-sets）で左右入れ替えの型にした小節だけ寄せない
    （ほかはどの打点も寄せる＝続けて左右反転・同じ振りの写す側を外しても左右反転できた割合は戻らず、隣の小節の段の相関だけが下がった・
    docs/方針.md 6.36）"""
    bi = ev.bar
    return bi is not None and bi in (_SETS.get('mirror_bars') or {})


# ---------- くり返しのセット（compose --rep-sets・automap/rep_detect.py・nest.py・docs/方針.md 6.50）----------
# 音楽から見つけたすぐ後ろのくり返し（rep_detect）を頭から 2 つずつのセット（元・左右逆）に組み、セットの 2 つ目を 1 つ目の左右逆（手を入れ替えた
# 鏡写し）にする（nest）。段: 打点をそろえる（_sets_before・同じ音楽の区間の写しの前）→ 両手の数を戻す（_sets_comp・写しの後）→ 小節の型
# （_sets_bars・左右逆の単位は前の単位の型の左右入れ替え・新しいセットの頭は前の単位のどれとも違う型＝_sets_new_bars）→ 印（nest.mark）→
# 計算の後の見直し（nest.check・外す前に新しいセットの頭の型を引き直す＝_sets_retry）→ 左右逆が置けない続きの頭と終わりで両手の振りの向きの
# そろい方を合わせる（_sets_parity）→ 自動の組の写す側の回が手本どおりに置けなかった時の守り（_sets_guard）。
REP_SETS = False     # compose --rep-sets（_rep_sets_switch が作り直しのたびに入れ直す・切＝前と 1 ビットも同じ答え）
_SETS = {}           # 作り直し 1 回の中の状態（見つけた続き・使い方・印・外した組…・報告の元）
SETS_GID = 800000    # 左右入れ替えにした小節のテーマの番号（小節の外＝型を使い切るの続きにしない）
SETS_ECHO_K = 5.0    # 左右逆の印の重み（flow.Style.w_echo・w_echo_want・w_echo_phase）の倍（試し3 で 3 と 5 を比べた・5＝左右逆が流れの計算に負けない）
SETS_HOLE = 2.5      # リズムをそろえる時に残す型の空き（拍・echo.HOLE）
SETS_GUARD = 0.85    # 自動の組の写す側の回の手本どおりがこれ未満なら、その回の入りの前の左右逆の印を外して計算し直す（_sets_guard）
SETS_STEPS = 8       # 新しいセットの頭の小節の型: 箱から引き直すずらしの数（別の案の 1〜N 番と同じ引き方）
SETS_PAL = 5         # 同じ: 別の案のテーマの並びのずらしの数（箱で違う型が引けない・箱でない小節も）
SETS_OK = 0.5        # 同じ: 前の単位の型との「頭から 4 振りの同じ振りの割合」がこれ以下の候補を先に
SETS_M = 4           # 同じ: 比べる振りの数（頭から）
SETS_RETRY = 6       # 新しいセットの頭の後ろの左右逆の印を外す前に、新しいセットの頭の型を次の候補にして計算し直す回数
SETS_REROLL = 4      # 流れの計算の道の選び方で外れた印を外す前に、その続きの所だけ揺らぎの種を替えて計算し直す回数（_sets_reroll）
SETS_REASONS = ('onehand', 'alt', 'b_onehand')   # _sets_parity が直しを試す、印を外した訳（nest.check）
SETS_W = 4.0         # _sets_parity: 続きの頭の前・終わりの後ろの、打点を抜く・片手にする・足すのを探す範囲（拍）
SETS_HOW = ('cut', 'soften', 'add')   # _sets_parity: 試すやり方の順（抜く・片手にする・足す）
SETS_FOL_DROP = 2    # _sets_parity: 試すと同じ振りの手本どおりのノーツがこれより多く減るなら戻す


def _rep_sets_switch(a):
    """くり返しのセット（--rep-sets）の切り替えをモジュールの定数に入れる（作り直しのたびに入れ直す・a＝None は切＝前と同じ答え）。
    前の作り直しの状態も消す（同じプロセスで続けて作る時）"""
    global REP_SETS
    REP_SETS = bool(getattr(a, 'rep_sets', False)) if a is not None else False
    repeat.LONG = repeat.FLIP0 = REP_SETS
    echo.SETS = REP_SETS
    echo.HOLE = SETS_HOLE if REP_SETS else 0.0
    _SETS.clear()
    nest.reset()


def _sets_free(anc, hits, groups, md0, mu):
    """比べ用（--rep-sets-anchor）: 前の作りの譜面に寄せる時、くり返しの所だけ自由に作る所に（打点が前の譜面と違う小節・組の写す側の回で
    種類が前と違う回・くり返しのセットの組の所）"""
    edges = list(mu['bars']) + [mu['bars'][-1] + 4]
    at = anc['at']
    cur = {}
    for h in hits:
        if not getattr(h, 'kept', False):
            cur[round(h.beat, 4)] = h.hands
    old = {b: len(f) for b, f in at.items()}
    extra = []
    for i in range(len(edges) - 1):
        x, y = edges[i], edges[i + 1]
        c = {(b, v) for b, v in cur.items() if x - 1e-6 <= b < y - 1e-6}
        o = {(b, v) for b, v in old.items() if x - 1e-6 <= b < y - 1e-6}
        if c != o:
            extra.append((x, y))
    g0 = repeat.parse_groups(md0 or '') or []
    s0 = {(round(o['b0'], 4), round(o['b1'], 4), o['kind']) for g in g0 for o in g['occ'] if o['kind'] != 'model'}
    s1 = set()
    for g in (groups or []):
        for k, (b0, b1) in enumerate(g['occ']):
            if k:
                s1.add((round(float(b0), 4), round(float(b1), 4), 'mirror' if k % 2 != g.get('flip', 0) else 'same'))
    for b0, b1, kd in s0 ^ s1:
        extra.append((b0, b1))
    for x, y in nest.spans_b(_SETS.get('plans') or []):   # 手本の回と写す側の回の、セットの組の所
        extra.append((x, y))
    anc['free'] = intent.merge_spans(list(anc['free']) + extra)
    anc.setdefault('what', []).append('くり返しのセットの所（比べ用 --rep-sets-anchor）')


def _sets_touch_free(anc):
    """くり返しのセット: 前の譜面に寄せる時、自由に作る所（と前後 kime.ANCHOR_MARGIN 拍）にかかるセットの組は、組の全部（前の単位と後ろの単位・
    同じ音楽の区間の写す側の回も）を自由に作る所に（組の片方だけ作り直すと、寄せたもう片方と左右逆の印が引き合い、休みを足して外しても
    元の譜面に戻らなかった＝作り物の曲で前のまま 79%）。指示を変えない作り直し（自由に作る所が無い）は何も変えない"""
    if not anc.get('at') or not anc.get('free'):
        return
    m = kime.ANCHOR_MARGIN
    fr = [(x - m, y + m) for x, y in anc['free']]
    add = []
    for P in _SETS.get('plans') or []:
        m0 = P['occ'][0][0]
        for a_, U_, sc, why, det, depth, mode in P['pairs']:
            if mode == 'skip':
                continue
            e = a_ + 2 * U_ - nest.pcut(det)
            spans = [(o0 + a_ - m0, o0 + e - m0) for o0, o1 in P['occ']] + nest.map_spans(P, a_, e)
            if any(x < y2 - 1e-6 and y > x2 + 1e-6 for x, y in spans for x2, y2 in fr):
                add += spans
    for s, U, n, c in _SETS.get('prev_det') or []:   # 前の版の続きで自由に作る所にかかる物（今は使わない・形が変わった続き）も全部を
        x, y = s, s + U * n - c                         # （打点が前の版と違う所を寄せる所に残すと _prev_sync が打点をそろえなくなった）
        if any(x < y2 - 1e-6 and y > x2 + 1e-6 for x2, y2 in fr):
            add.append((x, y))
    if add:
        merged = intent.merge_spans(list(anc['free']) + add)
        if merged != intent.merge_spans(list(anc['free'])):
            anc['free'] = merged
            anc.setdefault('what', []).append('そこにかかるくり返しのセットの組')


def _sets_cuts(RD, det, rgroups, used_ok, fz, flip):
    """切った続き（rep_detect の LAST_CUT）の cut を nest へ（nest.DET_CUT・det と同じ並び）。中の短い検出を取りのけて足した続き（path 'cu'）が
    使い方の段（nest.plan・組の回の境目など）で使われない時は、取りのけた検出に戻す（その曲の検出は切った続きの無い時と同じ＝左右逆が減らない）
    → (戻した後の) det。記録は _SETS['cuts']"""
    import copy as _cp
    cuts = [float(RD.cut_beats(d)) for d in det]
    rec = {'last_cut': [dict(x) for x in RD.LAST_CUT],
           'absorb': [[list(k), [list(x) for x in v]] for k, v in RD.LAST_CUT_ABSORB], 'restored': []}
    _SETS['cuts'] = rec
    nest.DET_CUT[:] = cuts
    if not any(cuts):
        rec['cuts'] = []
        return det
    path = {(round(float(x['s']), 4), float(x['L']), int(x['n'])): x.get('path') for x in RD.LAST_CUT}
    absorb = {(round(float(k[0]), 4), float(k[1]), int(k[2])): [tuple(x) for x in v] for k, v in RD.LAST_CUT_ABSORB}
    g2 = _cp.deepcopy(rgroups)   # 使い方の段を写しの組で試す（本物の組・打点は変えない）
    ext = nest.ext_occ(det, g2, fz, flip)
    _, _, use = nest.plan(det, g2, used_ok, ext=ext)
    used_ci = {u['ci'] for u in use if u.get('st') == 'used'}
    drop = []
    for ci, (d, c) in enumerate(zip(det, cuts)):
        k = (round(float(d[0]), 4), float(d[1]), int(d[2]))
        if c and ci not in used_ci and path.get(k) == 'cu' and absorb.get(k):
            drop.append(ci)
            rec['restored'].append({'chain': [float(d[0]), float(d[1]), int(d[2]), c], 'back': [list(x) for x in absorb[k]],
                                    'why': sorted({u.get('kind') for u in use if u.get('ci') == ci} - {None})})
    if drop:
        det = sorted([d for ci, d in enumerate(det) if ci not in drop] + [x for ci in drop for x in absorb[(round(float(det[ci][0]), 4), float(det[ci][1]), int(det[ci][2]))]])
        cuts = [float(RD.cut_beats(d)) for d in det]
        nest.DET_CUT[:] = cuts
    nest.CUT.clear()
    rec['cuts'] = [[float(d[0]), float(d[1]), int(d[2]), c] for d, c in zip(det, cuts) if c]
    return det


def _sets_before(a, hits, rgroups, secs, avoid, pg=None):
    """くり返しのセットの段の頭（同じ音楽の区間の写しの前）: 写しの後の打点で続きを見つけ（rep_detect）、使い方を決め（nest.plan）、打点を
    そろえる（nest.align）。組の回とぴったり同じ単位のすぐ後ろの単位は組の回として足す（rgroups を直す＝この後の組の写しで置く・nest.ext_occ）。
    そろえる前の写しの区間ごとの打点と両手の数を控える（_sets_comp）。avoid＝利用者の意思入れの区間（打点を変えない）"""
    inside = lambda b: any(r0 - 1e-6 <= b < r1 - 1e-6 for r0, r1 in avoid)
    ins = lambda h, r: r[0] - 1e-6 <= h.beat < r[1] - 1e-6

    def used_ok(g):
        if any(getattr(h, 'motif', None) and any(ins(h, r) for r in g['occ']) for h in hits):
            return False
        return any(ins(h, g['occ'][0]) for h in hits)
    frozen = lambda h: (getattr(h, 'kept', False) or getattr(h, 'picked', False) or h.src in ('lead', 'kept') or inside(h.beat)
                        or bool(getattr(h, 'motif', None)))
    import copy as _cp
    h0, g0 = _cp.deepcopy(hits), _cp.deepcopy(rgroups)
    hb, _ = repeat.apply(h0, g0, secs)
    base = {}
    for h in hb:
        d = base.setdefault(h.sec_i, [0, 0])
        d[0] += 1
        d[1] += h.hands == 2
    from . import rep_detect as RD
    hbs = sorted(hb, key=lambda h: h.beat)   # 写しの後の打点（打つ打点の並び＝打点の道の手がかり）
    det = RD.detect(RD.load(a.stems, bounds=sorted({float(x.b0) for x in secs}), hits=[(h.beat, h.hands) for h in hbs]))
    # 利用者の意思入れの区間にかかる所は変えない（休みの区間は打点が無い＝frozen だけでは見つからない・指示が勝つ）
    blocked = lambda b0, b1: any(b0 < r1 - 1e-6 and b1 > r0 + 1e-6 for r0, r1 in avoid)
    fz = lambda b0, b1: (not blocked(b0, b1) and not any(frozen(h) for h in hits if b0 - 1e-6 <= h.beat < b1 - 1e-6)
                         and any(b0 - 1e-6 <= h.beat < b1 - 1e-6 for h in hits))
    flip = lambda g: g['flip'] if 'flip' in g else 0
    det = _sets_cuts(RD, det, rgroups, used_ok, fz, flip)
    carry = (pg or {}).get('sets') if not getattr(a, 'rep_sets_anchor', False) else None
    if carry is not None:   # 前の譜面に寄せる作り直し: 指示が変わった所にかからない続きは前の版のまま（_sets_carry）
        det = _sets_carry(det, carry, pg.get('touch') or ())
    _SETS['det'] = [list(d) for d in det]
    ext = nest.ext_occ(det, rgroups, fz, flip)
    for g in rgroups:
        if g.get('occ_kinds'):
            g['kinds'] = list(g['occ_kinds'])   # 報告の「同じ音楽の区間」の行は回ごとの種類で書く（次の作り直しが occ_kinds を読む）
    _SETS['extocc'] = [[ci, nm, list(o), kd, j] for ci, nm, o, kd, j in ext]
    plans, _SETS['split'], _SETS['use'] = nest.plan(det, rgroups, used_ok, ext=ext)
    hits, _ = nest.align(hits, plans, secs, frozen, blocked)
    plans = ([P for P in plans if any(p[6] != 'skip' for p in P['pairs'])]
             + [dict(P, pairs=[]) for P in plans if not any(p[6] != 'skip' for p in P['pairs'])])
    _SETS['plans_all'] = plans
    _SETS['plans'] = [P for P in plans if P['pairs']]
    _SETS['base'] = base
    ra = []
    for P in _SETS['plans']:
        m0 = P['occ'][0][0]
        for x, y in nest.regions([P]):
            for o0, o1 in P['occ']:
                ra.append((o0 + x - m0, o0 + y - m0))
            ra += nest.map_spans(P, x, y)   # 回の境目をまたいだ続きの手本の回の中の分（写す側の回）
    _SETS['regions_all'] = ra
    _SETS['spans'] = nest.spans_b(_SETS['plans'])
    return hits


# 左右逆にする続きの頭と終わりで、両手の振りの向きのそろい方を合わせる（_sets_parity）:
# 前の単位 A の手の振りの数（両手を含む）が L・R の時、後ろの単位 B を A の手を入れ替えた左右逆にできるのは、L と R の偶奇が同じで、A の頭で
# 両手の最後の振りの向きのそろい方（同じ向き＝偶数・違う向き＝奇数）がそれと合う時だけ。そろい方は片手の打点のたびに入れ替わる＝手の割り振りでは
# 変えられない（打点の並びで決まる）。合わない時、流れの計算は A の中で同じ手を続けて合わせ（A が片手寄り → 印を外す）、外すと交互の A の
# 後ろで左右逆が置けない（つなぎ目で同じ向き）。そこで、同じ振りの入りを合わせた後（そろい方がもう変わらない所）で、左右逆にならなかった単位の
# うち、打点のリズムは前の単位とそろっているのに、今の譜面のつなぎ目で左右逆の狙いがどの手も前の振りと同じ向きになる物は、続きの頭の前と
# 終わりの後ろの打点を 1 つずつ抜く・片手にする・足して（続きの中だけそろい方を入れ替える＝外のそろい方・前の譜面に合わせた偶奇はそのまま）、
# 印を戻して計算し直す。見直し（nest.check）を通って左右逆になり、ほかの左右逆・同じ振りの写しを崩さなければ残し、そうでなければ元に戻す。
# 同じ音楽の区間の手本の回の中の続きは、どの回でも同じ所を変え、その所の決めた置き方（Event.fix）を外して計算し直し、写す側に写し直す
# （_fix_motifs）。打点を変える所: ほかの続きの単位・同じ音楽の区間の回の境目をまたがない・残したノーツ・選び直した打点・区間の入り・
# 前の譜面に寄せる所（自由に作る所の外）・休みには触れない。

def _sets_at(gen):
    at = {}
    for n in gen:
        at.setdefault(round(n['beat'] * 48), {})[n['c']] = (n['x'], n['y'], n['d'])
    return at


def _sets_win(at, a, U):
    p0 = round(a * 48)
    return [(p - p0, c, x, y, d) for p, h in at.items() if a * 48 - 0.5 <= p < (a + U) * 48 - 0.5 for c, (x, y, d) in h.items()]


def _sets_mirrored(at, a, U):
    """後ろの単位が前の単位の左右逆（手を入れ替えた鏡写し）に 75% 以上なったか（切った続きの最後の組は合う部分の長さで）"""
    _c = nest.cut_at(a, U)
    Lw = U - _c if _c else U
    A, B = _sets_win(at, a, Lw), set(_sets_win(at, a + U, Lw))
    m = max(len(A), len(B))
    if m < 2:
        return False
    mir = {(r, 1 - c, 3 - x, y, nest.MD.get(d, d)) for r, c, x, y, d in A}
    return len(B & mir) / m >= 0.75 - 1e-9


def _sets_rhythm(at, a, U):
    """A と B の打点のリズム（所と片手／両手）が左右逆の物差し（0.75）に届くほどそろっているか"""
    _c = nest.cut_at(a, U)
    Lw = U - _c if _c else U
    ra = {}
    for r, c, x, y, d in _sets_win(at, a, Lw):
        ra[r] = ra.get(r, 0) + 1
    rb = {}
    for r, c, x, y, d in _sets_win(at, a + U, Lw):
        rb[r] = rb.get(r, 0) + 1
    na, nb = sum(ra.values()), sum(rb.values())
    m = max(na, nb)
    return m >= 2 and sum(min(v, rb.get(r, 0)) for r, v in ra.items() if rb.get(r) == v) / m >= 0.75 - 1e-9


def _sets_junction(at, a, U):
    """B＝[a+U, a+2U) の頭で、手ごとに、左右逆の狙い（A の反対の手の最初の振りの左右逆）がその手の前の振りと同じ向きか → {手: True＝同じ向き}"""
    b0 = round((a + U) * 48)
    _c = nest.cut_at(a, U)   # 狙いは前の単位の合う部分の中の最初の振り
    e0 = round((a + U - _c) * 48) if _c else b0
    ps = sorted(at)
    out = {}
    for c in (0, 1):
        tgt = next((h[1 - c] for p in ps if round(a * 48) - 0.5 <= p < e0 - 0.5 for h in (at[p],) if (1 - c) in h), None)
        prv = next((h[c] for p in reversed(ps) if p < b0 - 0.5 for h in (at[p],) if c in h), None)
        if tgt is None or prv is None:
            continue
        pt = flow.parity_of(c, nest.MD.get(tgt[2], tgt[2]))
        pp = flow.parity_of(c, prv[2])
        if pt is None or pp is None:
            continue
        out[c] = pt == pp
    return out


def _fx_get(e):
    return (e.fix, e.fix_w, e.__dict__.get('anchored', '_none_'))


def _fx_set(e, t):
    e.fix, e.fix_w = t[0], t[1]
    if t[2] == '_none_':
        e.__dict__.pop('anchored', None)
    else:
        e.anchored = t[2]


def _sets_parity(hits, events, gen, cost, flow_gen, anc, allow, block, rgroups, ons, mgroups):
    """左右逆が置けない続きの頭と終わりで両手の振りの向きのそろい方を合わせる（上の説明）→ (gen, cost)。記録は _SETS['parity']"""
    rec = _SETS.setdefault('parity', {})
    rec['blocks'] = []
    at = _sets_at(gen)
    info, plan_of = {}, {}
    for P in _SETS.get('plans') or []:
        for p in P['pairs']:
            k = (round(float(p[0]), 4), float(p[1]))
            info[k] = p[4] if isinstance(p[4], dict) else {}
            plan_of[k] = P
    undo = {(round(float(a_), 4), float(U_)): w_ for a_, U_, w_ in (_SETS.get('undo') or [])}
    marked = {(round(float(m_[0]), 4), float(m_[1])): m_ for m_ in (_SETS.get('marked') or []) if m_[2]}
    chains = {}
    for k, m_ in marked.items():
        a_, U_ = m_[0], m_[1]
        ch = (info.get(k) or {}).get('chain')
        P = plan_of.get(k)
        if not ch or P is None:
            continue
        s, Uc, n = float(ch[0]), float(ch[1]), int(ch[2])
        w = undo.get(k)
        ok = w is None and _sets_mirrored(at, a_, U_)
        jn = _sets_junction(at, a_, U_)
        rh = _sets_rhythm(at, a_, U_)
        cand = (not ok) and (w in SETS_REASONS or w is None) and rh and bool(jn) and all(jn.values())
        retry = (not ok) and w in SETS_REASONS and rh and bool(jn) and not any(jn.values())   # つなぎ目の向きは合うのに印を外した単位も、印を戻してもう一度
        _cc = float((info.get(k) or {}).get('ccut') or 0.0)   # 切った続きの終わり＝合う部分の終わり
        C = chains.setdefault((P['g'], s), {'s': s, 'e': s + Uc * n - _cc, 'g': P['g'], 'occ': [tuple(map(float, o)) for o in P['occ']], 'pairs': []})
        C['pairs'].append({'k': k, 'a': float(a_), 'U': float(U_), 'undo': w, 'ok': ok, 'cand': cand, 'retry': retry, 'rh': rh,
                           'jn': {('LR'[c]): v for c, v in jn.items()}})
    cs = sorted(chains.values(), key=lambda C: C['s'])
    for C in cs:
        C['kind'] = 'flip' if any(p['cand'] for p in C['pairs']) else ('retry' if any(p['retry'] for p in C['pairs']) else None)
        C['cand'] = C['kind'] is not None
    # 打点を変えてはいけない所（壁）: ほかの続きの単位・同じ音楽の区間の回（手本も写す側も）
    occs = [(float(o[0]), float(o[1])) for g in (rgroups or []) for o in g['occ']]
    regs = [(float(x), float(y)) for x, y in (_SETS.get('regions_all') or [])]
    free = intent.merge_spans([(x - kime.ANCHOR_MARGIN, y + kime.ANCHOR_MARGIN) for x, y in anc['free']]) if anc.get('at') else None
    pk = lambda x: getattr(x, 'picked', None)
    okb = lambda b: (allow is None or allow[0] - 1e-9 <= b < allow[1] - 1e-9) and not any(r0 - 1e-9 <= b < r1 - 1e-9 for r0, r1 in block) \
        and (free is None or any(x - 1e-9 <= b < y - 1e-9 for x, y in free))
    strength = {}
    for kk in ('kick', 'snare', 'vocal', 'other'):
        for o in ons.get(kk, []):
            strength[round(o.beat, 4)] = max(strength.get(round(o.beat, 4), 0.0), o.s)
    # 続きの塊: 隣り合う左右逆の置けない続き（同じ組・間にほかの続き・回の境目が無い）はまとめて 1 つに
    blocks = []
    for C in cs:
        if not C['cand']:
            continue
        if blocks and blocks[-1]['g'] == C['g'] and C['kind'] == 'flip' and blocks[-1]['kind'] == 'flip':
            B_ = blocks[-1]
            mid = (B_['e'], C['s'])
            if not any(x < mid[1] - 1e-6 and y > mid[0] + 1e-6 for x, y in regs if not (B_['s'] - 1e-6 <= x and y <= C['e'] + 1e-6)) \
                    and not any(mid[0] + 1e-6 < x < mid[1] - 1e-6 or mid[0] + 1e-6 < y < mid[1] - 1e-6 for x, y in occs):
                B_['e'] = max(B_['e'], C['e'])
                B_['chains'].append(C)
                continue
        blocks.append({'g': C['g'], 's': C['s'], 'e': C['e'], 'occ': C['occ'], 'chains': [C], 'kind': C['kind']})

    def walls(own):
        w = []
        for x, y in regs:
            if own[0] - 1e-6 <= x and y <= own[1] + 1e-6:
                continue
            w += [x, y]
        for x, y in occs:
            w += [x, y]
        return w

    def window(B_, side):
        """続きの塊の頭の前（side=0）・終わりの後ろ（1）の探す範囲（手本の座標）。壁を越えない＝同じ音楽の区間の手本の回の中の続きは
        回の中だけ（回の頭と終わりのそろい方は今のまま）"""
        s, e = B_['s'], B_['e']
        w = walls((s, e))
        if side == 0:
            lo = max([s - SETS_W] + [x for x in w if x <= s + 1e-6])
            return None if lo >= s - 1e-6 else (lo, s)
        hi = min([e + SETS_W] + [x for x in w if x >= e - 1e-6])
        return None if hi <= e + 1e-6 else (e, hi)

    def offs(B_):
        m0 = B_['occ'][0][0]
        return [0.0] + ([o0 - m0 for o0, o1 in B_['occ'][1:]] if B_['g'] != '外' else [])

    def find(B_, side):
        """抜く・片手にする・足す打点 → (やり方, 拍) か None。弱い・裏・続きに近い物から"""
        win = window(B_, side)
        if win is None:
            return None
        lo, hi = win
        D = offs(B_)
        bs = {round(h.beat, 4): h for h in hits}
        grp = B_['g'] != '外'

        def same_all(h, test):
            for d in D:
                x = bs.get(round(h.beat + d, 4))
                if x is None or not test(x) or not okb(x.beat):
                    return False
            return True
        base_ok = lambda x: not getattr(x, 'kept', False) and x.src not in ('lead', 'kept') and not pk(x) \
            and (grp or not getattr(x, 'motif', None))
        if side == 0:
            inside = [h for h in hits if lo + 1e-6 < h.beat < hi - 1e-6]
        else:
            inside = [h for h in hits if lo - 1e-6 <= h.beat < hi - 1e-6]
        key = lambda h: (h.s, abs(h.beat - round(h.beat)) < 1e-6, (B_['s'] - h.beat) if side == 0 else (h.beat - B_['e']))
        if 'cut' in SETS_HOW:
            c = [h for h in inside if h.hands == 1 and same_all(h, lambda x: x.hands == 1 and base_ok(x))]
            if c:
                return ('cut', min(c, key=key).beat)
        if 'soften' in SETS_HOW:
            c = [h for h in inside if h.hands == 2 and same_all(h, lambda x: x.hands == 2 and base_ok(x) and not getattr(x, 'force_strong', False))]
            if c:
                return ('soften', min(c, key=key).beat)
        if 'add' in SETS_HOW and not grp:   # 空いた所の強い音（拍の頭・裏）に 1 つ足す（前後 1/2 拍が空いている所）
            pts = sorted(h.beat for h in hits)
            cand = [b for b, v in strength.items() if lo + 1e-6 < b < hi - 1e-6 and abs(b * 2 - round(b * 2)) < 1e-6
                    and all(abs(b - q) >= 0.5 - 1e-6 for q in pts) and okb(b)]
            if cand:
                return ('add', max(cand, key=lambda b: (strength[b], -abs(b - (B_['s'] if side == 0 else B_['e'])))))
        return None

    def apply(B_, how, b):
        """→ 元に戻す控え"""
        us = []
        for d in offs(B_):
            x = round(b + d, 4)
            j = next((i for i, h in enumerate(hits) if abs(h.beat - x) < 1e-6), None)
            if how == 'cut':
                us.append(('cut', j, hits[j], events[j]))
                del hits[j], events[j]
            elif how == 'soften':
                h, e = hits[j], events[j]
                us.append(('soften', h, e, h.hands, e.hands, h.__dict__.get('force_dbl', '_none_'), _fx_get(e)))
                h.hands = e.hands = 1
                h.force_dbl = False
                if e.fix and len(e.fix) > 1:
                    _fx_set(e, (None, None, False))
            else:
                j = next((i for i, h in enumerate(hits) if h.beat > x), len(hits) - 1)
                nx = hits[j]
                e1 = events[j]
                e0 = events[j - 1] if j > 0 else None
                t = e1.sec - (e1.beat - x) * ((e1.sec - e0.sec) / (e1.beat - e0.beat) if e0 and e1.beat > e0.beat else 0.5)
                q = rhythm.Hit(x, 1, nx.sec_i, nx.phr_i, 'lead', strength.get(round(x, 4), 0.3))
                hits.insert(j, q)
                events.insert(j, flow.Event(x, t, 1, e1.gid, e1.cyc))
                us.append(('add', q))
        return us

    def loosen(B_, lo, hi):
        """同じ音楽の区間の手本の回の中の続き: どの回でも [lo, hi) の決めた置き方を外す（計算し直した手本を _fix_motifs で写し直す）→ 控え"""
        us = []
        for d in offs(B_):
            for h, e in zip(hits, events):
                if lo + d - 1e-6 <= h.beat < hi + d - 1e-6 and e.fix and not getattr(h, 'kept', False):
                    us.append(('fix', e, _fx_get(e)))
                    _fx_set(e, (None, None, False))
        return us

    def revert(us):
        for u in reversed(us):
            if u[0] == 'cut':
                hits.insert(u[1], u[2])
                events.insert(u[1], u[3])
            elif u[0] == 'soften':
                h, e, hh, eh, fd, fx = u[1:]
                h.hands, e.hands = hh, eh
                _fx_set(e, fx)
                if fd == '_none_':
                    h.__dict__.pop('force_dbl', None)
                else:
                    h.force_dbl = fd
            elif u[0] == 'fix':
                _fx_set(u[1], u[2])
            else:
                j = next(i for i, h in enumerate(hits) if h is u[1])
                del hits[j], events[j]

    def fixes():
        return [(e, _fx_get(e)) for e in events]

    def follow(gen_):
        """同じ振りの写す側の回の手本どおりのノーツの (合った数, 狙った数)"""
        if not mgroups:
            return (0, 0)
        r_, _ = _motif_match(hits, events, gen_, mgroups)
        return (sum(v[1] for v in r_.values()), sum(v[2] for v in r_.values()))

    undo_now = dict(undo)

    def n_ok(at_):
        return sum(1 for k, m_ in marked.items() if k not in undo_now and _sets_mirrored(at_, m_[0], m_[1]))
    base_ok, base_fol = n_ok(at), follow(gen)
    for B_ in blocks:
        r = {'s': B_['s'], 'e': B_['e'], 'g': B_['g'], 'kind': B_['kind']}
        rec['blocks'].append(r)
        if B_['kind'] == 'flip':
            f1, f2 = find(B_, 0), find(B_, 1)
        else:
            f1 = f2 = ('none', None)
        if f1 is None or f2 is None:
            r['st'] = 'no_place'
            continue
        restore = [p for C in B_['chains'] for p in C['pairs'] if p['undo'] and (p['cand'] or p['retry'])]
        grp = B_['g'] != '外'
        fx0 = fixes() if grp else None
        us = (apply(B_, *f1) + apply(B_, *f2)) if B_['kind'] == 'flip' else []
        if grp:
            lo_, hi_ = (min(f1[1], B_['s']), max(f2[1], B_['e']) + 1e-3) if B_['kind'] == 'flip' else (B_['s'], B_['e'])
            us += loosen(B_, lo_, hi_)
        for p in restore:
            for e_ in marked[p['k']][3]:
                e_.echo = p['U']
            undo_now.pop(p['k'], None)
        gen2, cost2 = flow_gen()
        if grp:   # 計算し直した手本を写す側に写し直す
            _fix_motifs(hits, events, gen2)
            gen2, cost2 = flow_gen()
        at2 = _sets_at(gen2)
        mk = [marked[p['k']] for C in B_['chains'] for p in C['pairs'] if p['k'] not in undo_now]
        und = nest.check(mk, gen2)
        mir = [p for C in B_['chains'] for p in C['pairs'] if _sets_mirrored(at2, p['a'], p['U'])]
        ok2, fol2 = n_ok(at2), follow(gen2)
        good = not und and len(mir) >= 1 and ok2 > base_ok and (fol2[1] - fol2[0]) <= (base_fol[1] - base_fol[0]) + SETS_FOL_DROP
        if good:
            r['st'] = 'kept'
            gen, cost, at, base_ok, base_fol = gen2, cost2, at2, ok2, fol2
            _SETS['undo'] = [u for u in (_SETS.get('undo') or []) if (round(float(u[0]), 4), float(u[1])) in undo_now]
            continue
        r['st'] = 'reverted'
        revert(us)
        if grp:
            for e, fx in fx0:
                _fx_set(e, fx)
        for p in restore:
            for e_ in marked[p['k']][3]:
                e_.echo = None
            undo_now[p['k']] = p['undo']
        gen, cost = flow_gen()
        at = _sets_at(gen)
    return gen, cost


def _sets_occ_follow(hits, events, gen):
    """自動の組の写す側の回ごとの手本どおりの割合 → {(組, 回の頭): (合った数, 狙った数)}"""
    at = {}
    for n in gen:
        at.setdefault(round(n['beat'], 4), {})[n['c']] = (n['x'], n['y'], n['d'])
    out = {}
    for h, ev in zip(hits, events):
        m = getattr(h, 'motif', None)
        if not (m and m.get('auto') and m.get('occ') and ev.fix):
            continue
        got = at.get(round(h.beat, 4), {})
        k = (m['key'], float(m['b0']))
        ok, n = out.get(k, (0, 0))
        out[k] = (ok + sum(got.get(c) == v for c, v in ev.fix.items()), n + len(ev.fix))
    return out


def _sets_guard(hits, events, gen, cost, flow_gen, motif_rep, motif_groups):
    """守り: 自動の組の写す側の回が手本どおりに置けなかった（SETS_GUARD 未満）時、その回の入りの前 8 拍に終わる続きの後ろの単位・
    その組の手本の回の中の続きの左右逆の印を外して計算し直す（手本の置き方を写す側の回にもう一度渡す）。良くならなければ前の答えに戻す
    → (gen, cost, motif_rep)。記録は _SETS['guard']"""
    fol = _sets_occ_follow(hits, events, gen)
    bad = {k: v for k, v in fol.items() if v[1] and v[0] / v[1] < SETS_GUARD}
    rec = {'bad': [[k[0], k[1], v[0], v[1]] for k, v in sorted(bad.items())], 'undo': [], 'kept': None}
    _SETS['guard'] = rec
    if not bad:
        return gen, cost, motif_rep
    models = {}
    for h in hits:
        m = getattr(h, 'motif', None)
        if m and m.get('auto') and m.get('occ') == 0:
            lo, hi = models.get(m['key'], (h.beat, h.beat))
            models[m['key']] = (min(lo, h.beat), max(hi, h.beat))
    gone = {(a_, U_) for a_, U_, w_ in (_SETS.get('undo') or [])}
    pick = []
    for a_, U_, n_, evs_ in _SETS['marked']:
        if (a_, U_) in gone or not n_:
            continue
        b0, b1 = a_ + U_, a_ + 2 * U_ - nest.cut_at(a_, U_)   # 切った続きの最後の組は合う部分の終わり
        for (key, c0), v in bad.items():
            near = c0 - 8.0 - 1e-6 <= b1 <= c0 + 1e-6
            mlo, mhi = models.get(key, (None, None))
            inm = mlo is not None and a_ < mhi + 1e-6 and b1 > mlo - 1e-6
            if near or inm:
                pick.append((a_, U_, evs_))
                break
    if not pick:
        return gen, cost, motif_rep
    keep = (gen, cost, motif_rep, [(e_, e_.echo) for a_, U_, evs_ in pick for e_ in evs_], [(e_, e_.fix) for e_ in events])
    for a_, U_, evs_ in pick:
        for e_ in evs_:
            e_.echo = None
        rec['undo'].append([a_, U_])
    gen, cost = flow_gen()
    _fix_motifs(hits, events, gen)
    gen, cost = flow_gen()
    motif_rep2, _ = _motif_match(hits, events, gen, motif_groups)
    fol2 = _sets_occ_follow(hits, events, gen)
    sc = lambda f: sum(v[0] for v in f.values()) / max(1, sum(v[1] for v in f.values()))
    rec['before'], rec['after'] = round(sc(fol), 4), round(sc(fol2), 4)
    if sc(fol2) <= sc(fol) + 1e-9:   # 良くならなかった＝印を戻して前の答え
        for e_, v_ in keep[3]:
            e_.echo = v_
        for e_, v_ in keep[4]:
            e_.fix = v_
        rec['kept'] = 'before'
        return keep[0], keep[1], keep[2]
    rec['kept'] = 'after'
    _SETS['undo'] = list(_SETS.get('undo') or []) + [(a_, U_, 'follow') for a_, U_, evs_ in pick]
    return gen, cost, motif_rep2


def _sets_comp(hits, groups, secs):
    """写しの後、区間ごとの両手の数をそろえる前の写しに戻す（組の回・セットの所の外で・強さの弱い両手を片手に／強い片手を両手に）"""
    hs = sorted(hits, key=lambda h: h.beat)
    base = _SETS['base']
    occ = [r for g in (groups or []) for r in g['occ']]
    inr = lambda b: any(x - 1.0 - 1e-6 <= b < y + 1.0 - 1e-6 for x, y in occ)
    now = {}
    for h in hs:
        d = now.setdefault(h.sec_i, [0, 0])
        d[0] += 1
        d[1] += h.hands == 2
    firsts = {}
    for h in hs:
        firsts.setdefault(h.sec_i, id(h))
    beats = [h.beat for h in hs]
    rep = {'want': 0, 'done': 0, 'short': 0, 'notes': (sum(v[0] for v in base.values()), len(hs))}
    for si in sorted(set(base) | set(now)):
        d = now.get(si, [0, 0])[1] - base.get(si, [0, 0])[1]
        if not d:
            continue
        rep['want'] += abs(d)
        pool = [h for h in hs if h.sec_i == si and not inr(h.beat) and id(h) != firsts[si] and not getattr(h, 'motif', None)
                and not getattr(h, 'kept', False) and not getattr(h, 'picked', False) and h.src not in ('lead', 'kept')
                and not getattr(h, 'reentry', False) and not getattr(h, 'force_strong', False)
                and not any(x - 1e-6 <= h.beat < y - 1e-6 for x, y in (_SETS.get('regions_all') or []))]
        if d > 0:
            cand = sorted((h for h in pool if h.hands == 2), key=lambda h: (h.s, h.beat))
        else:
            def roomy(h):
                i = beats.index(h.beat)
                return (i == 0 or h.beat - hs[i - 1].beat >= 0.5 - 1e-6) and (i + 1 >= len(hs) or hs[i + 1].beat - h.beat >= 0.5 - 1e-6)
            cand = sorted((h for h in pool if h.hands == 1 and roomy(h)), key=lambda h: (-h.s, h.beat))
        for h in cand[:abs(d)]:
            h.hands = 1 if d > 0 else 2
            rep['done'] += 1
        rep['short'] += max(0, abs(d) - len(cand))
    rep['dbl'] = (sum(v[1] for v in base.values()), sum(h.hands == 2 for h in hs))
    _SETS['comp'] = rep
    return hs


def _sets_sim(c, r, m=SETS_M):
    """2 つの型（{0: 左手, 1: 右手}）の頭から m 振りの同じ振りの割合（0〜1）"""
    tot = same = 0
    for h in (0, 1):
        x, y = (c or {}).get(h) or [], (r or {}).get(h) or []
        if not x or not y:
            continue
        for i in range(m):
            tot += 1
            same += tuple(x[i % len(x)]) == tuple(y[i % len(y)])
    return same / tot if tot else 1.0


def _sets_mir(c):
    return {0: theme.mirror(c[1]), 1: theme.mirror(c[0])}


def _sets_new_bars(bgd, fbox, mu, hits, plans):
    """新しいセットの頭の単位（細目の role 'new'）にかかる小節の型を、同じ続きの前の単位（元・左右逆・前の新しい置き方）の同じ所の小節の型
    とその左右逆のどれとも違う型に（頭から 4 振りの同じ振りの割合が一番小さい物）。箱の小節は箱から別の案と同じ引き方（_VariantBox＝melody.apply の
    step・振りにくさの段で絞ったまま）で、別の案のテーマの並び（_variant_guides）の候補も足す。元の単位・ほかの新しいセットの頭の単位にも
    かかる小節・続きの外にはみ出す小節は変えない → 記録 _SETS['newbars']"""
    bars = mu['bars']
    vbox, pal_of, blocks = _SETS.get('vbox'), _SETS.get('pal_of'), _SETS.get('blocks')
    end = lambda i: bars[i + 1] if i + 1 < len(bars) else bars[i] + 4
    allp = [p for P in plans for p in P['pairs'] if p[6] != 'skip']
    drivers = set()   # 型が置き方を決める単位（元・新しいセットの頭）
    for p in allp:
        s, U_, n = p[4]['chain']
        drivers.add((float(s), float(s + U_)))
        if nest.is_new(p):
            drivers.add((float(p[0] + p[1]), float(p[0] + 2 * p[1])))
    mot = {flow.bar_index(bars, h.beat) for h in hits if getattr(h, 'motif', None) and not (h.motif or {}).get('auto')}
    amot = {flow.bar_index(bars, h.beat) for h in hits if (getattr(h, 'motif', None) or {}).get('auto')}
    rows, alt = [], {}
    for p in sorted((p for p in allp if nest.is_new(p)), key=lambda p: p[0]):
        a, U, sc, why, det = p[:5]
        s, _, n = det['chain']
        pos = det['j'] + 1
        _cc = nest.pcut(det)   # 切った続きの最後の組（新しいセットの頭は n ≥ 3 の時だけ＝切った続きには無い）
        _ce = float(det.get('ccut') or 0.0)
        b0, b1 = float(a + U), float(a + 2 * U - _cc)
        for i in range(len(bars)):
            x0, x1 = float(bars[i]), float(end(i))
            if not (x0 < b1 - 1e-6 and x1 > b0 + 1e-6):
                continue
            row = {'bar': i, 'unit': [b0, b1], 'set': det.get('set'), 'chain': [s, U, n]}
            rows.append(row)
            if x0 < s - 1e-6 or x1 > s + U * n - _ce + 1e-6:
                row['how'] = 'chain_out'
                continue
            if any(d != (b0, b1) and x0 < d[1] - 1e-6 and x1 > d[0] + 1e-6 for d in drivers):
                row['how'] = 'driver'
                continue
            if i not in bgd or not bgd[i][1] or i in mot:
                row['how'] = 'no_theme' if i not in mot else 'motif'
                continue
            refs = []
            for k_ in range(1, pos + 1):   # 前の単位の同じ所（単位の長さずつ前）の小節の型とその左右逆
                xb = x0 - k_ * U
                if xb < s - 1e-6:
                    break
                j_ = flow.bar_index(bars, xb + 1e-6)
                if j_ in bgd and bgd[j_][1] and 0 in bgd[j_][1] and 1 in bgd[j_][1]:
                    refs += [bgd[j_][1], _sets_mir(bgd[j_][1])]
            cur = bgd[i]
            refs.append(cur[1])   # 今の型（同じ音楽の小節は元と同じ型を引いている）
            score = lambda c: max((_sets_sim(c, r) for r in refs), default=0.0)
            before = score(cur[1])
            row['before'] = round(before, 3)
            cands = []   # (近さ, 引き方, ずらし, bgd の項目, fbox の項目)＝前の単位のどれとも違う順（同じ近さは箱を先・ずらしの小さい順）
            if vbox is not None and i in fbox:
                for k in range(1, SETS_STEPS + 1):
                    bk, ok, rk = vbox(k)
                    if i in ok and bk[i][1] and not any(bk[i][1] == c[3][1] for c in cands):
                        cands.append((score(bk[i][1]), 'box', k, bk[i], (ok[i], rk['bar'][i])))
            if pal_of is not None and blocks is not None:   # 別の案のテーマの並びの候補も（試しでは箱の候補が足りない時だけの決まりが、いつも効いていた形で決めた）
                for k in range(1, SETS_PAL + 1):
                    if k not in alt:
                        nn, ss = intent.variant_spec(k)
                        _, seq = pal_of(ss)
                        alt[k] = _variant_guides(bgd, blocks, mu, seq, nn)
                    g = alt[k].get(i)
                    if g and g[1] and 0 in g[1] and 1 in g[1] and not any(g[1] == c[3][1] for c in cands):
                        cands.append((score(g[1]), 'pal', k, g, None))
            cands = [c for c in cands if c[0] < before - 1e-9]
            ok_ = [c for c in cands if c[0] <= SETS_OK + 1e-9]
            cands = sorted(ok_ or cands, key=lambda c: (round(c[0], 6), c[1] != 'box', c[2]))
            if not cands:
                row['how'] = 'same'
                continue
            _sets_put(bgd, fbox, i, cands[0])
            row.update({'how': cands[0][1], 'k': cands[0][2], 'after': round(cands[0][0], 3), 'n_cands': len(cands)})
            if i in amot and i not in fbox:   # 自動の同じ振りの手本の回で箱でない小節は、打点が組のテーマで置かれる（小節の型は効かない）
                row['eff'] = False
            e = _SETS.setdefault('t9c', {}).setdefault((round(b0, 4), float(U)), {'bars': [], 'cands': {}, 'pick': {}, 'tries': 0, 'log': []})
            e['bars'].append(i)
            e['cands'][i] = cands
            e['pick'][i] = 0
    _SETS['newbars'] = rows


def _sets_put(bgd, fbox, i, c):
    v, how, k, g, fb = c
    bgd[i] = g
    if fb is not None:
        fbox[i] = fb
    else:
        fbox.pop(i, None)


def _sets_retry(und, hits, events, bgd, fbox, bars, mod0, fspec, placed):
    """印を外す組（nest.check の答え）のうち、前の単位が新しいセットの頭の単位の物は、その単位の小節の型を次の候補にし（後ろの左右逆の
    小節も付け直す）、打点のテーマを付け直す（もう一度計算して見直す・候補が無い／SETS_RETRY 回を超えたら今まで通り外す）→ (外す物, 引き直した物)"""
    C = _SETS.get('t9c') or {}
    keep, re_, changed = [], [], set()
    for a_, U_, w_ in und:
        e = C.get((round(float(a_), 4), float(U_)))
        if e is None or e['tries'] >= SETS_RETRY:
            keep.append((a_, U_, w_))
            continue
        nxt = {i: e['pick'][i] + 1 for i in e['bars'] if e['pick'][i] + 1 < len(e['cands'][i])}
        if not nxt:
            keep.append((a_, U_, w_))
            continue
        e['tries'] += 1
        for i, n in nxt.items():
            e['pick'][i] = n
            _sets_put(bgd, fbox, i, e['cands'][i][n])
            changed.add(i)
        e['log'].append({'why': w_, 'to': {i: [e['cands'][i][n][1], e['cands'][i][n][2], round(e['cands'][i][n][0], 3)] for i, n in nxt.items()}})
        re_.append((a_, U_, w_))
    if not changed:
        return keep, re_
    done = dict(_SETS.get('bgd') or [])   # 左右入れ替えにした小節 → 元の小節（_sets_bars）＝付け直す
    grow = True
    while grow:
        grow = False
        for iB, iA in done.items():
            if iA in changed and iB not in changed:
                cyc = bgd[iA][1]
                bgd[iB] = (SETS_GID + iB, {0: theme.mirror(cyc[1]), 1: theme.mirror(cyc[0])}) + tuple(bgd[iA][2:])
                if iA in fbox:
                    fbox[iB] = fbox[iA]
                else:
                    fbox.pop(iB, None)
                changed.add(iB)
                grow = True
    for h, ev in zip(hits, events):   # 打点のテーマを付け直す（イベントを作った所と同じ決まり・小節の型か同じ振りの手本の回の小節の型）
        if getattr(h, 'kept', False):
            continue
        m = getattr(h, 'motif', None)
        if m:
            g_ = m.get('group')
            if g_ not in mod0:
                continue
            mb0, mlast = mod0[g_]
            if max(0, flow.bar_index(bars, min(mb0 + (h.beat - m['b0']), mlast))) not in changed:
                continue
            mb = _motif_box(h, m, mod0, fbox, bgd, bars, fspec) if fbox and MOTIF_BOX else None
            if mb:
                ev.gid, ev.cyc = (mb[0], mb[1]) if mb[0] != -1 else (-1, None)
                if mb[2] is not None:
                    placed[mb[2]] = fbox[mb[2]][1]
            continue
        bi = max(0, flow.bar_index(bars, h.beat))
        if bi not in changed or bi not in bgd:
            continue
        fb = fbox.get(bi)
        if fb and round(h.beat, 4) in fb[1]['skip']:
            ev.gid, ev.cyc = -1, None
            placed.pop(bi, None)
        else:
            ev.gid, ev.cyc = bgd[bi][0], bgd[bi][1]
            if fb:
                placed[bi] = fb[1]
            else:
                placed.pop(bi, None)
    return keep, re_


def _sets_reroll(und, events, gen, cost, flow_gen, seed):
    """印を外す組のうち、流れの計算の道の選び方で外れた物（前の単位が片手寄り・片手だけの単位の交代・後ろの単位が片手だけ）は、外す前に
    その続きの所（前後 SETS_W 拍）だけ揺らぎの種を替えて（Event.jseed）計算し直す（SETS_REROLL 回まで）。見直し（nest.check）を通って
    左右逆になった組が増えた時だけ残す（種を替えた所はそのまま）→ (外す物, gen, cost)。記録は _SETS['reroll']。
    全部作り直すと続きの前の譜面が種ごとに変わり、同じ組が種によって左右逆になったりならなかったりした（桃源郷の切った続き 拍 306〜334 は
    種 8 通りのうち 4 つ・前の譜面に寄せた試し14 は 8/8）"""
    rec = _SETS.setdefault('reroll', [])
    gone = {(a_, U_) for a_, U_, w_ in (_SETS.get('undo') or [])}
    live = [m_ for m_ in (_SETS.get('marked') or []) if m_[2] and (m_[0], m_[1]) not in gone]
    kf = lambda a_, U_: (round(float(a_), 4), float(U_))

    def score(g):
        u = nest.check(live, g)
        bad = {kf(a_, U_) for a_, U_, w_ in u}
        at = _sets_at(g)
        return sum(1 for m_ in live if kf(m_[0], m_[1]) not in bad and _sets_mirrored(at, m_[0], m_[1])), u
    base, _ = score(gen)
    for t in range(1, SETS_REROLL + 1):
        want = [(a_, U_) for a_, U_, w_ in und if w_ in SETS_REASONS]
        if not want:
            break
        spans = [(a_ - SETS_W, a_ + 2 * U_ - nest.cut_at(a_, U_) + SETS_W) for a_, U_ in want]
        evs = [e for e in events if any(x - 1e-6 <= e.beat < y - 1e-6 for x, y in spans)]
        old = [(e, e.jseed) for e in evs]
        for e in evs:
            e.jseed = (int(seed) * 1000003 + t * 7919 + 104729) & 0x7fffffff
        g2, c2 = flow_gen()
        ok2, u2 = score(g2)
        rec.append({'try': t, 'want': [list(x) for x in want], 'ok': [base, ok2], 'kept': ok2 > base})
        if ok2 > base:
            gen, cost, base, und = g2, c2, ok2, [(a_, U_, w_) for a_, U_, w_ in u2]
            js_ = (int(seed) * 1000003 + t * 7919 + 104729) & 0x7fffffff
            _SETS.setdefault('jseed', []).extend((x, y, js_) for x, y in spans)   # 報告に書いて次の作り直しが同じ所に同じ種（_sets_carry_line）
            continue
        for e, v in old:
            e.jseed = v
    return und, gen, cost


SETS_LINE = '- くり返しのセット（'   # 報告の行の頭（作る側は読まない＝形を変えてよい・ほかの行の頭と重ねない）
SETS_HEAD = '## くり返しのセットの場所（docs/方針.md 6.50）'
UNDO_WORD = {'onehand': '前の単位が片手寄り', 'b_onehand': '後ろの単位が片手だけ', 'plain': '左右対称の交互だけ', 'alt': '片手だけの単位の交代ができた',
             'follow': '同じ音楽の区間の写す側を守った', 'prev': '前の譜面で左右逆でない（寄せる所）', 'long': '組の所に 4 秒以上の片手の続き（派生）'}


def _sets_report(gen, tempo, off):
    """くり返しのセットの報告 → (行, 表の行)。行＝見つけた続き・使った続き・切った続き・左右逆の組と結果・外した訳・向きのそろい方の直し・守り。
    表＝使った続きごとの場所・単位×回・組・手がかり・単位の役（元・逆・新・新の逆）・左右逆になった組の数。表の行は「拍 」で始める
    （続けて左右反転の場所の表の読み方 echo.parse_rows に拾われない）"""
    if not REP_SETS:
        return '', []
    det = _SETS.get('det') or []
    cuts = {(round(float(c[0]), 4), float(c[1]), int(c[2])): float(c[3]) for c in ((_SETS.get('cuts') or {}).get('cuts') or [])}
    plans = _SETS.get('plans') or []
    at = _sets_at(gen)
    undo = {(round(float(a_), 4), float(U_)): w_ for a_, U_, w_ in (_SETS.get('undo') or [])}
    mk = {(round(float(m_[0]), 4), float(m_[1])): m_[2] for m_ in (_SETS.get('marked') or [])}
    chains, mir_n, mir_ok = {}, 0, 0
    for P in plans:
        for p in P['pairs']:
            if p[6] == 'skip':
                continue
            d = p[4] if isinstance(p[4], dict) else {}
            s, U, n = d.get('chain') or (p[0], p[1], 2)
            c = chains.setdefault((P['g'], round(float(s), 4), float(U)), {'g': P['g'], 's': float(s), 'U': float(U), 'n': int(n), 'src': d.get('src'),
                                                                          'cut': float(d.get('ccut') or 0.0), 'pairs': 0, 'ok': 0,
                                                                          'straddle': bool(d.get('straddle'))})
            if nest.is_new(p):
                continue
            k = (round(float(p[0]), 4), float(p[1]))
            c['pairs'] += 1
            mir_n += 1
            if mk.get(k) and k not in undo and _sets_mirrored(at, p[0], p[1]):
                c['ok'] += 1
                mir_ok += 1
    why = {}
    for w_ in undo.values():
        why[w_] = why.get(w_, 0) + 1
    par = [b for b in ((_SETS.get('parity') or {}).get('blocks') or []) if b.get('st') == 'kept']
    guard = (_SETS.get('guard') or {})
    rr = _SETS.get('reroll') or []   # 揺らぎを引き直した回（_sets_reroll）
    new_bars = [r for r in (_SETS.get('newbars') or []) if r.get('how') in ('box', 'pal')]
    n_in = sum(1 for c in chains.values() if c['g'] != '外')
    n_strad = sum(1 for c in chains.values() if c['straddle'])
    line = (f'{SETS_LINE}docs/方針.md 6.50・--rep-sets）: 見つけた続き {len(det)}（うち 2 回目の終わりを切った続き {len(cuts)}）・使った続き {len(chains)}'
            f'（同じ音楽の区間の手本の回の中 {n_in}・回の境目をまたいだ {n_strad}・組の外 {len(chains) - n_in - n_strad}）・左右逆の組 {mir_n} のうち'
            f'手を入れ替えた左右逆になった {mir_ok}'
            + (f'・印を外した {len(undo)}（' + '・'.join(f'{UNDO_WORD.get(k, k)} {v}' for k, v in sorted(why.items())) + '）' if undo else '')
            + (f'・新しいセットの頭の型を替えた小節 {len(new_bars)}' if new_bars else '')
            + (f'・左右逆の頭と終わりで向きのそろい方を合わせた {len(par)}' if par else '')
            + (f'・続きの所の揺らぎを引き直して計算し直した {sum(1 for x in rr)}（良くなった {sum(1 for x in rr if x["kept"])}）' if rr else '')
            + (f'・写す側の回を守って印を外した {len(guard.get("undo") or [])}' if guard.get('kept') == 'after' else ''))
    if not chains:
        return line, []
    mm = lambda b: f'{int((tempo.sec(b) + off) // 60)}:{(tempo.sec(b) + off) % 60:04.1f}'
    rows = ['| 拍（時刻・元の音源） | 単位×回 | 組 | 手がかり | 単位の役 | 左右逆になった |', '|---|---|---|---|---|---|']
    for c in sorted(chains.values(), key=lambda c: c['s']):
        e = c['s'] + c['U'] * c['n'] - c['cut']
        seq = '・'.join(('逆' if st == 0 else '新の逆') if r == 'mir' else ('元' if st == 0 else '新') for r, st in nest.unit_roles(c['n']))
        if c['cut']:
            seq += f'（終わり {c["cut"]:g} 拍は切った）'
        where = '組の外' if c['g'] == '外' and not c['straddle'] else ('回の境目をまたいだ' if c['straddle'] else f'{c["g"]} の手本の回の中')
        rows.append(f'| 拍 {c["s"]:g}〜{e:g}（{mm(c["s"])}〜{mm(e)}） | {c["U"]:g} 拍×{c["n"]} | {where} | {nest.why_of(c["src"])} | {seq} | '
                    f'{c["ok"]}/{c["pairs"]} |')
    return line, rows


def _sets_common(at, a, U):
    """組（拍 a・単位 U・切った続きの最後の組は合う部分）の前の単位と後ろの単位 → (両方にある位置の数, そのうち手を入れ替えた左右逆の数,
    打点（所と片手／両手）が同じか)"""
    _c = nest.cut_at(a, U)
    Lw = U - _c if _c else U
    A, B = {}, {}
    for r, c, x, y, d in _sets_win(at, a, Lw):
        A.setdefault(r, {})[c] = (x, y, d)
    for r, c, x, y, d in _sets_win(at, a + U, Lw):
        B.setdefault(r, {})[c] = (x, y, d)
    com = set(A) & set(B)
    mir = sum(1 for r in com if set(B[r]) == {1 - c for c in A[r]}
              and all(B[r].get(1 - c) == (3 - x, y, nest.MD.get(d, d)) for c, (x, y, d) in A[r].items()))
    same = set(A) == set(B) and all(len(A[r]) == len(B[r]) for r in A)
    return len(com), mir, same


SETS_RUN_SEC = 4.0   # 派生: 組の所にこの秒以上の片手の続き（同じ手の片手だけが続く）が基準に無くできたら左右逆の印を外す（_compose の見直し）
SETS_RUN_AFTER = 8.0   # 〃 組の所＝前の単位の頭から後ろの単位の終わりのこの拍後まで（左右逆で手の向きが変わり、すぐ後ろに続きができた＝ストロボの 2 拍の組）


def _sets_long_run(notes, a, b, sec):
    """ノーツ（gen の形）の [a, b) にかかる SETS_RUN_SEC 秒以上の片手の続きがあるか"""
    seq = sorted(_sets_at(notes).items())
    i = 0
    while i < len(seq):
        if len(seq[i][1]) != 1:
            i += 1
            continue
        c = next(iter(seq[i][1]))
        j = i
        while j + 1 < len(seq) and len(seq[j + 1][1]) == 1 and c in seq[j + 1][1]:
            j += 1
        b0, b1 = seq[i][0] / 48, seq[j][0] / 48
        if b1 >= a - 1e-6 and b0 < b - 1e-6 and sec(b1) - sec(b0) >= SETS_RUN_SEC - 1e-9:
            return True
        i = j + 1
    return False


def _sets_derive_line(notes, dv=None):
    """派生の報告の行: 基準の表の組のうち印を付けた組と、手を入れ替えた左右逆になった組・打点が前の単位と同じ組・両方の単位にある打点の
    左右逆（基準で左右逆になった組の全部で）・間引く・足すをそろえたか（derive.SetLinks）"""
    if not REP_SETS:
        return ''
    mk = _SETS.get('marked') or []
    at = _sets_at(notes)
    undo = {(round(float(a_), 4), float(U_)) for a_, U_, w_ in (_SETS.get('undo') or [])}
    live = [m for m in mk if m[2] and (round(float(m[0]), 4), float(m[1])) not in undo]
    ok = sum(1 for m in live if _sets_mirrored(at, m[0], m[1]))
    cm = [_sets_common(at, m[0], m[1]) for m in mk]
    com, mir, same = sum(x[0] for x in cm), sum(x[1] for x in cm), sum(1 for x in cm if x[2])
    how = ''
    if dv is not None and dv.get('set_links') is not None:
        how = ('・間引く・足すは組の前の単位と後ろの単位で同じ所（両手・片手も同じ所・前の単位の片手の数の偶奇を戻した '
               f'{dv.get("set_parity_fix", 0)}）')
    return (f'{SETS_LINE}docs/方針.md 6.50・派生は基準の報告の表から）: 基準で左右逆になった組 {len(mk)}・印を付けた {len(live)} のうち'
            f'手を入れ替えた左右逆になった {ok}・打点が前の単位と同じ組 {same}・両方の単位にある打点の左右逆 {mir}/{com}'
            + (f'（{mir / com:.0%}）' if com else '') + how)


SETS_CARRY_LINE = '- くり返しのセットの元（次の作り直しが引き継ぐ・docs/方針.md 6.50）: '


def _sets_carry_line():
    """報告の「くり返しのセットの元」の行（次の「変えた所だけ」が読む＝_sets_carry_parse・形を変えたら両方とテストを直す）:
    使った検出の続き（拍・単位・回数・一致・手がかり・切った拍＝nest.plan に渡した並びのまま）と、揺らぎを引き直した所（拍の範囲・種）"""
    if not REP_SETS or _SETS.get('det') is None:
        return ''
    det = _SETS.get('det') or []
    cuts = list(nest.DET_CUT) + [0.0] * max(0, len(det) - len(nest.DET_CUT))
    ds = ' '.join(f'{float(d[0])!r}:{float(d[1])!r}:{int(d[2])}:{float(d[3])!r}:{d[4]}:{float(c)!r}' for d, c in zip(det, cuts))
    js = ' '.join(f'{float(x0)!r}:{float(x1)!r}:{int(v)}' for x0, x1, v in (_SETS.get('jseed') or []))
    return f'{SETS_CARRY_LINE}続き {ds or "なし"} ／ 引き直し {js or "なし"}'


def _sets_carry_parse(md):
    """前の版の報告の「くり返しのセットの元」の行 → {'det': [(s, U, n, 一致, 手がかり, cut)], 'jseed': [(x0, x1, 種)]} か None（行が無い＝前の作り）"""
    for ln in (md or '').splitlines():
        if not ln.startswith(SETS_CARRY_LINE):
            continue
        body = ln[len(SETS_CARRY_LINE):]
        dpart, _, jpart = body.partition(' ／ 引き直し ')
        dpart = dpart[len('続き '):] if dpart.startswith('続き ') else dpart
        det, js = [], []
        try:
            for t in ([] if dpart.strip() == 'なし' else dpart.split()):
                s, U, n, r, src, c = t.split(':')
                det.append((float(s), float(U), int(n), float(r), src, float(c)))
            for t in ([] if jpart.strip() in ('なし', '') else jpart.split()):
                x0, x1, v = t.split(':')
                js.append((float(x0), float(x1), int(v)))
        except ValueError:
            return None
        return {'det': det, 'jseed': js}
    return None


def _sets_carry(det, carry, touch):
    """前の譜面に寄せる作り直し: 前の版の検出の続き（carry）のうち、指示が変わった所（touch）にかからない物はそのまま・かかる物は今の検出の
    （かかる）続きに替える（repeat.carry・echo の keep と同じ考え・指示を外した所は今の検出＝元の続きに戻る）→ det。nest.DET_CUT・記録も直す。
    前は曲の全部で検出と使い方を選び直し、指示を 1 つ足すと区間の外の組み方まで変わった（曲F の 4 拍の指示で外の同じノーツ 82%）"""
    hit = lambda s, e: any(s < y - 1e-6 and e > x + 1e-6 for x, y in touch)
    key = lambda d: (round(float(d[0]), 4), float(d[1]), int(d[2]))
    newcut = {key(d): float(c) for d, c in zip(det, list(nest.DET_CUT) + [0.0] * len(det))}
    keep = [((s, U, n, r, src), c) for s, U, n, r, src, c in carry['det'] if not hit(s, s + U * n - c)]
    kk = {key(d) for d, c in keep}
    add = [(tuple(d), newcut.get(key(d), 0.0)) for d in det
           if hit(float(d[0]), float(d[0]) + float(d[1]) * int(d[2]) - newcut.get(key(d), 0.0)) and key(d) not in kk]
    # 並びは今の検出の並び（前の版にだけある続きは、前の版でその前にあった続きのすぐ後ろ）＝指示を足して外すと元の並びに戻る
    pos_new = {key(d): i for i, d in enumerate(det)}
    ordk, last = {}, -1.0
    for j, (d, c) in enumerate(keep):
        if key(d) in pos_new:
            last = float(pos_new[key(d)])
            ordk[id(d)] = last
        else:
            ordk[id(d)] = last + 0.001 * (j + 1)
    for d, c in add:
        ordk[id(d)] = float(pos_new[key(d)])
    comb = sorted(keep + add, key=lambda x: ordk[id(x[0])])
    out = [d for d, c in comb]
    nest.DET_CUT[:] = [c for d, c in comb]
    rec = _SETS.setdefault('cuts', {})
    rec['cuts'] = [[float(d[0]), float(d[1]), int(d[2]), c] for d, c in comb if c]
    _SETS['carry'] = {'kept': len(keep), 'new': len(add), 'gone': [[s, U, n] for s, U, n, r, src, c in carry['det'] if hit(s, s + U * n - c)],
                      'spans': [(s, s + U * n - c) for s, U, n, r, src, c in carry['det'] if hit(s, s + U * n - c)]
                      + [(float(d[0]), float(d[0]) + float(d[1]) * int(d[2]) - c) for d, c in add]}   # 組み直した続きの所（_prev_sync の上限に数えない）
    _SETS['prev_det'] = [(s, U, n, c) for s, U, n, r, src, c in carry['det']]
    return out


def _sets_prev_state(anc, marked):
    """前の譜面に寄せる作り直し: 自由に作る所（前後 ANCHOR_MARGIN 拍）にかからない印の付いた組の、前の譜面で手を入れ替えた左右逆だったか
    → {(a, U): True|False}（前の版の形を優先する＝左右逆だった組は見直しで外さない・左右逆でなかった組は印を付けない・2026-11-30）。
    前は寄せる回にも見直しで外し・引き直しをし直し、寄せる所の打点を前の譜面にそろえた後の打点（全部作り直した回の見直しの時と違う）で
    外れ、指示を変えない 1 回目の「変えた所だけ」で左右逆が 2 組外れて置き方が 17% 動いた（作り物の曲）"""
    if not anc.get('at') or anc.get('sync_skip'):
        return {}
    at48 = {round(b * 48): f for b, f in anc['at'].items()}
    m = kime.ANCHOR_MARGIN
    fr = [(x - m, y + m) for x, y in anc.get('free') or ()]
    out = {}
    for a_, U_, n_, evs_ in marked:
        if not n_:
            continue
        e = a_ + 2 * U_ - nest.cut_at(a_, U_)
        if any(a_ < y - 1e-6 and e > x + 1e-6 for x, y in fr):
            continue
        out[(a_, U_)] = _sets_mirrored(at48, a_, U_)
    return out


def _sets_jseed_carry(events, pg):
    """前の譜面に寄せる作り直し: 前の版で揺らぎを引き直した所（報告の「くり返しのセットの元」の行）の打点に同じ種（Event.jseed）を付ける
    （指示が変わった所にかかる物は除く・付けた物は今の版の報告にも書く）→ 付けた打点の数。前は付けず、指示を変えない作り直しで同じ道を
    たどれずに左右逆が外れることがあった"""
    carry = (pg or {}).get('sets')
    if not carry or not carry.get('jseed'):
        return 0
    touch = pg.get('touch') or ()
    n = 0
    for x0, x1, v in carry['jseed']:
        if any(x0 < y - 1e-6 and x1 > x + 1e-6 for x, y in touch):
            continue
        for e in events:
            if x0 - 1e-6 <= e.beat < x1 - 1e-6:
                e.jseed = v
                n += 1
        _SETS.setdefault('jseed', []).append((x0, x1, v))
    return n


def _sets_parse(md):
    """報告のくり返しのセットの表（_sets_report の表の行）→ [(拍の始まり, 単位の長さ, 回数, 最後の単位の終わりの切った拍)]（無ければ []）"""
    import re
    out = []
    for m in re.finditer(r'^\| 拍 ([-\d.]+)〜([-\d.]+)（[^）]*） \| ([\d.]+) 拍×(\d+) \| [^|]+ \| [^|]+ \| [^|]+ \| \d+/\d+ \|$', md or '', re.M):
        s, e, U, n = float(m.group(1)), float(m.group(2)), float(m.group(3)), int(m.group(4))
        out.append((s, U, n, round(s + U * n - e, 4)))
    return out


def _sets_derive_pairs(at, md):
    """派生（展開）: 基準の報告のくり返しのセットの表の組のうち、基準の譜面 at（derive.swings の形）で手を入れ替えた左右逆になった組 →
    [(a, U, 切った拍)]（外側＝長い単位から・切った続きの最後の組は nest.CUT にも）"""
    at48 = {round(b * 48): h for b, h in (at or {}).items()}
    pairs = []
    for s, U, n, cut in _sets_parse(md):
        for j, (r, st) in enumerate(nest.unit_roles(n)):
            if j and r != 'base':
                pairs.append((s + (j - 1) * U, U, cut if j == n - 1 else 0.0))
    for a_, U_, c in pairs:
        if c:
            nest.CUT[(round(float(a_), 4), float(U_))] = float(c)
    return [(a_, U_, c) for a_, U_, c in sorted(pairs, key=lambda p: -p[1]) if _sets_mirrored(at48, a_, U_)]


def _sets_derive_marks(events, at, md):
    """派生（展開）: 基準の報告のくり返しのセットの表から、基準で手を入れ替えた左右逆になった組の後ろの単位の打点に Event.echo（基準と
    同じ印＝nest.mark・左右逆の印の重みも同じ）→ 印の組 [(a, U, 印の数, [打点])]（nest.check が見直す）。前は派生がセットを知らず、
    基準に寄せる重みだけでは左右逆が崩れた（桃源郷の Expert で基準の左右逆 8 組・派生 0 組・両方にある打点の左右逆 4 割）。
    派生は打点を間引く・足す＝前の単位の同じ拍に同じ片手／両手がある打点だけ（2026-11-30 から間引く・足すも組の前の単位と後ろの単位で
    同じ所に＝derive.SetLinks・_derive_core）。切った続きの最後の組は合う部分だけ（nest.CUT）"""
    eb = {round(e.beat * 48): e for e in events}
    out = []
    for a_, U_, c in _sets_derive_pairs(at, md):   # 外側（長い単位）を先に・内側で上書きしない（nest.mark と同じ）
        got = []
        for p, e in eb.items():
            if not ((a_ + U_) * 48 - 0.5 <= p < (a_ + 2 * U_ - c) * 48 - 0.5):
                continue
            r = eb.get(p - round(U_ * 48))
            if r is None or r.hands != e.hands or (e.fix and not getattr(e, 'anchored', False)):
                continue
            e.echo = U_
            e.want, e.want_w, e.hoflex, e.loop, e.erun = None, None, None, None, None
            got.append(e)
        out.append((a_, U_, len(got), got))
    return out


def _sets_bars(bgd, fbox, mu, hits, plans):
    """後ろの単位（小節に乗る物）の小節のテーマを、前の単位の同じ所の小節のテーマの左右入れ替えに（短い単位から・同じ振りの手本の打点は
    _motif_box が bgd の型を読む）。新しいセットの頭の単位は先に前の単位のどれとも違う型に（_sets_new_bars＝その後ろの単位が新しい型の
    左右逆になる）→ 左右入れ替えにした小節は _SETS['bgd']・前の小節の居場所に寄せない（_home_off・_SETS['mirror_bars']）"""
    bars = mu['bars']
    bset = {round(float(b), 3): i for i, b in enumerate(bars)}
    done = {}
    _sets_new_bars(bgd, fbox, mu, hits, plans)
    allp = sorted((p for P in plans for p in P['pairs'] if p[6] != 'skip' and not nest.is_new(p)), key=lambda p: (p[1], p[0]))
    for a, U, sc, why, det, depth, mode in allp:
        if U % 4 or round(a, 3) not in bset:
            continue
        q = int(U // 4)
        i0 = bset[round(a, 3)]
        if i0 + 2 * q > len(bars) or any(round(float(bars[i0 + x]) - float(bars[i0]), 3) != 4.0 * x for x in range(2 * q)):
            continue
        _cc = nest.pcut(det)   # 切った続きの最後の組は合う部分の小節だけ左右入れ替え（切った終わりの小節はその小節のふつうの型）
        for x in range(int((U - _cc) // 4) if _cc else q):
            iA, iB = i0 + x, i0 + q + x
            if iA not in bgd:
                continue
            gA = bgd[iA]
            cyc = gA[1]
            if not cyc or 0 not in cyc or 1 not in cyc:
                continue
            bgd[iB] = (SETS_GID + iB, {0: theme.mirror(cyc[1]), 1: theme.mirror(cyc[0])}) + tuple(gA[2:])
            if iA in fbox:
                fbox[iB] = fbox[iA]
            else:
                fbox.pop(iB, None)
            done[iB] = iA
    _SETS.setdefault('mirror_bars', {}).update(done)
    _SETS['bgd'] = sorted(done.items())


# 報告の「前の小節の居場所」の行の頭（次の作り直しが前の版の作り方を読む＝_home_mark。形を変えたら _home_mark とテストも直す）
HOME_LINE = '- 前の小節の居場所に'
HOME_PART = '自由に作った所だけ'


# 報告の「型を使い切る」の行の頭（_home_mark と同じ決まりで次の作り直しが読む＝_cont_mark）
CONT_LINE = '- 型の 1 周の途中は'


def _line_mark(md, head, off):
    """報告の head で始まる行 → 'full'（曲の全部で効かせた）・'part'（自由に作った所だけ＝HOME_PART）・'none'（行に off＝切る引数）・
    None（行が無い＝仕組みより前の版・報告が無い）"""
    for ln in (md or '').splitlines():
        if ln.startswith(head):
            if off in ln:
                return 'none'
            return 'part' if HOME_PART in ln else 'full'
    return None


def _home_mark(md):
    """報告の「前の小節の居場所」の行 → 'full'・'part'・'none'・None（_line_mark）"""
    return _line_mark(md, HOME_LINE, '（--no-home）')


def _cont_mark(md):
    """報告の「型を使い切る」の行 → 'full'・'part'・'none'・None（_line_mark）"""
    return _line_mark(md, CONT_LINE, '（--no-theme-cont）')


def _prev_md(a, out, dv):
    """前の版の作り方を読む報告: 派生は基準の報告（--base-report・無ければ結果のファイルの隣）・ほかは今の結果のファイルの報告（書き換える前）、
    無ければ --prev-intent の隣の報告（_prev_kimes と同じ）→ 中身か None"""
    if dv:
        paths = [Path(p) for p in filter(None, [getattr(a, 'base_report', None), out.with_suffix('.report.md')])]
    else:
        pi = getattr(a, 'prev_intent', None)
        paths = [out.with_suffix('.report.md')] + ([Path(pi).with_name(Path(pi).name[:-len('.intent.json')] + '.report.md')]
                                                   if pi and Path(pi).name.endswith('.intent.json') else [])
    for p in paths:
        try:
            return p.read_text(encoding='utf-8')
        except OSError:
            continue
    return None


def _plan_of(mark, anc, plan, only, cut, dv):
    """作り直しの仕組み（前の小節の居場所・型を使い切る）を効かせる所 → {mode: 'all'（曲の全部）・'in'（spans の中だけ）, spans, mark:
    報告の印 'full'|'part'}。mark＝前の版の報告のその仕組みの行（_home_mark・_cont_mark）。
    前の譜面に寄せる作り直し（--prev-intent）・選んだ区間だけ・「ここから」では、前の版が曲の全部で効かせていれば今まで通り曲の全部（前の
    譜面と同じ決まりで計算する＝指示を変えなければ前の譜面に戻る）。仕組みより前の版（行が無い）か一部だけなら、自由に作る所（指示が変わった
    所の前後 kime.ANCHOR_MARGIN 拍）だけ（'in'・前の版がその仕組み無しで作った譜面の寄せる所でも効かせると、指示を変えていないのに曲のノーツの
    1 割ほどが変わった・前の小節の居場所・6 曲 × 種 3・寄せない時は 1.5%）。前の譜面に寄せる所の寄せる相手を前の譜面の前の小節の居場所に
    固定する形も試したが、指示を変えない作り直しで前のままの割合が下がった（docs/方針.md 6.36）。
    派生（--derive-from）は基準の報告の印を見る（基準が曲の全部で効かせていれば曲の全部・前の基準なら効かせない＝前と同じ答え）"""
    if dv:
        return {'mode': 'all', 'mark': 'full'} if mark == 'full' else {'mode': 'in', 'spans': [], 'mark': 'part'}
    kept = bool(anc.get('at')) or (plan is not None and (only or cut is not None))
    if not kept or mark == 'full':
        return {'mode': 'all', 'mark': 'full'}
    if anc.get('at'):
        return {'mode': 'in', 'spans': [(x - kime.ANCHOR_MARGIN, y + kime.ANCHOR_MARGIN) for x, y in anc['free']], 'mark': 'part'}
    return {'mode': 'all', 'mark': 'part'}   # 選んだ区間だけ・「ここから」: 作り直す所は全部（外は前の版のまま＝前の作り）


def _user_avoid(it):
    """自動の同じ振り・続けて左右反転・量の目安が避ける利用者の意思入れの区間 [(拍, 拍)]。振りにくさの差だけの区間（set が tough と
    コメントだけ）は除く＝置き方の段だけの指示は組を壊さない（組の全部の回に同じ段＝_group_tough・2026-11-26）。
    ★の帯（band・2026-11-26 に除いた＝効かない）とコメントは無い物として数える（★の帯だけ・コメントだけ・中身の無い区間は避けない。
    前はコメントだけ・中身の無い区間も避け、自動のくり返し・続けて左右反転が止まって譜面が変わった・2026-11-28）"""
    from . import library_setting
    out = []
    for r in ((it or {}).get('ranges') or []):
        st = {k: v for k, v in library_setting.drop_set(r.get('set') or {}).items() if k not in ('band', 'comment')}   # 型の幅・型の変わり方・腕の高さ +1 も除いた（2026-11-28）
        if not st:
            continue
        if set(st) <= set(intent.TOUGH_ONLY) and intent.tough_of(st) is not None:
            continue
        out.append((float(r['b0']), float(r['b1'])))
    return out


def _tough_level(a):
    """曲の振りにくさの段（compose --tough・−2〜+3）。--no-ease なら None（段を使わない＝前の作り）"""
    if not getattr(a, 'ease', True):
        return None
    return flow.tough_clamp(getattr(a, 'tough', 0) or 0)


def _hit_tough(h, song, mods=None):
    """打点の振りにくさの段＝曲の段（song）＋区間の差（自動の同じ振りの組の差 tough_g・無ければ意思入れの set.tough → 打点の mods の tough）
    を −2〜+3 に（_mark_tough とメロディの箱の段で絞る所が同じ決まり）"""
    tg = getattr(h, 'tough_g', None)   # 自動の同じ振りの組の差（_group_tough）
    return flow.tough_clamp(song + (tg if tg is not None else ((getattr(h, 'mods', None) or mods or {}).get('tough') or 0)))


def _mark_tough(events, hits, song):
    """流れの計算の前に、打点に振りにくさの段（flow.Event.tough）を付ける。段＝曲の段（song）＋区間の差（意思入れの set.tough →
    打点の mods の tough）を −2〜+3 に。0 は None（段 0＝作り直しの既定の Style のまま＝前と 1 ビットも同じ答え）。song が None
    （--no-ease）・残したノーツの打点は付けない。毎回付け直す（打点が足される・決めが入る）"""
    for h, ev in zip(hits, events):
        if song is None or getattr(h, 'kept', False):
            ev.tough = None
            continue
        ev.tough = _hit_tough(h, song, ev.mods) or None


# 報告の「振りにくさ」の行の頭（派生・次の作り直しは読まない＝形を変えてよい・画面の表示用）
TOUGH_LINE = '- 振りにくさ: '


def _tough_line(a, it, song):
    """報告の「振りにくさ」の行: 曲の段と区間の段"""
    if song is None:
        return TOUGH_LINE + '段を使わない（--no-ease＝前の作り）'
    sg = lambda k: f'{k:+d}' if k else '0'
    rs = [(r['b0'], r['b1'], flow.tough_clamp(song + d)) for r in ((it or {}).get('ranges') or [])
          for d in [intent.tough_of(r.get('set'))] if d is not None]
    return (TOUGH_LINE + f'曲の段 {sg(song)}' + (f'（{flow.TOUGH_MIN}〜+{flow.TOUGH_MAX}・段 0＝既定）' if True else '')
            + ('・区間の段: ' + '・'.join(f'拍 {b0:g}〜{b1:g} は {sg(k)}' for b0, b1, k in rs) if rs else ''))


def _ease_line(a):
    """報告の「振りにくい置き方」の行（EASE_*・--no-ease）"""
    if not getattr(a, 'ease', True):
        return '- 振りにくい置き方を避ける既定を切った（--no-ease）'
    return (f'- 振りにくい置き方を避けた: 上の段の振り下ろし（減点 +{EASE_TOP_DOWN:g}）・上の段が同じ手で続く（減点 ×{EASE_TOP_AGAIN:g}）・'
            + (f'曲ごとのマスの癖を強く散らす（{EASE_HABIT_K:g}・前は {style.HABIT_K:g}）' if EASE_HABIT_K else 'マスの癖の散らしは前のまま')
            + '。上の隅の振り上げ・左右に開く同時は避けない')


def _cont_line(cp):
    """報告の「型を使い切る」の行（cp＝_plan_of の答え・None＝切った）"""
    if cp is None:
        return f'{CONT_LINE}次の小節で続けない（--no-theme-cont）'
    part = (f'・{HOME_PART}＝前の版は続ける前の作りなので、前の譜面に寄せた所・残した所は前のまま。曲の全部に効かせるのは「全部作り直す」'
            if cp.get('mark') == 'part' else '')
    return f'{CONT_LINE}次の小節でもその型で続けた（{CONT_BARS:g} 小節先まで・同じまとまりの中・小節ごとのテーマ{part}）'


def _home_line(notes, hb, a, mu, blocks, mark='full', on=True):
    """報告の「前の小節の居場所」の行: 寄せたか（on・mark＝_plan_of）・同じまとまりの中の隣の小節どうしの同じ手の居場所（マスの重心）の
    動きの平均（マス）"""
    starts, link = hb or _home_bars(mu, blocks)
    cen = {}
    for n in notes:
        if n.get('c') in (0, 1):
            bi = flow.bar_index(starts, n['beat'])
            if bi >= 0:
                cen.setdefault((n['c'], bi), []).append((n['x'], n['y']))
    mv = []
    for (c, bi), ps in cen.items():
        qs = cen.get((c, bi + 1))
        if len(ps) >= 2 and qs and len(qs) >= 2 and bi + 1 < len(link) and link[bi + 1]:
            p = (sum(x for x, _ in ps) / len(ps), sum(y for _, y in ps) / len(ps))
            q = (sum(x for x, _ in qs) / len(qs), sum(y for _, y in qs) / len(qs))
            mv.append(abs(p[0] - q[0]) + abs(p[1] - q[1]))
    m = f'{sum(mv) / len(mv):.2f} マス（{len(mv)} 組）' if mv else '数える小節が無い'
    part = (f'・{HOME_PART}＝前の版は寄せる前の作りなので、前の譜面に寄せた所・残した所は前のまま。曲の全部に効かせるのは'
            '「全部作り直す」' if mark == 'part' else '')
    return ((f'{HOME_LINE}寄せた（重み {HOME_W:g}・同じまとまりの中の隣の小節{part}）' if on else
             f'{HOME_LINE}寄せない（--no-home）') + f': 隣の小節の同じ手の居場所の動き 平均 {m}')


# 長い間（flow.Style.reset_gap 秒）の後で振りの順をやり直す（同じ向きを続ける）減点。NLM はやり直しを間の長さによらず振りの警告にする。
# 前は flow の既定の 3 で、先読み（flow_nb._look_tables）がやり直しを見込むようにしたら（2026-11-10）、同じ振りの写しの頭の向きを合わせる
# やり直しが増え、11 曲の NLM の振りの警告が 11 → 24 になった。30 で 13・60 で 11（直す前と同じ・派生の derive.W_RESET も 60）
W_RESET = 60.0
# メロディの箱（新しい作り）の時、同じ振りの写す側（2 回目から）でない打点の振りの順のやり直しの減点（Event.reset_w・2026-11-28）。NLM は間の長さに
# よらずやり直しを警告にするが、流れの計算は reset_gap（1.5 秒）の後なら W_RESET で許す＝同じ振りの回の出口・間の後の強い拍で使っていた。
# 箱の型（小節ごとに頭からたどり直す）で同じ振りの手本を作ると回の出口の向きが前と変わり、やり直しが増えた（6 曲×種 9 で 54 → 61）。
# 同じ振りの写す側は今まで通り（写す側は手本に合わせるためにやり直しを使う＝全部を重くすると手本どおりが 0.95 → 0.92・150 で 0.93）。手本の回は
# 重くする（2026-11-28 利用者「警告の対策も入れよう」・手本の回も今まで通りだと警告 52）。前の譜面に寄せる打点も今まで通り
# （寄せる重みより重いと曲の後ろの振りの向きの位相ごと入れ替わった＝こだまで前のまま 68%）
RESET_BOX_W = 400.0
# 自動の同じ振り（同じ音楽の区間）の手本の回（occ 0）の入りから RESET_BOX_HEAD 拍（1 小節）の打点は、やり直しの減点を W_RESET のまま
# （2026-11-28・docs/方針.md 6.49）: 手本の入りで両手の振りの向きのそろい方が直前と合わない時、合わせる道は休みでのやり直ししか無く、
# それが RESET_BOX_W だと流れの計算は手本の区間を丸ごと片手で振る形を選び、_model_drift がそれを手本に取り直して、左右反転の回が
# もう片方の手の長い片手の区間として写した（片手だけの続き 4〜14 秒・人の譜面は 3.8 秒まで）。入りの前の打点を抜く・足す（_motif_breath の
# model_heads）と組で使う
RESET_BOX_HEAD = 4.0


def _reset_rule(hits, events, fst, dv, box):
    """振りの順のやり直しの減点の決まり（1 か所・2026-11-28）。Style.w_reset は W_RESET（compose の既定）。
    - 派生: 曲全体で派生の derive.W_RESET 以上・基準の小節の型を受け継いで基準の振りを狙う時（DERIVE_SWING）は DERIVE_RESET_W 以上（打点ごとの
      RESET_BOX_W は使わない＝派生は基準の置き方に寄せる＝寄せる打点と同じ扱い・先読みの表も同じ重みで見込む）。
    - 基準（手本の箱＝box の時）: 打点ごとに RESET_BOX_W（同じ振りの写す側・前の譜面に寄せる打点・残したノーツと、自動の同じ振りの手本の回の
      入りから RESET_BOX_HEAD 拍の打点は Style のまま）
    → 自動の同じ振りの手本の回の入りでも両手の振りの向きのそろい方を合わせるか（_motif_breath の model_heads）: 派生と、基準の手本の箱の時
    （2026-11-28・docs/方針.md 6.49）。前の作りの基準は今まで通り False（答えを 1 ビットも変えない）"""
    if dv:
        from . import derive
        fst.w_reset = max(fst.w_reset, derive.W_RESET)
        if DERIVE_SWING and dv.get('bars_got'):
            fst.w_reset = max(fst.w_reset, DERIVE_RESET_W)
        return True
    if not box:
        return False
    for h, ev in zip(hits, events):
        m = getattr(h, 'motif', None) or {}
        if getattr(h, 'kept', False) or getattr(ev, 'anchored', False) or m.get('occ'):
            continue
        if m.get('auto') and m.get('occ') == 0 and m.get('b0') is not None and h.beat < m['b0'] + RESET_BOX_HEAD - 1e-6:
            continue   # 自動の同じ振りの手本の回の入り（1 小節）
        ev.reset_w = RESET_BOX_W
    return True


def _swings_per_sec(hits, tempo):
    """打点の並び → 1秒の振りの数（両手同時は 2）。ランク譜面の物差し（stats.spread の sps）と同じ数え方の近似＝両手の広がりの目標の帯を決める"""
    if len(hits) < 2:
        return None
    span = tempo.sec(hits[-1].beat) - tempo.sec(hits[0].beat)
    return sum(h.hands for h in hits) / span if span > 0 else None


def _njs_formula(proj, dkey, tempo, offset=None, settle=False, ui=False):
    """難易度の式の NJS（★・BPM・難易度・automap/njs.py）→ (値か None, 決め方の説明)。★は nlm-rating で今の中身（今の NJS）を測る
    （無い PC は1秒のノーツの式）。ノーツが 2 つより少なければ (None, 理由)。settle＝式の値が今の NJS と違えば、その速さで測り直す
    （njs.settle・3D で決めた値が入った基準・決めた値から作った派生の式の値を、決めた値の速さの★でずらさない）。
    ui＝説明を画面の字で（アプリの展開の記録・app/expand.py）。報告の行（_njs_value）は日本語のまま"""
    from . import diffs, njs, rating
    if offset is None:
        offset = njs.setting()[1]
    name = diffs.name_of(dkey)
    ns = nlmf.clip_notes(proj, dkey, include_muted=True)
    if len(ns) < 2:
        return None, T('srv.njs.fewNotes', 'ノーツが少ない') if ui else 'ノーツが少ない'
    span = tempo.sec(ns[-1]['beat']) - tempo.sec(ns[0]['beat'])
    nps = len(ns) / span if span > 0 else None
    if settle:
        def at(v):
            r = rating.measure_proj(njs.with_njs(proj, dkey, v), name)
            return r.get('stars') if r.get('ok') else None
        cur = rating.njs_of(proj, dkey, name)[0]
        return njs.settle(name, proj['bpm'], lambda v: at(v) if v != cur else _stars(rating.measure_proj(proj, name)), cur, nps=nps, offset=offset, ui=ui)
    stars = _stars(rating.measure_proj(proj, name))
    return njs.suggest(name, proj['bpm'], stars=stars, nps=nps if stars is None else None, offset=offset, ui=ui)


def _stars(r):
    return r.get('stars') if r.get('ok') else None


def _set_njs(proj, dkey, tempo, base=None, base_formula=None, dv=None):
    """_njs_value（NJS）→ 報告の行に見え始める距離を足す（njs.apply・put がその NJS で狙いの JD になるオフセットも書いた＝njs.fix_jd・
    2026-11-10）。例「- NJS: 16（…から式で）・JD 19.1m・反応 0.57 秒（オフセット −0.623 拍）」"""
    from . import njs
    line = _njs_value(proj, dkey, tempo, base=base, base_formula=base_formula, dv=dv)
    if not line or '決められなかった' in line:
        return line
    t = njs.jd_text(njs.fix_jd(proj, dkey))
    return line + (f'・{t}' if t else '')


def _fix_jd_others(proj, dkey):
    """基準の作り直し: ほかの難易度（アプリが NJS を書いた物）のオフセットも、その NJS で狙いの JD に（njs.fix_all・NLM で決めた
    オフセットは触らない）→ 報告の行（書いた物が無ければ ''）"""
    from . import diffs, njs
    if not njs.setting()[0]:
        return ''
    got = njs.fix_all(proj, skip={dkey})
    if not got:
        return ''
    return '- 見え始める距離（JD）をほかの難易度でも整えた: ' + '・'.join(
        f'{diffs.TEXT[diffs.name_of(k)]} {before:.1f}→{r["jd"]:.1f}m' for k, before, r in got)


def _njs_value(proj, dkey, tempo, base=None, base_formula=None, dv=None):
    """書いた難易度の NJS を★・BPM・難易度から決めて njsCfg に書く（automap/njs.py・docs/アプリ仕様.md 20 節）→ 報告の行。
    ★は nlm-rating で測る（無い PC は1秒のノーツの式）。NLM で利用者が決めた NJS は上書きしない。config の njs_auto: false なら書かない。
    base＝3D で決めた基準の NJS（作業ファイルの njs.base・compose --njs-base・2026-11-09）: 基準（dv が無い）はその値をそのまま（★は測らない・
    njs_auto に依らない）・派生（dv）は基準の NJS＋（派生の式 − 基準の式）（njs.from_base・base_formula＝基準の式の値・無ければ基準の★を測る）。
    派生の元にする基準の NJS は最後に決めた方（njs.base_value）: 基準が NLM で直されていればその値（base が無くても）・無ければ base"""
    from . import njs
    on, off = njs.setting()
    src = '3d'
    if dv is not None:   # 派生: 基準が NLM で直されていれば、その値を元に（3D で決めた値より後＝NLM の値が勝つ）
        base, src = njs.base_value(proj, dv['bkey'], base)
    if base is not None and dv is None:   # 基準: 3D で決めた値そのまま（ON の後で NLM で直された値は触らない）
        if not nlmf.clip_notes(proj, dkey, include_muted=True):
            return ''
        e = (proj.get('njsCfg') or {}).get(dkey)
        if njs.user_value(e) is not None:
            return f'- NJS: {e["njs"]:g}（NLM で直した値のまま＝最後に決めた方・3D で決めた基準の NJS は {base:g}）'
        st, cur = njs.apply(proj, dkey, float(base), force=True)
        return f'- NJS: {cur:g}（3D で決めた基準の NJS・式は使わない）'
    if not on:
        return ''
    v, how = _njs_formula(proj, dkey, tempo, off, settle=base is not None)   # 決めた値からの派生は式の値の速さの★で（展開し直してもずれない）
    if v is None:
        return '' if how == 'ノーツが少ない' else f'- NJS: 決められなかった（{how}）'
    if base is not None:   # 派生: 基準の決めた値から式の上下の間隔を保ってずらす
        fb = base_formula
        if fb is None:
            fb, how_b = _njs_formula(proj, dv['bkey'], tempo, off, settle=True)
            if fb is None:
                return f'- NJS: 決められなかった（基準の式の値: {how_b}）'
        d = njs.from_base(base, v, fb)
        st, cur = njs.apply(proj, dkey, d, force=True)
        if st == 'kept':
            return f'- NJS: {cur:g}（NLM で決めた値のまま・基準の NJS からなら {d:g}）'
        return (f'- NJS: {cur:g}（{njs.BASE_FROM[src]} {float(base):g}＋式の差 {v - float(fb):+g}＝{how}から式で {v:g}・'
                f'基準の式 {float(fb):g}）')
    st, cur = njs.apply(proj, dkey, v)
    if st == 'kept':
        return f'- NJS: {cur:g}（NLM で決めた値のまま・式なら {v:g}＝{how}）'
    return f'- NJS: {cur:g}（{how}から式で' + (f' {v:g}・前に書いた値と 0.5 以内なので前のまま）' if st == 'same' else '）')


OLD_SUBS = ('意思入れ', '試作5', '試作4')   # 前に作り直し・取り込みが既定で入れていたサブタイトル（2026-11-09 利用者「書き出しの曲の情報に意思入れが入っているのを消して」・
# 試作5＝取り込みの最初の作り直しが入れていた＝Beat Saber に「試作5」で出た）


def _clear_old_subtitle(proj):
    """曲のサブタイトルが前の既定（OLD_SUBS）のままなら空にする（利用者が入れたサブタイトル・書き出すフォルダ名は触らない）。
    前は書き出すフォルダ名に -4・-5・-i、サブタイトルに「試作4」等を入れていた（試作4 と v0.1 の譜面を並べて遊ぶため・試作4 の道は除いた）"""
    info = proj.get('info') or {}
    if info.get('_songSubName') in OLD_SUBS:
        info['_songSubName'] = ''
    for v in ((proj.get('infoGraph') or {}).get('nodes') or {}).values():
        if v.get('t') == 'meta' and (v.get('data') or {}).get('sub') in OLD_SUBS:
            v['data']['sub'] = ''


def _fit_amount(a, hits, ons, secs, bars, end, tempo, avoid=()):
    """量の目安（--nps-target・automap/amount.py）: 自動の打点（意思入れの前）の1秒のノーツの数を目安に合わせる →
    (打点, 報告の数（line＝報告の行）か None, 意思入れの区間の量 ±に掛ける関数か None)。目安が無ければ何もしない（答えを変えない）"""
    t = getattr(a, 'nps_target', None)
    if not t:
        return hits, None, None
    from . import amount
    out, info = amount.fit(hits, ons, secs, bars, end, t, tempo, avoid, dbl=getattr(a, 'dbl_scale', True),
                           kind=(getattr(a, '_drum_kind', None) or (None,))[0] if getattr(a, 'drum_map', False) else None)
    info['line'] = amount.report_line(info, getattr(a, 'nps_from', None))
    return out, info, amount.make_scale(ons, secs, bars, end, tempo, info['ratio'], avoid)


def _derive_check(a):
    """派生の道（--derive-from）の引数を確かめる → (基準の難易度, 派生の難易度, 量の割合)。一緒に使えない物は理由を出して止める"""
    from . import diffs
    try:
        base, target = diffs.name_of(a.derive_from), diffs.name_of(a.diff)
    except ValueError as e:
        sys.exit(str(e))
    if base == target:
        sys.exit(T('compose.sameDiff', '--diff（派生の難易度）と --derive-from（基準の難易度）が同じ: {diff}', diff=base))
    for flag, on in (('--prev-intent', a.prev_intent), ('--only', a.only), ('--variant', a.variant), ('--rare', a.rare),
                     ('--fresh', a.fresh), ('--no-anchor', a.no_anchor)):
        if on:
            sys.exit(T('compose.deriveFlag', '派生（--derive-from）は {flag} と一緒に使えない（派生は基準から作り直すだけ・区間の案や前の譜面への寄せは基準で）', flag=flag))
    r = diffs.ratio(base, target) if a.ratio is None else float(a.ratio)
    if not 0.1 <= r <= 4.0:
        sys.exit(T('compose.ratio', '--ratio は 0.1〜4.0（基準の1秒のノーツに対する割合）: {r}', r=f'{r:g}'))
    return base, target, r


def _derive_lane(proj, bkey, plan):
    """派生の作ったクリップのレーン: 派生に作ったクリップがあればそのレーン・無ければ基準の作ったクリップのレーン（レーンを増やさない＝
    ほかの難易度の番号をずらさない）・それも無ければ基準のノーツのクリップの一番多いレーン。どれも無ければ None（一番上に足す）"""
    if plan['lane'] is not None:
        return plan['lane']
    _, _, lane = nlmf.classify(proj, bkey)
    if lane is None:
        cnt = {}
        for s in nlmf.note_clips(proj['difficulties'][bkey]):
            cnt[s.get('track') or 0] = cnt.get(s.get('track') or 0, 0) + 1
        lane = max(cnt, key=lambda k: (cnt[k], -k)) if cnt else None
    if lane is not None:
        rng = lambda s: ((s.get('beat') or 0), (s.get('beat') or 0) + (s.get('len') or 0))
        plan['exclude'] = plan['exclude'] + [rng(s) for s, _ in plan['kept'] if (s.get('track') or 0) == lane]
    return lane


def _base_report(a, out):
    """派生: 基準の作り直しの報告の中身（--base-report・無ければ結果のファイルの隣の報告）か None"""
    from . import diffs
    for p in ([Path(a.base_report)] if getattr(a, 'base_report', None) else []) + [diffs.report_path(out)]:
        try:
            return p.read_text(encoding='utf-8')
        except OSError:
            continue
    return None


def _derive_groups(a, out, dv, at, used, bars):
    """派生でそろえる同じ音楽の区間の組（derive.rep_groups → check_groups＝基準でそろっている回だけ）を dv に控える"""
    from . import derive
    if not getattr(a, 'auto_repeat', True):
        dv.update(groups=[], groups_src=None, groups_dropped=[])
        return
    gs, src = derive.rep_groups(_base_report(a, out), used, bars)
    dv['groups'], dv['groups_dropped'] = derive.check_groups(gs, at)
    dv['groups_src'] = src


def _derive_hits(a, proj, bkey, auto, it, secs, ons, mu, tempo, end, plan, dv):
    """派生の打点: 結果のファイルの基準の難易度の今のノーツ（NLM で手で直した所も）を打点にし、下は間引く・上は足す（automap/derive.py）。
    派生の難易度の NLM で直して残したクリップ・消した所（plan の blocked）の打点は先に抜く（残したノーツは後で決めたノーツとして入る）。
    同じ音楽の区間の組（dv['groups']）の回の打点には自動の同じ振りの印（足す・間引くはどの回も同じ所・置き方は手本の回に写す）"""
    from . import derive
    base_notes = nlmf.clip_notes(proj, bkey, include_muted=True)
    if not base_notes:
        sys.exit(T('compose.baseEmpty', '基準の難易度 {diff} にノーツが無い', diff=dv['base']))
    at = derive.swings(base_notes, tempo)
    _derive_groups(a, dv['out'], dv, at, dv.get('used_groups'), mu['bars'])
    _derive_sets(a, dv, at)
    hits = derive.mark_groups(derive.base_hits(at, auto, secs, ons, it), dv['groups'])
    blk = lambda b: any(r0 - 1e-9 <= b < r1 - 1e-9 for r0, r1 in plan['blocked'])
    hits = [h for h in hits if not blk(h.beat)]
    bars = mu['bars']
    brk = dv['brk'] = [(br['beat'], br['beat'] + br['len']) for br in mu['breaks'] if br['kind'] == 'all' or br['len'] >= 1.0] \
        + dv.get('tail_blk', [])   # 曲の終わりを詰めてある時の、打たない範囲（tail.hit_limit）
    r = dv['ratio']
    up = lo = avoid = None
    if r < 1 - 1e-6:   # 間の難易度・下の難易度があれば入れ子に（間に無い打点から・下にある打点は後に間引く）
        nest = lambda d, memo: _derive_nest(proj, dv, auto, it, secs, ons, bars, end, tempo, at, d, memo)
        up, lo, dv['up'], dv['lo'] = nest(dv['target'], {})
        dv['up_at'] = up
    elif r > 1 + 1e-6:
        # 足さない範囲: NLM で直した所・利用者の同じ振りの区間・途切れ（自動の同じ振りの組は thicken がどの回も同じ所に足す）
        avoid = list(plan['blocked']) + [(b0, b1) for b0, b1, m in derive.motif_regions(auto, it) if not m.get('auto')] + brk
    mv = dv.get('drum_moves')   # --drum-map: 基準の入れ替えた組（報告の DRUM_LINE）があれば、両手の数を前の作りにそろえる（derive.drum_undo）
    if mv is not None:   # 前の作りの数: 基準の両手を入れ替える前に戻し、上乗せ無しで同じ決まりで作った派生の両手の数（下で使うのは数だけ）
        oh = [copy.copy(h) for h in hits]
        dv['drum_undo'] = derive.drum_undo(oh, mv)
        oh, _, _ = _derive_core(oh, dv, dv['target'], r, up, lo, avoid, it, secs, ons, bars, end, tempo, plan, None, None, record=False)
        dv['dbl_old'] = sum(h.hands == 2 for h in oh)
    hits, info, pre = _derive_core(hits, dv, dv['target'], r, up, lo, avoid, it, secs, ons, bars, end, tempo, plan, dv.get('dbonus'),
                                   dv.get('dbl_old'))
    if mv is not None:   # 同じ音楽の区間の偶奇の直しで変わった分も前の作りの数に（区間の回の中は変えない）
        hits, dv['dbl_fit'] = derive.fit_doubles(hits, dv['dbl_old'], pre, dv['groups'], derive._with_bonus(derive.accent_at(ons), dv.get('dbonus')),
                                                 tempo, r < 1 - 1e-6, sets=dv.get('set_links'))
        info['after'] = derive.amount.measure(hits, tempo)
    dv.update(at=at, base_notes=base_notes, info=info)
    return hits


# 派生でくり返しのセットの組をそろえる（2026-11-30・--rep-sets の派生だけ・derive.SetLinks）: 基準の報告の表の組のうち基準で手を入れ替えた
# 左右逆になった組の前の単位と後ろの単位は、同じ所を間引く・足す・両手と片手も同じ所・前の単位の片手の数の偶奇を戻す（同じ音楽の区間の組と
# 同じ考え）。False＝前の作り（左右逆の印を付けるだけ）
DERIVE_SETS = True


def _derive_sets(a, dv, at):
    """派生でそろえるくり返しのセットの組（基準で左右逆になった組＝_sets_derive_pairs）→ dv['set_pairs']・dv['set_links']（無ければ None）"""
    from . import derive
    dv['set_pairs'], dv['set_links'] = [], None
    if not (REP_SETS and DERIVE_SETS):
        return
    dv['set_pairs'] = _sets_derive_pairs(at, _base_report(a, dv['out']) or '')
    if dv['set_pairs']:
        dv['set_links'] = derive.SetLinks(dv['set_pairs'], dv['groups'])


def _derive_core(hits, dv, target, r, up, lo, avoid, it, secs, ons, bars, end, tempo, plan, dbonus, want_dbl, record=True):
    """派生の打点の本体（_derive_hits・_derive_predict）: 同じ音楽の区間の組の写す側を手本に → 下は間引く・上は足す（dbonus＝ドラムの種類の
    上乗せ・want_dbl＝両手の数の目安＝前の作りの数）→ 組の片手の数の偶奇を戻す → (打点, 報告の数, 間引く・足す前の打点)。
    くり返しのセットの組（dv['set_links']）は前の単位と後ろの単位で同じ所を間引く・足す・偶奇を戻す（keep_parity_sets）。
    record＝偽なら dv に数を書かない（前の作りの数を数えるだけの時）"""
    from . import derive
    sl = dv.get('set_links')
    if dv['groups']:   # 写す側の回の打点を手本の回と同じ所に（基準の入りの前に足した打点などで少し違う）
        hits, ud, ua = derive.unify_groups(hits, dv['groups'], tempo, secs, list(plan['blocked'] if plan else []) + dv['brk'])
        if record:
            dv['unify_del'], dv['unify_add'] = ud, ua
        _group_tough(hits, dv['groups'], it)   # 組の回にかかる振りにくさの差は組の全部の回に（基準と同じ決まり）
    pre = list(hits)   # 間引く・足す前（同じ音楽の区間の組の片手の数の偶奇を戻す元・thin／thicken は写しを直す）
    if r < 1 - 1e-6:
        hits, info = derive.thin(hits, r, bars, end, tempo, ons, dv['base'], target, (up, lo) if (up or lo) else None,
                                 dbonus=dbonus, want_dbl=want_dbl, sets=sl)
    elif r > 1 + 1e-6:
        hits, info = derive.thicken(hits, r, bars, end, tempo, ons, secs, dv['base'], target, avoid, dv['groups'],
                                    dbonus=dbonus, want_dbl=want_dbl, sets=sl)
    else:
        v = derive.amount.measure(hits, tempo)
        info = {'target': v, 'before': v, 'after': v, 'k': 1.0, 'del': 0, 'conv': 0, 'add': 0, 'short': 0, 'dbl': 0, 'far': False,
                'dbl_share': None}
    # 曲の頭から最初の組の回・セットまでの片手の数の偶奇も基準と同じに（手ごとの曲の最初のノーツは振り下ろし・FIRST_LIFT_W）
    head = derive.parity_head(dv['groups'], sl) if FIRST_LIFT_W else None
    if dv['groups'] and abs(r - 1) > 1e-6:
        hits, pf = derive.keep_parity(hits, pre, dv['groups'], tempo, skip=sl.linked if sl is not None else None,
                                      head=head if sl is None else None)
        if record:
            dv['parity_fix'] = pf
        info['after'] = derive.amount.measure(hits, tempo)
    if sl is not None and abs(r - 1) > 1e-6:
        hits, sf = derive.keep_parity_sets(hits, pre, sl, tempo, dv["groups"], head=head)
        if record:
            dv['set_parity_fix'] = sf
        info['after'] = derive.amount.measure(hits, tempo)
    return hits, info, pre


def _drum_moves_line(rep):
    """基準: ドラムの種類で両手の入れ替えた組の行（展開の派生が読む・derive.drum_line）"""
    from . import derive
    return derive.drum_line(rep) if rep and rep.get('kind') else ''


def _drum_derive_line(dv):
    """派生: ドラムの種類で両手の決め方の行"""
    if dv.get('drum_moves') is None:
        return ('- ドラムの種類で両手の派生: 基準の報告に入れ替えた組が無い（この印より前の版の基準）＝基準の今の両手から、間引く・足す順に'
                'その種類の上乗せ（両手の数は前の作りにそろえない・基準を作り直すとそろえる）' if dv.get('dbonus') else '')
    return (f'- ドラムの種類で両手の派生: 両手の数は前の作りと同じ {dv.get("dbl_old")}（基準の両手を入れ替える前に戻して '
            f'{dv.get("drum_undo", 0)} / {len(dv["drum_moves"])} 組・上乗せ無しで同じ決まりで作った派生の数）。どこを両手にするかは基準の今の両手から'
            f'（その種類の上乗せ・同じ音楽の区間の偶奇の直しの後にそろえた {dv.get("dbl_fit", 0)}）')


def _bar_levels(a, hits):
    """小節の打点の振りにくさの段 fn(拍の始まり, 終わり) → 段（melody.apply の段で絞る所と同じ決まり＝小節の打点の段の一番下）か None
    （--no-ease・BOX_TOUGH を切った時＝段を使わない）"""
    from . import melody
    t_song = _tough_level(a) if BOX_TOUGH else None
    if t_song is None:
        return None
    return melody._bar_level({round(h.beat, 4): _hit_tough(h, t_song) for h in hits if not getattr(h, 'kept', False)}, t_song, hits)


def _bars_rows(a, bgd, fbox, hits, mu):
    """基準の小節の型の表の行の元（derive.bars_rows・報告の終わりに書く＝展開の派生が受け継ぐ）: 最後に使った小節ごとのテーマ・手本の箱の型の
    小節（選んだ行の配置の段・型の外にした打点）・小節の打点の段"""
    from . import derive
    bars = mu['bars']
    lev = _bar_levels(a, hits)
    levels = {i: lev(bars[i], bars[i + 1] if i + 1 < len(bars) else bars[i] + 4.0) for i in bgd if i < len(bars)} if lev else {}
    box = {i: (info.get('tlv'), info.get('skip') or (), th) for i, (th, info) in fbox.items()}
    return derive.bars_rows(bgd, bars, box, levels)


# 派生が受け継いだ小節の狙い（2026-11-28・--melody-box の時だけ）: 型を小節の頭から振りの数でたどると、打点の数が基準と違う派生（上は足した
# 打点・下は間引いた打点）では型の何番目かが基準とずれ、同じ型でも基準と違う所を狙った（こだま Expert で基準と同じ打点の置き方 41%・前の作り
# 55%＝前のくじの型は 2 振りのくり返しが多くずれに強かった）。→ 打点ごとに、手ごと・振りの側ごと（振り下ろし・振り上げ）に、基準がその小節で
# 型をたどって置いた振りのうち一番近い物を狙う（同じ手・同じ側の振りが小節に無ければ前後 DERIVE_NEAR 拍まで・それも無ければ受け継いだ型の
# その側の最初の振り）。テーマの番号は DERIVE_GID＋小節（小節のテーマの続き＝型を使い切るには入れない）。False＝型を小節の頭からたどる。
# 基準の振りを狙うと、手の振りの向きが基準とずれた所で休みの後に振りの順を戻して合わせ、NLM の振りの警告が出た（こだまの Normal・Expert+ で 1 つずつ）
# → 振りの順のやり直しの減点を DERIVE_RESET_W に（派生の W_RESET 60 より重く・120 では消えず 200 で 0・5 曲のほかの難易度は変わらなかった）
DERIVE_SWING = True
# 同じ振り・自動の同じ音楽の区間の打点も（2026-11-28・基準が MOTIF_BOX で回にも箱の型を使うようになり、派生の同じ振りの打点が型を頭からたどると
# 基準と離れた＝BURN Expert で基準と同じ置き方 48 → 61%・こだま Expert 46 → 60%・NLM の警告 0 のまま）。写す側は手本の置き方に合わせる（_fix_motifs）
DERIVE_SWING_MOTIF = True
DERIVE_GID = 900000
DERIVE_NEAR = 4.0
DERIVE_RESET_W = 200.0


def _swing_targets(dv, beat, bars, bi, cyc):
    """派生の打点（拍 beat・小節 bi）の狙い {手: [振り下ろしの狙い, 振り上げの狙い]}（DERIVE_SWING の説明）。cyc＝受け継いだ小節の型（控え）"""
    sw = dv.get('base_sw')
    if sw is None:   # 基準の振り {手: [(拍, (x, y, d), 側)]}（点は入れない）
        sw = dv['base_sw'] = {0: [], 1: []}
        for b, f in sorted(dv['at'].items()):
            for c, v in f.items():
                q = flow.parity_of(c, v[2])
                if q is not None:
                    sw[c].append((b, tuple(v), q))
    b0 = bars[bi]
    b1 = bars[bi + 1] if bi + 1 < len(bars) else b0 + 4.0
    out = {}
    for h in (0, 1):
        tg = []
        for q in (flow.F, flow.B):
            best = None
            for lo, hi in ((b0, b1), (b0 - DERIVE_NEAR, b1 + DERIVE_NEAR)):
                c = [(abs(b - beat), b, v) for b, v, p in sw[h] if p == q and lo - 1e-6 <= b < hi - 1e-6]
                if c:
                    best = min(c)[2]
                    break
            if best is None:
                best = next((tuple(s) for s in cyc[h] if flow.parity_of(h, s[2]) == q), None) or (
                    (cyc[h][0][0], cyc[h][0][1], 1 if q == flow.F else 0))
            tg.append(best)
        out[h] = tg
    return out


def _derive_inherit(a, dv, bgd, fbox, hits, blocks, mu):
    """派生: 基準の小節の型の表（dv['bars_tab']＝基準の報告の derive.parse_bars）を小節ごとのテーマに（derive.inherit_bars）→ (bgd, fbox)。
    受け継いだ手本の箱の型の小節は fbox に（型の外にした打点も基準のまま・報告の箱の小節に数える）・くじの型の小節は fbox から外す。
    dv['bars_got']・dv['bars_miss']＝受け継いだ・受け継がなかった小節（報告の行）"""
    from . import derive
    tab = dv.get('bars_tab')
    dv['bars_got'], dv['bars_miss'] = {}, {}
    if not tab:
        return bgd, fbox
    bars = mu['bars']
    lev = _bar_levels(a, hits)
    bgd, got, miss = derive.inherit_bars(tab, bgd, bars, lev)
    fbox = dict(fbox)
    blk = {i: b for b in blocks for i in range(b.i0, b.i1)}
    for i, r in got.items():
        if r['kind'] == 'box':
            b1 = bars[i + 1] if i + 1 < len(bars) else bars[i] + 4.0
            # 型は変え方の前の箱の型（同じ振りの形 B が左右入れ替えに使う・_motif_box）・前の表は変えた後の型から
            fbox[i] = (theme.Theme(list(r['raw'][0]), list(r['raw'][1]), 1, 'place') if r.get('raw') else
                       theme.Theme(list(r['c1']), theme.mirror(r['c0']), 1, 'place'),
                       {'cue': 'base', 'shift': 1 if r['skip'] else 0, 'inter': not blk[i].vocal if i in blk else False,
                        'skip': {round(x, 4) for x in r['skip']}, 'lv': lev(bars[i], b1) if lev else None, 'got': None, 'tlv': r['lv']})
        else:
            fbox.pop(i, None)
    dv['bars_got'], dv['bars_miss'] = got, miss
    return bgd, fbox


def _derive_with(a):
    """--derive-with（同じ展開で一緒に作る派生 '難易度=割合,…'）→ {難易度: 割合}"""
    from . import diffs
    out = {}
    for x in (getattr(a, 'derive_with', None) or '').split(','):
        if x.strip():
            try:
                d, r = x.split('=')
                out[diffs.name_of(d)] = float(r)
            except ValueError:
                sys.exit(T('compose.deriveWith', '--derive-with は「難易度=割合」をコンマで: {x}', x=x))
    return out


def _derive_nest(proj, dv, auto, it, secs, ons, bars, end, tempo, at, target, memo):
    """派生 target の入れ子の相手 → (上の振りの拍, 下の振りの拍, 上の名前, 下の名前)（derive.nest_pick で選ぶ相手）。上が同じ展開で一緒に作る
    派生（--derive-with・割合 < 1）なら、できた譜面を待たずに、その派生の compose と同じ決まりで間引いた打点で見込む（_derive_predict・
    並べて作れる。流れの計算の中で同じ振りの入りに抜く・足す打点は見込まない）"""
    from . import derive, diffs
    w = {d: r for d, r in dv['with'].items() if r < 1 - 1e-6}
    up, lo = derive.nest_pick(proj, dv['base'], target, w)
    beats = lambda d: set(derive.swings(nlmf.clip_notes(proj, diffs.key(d), include_muted=True), tempo)) if d else None
    if up in w:
        if up not in memo:
            memo[up] = _derive_predict(proj, dv, auto, it, secs, ons, bars, end, tempo, at, up, w[up], memo)
        return memo[up], beats(lo), up, lo
    return beats(up), beats(lo), up, lo


def _derive_predict(proj, dv, auto, it, secs, ons, bars, end, tempo, at, d, r, memo):
    """同じ展開で一緒に作る派生 d（割合 r）の振りの拍の見込み: d を作る compose と同じく、基準の打点から d の残したクリップ・消した所の
    打点を抜き、d の入れ子の相手で間引いた打点の拍＋d の残したノーツの振りの拍"""
    from . import derive, diffs
    k = diffs.key(d)
    pl = _keep_plan(proj, k, dv['as_written'], dv['end_clip']) if k in proj['difficulties'] else None
    gs = dv.get('groups') or []
    hits = derive.mark_groups(derive.base_hits(at, auto, secs, ons, it), gs)   # 同じ組を同じ決まりで（d の compose の _derive_hits と同じ）
    if pl:
        hits = [h for h in hits if not any(r0 - 1e-9 <= h.beat < r1 - 1e-9 for r0, r1 in pl['blocked'])]
    hits = [h for h in hits if not any(r0 - 1e-9 <= h.beat < r1 - 1e-9 for r0, r1 in dv.get('tail_blk', ()))]   # 曲の終わりを詰めてある時（d の compose と同じ）
    up, lo, _, _ = _derive_nest(proj, dv, auto, it, secs, ons, bars, end, tempo, at, d, memo)
    mv, want = dv.get('drum_moves'), None   # 両手の数を前の作りにそろえる時（_derive_hits と同じ）
    if mv is not None:
        oh = [copy.copy(h) for h in hits]
        derive.drum_undo(oh, mv)
        oh, _, _ = _derive_core(oh, dv, d, r, up, lo, None, it, secs, ons, bars, end, tempo, pl, None, None, record=False)
        want = sum(h.hands == 2 for h in oh)
    out, _, pre = _derive_core(hits, dv, d, r, up, lo, None, it, secs, ons, bars, end, tempo, pl, dv.get('dbonus'), want, record=False)
    if mv is not None:   # 両手の数をそろえる所で抜く片手も見込む（d の compose と同じ）
        out, _ = derive.fit_doubles(out, want, pre, dv['groups'], derive._with_bonus(derive.accent_at(ons), dv.get('dbonus')), tempo, True,
                                    sets=dv.get('set_links'))
    got = {round(h.beat, 4) for h in out}
    if pl:
        got |= set(derive.swings(pl['kept_notes'], tempo))
    dv.setdefault('predicted', []).append(d)
    return got


def _derive_repeat_line(dv):
    """派生の報告の「同じ音楽の区間」の行: 派生でそろえた組（画面の帯が読む・repeat.report_line と同じ形）。そろえた組が無ければその訳"""
    if dv.get('groups'):
        return repeat.report_line(dv['groups'])
    if dv.get('groups_src') is None:
        return ''
    return ('- 同じ音楽の区間（自動の同じ振り・docs/方針.md 6.31）: 派生でそろえた組は無い（'
            + ('基準の組は回どうしの譜面が違う＝NLM で直した等' if dv.get('groups_dropped') else '基準に組が無い') + '）')


def _derive_group_line(dv, final, tempo):
    """派生の節の「同じ音楽の区間」の行: そろえた組と回・足した数・できた譜面で手本と同じ回（打点・置き方）・外した回"""
    from . import derive
    gs = dv.get('groups') or []
    if dv.get('groups_src') is None or not (gs or dv.get('groups_dropped')):
        return []
    sw = derive.swings(final, tempo)
    ms = [derive.occ_match(sw, g['occ'][0], o, kind) for g in gs for o, kind in zip(g['occ'][1:], g['kinds'][1:])]
    n_occ = sum(len(g['occ']) for g in gs)
    info = dv.get('info') or {}
    add = f'・組の中に足した打点 {info["g_add"]}（どの回も同じ所）' if info.get('g_add') else ''
    line = (f'- 同じ音楽の区間（{dv["groups_src"]}）: {len(gs)} 組 {n_occ} 回を基準の繰り返しのままそろえた（足す・間引くはどの回も同じ所・置き方は'
            f'手本の回に写す）{add}' if gs else f'- 同じ音楽の区間（{dv["groups_src"]}）: そろえた組は無い')
    if ms:
        line += (f'。できた譜面で写す側の回が手本と同じ割合（回ごとの平均）: 打点 {sum(r for r, _ in ms) / len(ms):.0%}・'
                 f'置き方 {sum(p for _, p in ms) / len(ms):.0%}')
    if dv.get('groups_dropped'):
        line += '。基準で手本と違うので外した回: ' + '・'.join(f'{n} 拍 {b:g}（打点 {r:.0%}・置き方 {p:.0%} 同じ）' for n, b, r, p in dv['groups_dropped'])
    return [line]


def _derive_lines(dv, final, tempo, proj, plan, n_anc, a, lib):
    """派生の報告の「派生」の節"""
    from . import derive, diffs
    b, t, info = dv['base'], dv['target'], dv['info']
    mb, md = derive.measures(dv['base_notes'], tempo), derive.measures(final, tempo)
    sp = derive.same_place(dv['at'], final, tempo)
    hr = lambda k: derive.HUMAN[k][t] / derive.HUMAN[k][b]
    pc = lambda v: '-' if v is None else f'{v:.0%}'
    sec = lambda v: '-' if v is None else f'{v:.3f} 秒'
    how = ('間引いた（弱い打点から・小節ごとに同じ倍率 ' + f'{info["k"]:.2f}・消した {info["del"]}・両手を片手に {info["conv"]}）'
           if dv['ratio'] < 1 - 1e-6 else
           f'足した（拾った候補から・小節ごとの倍率 {info["k"]:.2f}・足した {info["add"]}・片手を両手に {info["dbl"]}）'
           if dv['ratio'] > 1 + 1e-6 else '同じ量（打点はそのまま）')
    lines = ['## 派生（基準の譜面から）', '',
             f'- 基準: {diffs.TEXT[b]}（{dv["bkey"]}・作り直していない）→ 派生: {diffs.TEXT[t]}（{dv["dkey"]}'
             + ('・無いか空だったので、この作り直しで置いた＝書き出す印も付けた' if dv['new'] else '') + '）',
             f'- 量の割合 {dv["ratio"]:g}（{"既定＝1段 " + format(diffs.STEP_PCT, "g") + "%" if a.ratio is None else "--ratio"}）: '
             f'打点の1秒のノーツ {info["before"]:.2f} → {info["after"]:.2f}（目安 {info["target"]:.2f}）。{how}',
             f'- 1秒のノーツ（譜面全体・残したクリップも）: 基準 {mb["nps"]:.2f} → 派生 {md["nps"]:.2f}（{md["nps"] / max(1e-9, mb["nps"]):.2f} 倍）',
             f'- 派生の打点のうち基準にもある打点 {sp["common"]:.1%}（打点 {sp["events"]}・基準 {sp["base_events"]}）。'
             f'基準と同じ置き方のノーツ: 拍・手・マス・向き {sp["same"]:.1%}・拍・手・マス {sp["cell"]:.1%}（基準の置き方に寄せた打点 {n_anc}・重み {a.anchor_w:g}）',
             *([f'- 入れ子: 間の難易度 {diffs.TEXT[dv["up"]]} に無い打点から間引いた（派生の打点のうち {diffs.TEXT[dv["up"]]} にもある '
                f'{sum(1 for x in derive.swings(final, tempo) if x in dv["up_at"]) / max(1, sp["events"]):.1%}'
                + ('＝一緒に作る派生なので、その派生と同じ決まりで間引いた打点で見込んだ（できた譜面を待たない）' if dv['up'] in dv.get('predicted', ()) else '')
                + '）'] if dv.get('up') else []),
             *([f'- 入れ子: 下の難易度 {diffs.TEXT[dv["lo"]]} の打点は後に間引いた'] if dv.get('lo') else []),
             f'- 両手（打点あたり）: 基準 {pc(mb["double"])} → 派生 {pc(md["double"])}（人の譜面の比 {hr("double"):.2f} 倍の目安 '
             f'{pc(mb["double"] * hr("double"))}）',
             f'- 打点の間が 1/4 拍: 基準 {pc(mb["quarter"])} → 派生 {pc(md["quarter"])}（人の譜面の比の目安 {pc(mb["quarter"] * hr("quarter"))}）',
             f'- 同じ手の振りの間: 一番短い {sec(mb["gap_min"])} → {sec(md["gap_min"])}・速い方から1割 {sec(mb["gap_q10"])} → {sec(md["gap_q10"])}'
             f'（人の譜面 {derive.HUMAN["fast"][b]:g} → {derive.HUMAN["fast"][t]:g} 秒・流れの計算の最短の間 {dv["min_gap"]:g} 秒）',
             f'- 型の範囲: {_library_desc(a, lib)}',
             *([derive.inherit_text(dv.get('bars_tab'), dv.get('bars_got') or {}, dv.get('bars_miss') or {},
                                    len((dv.get('bars_tab') or {}).get('rows') or {}), dv.get('chosen_got'))] if getattr(a, 'melody_box', None) else []),
             '- 決め（珍しい型）は派生では新しく入れない（基準の決めのノーツは、基準の置き方に寄せる仕組みで残りやすい）',
             *_derive_group_line(dv, final, tempo)]
    if info.get('far'):
        lines.append(f'- **目安 {info["target"]:.2f} に対して {info["after"]:.2f}**（'
                     + (_short_text(info) if info['after'] < info['target'] else '間引けない打点（小節の頭・区間の頭・途切れの戻り・両手）が多い') + '）')
    return lines + ['']


def _short_text(info):
    """足りなかった訳の文（derive.thicken の why）"""
    w = info.get('why') or {}
    out = ['拾える打点が足りない']
    if w.get('ceil') and info['target'] > w['ceil']:
        out.append(f'1/4 拍の升を全部埋めても 1秒 {w["ceil"]:.2f}（足すのは 1/4 拍の目盛りまで・打点の間は 1/4 拍より詰めない）')
    if w.get('avoid', 0) >= 0.05:
        out.append(f'足さない範囲（利用者の同じ振りの区間・途切れ・NLM で直した所）が曲の {w["avoid"]:.0%}')
    if w.get('pool'):
        out.append(f'拾った音の立ち上がり（半拍・1/4 拍の目盛り）{w["pool"]} のうち {w["used"]} に打った＝残りは前後が詰まる所'
                   if w['used'] < w['pool'] else f'拾った音の立ち上がり（半拍・1/4 拍の目盛り）{w["pool"]} を全部使った')
    return out[0] + ('：' + '・'.join(out[1:]) if len(out) > 1 else '')


EASE_INNER_CHOICES = {'out31': (3, 1, 5), 'up31': (3, 1, 0), 'keep': None}   # --ease-inner → theme.EASE_INNER（右手の形）


def _trial_switches(a):
    """試しの切り替え（2026-11-28・手本の外の 20 譜面の比べ）をモジュールの定数に入れる（毎回入れ直す＝同じプロセスで前の値が残らない）。
    どれも既定（切）なら前と 1 ビットも同じ答え → 報告の行（切り替えが無ければ None）"""
    from . import melody
    echo.ERUN_MIN_SEC = float(getattr(a, 'erun_min_sec', 0.0) or 0.0)
    echo.ECHO_MIN_SEC = float(getattr(a, 'echo_min_sec', 0.0) or 0.0)
    melody.BOX_EASE = not (getattr(a, 'box_follow', 0.0) or 0.0) > 0
    theme.EASE_INNER = EASE_INNER_CHOICES[getattr(a, 'ease_inner', None) or 'out31']
    on = [t for t, f in (('両手の数は今のまま（--no-dbl-scale）', getattr(a, 'nps_target', None) and not getattr(a, 'dbl_scale', True)),
                         (f'前のセットを片手にするのは片手の間 {echo.ERUN_MIN_SEC:g} 秒以上（--erun-min-sec）', echo.ERUN_MIN_SEC > 0),
                         (f'反転の印は片手の間 {echo.ECHO_MIN_SEC:g} 秒以上の所だけ（--echo-min-sec）', echo.ECHO_MIN_SEC > 0),
                         (f'箱の型どおり（軽くしない・テーマに沿う重み ×{getattr(a, "box_follow", 0.0):g}・--box-follow）', not melody.BOX_EASE),
                         ('続けて左右反転の重みも同じ倍（--box-follow-echo）', not melody.BOX_EASE and getattr(a, 'box_follow_echo', False)),
                         (f'軽くする時の 2 列目の下げ先 {getattr(a, "ease_inner", "out31")}（--ease-inner）', (getattr(a, 'ease_inner', None) or 'out31') != 'out31'),
                         ('作り方の印が違っても前の譜面に寄せてくり返しの所だけ自由に（比べ用 --rep-sets-anchor）', getattr(a, 'rep_sets_anchor', False))) if f]
    return ('- 試しの切り替え: ' + '・'.join(on)) if on else None


def cmd_compose(a):
    try:
        return _compose(a)
    finally:
        _rep_sets_switch(None)   # 作り直しの外（同じプロセスのテスト・道具が repeat・echo を直に呼ぶ）では前と同じ答え


def _compose(a):
    if not (a.form and a.style):   # 試作1〜4 の道（--form・--style 無し）は除いた（docs/除いた物.md）
        sys.exit(T('compose.needFormStyle', 'compose は --form --style と一緒に使う（試作1〜4 の作り方は除いた・docs/除いた物.md）'))
    trial_line = _trial_switches(a)   # 試しの切り替え（どれも既定なら前と同じ答え）
    _rep_sets_switch(a)   # くり返しのセット（--rep-sets・切なら前と同じ答え）
    if getattr(a, 'melody_box', None):   # 手本の箱の表が使えなければ止める（2026-11-28・黙って前の作りにしない＝型のデータベースが使えない時と同じ）
        from . import melody as mel_m
        why = mel_m.box_problem(a.melody_box)
        if why:
            sys.exit(T('compose.noBox', '{why}。作り直しを止めた（置き方の手本の表は配布物の data/{file}・開発の PC は設定の melody_box）', why=why, file=mel_m.BOX_FILE))
    from . import library_use
    # 型の出どころ: --library が無い・前の形（出どころに手元の譜面）はランク譜面へ読み替える（library_use.migrate_filters・無ければ既定＝
    # 振りにくさ 0 の型の集まり）。年の項目は外す（2026-11-28 に年の絞り込みを除いた＝前の時期の自動 resolve も除いた）
    lf = library_use.migrate_filters(library_use.filters_of(a.library) if getattr(a, 'library', None) else None)
    a.library = json.dumps(library_use.no_years(lf), ensure_ascii=False)
    dv = None
    if getattr(a, 'derive_from', None):   # 派生の道（難易度の展開・docs/アプリ仕様.md 17 節・automap/derive.py）
        b_, t_, r_ = _derive_check(a)
        dv = {'base': b_, 'target': t_, 'ratio': r_, 'soft': []}
    hard_dropped = _drop_hard(a)   # 置き方の難しさ（2026-11-26 に除いた）は型の絞り込みに使わない
    anchor_given = a.anchor_w is not None   # 寄せる重みを決めて渡された（前の小節の居場所に寄せる曲でも変えない・HOME_ANCHOR_W）
    if a.anchor_w is None:
        from . import derive
        a.anchor_w = derive.ANCHOR_W if dv else kime.ANCHOR_W
    out = _out_for(a, f'{Path(a.input).stem.split(".")[0]}.{"intent" if a.intent else "style"}-s{a.seed}.nlmf')
    regen = out.exists() and not getattr(a, 'fresh', False)   # 結果のファイルを土台に作り直す（NLM で直した所を残す）
    if getattr(a, 'variant', 0) < 0:
        sys.exit(T('compose.variant', '--variant は案の番号（1 から・0＝無し）'))
    only, it = None, None
    if getattr(a, 'only', None):   # 選んだ区間だけ作り直す（外は結果のファイルの今の譜面のまま）
        try:
            only = tuple(sorted(float(x) for x in a.only.split(',')))
        except ValueError:
            sys.exit(T('compose.only', '--only は「拍の始まり,拍の終わり」'))
        if len(only) != 2 or only[1] - only[0] <= 1e-6:
            sys.exit(T('compose.only', '--only は「拍の始まり,拍の終わり」'))
        if not regen:
            sys.exit(T('compose.onlyNeedsFile', '選んだ区間だけ作り直すのは、結果のファイルがある時だけ（--fresh とは一緒に使えない）'))
    as_written = regen and not _edited_since_written(out)       # こちらで書いたまま（前の形式のファイルの判定に使う）
    # 作り方の印（automap/make_mark.py・2026-11-28）: 前の版の報告と作り方（--drum-map・--melody-box 等）が違えば、曲の全体の設定を変えた時と
    # 同じに前の譜面に寄せない（混ざった譜面にしない・NLM で直した所・固定・そのまま残す・「ここから」は今まで通り残す）
    make_now = make_mark.of_args(a)
    make_was = make_mark.of_report(_prev_md(a, out, None)) if regen and not dv else None
    make_why = make_mark.changed(make_was, make_now) if make_was is not None else None
    if getattr(a, 'rep_sets_anchor', False):   # 比べ用（--rep-sets-anchor）: 作り方の印の違いでは寄せをやめない（くり返しの所だけ自由に＝_sets_free）
        make_why = None
    if make_why and getattr(a, 'prev_intent', None) and not getattr(a, 'no_anchor', None):
        a.no_anchor = f'{make_why}: {make_mark.short(make_was)} → {make_mark.short(make_now)}'
    proj, src, note = _open_project(a, out)
    if src != Path(a.input):   # 結果のファイルを土台にした時、解析の帯の目盛りが今の無音追加と違えば（取り消し等で古い帯に戻った）入力の帯を使う
        base = nlmf.load(a.input)
        lead_now = round(-(((proj.get('graph') or {}).get('song') or {}).get('offset') or 0) * 1000)
        g_now = ((proj.get('analysis') or {}).get('grid') or {}).get('leadMs')
        g_in = ((base.get('analysis') or {}).get('grid') or {}).get('leadMs')
        if g_now != lead_now and g_in == lead_now and base.get('bpm') == proj.get('bpm'):
            proj['analysis'] = base['analysis']
    if dv:   # 派生: 基準の難易度は読むだけ。派生の難易度が無ければ空の難易度を足す（書き出す印も付ける・diffs.ensure）
        from . import diffs
        dv['bkey'] = diffs.key(dv['base'])
        if dv['bkey'] not in proj['difficulties']:
            sys.exit(T('compose.noBaseDiff', '基準の難易度が無い: {diff}（ある物: {have}）', diff=diffs.TEXT[dv['base']], have=', '.join(proj['difficulties'])))
        old = proj['difficulties'].get(diffs.key(dv['target']))
        dv['new'] = old is None or not diffs.notes_in(old)   # 無い・空の難易度＝派生を初めて置く（書き出す印も付ける）
        dkey = dv['dkey'] = diffs.ensure(proj, dv['target'], export=dv['new'])
    else:
        dkey = nlmf.diff_key(proj, a.diff)
    # 作り直す前の結果のファイルの基準のノーツ（量 + の区間で、できた譜面のノーツが増えたかの物差し＝intent.short_entries）
    prev_notes = nlmf.clip_notes(proj, dkey) if (regen and not dv) else None
    tempo = nlmf.tempo_of(proj)
    with audio.kept():   # 打点の候補・曲の中身を初めて作る時（取り込みの最初の譜面）、同じ分けた音を読み直さない
        bpm, lead, end, ons, info = _song_setup(proj, a.stems)
        # 曲の流れの表（まとまり・くり返しの記号・盛り上がりの段階・途切れ）
        ons_d = json.loads((Path(a.stems) / 'onsets.json').read_text(encoding='utf-8'))['onsets']
        mu = music.analyze(a.stems, ons_d, bpm, lead, int(end))
    if a.intent:
        it = intent.load(a.intent)
    vs_on, vs_off = intent.vsnap_ranges(it)
    vpull = None
    if vs_on or getattr(a, 'vocal_pull', True):   # 歌を拍に寄せる（迷った歌の打点をキック・スネアの鳴る目盛りへ・rhythm.vocal_pull・docs/方針.md 6.34）
        ons, vpull = rhythm.vocal_pull(ons, bpm, vs_on, auto=getattr(a, 'vocal_pull', True), skip=vs_off)
    groove_rep, repeat_groups, echo_rep = None, None, None
    blocks = form.build(mu, proj.get('markers') or [], int(end))
    secs = form.sections(blocks, proj.get('markers') or [], end)
    hits = rhythm.choose_hits(ons, secs, plan=form.plan(blocks))
    if getattr(a, 'groove', True):   # リズムの型を使い回す（automap/groove.py・docs/方針.md 6.31）
        hits, groove_rep = groove.regularize(hits, mu, secs, ons)
    hits = form.apply_breaks(hits, mu)
    drum_rep, drum_kind = None, None
    if getattr(a, 'drum_map', False):   # ドラムの種類で両手（automap/drummap.py・アプリの作り直しの既定・CLI は引数がある時だけ）: 曲の両手の種類は量の目安・意思入れの前の
        # 自動の打点で決める（基準と派生で同じ種類）。派生は両手の順に上乗せ（打点は基準の譜面から・derive.thin／thicken の dbonus）
        drum_kind = drummap.choose_kind(hits, drummap.Look(ons), Path(a.stems).name, a.seed)
        if dv:
            dv['dbonus'] = drummap.bonus(ons, drum_kind[0])
            from . import derive
            dv['drum_moves'] = derive.parse_drum(_base_report(a, out))   # 基準の入れ替えた組（無い＝前の版の基準＝上乗せの決め方）
            drum_rep = {'kind': drum_kind[0], 'count': drum_kind[1], 'why': drum_kind[2], 'derive': True}
    a._drum_kind = drum_kind   # 両手も増やす（--dbl-scale）が両手の種類の所から選ぶ
    hits, amt, amt_scale = _fit_amount(a, hits, ons, secs, mu['bars'], end, tempo, [
        (br['beat'], br['beat'] + br['len']) for br in mu['breaks'] if br['kind'] == 'all' or br['len'] >= 1.0])
    irep = None
    if a.intent:   # 意思入れ（区間の指示・全体の量のライン）
        n_auto = len(hits)
        hits, irep = intent.apply(hits, ons, secs, it, mu['bars'], int(end), scale=amt_scale, line=False, plan=form.plan(blocks))
    avoid = _user_avoid(it)   # 利用者の意思入れの区間（自動のくり返しを重ねない）
    pg = _prev_groups(a, out, it, mu, end, only) if regen and not dv else None   # 前の版のくり返しの組（作業中・棚上げの 2）
    rgroups = []
    if getattr(a, 'auto_repeat', True):
        if pg and pg['groups'] is not None and not getattr(a, 'rep_sets_anchor', False):   # 比べ用の --rep-sets-anchor は組をまっさらに作る
            rgroups, pg['dropped'] = repeat.carry(pg['groups'], pg['touch'], mu)
            # 指示が無くなった小節は、分かれた組を元の形に戻す（2026-11-10 利用者・まっさらに作った組がその組の続きなら伸ばす）
            rgroups, pg['grown'] = repeat.regrow(rgroups, repeat.find(mu, avoid), pg['touch'], avoid, mu)
        else:
            rgroups = repeat.find(mu, avoid)
    if getattr(a, 'echo', True) and not dv:   # 続けて左右反転のセットのリズムをそろえる（automap/echo.py・自動の同じ振りの前＝手本の区間の続きも写る・
        # 手本の境目と写す側にはかけない）
        hits, echo_rep = echo.unify(hits, mu, ons, avoid, [g['occ'] for g in rgroups], keep=pg['chains'] if pg else None,
                                    touch=pg['touch'] if pg else (), grow=repeat.gone(pg['touch'], avoid) if pg else ())
    if REP_SETS and not dv and getattr(a, 'auto_repeat', True):   # くり返しのセット（--rep-sets・上の説明）: 見つけて打点をそろえる（同じ音楽の区間の写しの前＝
        # 手本の回の中のセットは写す側の回にも出る）
        hits = _sets_before(a, hits, rgroups, secs, list(avoid or []) + list(intent.hit_ranges(it, intent.HANDS_KEYS) or []), pg=pg)
    if getattr(a, 'auto_repeat', True):   # 同じ音楽の区間は譜面ごとくり返す（automap/repeat.py・利用者の意思入れの区間とは重ねない）
        hits, repeat_groups = repeat.apply(hits, rgroups, secs)
        if _SETS.get('plans'):   # 写しで変わった区間ごとの両手の数を、そろえる前の写しに戻す
            hits = _sets_comp(hits, repeat_groups, secs)
        _group_tough(hits, repeat_groups, it)   # 組の回にかかる振りにくさの差は組の全部の回に
        if REP_SETS and not dv:   # くり返しのセットの左右逆の組も、前の単位と後ろの単位の同じ所に同じ段
            _sets_tough(hits, repeat_groups, it)
    if drum_kind and not dv and getattr(a, 'drum_map', False):   # ドラムの種類で両手（試し・automap/drummap.py）: 写しの後に、両手の数を変えずにその種類の鳴っている所へ入れ替える
        # （同じ振りの組の回・続けて左右反転のセットはどれも一緒に・意思入れの区間は動かさない）
        # 動かさないのは両手を決める指示・休み・そのまま残す・同じ振りの区間だけ（intent.HANDS_KEYS・元にする音・量で選び直した区間も
        # 両手を自動で決める＝入れ替える・2026-11-28）。置き方・型・速さ・決め・コメントの区間でも入れ替える
        hits, drum_rep = drummap.apply(hits, ons, mu['bars'], Path(a.stems).name, a.seed, secs=secs, avoid=intent.hit_ranges(it, intent.HANDS_KEYS),
                                       kind=drum_kind, chains=nest.chains(_SETS.get('plans') or []) + ((echo_rep or {}).get('chains') or []))
    if a.intent and it['line']:   # 全体の量のライン: 自動のくり返しの後（前は意思入れの中で、くり返しが写し直して戻った）・くり返しの回は同じ位置で
        inner = [[(s + j * U, s + (j + 1) * U) for j in range(k)] for s, U, k in ((echo_rep or {}).get('chains') or [])]
        # くり返しのセットの続き（左右逆の組の前と後ろの単位）も同じ位置で足し抜き（2026-11-30・後ろの単位だけにラインを引くと後ろの単位だけ
        # 間引いて左右逆が外れた＝ラインの値が違っても一番大きく変わる単位で決めて全部の単位へ・intent.apply_line の sets）。
        # 切った続きは全部の単位を合う部分の長さで（単位の終わりの切った長さはほかの打点と同じに小節ごと）・長い物を先に
        sets_w = ([[(c[0] + j * c[1], c[0] + j * c[1] + c[1] - (c[3] if len(c) > 3 else 0.0)) for j in range(int(c[2]))]
                   for c in nest.chains(_SETS.get('plans') or [])] if REP_SETS and not dv else [])
        outer = [list(g['occ']) for g in (repeat_groups or [])] + intent.motif_families(it, hits)
        hits, lrow = intent.apply_line(hits, it, mu['bars'], int(end), ons, secs, inner, outer, sets=sets_w)
        if lrow:
            irep.append(lrow)
    hits = [h for h in hits if tempo.sec(h.beat) >= 1.6]   # 曲の頭が早すぎない（譜面チェックの hotStart は 1.5 秒）
    cut = rhythm.regen_from(proj.get('markers')) if (src != Path(a.input) or regen) and not dv else None   # 「ここから」: 結果のファイルの前の部分を残す（派生では使わない）
    keep, init = None, None
    if cut is not None:
        keep = nlmf.items_before(proj, dkey, cut)
        kept_notes = [{'beat': t[0], 'x': t[1], 'y': t[2], 'c': t[3], 'd': t[4]} for t in keep['notes']]
        init = flow.init_from(kept_notes, tempo)
        hits = [h for h in hits if h.beat >= cut - 1e-6]
    end_clip = math.ceil(end / 4) * 4
    keeps = intent.keep_ranges(it) if not dv else []   # 意思入れの「そのまま残す」（前の譜面のノーツを NLM の「固定」と同じに残す・基準だけ）
    plan = _keep_plan(proj, dkey, as_written, end_clip, cut, only, keeps) if (regen or dv) else None
    # 曲の終わりを詰めてある（NLM かアプリの「終わりを詰める」・automap/tail.py）: 切る所の 2 秒前より後ろには新しく打たない（後で書き出しから
    # 落ちるノーツを作らない）。落とすのは打点だけ＝曲の終わりの拍 end・クリップを敷く範囲（_cover_clips・coverage_holes）は元の長さのまま
    # （縮めると、後で元の長さに戻した時に足りない所が「NLM で消した所」とみなされて二度と打たれない）。残したノーツ（NLM で直した所・固定）は
    # そのまま。打たない範囲として plan の blocked に足す＝後の段（入りの前に足す・偶奇合わせ・派生の足し）もここには足さない
    tl_lim = tail.hit_limit(proj, end * 60 / bpm - lead / 1000)
    tl_blk = [(tl_lim + 1e-6, max(end_clip, tl_lim) + 64.0)] if tl_lim is not None else []
    if plan and tl_blk:
        plan = dict(plan, blocked=plan['blocked'] + tl_blk, prev_notes=[n for n in plan['prev_notes'] if n['beat'] <= tl_lim + 1e-6])
    if dv:   # 派生: 打点を基準の譜面から（下は間引く・上は足す）。派生の難易度の NLM で直した所は下の決まりで残る
        dv['lane'] = _derive_lane(proj, dv['bkey'], plan)
        dv.update({'as_written': as_written, 'end_clip': end_clip, 'with': _derive_with(a), 'tail_blk': tl_blk})   # 一緒に作る派生の見込みに使う
        dv.update(out=out, used_groups=repeat_groups)   # 同じ音楽の区間の組（基準の報告が読めない時はこの作り直しで選び直した組）
        hits = _derive_hits(a, proj, dv['bkey'], hits, it, secs, ons, mu, tempo, end, plan, dv)
    if plan:   # NLM で直した所（残したクリップ・消した所）には打たない・残したノーツから 1/8 拍未満にも打たない。残したノーツは決めたノーツとして流れへ
        kb = sorted(n['beat'] for n in plan['kept_notes'])
        near = lambda b: any(abs(b - x) < 0.125 - 1e-9 for x in kb[max(0, bisect.bisect_left(kb, b - 0.2)):bisect.bisect_right(kb, b + 0.2)])
        blk = lambda b: any(r0 - 1e-9 <= b < r1 - 1e-9 for r0, r1 in plan['blocked'])
        in_keep = lambda b: any(r0 - 1e-9 <= b < r1 - 1e-9 for r0, r1 in plan['keep'])
        # 選んだ区間の外・そのまま残す区間にある同じ振りの手本: 手本の打点の印を、同じ拍の残したノーツへ移す（ほかの区間の写しが、今の譜面の手本の置き方に合う）
        out_model = {round(h.beat, 4): h.motif for h in hits if ((only and blk(h.beat)) or in_keep(h.beat))
                     and (getattr(h, 'motif', None) or {}).get('occ') == 0}
        hits = [h for h in hits if not blk(h.beat) and not near(h.beat)]
        kh = _kept_hits(plan['kept_notes'], secs, tempo, cut)
        for h in kh:
            if round(h.beat, 4) in out_model:
                h.motif = out_model[round(h.beat, 4)]
        hits = sorted(hits + kh, key=lambda h: h.beat)
    elif tl_blk:   # 初めて作る（結果のファイルが無い・--fresh）: 入力の元のプロジェクトが詰めてある時
        hits = [h for h in hits if h.beat <= tl_lim + 1e-6]
    prow, tilt, feats = {}, None, None
    vranges, vrep = _variant_ranges(it, getattr(a, 'variant', 0), only), None   # 「案 k」（「珍しい型まで」は 2026-11-28 に除いた）
    lot = None   # くじで型を選ぶ（試し・--pick lottery・automap/lottery.py）
    if getattr(a, 'pick', 'fit') == 'lottery':
        from . import library_use, lottery
        a.library = json.dumps(dict(library_use.filters_of(a.library), once_limit=0), ensure_ascii=False)   # 決めは区分の上限で切らない
    lib = _library(a)   # 型の出どころ（生の中身。データベースなら 1回だけの並び once 等も入っている）
    themes = theme.load_themes(lib)
    rare_box = {}   # 珍しい型まで広げた型の束（要る時だけ作る）

    def rare_themes():
        if 'themes' not in rare_box:
            rlib = _rare_lib(a, lib)
            rare_box['themes'] = theme.load_themes(rlib, freq='珍しい')
            rare_box['min'] = theme.thresholds(rlib, '珍しい')
            rare_box['again'] = rlib is not lib
        return rare_box['themes']
    fspec = intent.form_specs(it)   # 同じ振りの形の「案 k」・「珍しい型まで」（形の型を選び直す）
    singles = _speed_singles(hits, it, tempo) if it else []   # 振りの速さの上限 −1: 速い打点と隣り合う両手同時を片手に（後の段は両手に戻さない）
    sps = _swings_per_sec(hits, tempo)   # 1秒の振りの数（両手の広がりの目標を密度＝★に合わせる・docs/方針.md 6.21）
    # 試作5: 曲の個性で傾けた狙いで、性格ごとに PALETTE 個のテーマ・小節ごとに回す（form.mix_guides）。
    # テーマを選ぶ時の揺らぎの種は曲ごと（曲の名前と種・style.habit_seed）。前はどの曲も種 1 の同じ揺らぎで、同じ型の一覧なら同じ型が
    # 同じだけ得をし、曲どうしが似た（docs/方針.md 6.22）
    tseed = style.habit_seed(Path(a.stems).name, a.seed)
    if getattr(a, 'pick', 'fit') == 'lottery':
        lseed, lsrc = lottery.song_seed(proj, tseed)
        lseed += a.seed - 1   # 種（--seed）を変えれば違うくじ
        from . import library_db
        lot = {'seed': lseed, 'src': lsrc, 'level': library_db.RARITY.index(a.rarity) if a.rarity else len(library_db.RARITY) - 1,
               'wild': lottery.WILD if a.wild is None else a.wild, 'lift': int(getattr(a, 'rarity_lift', 0) or 0)}
        chosen, second, pal, order, feats, tilt, lot['log'] = lottery.pick(blocks, ons_d, bpm, lib, lseed, PALETTE, lot['level'], lot['wild'], sps,
                                                                           lift=lot['lift'])
    else:
        chosen, second, pal, order, feats, tilt = style.pick(blocks, ons_d, bpm, themes, seed=tseed, k=PALETTE, lib=lib, sps=sps)
    if dv and getattr(a, 'melody_box', None):   # 派生は基準の小節の型を受け継ぐ（--melody-box の時だけ・derive.parse_bars・2026-11-28）:
        # 記号ごとの頭のテーマ（同じ振り・報告の区間の表）も基準の物。小節の型は下（_derive_inherit）
        from . import derive
        dv['bars_tab'] = derive.parse_bars(_base_report(a, out))
        if dv['bars_tab']:
            chosen, dv['chosen_got'] = derive.inherit_chosen(dv['bars_tab'], chosen, _tough_level(a) if BOX_TOUGH else None)
    gd = form.guides(secs, blocks, chosen)   # まとまりの頭のテーマ（小節のテーマが無い打点の控え・報告の区間の表）
    bgd = form.mix_guides(blocks, mu, second)   # 小節ごとのテーマ
    mel_rep, box0, vbox = None, {}, None
    if getattr(a, 'melody_box', None):   # 手本の箱（automap/melody.py・アプリの作り直しの既定・CLI は引数がある時だけ）: 歌のある小節のテーマを、メロディの近い場所で
        # 使われた型の箱から種のくじで（同じ音楽の小節は同じ型・箱が小さい小節は今のテーマのまま）。案 k・珍しい型までの区間は下で上書きする
        from . import library_db, melody as mel_m
        try:
            # 歌の次の手がかり: その他の楽器の高さ（表に有る時だけ取る・分けた音のフォルダの other_notes.json に控える）・ドラムの種類と強さ（打点の候補）
            m_other = (mel_m.other_notes(a.stems, bpm, lead, Path(a.stems) / 'other_notes.json')
                       if 'o' in mel_m.CUES and mel_m.load(a.melody_box).get('idx', {}).get('o') else None)
            m_avoid = _box_avoid(it)   # 箱を引く小節は、打点を変える利用者の指示の無い最初の小節（melody.draw_bars）
            bgd0 = bgd
            # 振りにくさの段で箱を絞る（2026-11-28・melody.apply の tough）: 打点の段＝流れの計算と同じ（曲の段＋区間の差・_hit_tough）。
            # --no-ease（段を使わない前の作り）・BOX_TOUGH を切った時は絞らない
            t_song = _tough_level(a) if BOX_TOUGH else None
            m_tough = ({round(h.beat, 4): _hit_tough(h, t_song) for h in hits if not getattr(h, 'kept', False)}
                       if t_song is not None else None)

            # 派生: 基準の小節の型を受け継がない小節（派生の段が低く型の段が上）は、箱の中で基準の型に一番近い型（melody._prefer）
            m_pref = ({i: theme.Theme(list(r['c1']), theme.mirror(r['c0']), 1, 'base') for i, r in dv['bars_tab']['rows'].items()}
                      if dv and dv.get('bars_tab') else None)

            def box_k(k):   # 箱の引き直し（別の案・区間の案 k＝同じ箱から案ごとに別の型・同じ k なら同じ答え）
                return mel_m.apply(bgd0, blocks, mu, ons_d.get('vocal') or [], hits, lib,
                                   lot['level'] if lot else len(library_db.RARITY) - 1, lot['seed'] if lot else tseed,
                                   a.melody_box, step=k, bpm=bpm, other=m_other, ons=ons_d, avoid=m_avoid,
                                   tough=m_tough, tough0=t_song or 0, prefer=m_pref, lift=lot.get('lift', 0) if lot else 0)
            bgd, mel_rep, m_over, m_rar = box_k(0)
            box0 = {i: (bgd[i], th, mel_rep['bar'][i]) for i, th in m_over.items()}   # 箱の型にした小節（後で替えられたかを見る）
            vbox = _VariantBox(box_k)
            if lot:
                lot['over'], lot['over_rar'] = m_over, m_rar
        except mel_m.TableError as e:   # 黙って前の作りにしない（2026-11-28・表は頭の box_problem で確かめた＝ここへ来るのは読んでいる途中で壊れた時）
            sys.exit(T('compose.boxBroken', '手本の箱の表が使えない（{err}）。作り直しを止めた', err=e))
    by_seed = {(1, False, None): (pal, second)}

    def pal_of(s, rare=False):
        key = (s, rare, None)   # 3 つ目は前の★の帯の場所（2026-11-26 に除いた・いつも None）
        if key not in by_seed:   # 種 s（曲の種から数える）で選び直したテーマの並び。曲全体の種・テーマの束は変えない
            ts = rare_themes() if rare else themes
            if rare and rare is not True:   # 型の幅をほかの段に（2026-11-24）: 前の選び方はその段までの型だけ（無ければ広げた束のまま）
                from . import lottery as lot_mod   # 前の選び方では compose の頭で読んでいない
                rix = lot_mod.rarity_index(_rare_lib(a, lib))
                ts = [t for t in ts if rix.get(t.key(), 99) <= intent.rare_level(rare)] or ts
            if lot and not rare:   # くじ: 案 k は種をずらしたくじ
                _, sq, pl, *_ = lottery.pick(blocks, ons_d, bpm, lib, lot['seed'], PALETTE, lot['level'], lot['wild'], sps, step=s - 1,
                                             lift=lot['lift'])
            elif lot:   # くじ: 型の幅（区間・形・別の案）も同じくじで（2026-11-17 利用者「くじに一本化」）。型の幅は盛り上がりで段を下げずに
                # どの所もその段まで（ごく珍しい型まで＝True・ほかの段は名前・2026-11-24。曲の設定が頻度を絞っていれば書き出し直した束＝_rare_lib）
                src = _rare_lib(a, lib)
                lv = intent.rare_level(rare) if rare else lot['level']
                # 広げた束は既定と別の順で引く（同じ順だと箱の上位が同じで既定と同じ型を引きやすかった＝BURN の同じ振り「バーン」）。
                # ごく珍しい型までは前と同じ順（答えを変えない）・ほかの段は段ごとに別の順
                _, sq, pl, *_ = lottery.pick(blocks, ons_d, bpm, src, lot['seed'], PALETTE, lv, lot['wild'], sps,
                                             step=(('rare', s - 1) if rare is True else ('rare', rare, s - 1)) if rare else s - 1, flat=bool(rare))
            else:
                _, sq, pl, *_ = style.pick(blocks, ons_d, bpm, ts, seed=tseed + s - 1, k=PALETTE, lib=lib, sps=sps)
            by_seed[key] = (pl, sq)
        return by_seed[key]
    if vranges:   # 案 k・珍しい型まで: 区間と重なる小節のテーマを、案 k の種（珍しい型までは広げた束）のテーマの並びから
        # （メロディの箱の小節は、案 k なら箱から引き直す＝vbox・型の幅の区間は今のくじ）
        bgd, vrep = _apply_variants(bgd, blocks, mu, vranges, pal_of, box=vbox)
        rare_box['pals'] = [pl for (_, r, _), (pl, _) in by_seed.items() if r]
    # 最後に箱の型が残った小節 {小節: (型, 小節の記録)}（後で型の幅・前の別の案・同じ曲の中の組で替えた小節は入れない・2026-11-28）
    fbox = {i: (th, info) for i, (ent, th, info) in box0.items() if bgd.get(i) is ent}
    fbox.update((vbox.got if vbox else {}))
    bars_rows = None   # 基準: 報告の終わりに書く小節の型の表（--melody-box の時だけ・展開の派生が受け継ぐ・derive.bars_rows）
    if getattr(a, 'melody_box', None):
        if dv:   # 派生: 基準の小節の型を受け継ぐ（派生の段が低い小節は型の段で選ぶ）
            bgd, fbox = _derive_inherit(a, dv, bgd, fbox, hits, blocks, mu)
        else:
            bars_rows = _bars_rows(a, bgd, fbox, hits, mu)
    mod0 = _motif_models(hits) if fbox and MOTIF_BOX else {}   # 同じ振りの手本の回（MOTIF_BOX の時だけ手本の回の小節の箱の型で作る）
    placed = {}   # 実際に箱の型で置いた小節 → 小節の記録（報告を数え直す）
    prow = form.pitch_rows(hits, blocks)
    # 前の譜面に寄せる（docs/アプリ仕様.md 11 節）: 前の作り直しの表（--prev-intent）と比べて指示が変わった所（と前後 ANCHOR_MARGIN 拍）は
    # 自由に作り、ほかの打点は前の結果（結果のファイルの作ったノーツ）の置き方に弱く寄せる（決めたノーツ・重み --anchor-w）。
    # 寄せる所の打点は前の譜面の打点にそろえ、自由に作る所は振りの数の偶奇を前の譜面に合わせる（_prev_sync）
    anc = _prev_plan(a, plan, it, mu, end, only, tempo)
    # 前の版は曲の終わりを詰めて作った（報告の行）: 今は切る所が後ろ（元の長さに戻した・延ばした）なら、まだ打っていない所を自由に作る所に
    tl_was = tail.parse_line(_prev_md(a, out, None)) if regen and not dv else None
    tl_to = tl_lim if tl_lim is not None else end
    if anc.get('at') and tl_was is not None and tl_was < tl_to - 1e-3:
        anc['free'] = intent.merge_spans(list(anc['free']) + [(tl_was, tl_to)])
        anc.setdefault('what', []).append('曲の終わりを延ばした所')
    if _SETS.get('plans') and not dv:   # くり返しのセットの小節の型（左右逆の単位は前の単位の型の左右入れ替え・新しいセットの頭は違う型）
        _SETS['vbox'], _SETS['pal_of'], _SETS['blocks'] = vbox, pal_of, blocks   # 新しいセットの頭の小節の型を引き直す口
        _sets_bars(bgd, fbox, mu, hits, _SETS['plans'])
    if getattr(a, 'rep_sets_anchor', False) and anc.get('at'):   # 比べ用: くり返しの所だけ自由に作る
        _sets_free(anc, hits, repeat_groups, _prev_md(a, out, None), mu)
    _tough_free(anc, pg, repeat_groups)   # 振りにくさを変えた組は全部の回を自由に
    if _SETS.get('plans') and not dv:   # 自由に作る所にかかるくり返しのセットの組は組の全部を自由に
        _sets_touch_free(anc)
    # 前の版の組から外した小節（写す側）は自由に作らず、ほかの変えていない所と同じに前の譜面に弱く寄せる（2026-11-09 利用者「休みは特徴的な
    # ところや意図的なところに入れたいので、ミラー側へコピーする必要はない」）
    if anc.get('at') and REP_SETS and not dv and pg:   # 組を分けた・戻した組の回の全部と組み直したセットの続き（_prev_sync の上限に数えない）
        now_occ = {tuple(tuple(map(float, o)) for o in g['occ']) for g in rgroups}
        split = [tuple(map(float, o)) for g in (pg.get('groups') or []) if tuple(tuple(map(float, o)) for o in g['occ']) not in now_occ
                 for o in g['occ']]   # 分けた組の回の中は、続けて左右反転の続き・セットも組み直る（境目が変わる）
        anc['regroup'] = (list(pg.get('dropped') or []) + list(pg.get('grown') or []) + split
                          + list((_SETS.get('carry') or {}).get('spans') or []) + list(pg.get('regroup') or []))   # 前の版の数えない所も
    if anc.get('at'):
        hits = _prev_sync(hits, anc, ons, kime.ANCHOR_MARGIN)
    prev_k, prev_src = _prev_kimes(a, out) if (regen and lib.get('once') and not dv) else (None, None)   # 前の版の決め（報告を書き換える前に読む）
    motif_theme = {}   # 同じ振り（意思入れ）: グループの手本の区間のテーマ
    form_theme, form_rep = {}, []   # 同じ振りの形ごとのテーマ（(グループ, 'A'|'B') → テーマ）・報告の行の元
    events, seen = [], set()
    for h in hits:
        if getattr(h, 'kept', False):   # 残したノーツ: その置き方に決めて流れに入れる（出力には入れない）
            ev = flow.Event(h.beat, tempo.sec(h.beat), h.hands)
            ev.fix, ev.fix_w = h.fix, KEPT_FIX_W
            events.append(ev)
            continue
        sec = secs[h.sec_i]
        g = _bar_theme(bgd, mu['bars'], h.beat, getattr(h, 'variety', None))   # 小節ごとのテーマ
        gid, cyc, _ = g or gd[(h.sec_i, h.phr_i)]
        bi = max(0, flow.bar_index(mu['bars'], h.beat))   # _bar_theme と同じ小節
        fb = fbox.get(bi) if g is not None and g is bgd.get(bi) else None   # この小節の箱の型のまま
        if (dv and DERIVE_SWING and g is not None and g is bgd.get(bi) and bi in (dv.get('bars_got') or {})
                and not getattr(h, 'motif', None)):   # 派生: 基準から受け継いだ小節は、基準が型をたどって置いた振り（同じ手・同じ側の一番近い振り）を狙う
            gid, cyc = DERIVE_GID + bi, _swing_targets(dv, h.beat, mu['bars'], bi, cyc)
        elif fb and round(h.beat, 4) in fb[1]['skip']:   # メロディの箱で 1 打点ずらして決めた小節の頭の打点＝型の外（流れの計算に任せる）
            gid, cyc, fb = -1, None, None
        m = getattr(h, 'motif', None)
        mb = _motif_box(h, m, mod0, fbox, bgd, mu['bars'], fspec) if m and fbox and MOTIF_BOX else None
        if m:
            fb = None   # 同じ振りの打点: 箱で置いたと数えるのは手本の回の小節だけ（下の mb）
        if mb:   # 同じ振り: 手本の回の小節がメロディの箱の小節なら、その小節の箱の型（写す側は手本の回の同じ所の型＝置き方は下で手本に合わせる）
            gid, cyc, own = mb
            if own is not None:
                placed[own] = fbox[own][1]
        elif m:   # 同じ振り: 手本の区間のまとまりのテーマを、区間ごとに型の頭からたどる（置き方は下で手本に合わせる）
            if fspec:   # 形の設定に案 k・珍しい型まで・★の帯がある形は、その形の型を選び直す（B は A の型を元にする＝今まで通り）
                th = _motif_form_theme(m, sec.name, chosen, fspec, pal_of, form_theme, form_rep)
            else:
                th = motif_theme.setdefault(m.get('group'), chosen[sec.name])
            ta, tb = theme.transform(th, 'swap' if m.get('variant') == 'b' else 'base')
            gid, cyc = 500000 + m['idx'], ({0: theme.mirror(ta), 1: tb} if m.get('mirror') else {0: theme.mirror(tb), 1: ta})   # 左右反転の回は手を入れ替える
        if fb:
            placed[bi] = fb[1]
        if (m and dv and DERIVE_SWING and DERIVE_SWING_MOTIF and bi in (dv.get('bars_got') or {})
                and g is not None and g is bgd.get(bi)):   # 派生の同じ振りの打点も、受け継いだ小節では基準の振りを狙う（DERIVE_SWING_MOTIF）
            gid, cyc = DERIVE_GID + bi, _swing_targets(dv, h.beat, mu['bars'], bi, cyc if cyc else g[1])
        # 振り下ろしで打ちたい強い打点（振り上げの減点）: 区間の頭・人が「ドラム」と書いた範囲の頭・★の頭・両手同時・小節の頭
        drum_head = any(h.beat >= r0 - 1e-6 and not any(r0 - 1e-6 <= e.beat < h.beat - 1e-6 for e in events) and h.beat < r1
                        for r0, r1 in rhythm.drum_ranges(sec))
        if h.sec_i not in seen or drum_head or getattr(h, 'reentry', False) or getattr(h, 'force_strong', False):   # 途切れの戻り・キックで決めた所も
            strong = 3.0
            seen.add(h.sec_i)
        elif h.accent:
            strong = 1.5
        elif h.hands == 2:
            strong = 0.4
        else:
            strong = 0.2 if abs((h.beat - sec.b0) % 4) < 1e-6 else 0.0
        events.append(flow.Event(h.beat, tempo.sec(h.beat), h.hands, gid, cyc, h.accent, strong, prow.get(round(h.beat, 4)),
                                 getattr(h, 'min_gap', None), mods=getattr(h, 'mods', None)))
    inh = (dv or {}).get('bars_got') or {}   # 派生が基準から受け継いだ小節の型
    if (box0 or inh) and mel_rep is not None:   # メロディの箱の報告は、実際に箱の型で置いた小節で数え直す
        # （2026-11-28・前は後から替えた小節・写す側の小節も数えた）
        from . import melody as mel_m
        mel_m.recount(mel_rep, placed)
        if lot:
            lot['over'] = {i: fbox[i][0] for i in placed}
            lot['over_rar'] = {**(lot.get('over_rar') or {}), **(vbox.rar if vbox else {})}
    if inh and lot:   # 受け継いだくじの型の小節も、くじの報告の外（基準の型）
        for i, r in inh.items():
            th = theme.Theme(list(r['c1']), theme.mirror(r['c0']), 1, 'base')
            lot.setdefault('over', {})[i] = th
            lot.setdefault('over_rar', {})[th.key()] = '基準の型'
    fst = flow.Style(beam=a.beam, seed=a.seed, noise=0.05, col_cost=(1.5, 0.3, 0.05, 0.0), w_same_hand=1.0, min_gap=0.15, w_center=2.0,
                     w_target={k: 0.0 for k in ('row', 'dir', 'center', 'still', 'alt', 'col')}, w_pitch=0.35 if prow else 0.0)
    fst.w_left_fast = LEFT_FAST_W   # 片手だけの速い続きは右手に（flow.Style.w_left_fast・2026-11-03）
    fst.w_fast_set = SPEED_W   # 振りの速さの上限 −1 の区間は交互にできる所で必ず交互に（その指示の無い打点は変わらない）
    fst.w_reset = W_RESET   # 長い間の後の振りの順のやり直し（NLM の振りの警告になる）は重く（派生の derive.W_RESET と同じ）
    fst.w_hand_tech = HAND_TECH_K   # 向きの曲がり・大きな移動も右手に（flow.Style.w_hand_tech）
    fst.w_no_side = 0.0 if getattr(a, 'allow_side', False) else NO_SIDE_W        # 横の振りを入れない（振りにくさ +3 で軽く・区間の指示 side が勝つ）
    fst.w_pair_skew = 0.0 if getattr(a, 'allow_skew', False) else PAIR_SKEW_W   # 両手同時の 45°・135° のずれを避ける（振りにくさ +2 から軽く・区間の指示 pair が勝つ）
    fst.w_first_lift, fst.w_first_cross = FIRST_LIFT_W, FIRST_CROSS_W   # 手ごとの曲の最初のノーツは振り下ろし側・手が交差しない
    # 前の小節の居場所に寄せる（flow.Style.w_home・同じまとまりの中の隣の小節）・型を使い切る（flow.Style.cont_bars）。どこに効かせるかは
    # 前の版の報告の行で決める（_plan_of）
    hb, home_p, cont_p, bblk = None, None, None, None
    pmd = _prev_md(a, out, dv) if (getattr(a, 'home', True) or getattr(a, 'theme_cont', True)) else None
    if getattr(a, 'home', True) and HOME_W:
        fst.w_home = HOME_W
        home_p = _plan_of(_home_mark(pmd), anc, plan, only, cut, dv)
        if anc.get('at') and home_p.get('mode') == 'all' and not anchor_given:   # 前の版も寄せた曲を前の譜面に寄せる時は強めに
            a.anchor_w = max(a.anchor_w, HOME_ANCHOR_W)
    if getattr(a, 'theme_cont', True) and CONT_BARS:
        fst.cont_bars = CONT_BARS
        cont_p = _plan_of(_cont_mark(pmd), anc, plan, only, cut, dv)
        bblk = _bar_blocks(mu, blocks)
    if home_p is not None or cont_p is not None:
        hb = _home_bars(mu, blocks)
    if home_p is not None and cut is not None:   # 「ここから」: 残した所の小節の居場所も引き継ぐ
        init = flow.init_from(kept_notes, tempo, bars=hb, home_min=fst.home_min)
    # 試作5: 曲の個性の割合（斜め・外側の列・上の段）へ弱く寄せる。テーマに沿う重みは既定（前の --follow normal）
    ease = getattr(a, 'ease', True)   # 振りにくい置き方を避ける（EASE_TOP_DOWN・EASE_TOP_AGAIN・EASE_HABIT_K）＝振りにくさの段 0 の物差し
    tough = _tough_level(a)   # 振りにくさの段（曲・区間の差は打点ごとに _mark_tough）
    fst.targets, fst.w_target = style.targets(tilt, lib=lib, sps=sps, habit=style.habit_seed(Path(a.stems).name, a.seed),
                                              habit_k=EASE_HABIT_K if ease else None), dict(style.W_TARGET)
    if ease:
        rc = dict(fst.row_cost)
        rc[flow.F] = tuple(rc[flow.F][:2]) + (rc[flow.F][2] + EASE_TOP_DOWN,)
        fst.row_cost, fst.w_top_again = rc, fst.w_top_again * EASE_TOP_AGAIN
    fst.w_theme_cell, fst.w_theme_dir = 1.2, 0.6
    if (getattr(a, 'box_follow', 0.0) or 0.0) > 0:   # 箱の型どおりに置かせる（試し・--box-follow）: テーマに沿う重みを倍に（箱の小節も、ほかの小節のテーマも）
        fst.w_theme_cell, fst.w_theme_dir = fst.w_theme_cell * a.box_follow, fst.w_theme_dir * a.box_follow
        if BOX_FOLLOW_KEEP:   # 置き方の指示・振りにくさの段は ×K の前と同じ効き方に（2026-11-30・docs/方針.md 6.51・flow.Style.mod_k・skew_k）:
            # 置き方の指示の重み（flow.MOD_W）と段 +2・+3 の斜めのずれの減点の倍率を K 倍。指示が無く段 +1 以下の譜面は変わらない
            fst.mod_k, fst.skew_k = float(a.box_follow), float(a.box_follow)
            fst.height_k = HEIGHT_K
        if getattr(a, 'box_follow_echo', False):   # 続けて左右反転の重みも同じ倍に（--box-follow-echo・テーマだけ上げると反転が負けた＝左右反転になった数
            # 13,596 → 6,057・20 譜面×種 3。同じ倍にすると反転は 14,961 に残るが、同じ手の続き・隣の小節のくり返しは今のまま・離れた所の一致は上がらない）
            fst.w_echo, fst.w_echo_want, fst.w_echo_phase = (fst.w_echo * a.box_follow, fst.w_echo_want * a.box_follow,
                                                             fst.w_echo_phase * a.box_follow)
    if REP_SETS:   # くり返しのセット: 左右逆の印の重みを強く（SETS_ECHO_K）
        fst.w_echo, fst.w_echo_want, fst.w_echo_phase = fst.w_echo * SETS_ECHO_K, fst.w_echo_want * SETS_ECHO_K, fst.w_echo_phase * SETS_ECHO_K
    fst.w_center = style.W_CENTER
    if anc.get('at'):   # 前の譜面に寄せる（上の _prev_plan）
        anc['n'] = _prev_anchor(hits, events, anc['at'], anc['free'], a.anchor_w, kime.ANCHOR_MARGIN)
    n_anc = 0
    if dv:   # 派生: 基準と同じ拍の打点は基準の置き方（手・マス・向き）に弱く寄せる（前の譜面に寄せるのと同じ仕組み）。下の難易度は同じ手の振りの間を広げる
        from . import derive
        dv['min_gap'] = fst.min_gap = max(fst.min_gap, derive.min_gap(dv['base'], dv['target']))
        for ev in events:
            if ev.min_gap and ev.min_gap < fst.min_gap:
                ev.min_gap = fst.min_gap
        n_anc = _prev_anchor(hits, events, dv['at'], [], a.anchor_w, 0.0)
    # 手ごとの曲の最初の振り: 寄せる相手（前の譜面・派生の基準）の手の最初の振りが振り上げなら、その手は寄せる相手に合わせる（振り上げの減点を
    # 掛けない）＝最初の振りの向きを変えると手の振りの順が全部ずれ、前の譜面・基準に寄せる所で振りの順のやり直し（NLM の振りの警告）・同じ振りの
    # 崩れになる。直るのは「全部作り直す」（前の譜面に寄せない）か、基準を作り直した後の展開
    if fst.w_first_lift and (anc.get('at') or (dv or {}).get('at')):
        fst.first_lift_hands = _first_lift_hands(anc.get('at') or dv['at'])
    # 振りの順のやり直しの減点（基準・派生とも 1 か所で決める）。返り値＝自動の同じ振りの手本の回の入りでも両手の振りの向きのそろい方を
    # 合わせるか（_motif_breath の model_heads＝派生と、新しい作りの基準・2026-11-28・docs/方針.md 6.49）
    heads_too = _reset_rule(hits, events, fst, dv, bool(box0))
    # 左右の受け渡し（automap/handoff.py・docs/方針.md 6.29）: 寄せる打点は前の譜面の同じ手の続きを残し、ほかに新しく計画する
    for h, ev in zip(hits, events):   # 同じ振りの写す側（2 回目から）は受け渡しを計画しない＝手本の受け渡しがそのまま（左右反転の回は反転して）写る
        if (getattr(h, 'motif', None) or {}).get('occ'):
            ev.no_ho = True
    # 続けて左右反転（automap/echo.py・docs/方針.md 6.33）: 打点の段で選んだセット（echo.unify）の 2 つ目からに印（受け渡し・短い往復より先）
    ec_plan = (echo.plan(events, mu, echo_rep['chains'] if echo_rep else None, min_gap=fst.min_gap, anchored_free=bool(anc.get('at')))
               if getattr(a, 'echo', True) else None)
    # 前の譜面に寄せる時、短い往復は寄せていない時と同じ印の状態（寄せた打点の決めを外し、受け渡しは新しく計画した物）で選ぶ（_fresh_like）
    ghost = _fresh_like(events) if anc.get('at') and getattr(a, 'loops', True) else None
    ho_plan = handoff.plan(events, a.seed, mu['bars'], fst.min_gap) if getattr(a, 'handoff', True) else None
    # 短い往復（automap/loops.py・docs/方針.md 6.32）: 往復の区間の打点は同じ手の 2 つ前の振りと同じ置き方に寄せる
    lp_plan = None
    if getattr(a, 'loops', True):
        if ghost is not None:
            if getattr(a, 'handoff', True):
                handoff.plan(ghost, a.seed, mu['bars'], fst.min_gap)
            lp_plan = loops.plan(ghost, mu['bars'], a.seed, keep=pg.get('loops') if pg else None, touch=pg['touch'] if pg else ())
            for ev, g in zip(events, ghost):
                ev.loop = g.loop
        else:
            lp_plan = loops.plan(events, mu['bars'], a.seed)
    # 選んだ区間だけ作り直す時は、流れの計算を区間の前後だけで行う（automap/window.py・下の呼び出しは全部。外は残したノーツのまま）。
    # --only が無い時は今まで通り曲の全部（答えは 1 ビットも変えない）。AUTOMAP_ONLY_FULL=1 なら区間だけの時も全部で（比べ・測り用）
    if _SETS.get('plans') and not dv:   # くり返しのセットの印（後ろの単位の打点に Event.echo・受け渡し・往復の印は外す）
        _SETS['marked'] = nest.mark(events, _SETS['plans'])
        if not getattr(a, 'rep_sets_anchor', False):   # 前の版で揺らぎを引き直した所は同じ種で（指示を変えない作り直しで譜面が動かない）
            _sets_jseed_carry(events, pg)
            # 寄せる所の組は前の版の形を優先（左右逆でなかった組は印を外しておく・左右逆だった組は見直しで外さない＝_sets_prev_state）
            _SETS['prev_state'] = _sets_prev_state(anc, _SETS['marked']) if pg else {}
            _SETS['prev_undo'] = [(a_, U_, 'prev') for (a_, U_), v in _SETS['prev_state'].items() if v is False]
            pu = {(a_, U_) for a_, U_, w_ in _SETS['prev_undo']}
            for a_, U_, n_, evs_ in _SETS['marked']:
                if (a_, U_) in pu:
                    for e_ in evs_:
                        e_.echo = None
    elif REP_SETS and dv:   # 派生: 基準の表の組のうち基準で左右逆になった組に同じ印（_sets_derive_marks）
        _SETS['marked'] = _sets_derive_marks(events, dv.get('at'), _base_report(a, out) or '')
    win = {'pre': [{'beat': t[0], 'x': t[1], 'y': t[2], 'c': t[3], 'd': t[4]} for t in keep['notes']] if keep else [], 'spans': []} \
        if (only and plan and not window.full_wanted()) else None

    def flow_gen():
        if hb is not None:
            _mark_bars(events, hits, hb, home_p, bblk, cont_p)
        _mark_tough(events, hits, tough)
        if win is None:
            return flow.generate(events, fst, init=init)
        g, c, sp = window.generate(events, hits, fst, only, tempo, init=init, pre=win['pre'], bars=hb if home_p is not None else None)
        win['spans'].append(sp)
        return g, c
    t0 = time.time()
    gen, cost = flow_gen()
    if _SETS.get('marked'):   # くり返しのセットの見直し（nest.check）: 印を外す単位 → 外す前に新しいセットの頭の型を引き直す（_sets_retry）・
        # 外した後の計算でできた形ももう 1 回見る
        _SETS['undo'] = list(_SETS.get('prev_undo') or [])   # 寄せる所で前の譜面に左右逆でなかった組（_sets_prev_state）
        _SETS['retry'] = []
        keep_ = {k_ for k_, v_ in (_SETS.get('prev_state') or {}).items() if v_}   # 寄せる所で前の譜面に左右逆だった組は外さない
        rd, lim = 0, 2
        while rd < lim:
            rd += 1
            gone = {(a_, U_) for a_, U_, w_ in _SETS['undo']}
            und = nest.check([m_ for m_ in _SETS['marked'] if (m_[0], m_[1]) not in gone], gen)
            und = [u_ for u_ in und if (u_[0], u_[1]) not in keep_]
            if dv and dv.get('set_links') is not None:   # 派生: 基準でも同じ訳がある組は外さない（基準はその形のまま左右逆になった）・
                # 基準に無い 4 秒以上の片手の続きが組の所にできた組は外す（片手寄りの前の単位の少ない方の手を間引くと、左右逆で両方の単位が片手だけになった）
                b_und = {(a_, U_, w_) for a_, U_, w_ in nest.check(_SETS['marked'], dv['base_notes'])}
                und = [u_ for u_ in und if tuple(u_) not in b_und]
                seen_ = {(u_[0], u_[1]) for u_ in und} | gone
                und += [(m_[0], m_[1], 'long') for m_ in _SETS['marked'] if m_[2] and (m_[0], m_[1]) not in seen_
                        and _sets_long_run(gen, m_[0], m_[0] + 2 * m_[1] + SETS_RUN_AFTER, tempo.sec)
                        and not _sets_long_run(dv['base_notes'], m_[0], m_[0] + 2 * m_[1] + SETS_RUN_AFTER, tempo.sec)]
            if not und:
                break
            und, re_ = _sets_retry(und, hits, events, bgd, fbox, mu['bars'], mod0, fspec, placed)
            if re_:
                _SETS['retry'] += [list(x) for x in re_]
                lim += 1
            elif und:   # 道の選び方で外れた組は、その続きの所だけ揺らぎを引き直して計算し直す（_sets_reroll）
                und, gen, cost = _sets_reroll(und, events, gen, cost, flow_gen, fst.seed)
            if not und:
                gen, cost = flow_gen()
                continue
            _SETS['undo'] += [(a_, U_, w_) for a_, U_, w_ in und]
            uk = {(a_, U_) for a_, U_, w_ in und}
            for a_, U_, n_, evs_ in _SETS['marked']:
                if (a_, U_) in uk:
                    for e_ in evs_:
                        e_.echo = None
            gen, cost = flow_gen()
    sets_soft = _SETS.setdefault('soft', []) if REP_SETS else None   # くり返しのセット: 基準でも同じ振りの入りの直前 1 拍以内の両手を片手にしてよい（派生と同じ道）
    motif_cut, motif_add = [], []
    mb_block = (list(plan['blocked']) if plan else tl_blk) + intent.rest_spans(it)   # 休みの区間にも足さない（前は休みの終わりに足した）
    if anc.get('at') and not anc.get('sync_skip') and not only:   # 前の譜面に寄せる所（打点を前の譜面にそろえた）では入りの前を抜かない・足さない（試し・下の _anchored_spans）
        mb_block += _anchored_spans(anc['free'], kime.ANCHOR_MARGIN)
    if any(getattr(h, 'motif', None) for h in hits):   # 両手から入る手本の入りを先にそろえて、手本の置き方を決め直す
        motif_cut, motif_add = _motif_breath(hits, events, gen, ons, models=True, allow=only, block=mb_block,
                                             soften=dv['soft'] if dv else sets_soft)
        if motif_cut or motif_add:
            if anc.get('at'):   # 抜く・足すで自由な所の振りの数の偶奇が変わる
                _prev_parity(hits, events, anc, ons, kime.ANCHOR_MARGIN)
            gen, cost = flow_gen()
    motif_rep = _fix_motifs(hits, events, gen, prev=bool(anc.get('at')))   # 同じ振り: 手本の区間の置き方を、ほかの区間で狙ってもう一度
    motif_groups = motif_rep
    kept_miss = _kept_miss(hits, gen)
    if motif_rep or kept_miss:   # 残したクリップの入りで振りの向きが合わない時も、入りの前を抜く・足すで合わせる
        res = {}
        for _ in range(3):   # 抜く・足すと流れの計算の選び方も変わるので、合わない所が残れば読み直してもう一度（3回まで）
            cut_now, add_now = _motif_breath(hits, events, gen, ons, allow=only, block=mb_block,
                                             soften=dv['soft'] if dv else sets_soft, model_heads=heads_too, grp_cut=REP_SETS and not dv)
            for b in cut_now:   # 前の回に足した物を抜いた時・抜いた所に足した時は、差し引きなし
                (motif_add.remove(b) if b in motif_add else motif_cut.append(b))
            for b in add_now:
                (motif_cut.remove(b) if b in motif_cut else motif_add.append(b))
            if not motif_rep and not (cut_now or add_now):
                break
            if anc.get('at') and (cut_now or add_now):
                _prev_parity(hits, events, anc, ons, kime.ANCHOR_MARGIN)
            gen, cost = flow_gen()
            res, bad = _motif_match(hits, events, gen, motif_rep)
            kept_miss = _kept_miss(hits, gen)
            if not (bad or kept_miss) or not (cut_now or add_now):
                break
        motif_rep = res
        if _model_drift(hits, events, gen):   # 手本の回が決めた置き方から外れた → 今の譜面の手本に取り直し、写す側もそれに
            _fix_motifs(hits, events, gen)
            gen, cost = flow_gen()
            motif_rep, _ = _motif_match(hits, events, gen, motif_groups)
            kept_miss = _kept_miss(hits, gen)
    if REP_SETS and _SETS.get('marked') and not dv:   # くり返しのセット: 左右逆が置けない続きの頭と終わりで両手の振りの向きのそろい方を合わせる（同じ振りの入りを合わせた後）
        gen, cost = _sets_parity(hits, events, gen, cost, flow_gen, anc, only, (list(plan['blocked']) if plan else tl_blk) + intent.rest_spans(it),
                                 repeat_groups, ons, motif_groups)
        if motif_groups:
            motif_rep, _ = _motif_match(hits, events, gen, motif_groups)
        # 自動の組の写す側の回が手本どおりに置けなかった時の守り
        gen, cost, motif_rep = _sets_guard(hits, events, gen, cost, flow_gen, motif_rep, motif_groups)
    kimes, k_carry = [], None
    k_want, k_avoid = intent.kime_ranges(it)   # 意思入れの決め（1＝入れる・−1＝入れない・珍しい型までの区間は入れる側）
    # 派生はくじの時だけ決めを入れる（2026-11-17 利用者 案 A・前は入れず、基準の決めのノーツが派生に同じ置き方で残ったのは 15〜38%）
    if lib.get('once') and not getattr(a, 'no_kime', False) and (not dv or lot):   # 珍しい型を「決め」に: 同じ振り・残したノーツの後で、
        # 今の結果の手と振りの向きに合う所・型を選び、決めたノーツとして計算し直す（打点は増やさない・減らさない）
        keep_k, inside = [], None
        if anc.get('at') and prev_k is not None:   # 前の譜面に寄せる時: 指示を変えていない所の決めは前の版のまま・新しく選ぶのは変わった所だけ
            keep_k, k_drop = kime.carry(prev_k, lib, hits, events, gen, anc['at'], anc['free'], allow=only, avoid=k_avoid)
            inside = intent.merge_spans([(x - kime.ANCHOR_MARGIN, y + kime.ANCHOR_MARGIN) for x, y in anc['free']])
            k_carry = {'src': prev_src, 'drop': [(r, why) for r, why in k_drop if why not in ('選んだ区間の外',)]}
        kimes = kime.choose(lib, hits, events, gen, secs, blocks=blocks, mu=mu, targets=fst.targets, seed=a.seed,
                            allow=only, vranges=[v for v in vranges if v[2]], want=k_want, avoid=k_avoid, keep=keep_k, inside=inside,
                            lot=lot, no_top=ease, tough=tough)   # 上の段の振り下ろしのある型は選ばない（段 +3 の所は選ぶ）・段 +2 から難しい型・数を増やす
        if kimes:
            if anc.get('n'):   # 前の譜面に同じ決めが無い所（新しい決め）は、前後のつなぎを前の譜面に寄せない
                new_k = [k for k in kimes if not k.carried and any(
                    not getattr(events[i], 'anchored', False) or (events[i].fix or {}).get(k.hand) != tuple(c) for i, c in zip(k.idx, k.seq))]
                anc['released'] = kime.release(new_k, events)
            kime.apply(kimes, events)
            kime.anchor(kimes, events, gen, hits)   # 決めの所の外は今の結果に弱く留める（決めから遠い所まで変わらないように）
            gen, cost = flow_gen()
            kime.check(kimes, gen)
            kept_miss = _kept_miss(hits, gen)
            if motif_groups:
                motif_rep, _ = _motif_match(hits, events, gen, motif_groups)
    if dv and dv.get('set_links') is not None and _SETS.get('marked'):   # 派生: 最後の計算で組の所に基準に無い 4 秒以上の片手の続きが
        # できた組は左右逆の印を外してもう一度（見直しの後の同じ振りの入り・決めの計算し直しでできる事がある）
        gone = {(a_, U_) for a_, U_, w_ in _SETS.get('undo') or []}
        lr = [(m_[0], m_[1], 'long') for m_ in _SETS['marked'] if m_[2] and (m_[0], m_[1]) not in gone
              and _sets_long_run(gen, m_[0], m_[0] + 2 * m_[1] + SETS_RUN_AFTER, tempo.sec)
              and not _sets_long_run(dv['base_notes'], m_[0], m_[0] + 2 * m_[1] + SETS_RUN_AFTER, tempo.sec)]
        if lr:
            _SETS.setdefault('undo', []).extend(lr)
            uk = {(x_, y_) for x_, y_, w_ in lr}
            for a_, U_, n_, evs_ in _SETS['marked']:
                if (a_, U_) in uk:
                    for e_ in evs_:
                        e_.echo = None
            gen, cost = flow_gen()
            if kimes:
                kime.check(kimes, gen)
            kept_miss = _kept_miss(hits, gen)
            if motif_groups:
                motif_rep, _ = _motif_match(hits, events, gen, motif_groups)
    took = time.time() - t0
    kept_b = {round(h.beat, 4) for h in hits if getattr(h, 'kept', False)}
    gen = [n for n in gen if round(n['beat'], 4) not in kept_b]
    hits = [h for h in hits if not getattr(h, 'kept', False)]
    if plan:   # 作ったままのクリップだけ入れ替える（残したクリップ・消した所はそのまま）
        nlmf.remove_clips(proj, dkey, plan['remove'])
        clips = _cover_clips(proj, gen, end_clip, exclude=plan['exclude'], extra=plan['carry']) + plan['split']
        lane = dv['lane'] if dv else plan['lane']   # 派生は基準の作ったクリップと同じレーン（レーンを足すと全部の難易度の番号がずれる）
        if lane is None:   # 作ったクリップが1つも無い（全部消した等）＝一番上に新しいレーン
            nlmf.put_note_lane(proj, {dkey: clips})
        else:
            nlmf.put_clips(proj, dkey, clips, lane)
    else:
        _put_new_lane(proj, dkey, gen, keep, end_clip)
    if not dv:   # 派生は書き出すフォルダ名・サブタイトルに触らない（基準の作り直しが付けた物のまま）
        # 書き出すフォルダ名もサブタイトルも触らない（前の既定の「意思入れ」「試作5」は空に）。前は -i を足していて、書き出した後に
        # 作り直すと次の書き出しが別のフォルダになり Beat Saber に同じ曲が 2 つ出た（2026-11-09）。取り込みの最初の作り直しも同じ（前は -5・「試作5」）
        _clear_old_subtitle(proj)
    njs_line = _set_njs(proj, dkey, tempo, base=getattr(a, 'njs_base', None), base_formula=getattr(a, 'njs_base_formula', None),
                        dv=dv)   # NJS（★・BPM・難易度から・3D で決めた基準の NJS があれば基準はその値・NLM で決めた値は上書きしない）
    if not dv and njs_line:   # 基準: ほかの難易度（アプリが NJS を書いた物）の見え始める距離も整える（前の版で作った派生はオフセット 0 のまま）
        jd_more = _fix_jd_others(proj, dkey)
        if jd_more:
            njs_line += '\n' + jd_more
    if not dv:   # 基準: 書き出す印がまだ誰も決めていなければ付ける（NLM で外した印は触らない・派生は diffs.ensure と展開が付ける）
        from . import diffs
        if diffs.mark_default(proj, dkey):
            print(T('compose.exportMark', '書き出す印: {diff} に付けた（まだ決めていなかった）', diff=diffs.TEXT[diffs.name_of(dkey)]))
    _save(proj, out)
    final = nlmf.clip_notes(proj, dkey, include_muted=True)   # 残したクリップも入れた、この難易度の譜面
    kept_sp = ([(-1e9, cut)] if cut is not None else []) + (list(plan['blocked']) if plan else [])   # 作り直さなかった所（残したノーツ）
    # 区間だけ・「ここから」: 作り直さなかった所の続けて左右反転・短い往復は前の版の報告から書き写す（次の作り直しが曲の全部の引き継ぎとして読む）
    part = _part_of(only, cut) if not dv else None
    pc = _part_carry(_prev_md(a, out, dv), part, ec_plan, lp_plan, (pg or {}).get('touch') or ()) if part and plan else None
    ec_line = echo.report_line(ec_plan, events, gen, echo_rep)
    if ec_line and pc and pc['rows']:
        ec_line += f'・作り直さなかった所の続き {len(pc["rows"])} は前の版のまま'
    lp_show = dict(lp_plan, spans=pc['spans']) if lp_plan and pc and pc['spans'] is not None else lp_plan
    off = ((proj.get('graph') or {}).get('song') or {}).get('offset') or 0
    # くり返しのセット（--rep-sets の時だけ）。区間だけ・「ここから」・残したクリップのある時は曲の全部の譜面で数える（gen は流れの計算の窓の中だけ）
    sets_line, sets_rows = _sets_report(final if plan else gen, tempo, off) if not dv else (_sets_derive_line(final, dv), [])
    title = '意思入れ（試作5＋人の指示）' if a.intent else '試作5（曲の個性でテーマ）'
    if dv:
        title = f'派生（{proj["difficulties"][dv["bkey"]].get("name", dv["bkey"])} から）・{title}'
    lines = [f'# {title}: {Path(a.input).name} の {proj["difficulties"][dkey].get("name", dkey)}', '',
             f'- 土台: {src.name}（BPM {proj["bpm"]}・無音追加 {round(-off * 1000)} ms）' + (f'。{note}' if note else ''),
             f'- 打点 {len(hits)}（両手同時 {sum(h.hands == 2 for h in hits)}）・種 {a.seed}・計算 {took:.1f} 秒・減点の合計 {cost:.1f}',
             f'- 目盛りへの寄せ: {info}',
             f'- 型の出どころ: {_library_desc(a, lib)}・型 {len(themes)}',
             *filter(None, [amt and amt['line']]),   # 量の目安（無ければ行も足さない）
             *filter(None, [njs_line]),
             (f'- **選んだ区間（拍 {only[0]:g}〜{only[1]:g}）だけ作り直した**。外は結果のファイルの今の譜面のまま（区間をまたぐクリップは境目で分けた）'
              + (f'。流れの計算は区間の前後（拍 {min(s[0] for s in win["spans"]):g}〜{max(s[1] for s in win["spans"]):g}）だけ'
                 '＝前後の残したノーツを決めたノーツのまま入れてつなぐ（減点の合計はその中の分）' if win and win['spans'] else '')
              if only else ''),
             _variant_line(vranges, vrep),
             *filter(None, [_rare_line(vranges, vrep, len(themes), rare_box)]),   # 無ければ行も足さない（前と同じ報告）
             *filter(None, [_dropped_line(a, it, hard_dropped, [(b, t) for s_ in secs for b, t, _ in s_.tags if t in ('★', '静')])]),   # 除いた指示（★の帯・置き方の難しさ）が来た時
             *filter(None, [_unread_line(proj.get('markers'))]),   # 印と読まなかったマーカー（ドラムソロ等・無ければ行も足さない）
             *_form_theme_lines(form_rep, it),   # 同じ振りの形のテーマ（形に指示が無く、回ごとに違わなければ行も足さない）
             *filter(None, [_anchor_line(anc, a), _keep_line(keeps, plan)]),
             *filter(None, [_carry_groups_line(pg, repeat_groups, echo_rep, lp_plan) if anc.get('at') else '']),   # 前の版の組（作業中）
             *filter(None, [_PART_LINE if pc and pc['ok'] else '']),   # 区間だけ・「ここから」の報告が曲の全部の続け・往復を持つ印
             *filter(None, [rhythm.pull_text(vpull) and '- ' + rhythm.pull_text(vpull)]),   # 歌を拍に寄せた（寄せる区間が無ければ行も足さない）
             *filter(None, [groove.report_line(groove_rep)]),   # リズムの型（--no-groove なら行も足さない）
             *filter(None, [trial_line]),   # 試しの切り替え（どれも既定なら行も足さない）
             *filter(None, [drummap.report_line(drum_rep)]),   # ドラムの種類で両手（--drum-map の時だけ・無ければ行も足さない）
             *filter(None, [_drum_moves_line(drum_rep) if not dv else _drum_derive_line(dv)]),   # 入れ替えた組（派生が読む）・派生の入れ替え
             *filter(None, [_derive_repeat_line(dv) if dv else repeat.report_line(repeat_groups)]),   # 同じ音楽の区間（--no-auto-repeat なら行も足さない・派生はそろえた組）
             *filter(None, [ec_line]),   # 続けて左右反転（--no-echo なら行も足さない）
             *filter(None, [sets_line]),   # くり返しのセット（--rep-sets の時だけ）
             *filter(None, [_sets_carry_line() if not dv else '']),   # くり返しのセットの元（次の作り直しが引き継ぐ・_sets_carry）
             *filter(None, [_regroup_line(anc) if not dv else '']),   # 寄せる所の打点の違いを数えない所（次の作り直しも同じ・_prev_sync）
             *filter(None, [handoff.report_line(ho_plan, events, gen)]),   # 左右の受け渡し（--no-handoff なら行も足さない）
             *filter(None, [loops.report_line(lp_show, loops.share(gen) if lp_plan else None)]),   # 短い往復（--no-loops なら行も足さない）
             _home_line(final if (dv or plan) else gen, hb, a, mu, blocks, (home_p or {}).get('mark'), home_p is not None),   # 前の小節の居場所（--no-home でも動きを数える）
             _cont_line(cont_p),   # 型を使い切る
             _ease_line(a),   # 振りにくい置き方を避ける
             _tough_line(a, it, tough),   # 振りにくさの段
             # 作り方の印（次の作り直し・アプリの知らせが読む）。区間だけ・「ここから」で作り方が変わった時は前の版の印のまま（曲の大半は前の作り
             # ＝次の「変えた所だけ」も寄せずに曲の全部を今の作りにする）
             make_mark.line(make_was if (part and make_why) else make_now),
             f'- 出力: {out.name}（' + ('作ったままのクリップだけ入れ替え・NLM で直した所は残した' if plan else
                                                         'この難易度は作った譜面だけ・一番上のレーン') + '）',
             # 曲の終わりを詰めてある（次の作り直しが読む＝tail.parse_line・詰めていなければ行も足さない）。一部だけの作り直しは、まだ打っていない所を引き継ぐ
             *filter(None, [tail.report_line(tl_lim if not part or (part[0] <= (tl_was or 0) + 1e-6 and part[1] >= end - 1e-6) else
                                             min((x for x in (tl_was, tl_lim) if x is not None), default=None), tl_lim is not None)]),
             (f'- 「ここから」（拍 {cut:g}）より前は結果のファイルのまま残した（ノーツ {len(keep["notes"])}・'
              f'ほか {sum(len(v) for k, v in keep.items() if k != "notes")}）。後ろだけ作り直した' if cut is not None else ''), '',
             *(_derive_lines(dv, final, tempo, proj, plan, n_anc, a, lib) if dv else []),
             *(_keep_table(plan, tempo, proj) if plan else []),
             '## 区間ごとのテーマ（右手の形・x y。左手は左右反転）', '',
             '| 区間 | 拍 | 盛り上がり | 打点（1拍） | 山の音 | テーマ（曲数） | 変え方 |', '|---|---|---|---|---|---|---|']
    for si, sec in enumerate(secs):
        th = chosen[sec.name]
        hs = [h for h in hits if h.sec_i == si]
        sb = [i for i, x in enumerate(mu['bars']) if sec.b0 - 1e-6 <= x < sec.b1 - 1e-6] if box0 else []
        nb = sum(1 for i in sb if i in placed)   # メロディの箱の型で置いた小節（ほかの小節がくじのテーマ）
        lines.append(f'| {sec.name}{sec.nth + 1} | {sec.b0:g}〜{sec.b1:g} | 段階 {blocks[si].level} | {len(hs)}（{len(hs) / (sec.b1 - sec.b0):.2f}） | '
                     f'{sum(h.accent for h in hs)} | ' + (f'メロディの箱の型 {nb} / {len(sb)} 小節・ほかは ' if nb else '')
                     + f'右 {_cyc_text(th.a)} ／ 左 {_cyc_text(th.b)}（{th.maps}・{th.src}） | {gd[(si, 0)][2]} |')
    if motif_rep:
        lines += ['', '## 同じ振り（意思入れ・自動）', '', '| グループ | 区間（拍の頭） | 手本どおりのノーツ |', '|---|---|---|']
        for g, (b0s, ok, n) in motif_rep.items():
            lines.append(f'| {g} | {"・".join(f"{b:g}" for b in b0s)} | {ok} / {n} |')
    ec_rows = echo.table(ec_plan, events, gen, tempo, extra=pc['rows'] if pc and ec_plan is not None else ())
    if ec_rows:   # 続けて左右反転の場所（2026-11-08 利用者「どこがくり返しか分からない・拍で教えて」）
        lines += ['', '## 続けて左右反転の場所（docs/方針.md 6.33）', '', *ec_rows]
    if sets_rows:   # くり返しのセットの場所（--rep-sets）
        lines += ['', SETS_HEAD, '', *sets_rows]
    if motif_cut or motif_add or (plan and kept_miss) or (dv and dv['soft']):
        lines += ['', '## 振りの順を合わせた所（同じ振り・残したクリップの入り）', '']
        if dv and dv['soft']:
            lines.append(f'- 入りの直前の両手を片手にした: 拍 {"・".join(f"{b:g}" for b in sorted(dv["soft"]))}')
        if motif_cut:
            lines.append(f'- 直前の打点を抜いた: 拍 {"・".join(f"{b:g}" for b in sorted(motif_cut))}')
        if motif_add:
            lines.append(f'- 入りの前に打点を足した: 拍 {"・".join(f"{b:g}" for b in sorted(motif_add))}')
        if plan and kept_miss:
            lines.append(f'- 残したノーツのうち {kept_miss} 個は、前後の振りの向きと合わせられなかった（つなぎ目で振りが続く）')
    if vrep and any(r[7] for r in vrep):
        lines += ['', '## ごく珍しい型まで広げた区間' if all(r[7] is True for r in vrep if r[7]) else '## 型の幅を変えた区間', '',
                  *_rare_lines(vrep, bgd, mu['bars'], themes, rare_box)]
    if dv and not lot:   # 前の選び方の派生: 決めを入れないので表も書かない（くじの派生は自分の報告＝<結果>.<派生>.report.md に書く）
        pass
    elif lib.get('once'):
        lines += ['', kime.REPORT_HEAD, '', *_kime_lines(kimes, secs, tempo, proj, getattr(a, 'no_kime', False), k_want, k_avoid, k_carry)]
        if prev_k is not None and not getattr(a, 'no_kime', False):   # 残したノーツの中の決め（区間だけ作り直した時は無くても節を書く＝次の作り直しが外の決めを知る）
            rows = _kept_kimes(prev_k, kimes, kept_sp, final)
            if rows or only or cut is not None:
                lines += ['', kime.CARRY_HEAD, '', f'- {len(rows)}（作り直さなかった所＝前の版のまま・{prev_src} から）', '',
                          *(_kime_head() + [_kime_row(r) for r in rows] if rows else [])]
    elif k_want or k_avoid:
        lines += ['', '## 決め（珍しい型）', '', '- 区間の指示「決め」（と珍しい型までの区間の決め）は効かない: 型の書き出しに1回だけの並びが無い']
    if a.intent and dv:
        lines += ['', f'## 意思入れ（{Path(a.intent).name}）', '', '- 基準と同じ表で選んだ自動の打点から、同じ振りの区間の印・置き方の指示・'
                  '速さの上限・型の変わり方を基準の打点に写した（打点の数の指示は基準の譜面に入っている）']
        if singles:
            lines.append(SINGLE_HEAD + f'{len(singles)}（' + '・'.join(f'拍 {b:g}' for b in singles[:40]) + ('・…' if len(singles) > 40 else '') + '）')
    elif a.intent:
        sec_t = lambda b: tempo.sec(b) + (((proj.get('graph') or {}).get('song') or {}).get('offset') or 0)
        lines += ['', f'## 意思入れ（{Path(a.intent).name}）', '', (f'- 選んだ区間の中の打点 {len(hits)}（自動で選んだ打点・意思入れは曲全体で数えて区間の中だけ使った）' if only else
                   f'- 自動で選んだ打点 {n_auto} → 意思入れの後 {len(hits)}'), '',
                  '| 区間（元の音源の秒） | 拍 | 打点（前→後） | したこと |', '|---|---|---|---|']
        for r, n0, n1, did in irep:
            span = f'{sec_t(r["b0"]):.1f}〜{sec_t(r["b1"]):.1f}' if r['b1'] > r['b0'] else '—'
            cnt = f'{n0} → {n1}' if n0 is not None else ''
            lines.append(f'| {span} | {r["b0"]:g}〜{r["b1"]:g} | {cnt} | {"・".join(did)} |')
        # 量 + を付けたのに増やせなかった区間（アプリが読む・intent.parse_short・区間だけ・「ここから」も曲の全部の指示の分）・振りの速さの上限を守れなかった所
        amt_rows = intent.short_entries(final if (dv or plan) else gen, _prev_md(a, out, None), prev_notes)
        lines += ['', intent.SHORT_LINE + json.dumps(amt_rows, ensure_ascii=False, separators=(',', ':'))]
        lines += ['- 量 + の区間（できた譜面のノーツ・指示を付ける前 → 後）: ' + '・'.join(
            f'拍 {x["b0"]:g}〜{x["b1"]:g} 量 +{x["amount"]} {x["before"]} → {x["after"]}' + ('' if x['ok'] else '（増やせなかった・' + {
                'exhausted': f'{intent.short_who(x["kinds"])}を拾い切った', 'weak': f'{intent.short_who(x["kinds"])}が小さくて拾えない',
                'doubles': f'打点は {x["hits_before"]} → {x["hits_after"]} に増えたが、打点が詰まって両手同時が {x["dbl_before"]} → {x["dbl_after"]} に減った',
                'other': 'ほかの決まりで打点も増えなかった'}[x['why']] + '）') for x in amt_rows)] if amt_rows else []
        lines += _speed_lines(final if (dv or plan) else gen, tempo, it)
        if singles:
            lines.append(SINGLE_HEAD + f'{len(singles)}（' + '・'.join(f'拍 {b:g}' for b in singles[:40]) + ('・…' if len(singles) > 40 else '') + '）')
    lines += _ease_lines(final if (dv or plan) else gen, a)
    lines += ['', '## 曲の個性（style.py）', '', '- ' + style.describe(feats, tilt),
              f'- テーマ（性格ごとに {PALETTE} 個・小節ごとに回す' + (f'・メロディの箱の型で置いた小節 {len(placed)} / {len(mu["bars"])} はこの外'
                                                                 if box0 and placed else '') + '）: '
              + ' ／ '.join(f'{c} ' + '・'.join(f'{_cyc_text(t.a)}（{t.maps}）' for t in pal[c]) for c in order)]
    if lot:   # くじ（試し・automap/lottery.py）
        lines += lottery.report(lot, blocks, mu, second, kimes, sec=tempo.sec)
    elif os.environ.get('AUTOMAP_RARITY_REPORT') == '1':   # 比べ用: 今の選び方でも同じ内訳を出す（ふだんの報告は変えない）
        from . import library_db, lottery
        rar = lottery.rarity_index(lib)
        flog = [{'char': c, 'slot': i, 'wild': False, 'rarity': library_db.RARITY[rar[t.key()]] if t.key() in rar else '?',
                 'a': [list(s) for s in t.a], 'b': [list(s) for s in t.b]} for c in order for i, t in enumerate(pal[c])]
        lines += lottery.report({'log': flog, 'src': '（今の選び方）', 'level': len(library_db.RARITY) - 1, 'wild': 0.0},
                                blocks, mu, second, kimes)
    if mel_rep is not None:   # 手本の箱（--melody-box・表が使えない時は作り直しを止める＝警告の行は無い）
        from . import melody as mel_m
        lines += mel_m.report_lines(mel_rep, a.melody_box, sec=tempo.sec)
        if box0 and placed:   # 置いた振りが箱の型どおりの割合（作る側は読まない・2026-11-28）
            fl = mel_m.follow_line({i: box0[i][0][1] for i in placed if i in box0}, final if (dv or plan) else gen, mu['bars'])
            if fl:
                lines.append(fl)
    lines += ['', '## 曲の流れの表（まとまり・くり返しの記号・盛り上がりの段階 0〜3）', '', form.table(blocks, bpm, lead)]
    notes_h = [(b, t) for s_ in secs for b, t, _ in s_.tags if namewords.is_comment(t)]   # 「※」か「//」で始まる名前
    if notes_h:
        lines += ['', '## 人のコメント（※のマーカー）', ''] + [f'- 拍 {b:g}: {t}' for b, t in sorted(notes_h)]
    if dv:
        from . import diffs
        lines += ['', stats.table([(f'基準 {diffs.TEXT[dv["base"]]}', stats.summarize(dv['base_notes'], tempo)),
                                   (f'派生 {diffs.TEXT[dv["target"]]}', stats.summarize(final, tempo))]), '']
    else:
        lines += ['', stats.table([('この難易度の譜面' if plan else '作った譜面', stats.summarize(final if plan else gen, tempo))]), '']
    if bars_rows is not None:   # 基準: 小節の型の表（--melody-box の時だけ・展開の派生が受け継ぐ・derive.parse_bars）
        from . import derive
        if part:   # 区間だけ・「ここから」: 作り直さなかった小節（区間の外に収まる小節）は前の版の表の行のまま（その小節の譜面を作った型）
            ptab = derive.parse_bars(_prev_md(a, out, None))
            if ptab:
                bs_ = mu['bars']
                b1_ = lambda i: bs_[i + 1] if i + 1 < len(bs_) else bs_[i] + 4.0
                bars_rows = derive.merge_rows(bars_rows, ptab['rows'], lambda i: b1_(i) <= part[0] + 1e-6 or bs_[i] >= part[1] - 1e-6)
        lines += derive.bars_line(bars_rows, chosen, _tough_level(a) if BOX_TOUGH else None)
    rep = '\n'.join(lines)
    if dv:   # 派生の報告は <結果>.<派生の難易度>.report.md（基準の報告は決めの引き継ぎ・アプリの決めの印が読むので上書きしない）
        diffs.report_path(out, dv['target']).write_text(rep, encoding='utf-8')
    else:
        out.with_suffix('.report.md').write_text(rep, encoding='utf-8')
    print(rep)   # 報告（.report.md と同じ字・訳さない＝コードが読み戻す）
    print(T('compose.saved', '保存: {file}', file=out))


def _span(b0, b1):
    return '曲の全部' if b0 is None else f'拍 {b0:g}〜{b1:g} '


def _drop_hard(a):
    """--library の置き方の難しさ（hard・2026-11-26 に除いた＝振りにくさの段に置き換え）を外す → 外した値（無ければ None）"""
    from . import library_use
    spec = getattr(a, 'library', None)
    if not spec:
        return None
    try:
        f = library_use.filters_of(spec)
    except (OSError, ValueError):
        return None
    if not isinstance(f, dict) or 'hard' not in f:
        return None
    a.library = json.dumps({k: v for k, v in f.items() if k != 'hard'}, ensure_ascii=False)
    return f['hard'] or None


UNREAD_HEAD = '- 印と読まなかったマーカー'   # 報告の行の頭（人が読む案内だけ・次の作り直しもアプリも読まない）


def _unread_line(markers):
    """言葉の印（ドラム・歌・静）を含むのに、別の言葉の一部なので印と読まなかったマーカーの 1 行（namewords.unread_marks・無ければ ''）"""
    rs = namewords.unread_marks(markers)
    if not rs:
        return ''
    return (f'{UNREAD_HEAD}（ドラム・歌・静が別の言葉の一部）: ' + '・'.join(f'拍 {b:g}「{n}」' for b, n, _ in rs)
            + '。印にする時は名前をその言葉だけにするか、空白・記号で区切る（例「サビ ドラム」「サビ（ドラム）」）')


def _dropped_line(a, it, hard, marks=()):
    """報告の「除いた指示」の行（★の帯・置き方の難しさ＝2026-11-26 に振りにくさの段に置き換えた・型の幅（区間・形の設定・--rare）＝
    2026-11-28・docs/除いた物.md。来た時だけ）"""
    from . import library_setting
    parts = []
    rs = (it or {}).get('ranges') or []
    sp = lambda xs: '・'.join(f'拍 {r["b0"]:g}〜{r["b1"]:g}' for r in xs)
    bands = [r for r in rs if 'band' in (r.get('set') or {})]
    if bands:
        parts.append('区間の★の帯（' + sp(bands) + '）')
    if hard:
        parts.append(f'ライブラリの設定の置き方の難しさ（{hard}まで）')
    for k, name in (('rare', '型の幅'), ('variety', '型の変わり方'), ('height', '腕の高さ +1')):
        xs = [r for r in rs if k in library_setting.set_dropped(r.get('set'))]
        if xs:
            parts.append(f'区間の{name}（' + sp(xs) + '）')
    if getattr(a, 'rare', False):
        parts.append('--rare（珍しい型まで広げて作る）')
    if marks:
        parts.append('マーカーの★・静（' + '・'.join(f'拍 {b:g} {t}' for b, t in marks) + '）')
    if not parts:
        return ''
    return '- 除いた指示（振りにくさの段・作り方の見直しで外した）: ' + '・'.join(parts) + ' は効かない（型は曲の設定の範囲から選んだ）'


def _variant_line(vranges, vrep):
    """報告の「- 別の案: 拍 a〜b は案 k（ずらし n・種 s）」の行（無ければ空）。珍しい型までは _rare_line"""
    rs = [r for r in vrep or [] if r[2]]
    if not rs:
        return ''
    return '- 別の案: ' + '・'.join(f'{_span(r[0], r[1])}は案 {r[2]}（ずらし {r[3]}・種 {r[4]}' + ('・--variant' if '--variant' in r[5] else '')
                                    + (('・珍しい型まで' if r[7] is True else '・' + intent.rare_text(r[7])) if len(r) > 7 and r[7] else '')
                                    + ('・重なる小節が無い' if not r[6] else '')
                                    + (f'・メロディの箱から引き直した小節 {r[9]}' if len(r) > 9 and r[9] else '') + '）'
                                    for r in rs)


def _rare_line(vranges, vrep, n_base, box):
    """報告の「- 珍しい型まで: …」の行（無ければ空）"""
    if not any(_rare(v) for v in vranges):
        return ''
    hm, pm = box.get('min', (None, None))
    n_rare = len(box.get('themes') or [])
    rs = [r for r in vrep or [] if r[7]]
    head = (('- 珍しい型まで: ' if all(r[7] is True for r in rs) else '- 型の幅: ') + '・'.join(f'{_span(r[0], r[1]).strip()}（小節 {r[6]}' + (f'・案 {r[2]}' if r[2] else '')
                                         + ('' if r[7] is True else '・' + intent.rare_text(r[7]) + '＝盛り上がりで段を下げずにその段までの型から')
                                         + ('・--rare' if '--rare' in r[5] else '') + '）' for r in rs))
    return (head + f' のテーマを、広げた型の束（型 {n_rare}・曲の束は {n_base}。テーマに使うのは片手の型 {hm} 曲以上・両手の組 {pm} 曲以上'
            + ('・頻度を珍しいまでで書き出し直した' if box.get('again') else '') + '）から選び直した'
            + ('（曲の束と同じ＝曲の設定がもう珍しいまで）' if n_rare == n_base else ''))


def _rare_lines(vrep, bgd, bars, themes, box):
    """報告の「珍しい型まで広げた区間」の節: 区間ごとに、小節のテーマに使った型（右手の形・曲の数）と、曲の束に無い型（広げた分）の数"""
    base = {t.key() for t in themes}
    cands = [t for p in box.get('pals') or [] for ts in p.values() for t in ts]
    out = ['| 区間 | 小節 | 使った型（右手の形・x y／曲の数） | 曲の束に無い型（広げた分） |', '|---|---|---|---|']
    for r in vrep:
        if not r[7]:
            continue
        only = None if r[0] is None else (r[0], r[1])
        used = []
        for i in sorted(bgd):
            if i < len(bars) and _bar_in(bars, i, only):
                t = _theme_of(bgd[i], cands)
                if t is not None and t not in used:
                    used.append(t)
        new = sum(1 for t in used if t.key() not in base)
        out.append(f'| {_span(r[0], r[1]).strip()}' + ('' if r[7] is True else f'（{intent.rare_text(r[7])}）')
                   + f' | {r[6]} | ' + '・'.join(f'{_cyc_text(t.a)}／{t.maps}' for t in used)
                   + f' | {new} / {len(used)} |')
    return out


def _kime_head():
    return ['| 拍 | 時刻（元の音源の秒） | 区間 | 場所 | 手 | 型（その手の形・x y） | 曲の数（頻度・難しさ） | 置けた |',
            '|---|---|---|---|---|---|---|---|']


def _kime_row(r):
    """決めの表の1行（r＝kime.parse_row と同じ形の dict。読むのは kime.parse_row・app/check.py）"""
    t = f'{r["t"]:.1f}' if r.get('t') is not None else ''
    pl = f'{r["place"]}（拍 {r["place_beat"]:g}）' if r.get('place_beat') is not None else (r.get('place') or '')
    seq = r.get('seq_text') or _cyc_text(r['seq'])
    return (f'| {r["b0"]:g}〜{r["b1"]:g} | {t} | {r.get("sec") or ""} | {pl} | {"右" if r["hand"] == flow.RIGHT else "左"} | {seq} | '
            f'{r.get("maps")}（{r.get("freq")}・{r.get("hard")}） | {r.get("placed")} / {r.get("total") if r.get("total") is not None else len(r["seq"])} |')


def _kept_kimes(prev, kimes, spans, notes):
    """前の版の決め（kime.prev_kimes）のうち、作り直さなかった所（spans＝「ここから」の前・選んだ区間の外・残したクリップ・そのまま残す）に
    あって譜面 notes にまだある物（今の決めと同じ物は除く）→ 表の行の dict"""
    if not prev:
        return []
    inn = lambda b: any(x - 1e-9 <= b < y - 1e-9 for x, y in spans)
    have = {(k.hand, round(k.beats[0], 3), round(k.beats[-1], 3)) for k in kimes}
    return [r for r in prev if inn(r['b0']) and inn(r['b1']) and (r['hand'], round(r['b0'], 3), round(r['b1'], 3)) not in have
            and kime.present(r, notes)]


def _prev_kimes(a, out):
    """前の版の決め（kime.prev_kimes・None＝分からない）と読んだ報告の名前。今の結果のファイルの報告（書き換える前）、無ければ
    --prev-intent の隣の報告（アプリの履歴の版 <曲>.<版>.intent.json の隣の <曲>.<版>.report.md。別の案は結果のファイルの写しに
    作るので、隣に報告が無い）"""
    paths = [out.with_suffix('.report.md')]
    pi = getattr(a, 'prev_intent', None)
    if pi and Path(pi).name.endswith('.intent.json'):
        paths.append(Path(pi).with_name(Path(pi).name[:-len('.intent.json')] + '.report.md'))
    for p in paths:
        try:
            md = p.read_text(encoding='utf-8')
        except OSError:
            continue
        return kime.prev_kimes(md), p.name
    return None, None


def _carry_line(carry, kimes):
    """報告の「前の版の決めを引き継いだ」の行（前の譜面に寄せて前の版の決めが分かった時だけ）"""
    if not carry:
        return []
    n_c = sum(1 for k in kimes if getattr(k, 'carried', False))
    re_ = sum(1 for _, why in carry['drop'] if why == '指示が変わった所')
    other = [(r, why) for r, why in carry['drop'] if why != '指示が変わった所']
    return [f'- 前の版の決めを引き継いだ {n_c}（指示を変えていない所・{carry["src"]} から）・変わった所で選び直した {re_}・新しく選んだ {len(kimes) - n_c}'
            + ('。引き継がなかった前の決め: ' + '・'.join(f'拍 {r["b0"]:g}〜{r["b1"]:g}（{why}）' for r, why in other) if other else '')]


def _kime_lines(kimes, secs, tempo, proj, off_flag=False, want=(), avoid=(), carry=None):
    """報告の「決め（珍しい型）」の節の中身（kime.py）。want・avoid＝区間の指示の決め（入れる・入れない）。carry＝前の版から引き継いだ
    様子（cmd_compose の k_carry）"""
    if off_flag:
        return ['- 切った（--no-kime）']
    ask = []
    if want:
        got = lambda b0, b1: sum(1 for k in kimes if b0 - 1e-6 <= k.beats[0] and k.beats[-1] <= b1 + 1e-6)
        ask.append('入れる ' + '・'.join(f'拍 {b0:g}〜{b1:g}（' + (f'入った {got(b0, b1)}' if got(b0, b1) else '入る所が無かった') + '）'
                                        for b0, b1 in want))
    if avoid:
        ask.append('入れない ' + '・'.join(f'拍 {b0:g}〜{b1:g}' for b0, b1 in avoid))
    ask = ['- 区間の指示: ' + '／'.join(ask)] if ask else []
    if not kimes:
        return ask + ['- 入れる所が無かった（手と振りの向き・打点の間が合う所と型が無い）'] + _carry_line(carry, kimes)
    off = ((proj.get('graph') or {}).get('song') or {}).get('offset') or 0
    ok = sum(k.placed or 0 for k in kimes)
    tot = sum(len(k.seq) for k in kimes)
    out = ask + [f'- 決め {len(kimes)}・決めたとおりに置けたノーツ {ok} / {tot}（型は 1回だけの並び＝片手の 4 振り・曲の数は絞り込みの中で出た曲）',
                 *_carry_line(carry, kimes), '', *_kime_head()]
    for k in kimes:
        sec = secs[k.sec_i] if 0 <= k.sec_i < len(secs) else None
        it = k.item
        out.append(_kime_row({'b0': k.beats[0], 'b1': k.beats[-1], 't': tempo.sec(k.beats[0]) + off, 'sec': f'{sec.name}{sec.nth + 1}' if sec else '',
                              'place': k.place.kind, 'place_beat': k.place.beat, 'hand': k.hand, 'seq': k.seq, 'maps': it.get('maps'),
                              'freq': it.get('freq'), 'hard': (it.get('hard') or {}).get('class', ''), 'placed': k.placed, 'total': len(k.seq)}))
    return out


def _keep_table(plan, tempo, proj):
    """報告の「NLM で直した所（残したクリップ）」の節"""
    off = ((proj.get('graph') or {}).get('song') or {}).get('offset') or 0
    sec_t = lambda b: tempo.sec(b) + off
    rows = []
    n_out = sum(1 for _, why in plan['kept'] if why == 'outside')
    for s, why in sorted(plan['kept'], key=lambda t: (t[0].get('beat') or 0)):
        if why == 'outside':
            continue
        b0, L = s.get('beat') or 0, s.get('len') or 0
        n = sum(1 for t in (s.get('content') or {}).get('notes') or [] if isinstance(t, list) and t[0] is not None and 0 <= t[0] < L)
        rows.append(f'| {sec_t(b0):.1f}〜{sec_t(b0 + L):.1f} | {b0:g}〜{b0 + L:g} | {s.get("label") or ""} | {s.get("track") or 0} | {KEEP_REASON[why]} | {n} |')
    for h0, h1 in plan['holes']:
        rows.append(f'| {sec_t(h0):.1f}〜{sec_t(h1):.1f} | {h0:g}〜{h1:g} | — | {plan["lane"]} | 消した所（空のまま） | 0 |')
    head = ['## NLM で直した所（残したクリップ）', '']
    if n_out:
        head += [f'- 選んだ区間の外の作ったクリップ {n_out} はそのまま（区間をまたいで分けたクリップ {len(plan.get("split") or [])}）', '']
    if not rows:
        return head + ['- NLM で直して残したクリップは無い', '']
    return head + [f'- 作り直したクリップ {len(plan["remove"])}・残したクリップ {len(plan["kept"]) - n_out}・消した所 {len(plan["holes"])}', '',
                   '| 時刻（元の音源の秒） | 拍 | 名前 | レーン | 理由 | ノーツ |', '|---|---|---|---|---|---|'] + rows + ['']


def main(argv=None):
    from . import i18n
    if not os.environ.get(i18n.ENV):   # 言語（作った名前の字＝namewords）: アプリが起こした時は AUTOMAP_LANG（今の画面の言語）・無ければ
        os.environ[i18n.ENV] = i18n.cli_lang()   # 設定で選んだ言語・自動なら日本語（docs/開発メモ/多言語.md）
    p = argparse.ArgumentParser(prog='python -m automap')
    sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('compose', help='分けた音とテーマから譜面を作る（試作5＋意思入れ・--form --style を付ける）')
    c.add_argument('input')
    c.add_argument('--stems', required=True, help='分けた音のフォルダ（tools/separate.py の出力）')
    c.add_argument('--diff', default='ExpertPlus')
    c.add_argument('--seed', type=int, default=1)
    c.add_argument('--beam', type=int, default=64)
    c.add_argument('--library', help='型の出どころ＝BeatLeader のランク譜面の型のデータベースの絞り込み（JSON の文字列かファイル・'
                                     'automap/library_use.py）。無ければ新しい曲の既定（library_use.DEFAULT）')
    c.add_argument('--form', action='store_true', help='曲の流れの表（form.py）で決める＝試作4。必ず --style と一緒に（無い道は除いた）')
    c.add_argument('--style', action='store_true', help='テーマを曲の個性で選ぶ＝試作5（style.py）。必ず --form と一緒に')
    c.add_argument('--intent', help='意思入れの表（<曲>.intent.json・intent.py）を効かせる')
    c.add_argument('--only', help='選んだ区間だけ作り直す「拍の始まり,拍の終わり」（外は結果のファイルの今の譜面のまま・結果のファイルがある時だけ）')
    c.add_argument('--vocal-pull', action=argparse.BooleanOptionalAction, default=True,
                   help='歌を拍に寄せる（自動）: 歌の立ち上がりが目盛りからばらつく区間で、迷った歌の打点をキック・スネアの鳴る目盛りへ'
                        '（rhythm.vocal_pull・--no-vocal-pull で切る・区間の指示「歌を拍に寄せる」は切っても効く）')
    c.add_argument('--groove', action=argparse.BooleanOptionalAction, default=True,
                   help='リズムの型（automap/groove.py）: 同じ音楽の小節は同じリズム・似たリズムは 1 つの型へ（--no-groove で切る）')
    c.add_argument('--auto-repeat', action=argparse.BooleanOptionalAction, default=True,
                   help='同じ音楽の区間は譜面ごとくり返す（automap/repeat.py・2 回目・4 回目は左右反転）・--no-auto-repeat で切る')
    c.add_argument('--echo', action=argparse.BooleanOptionalAction, default=True,
                   help='続けて左右反転（automap/echo.py）: 曲の流れでセットを決め、次のセットを手を入れ替えた左右反転に（--no-echo で切る）')
    c.add_argument('--drum-map', action='store_true',
                   help='ドラムの種類で両手にする所を決める（automap/drummap.py・アプリの作り直しは必ず付ける＝新しい作り・2026-11-28）: 曲ごとに両手の種類'
                        '（キックかスネア）を決め、区間ごとに両手の数を保ってその種類の鳴っている所を両手に（派生は両手を残す・足す順に上乗せ）')
    c.add_argument('--dbl-scale', action=argparse.BooleanOptionalAction, default=True,
                   help='量の目安で打点を増やした倍率に両手の数も合わせる（automap/amount.py の add_doubles・2026-11-28 利用者が採用・'
                        '--no-dbl-scale で前の作り＝両手の数は今のまま）。量の目安が無い曲・量を減らす時は今のまま')
    c.add_argument('--erun-min-sec', type=float, default=0.0,
                   help='続けて左右反転の「前のセットを片手に」を、片手の打点の間がこの秒より短い所では使わない（試し・echo.ERUN_MIN_SEC・0＝今のまま）')
    c.add_argument('--echo-min-sec', type=float, default=0.0,
                   help='続けて左右反転の印も、前後のセットの片手の打点の間がこの秒より短い所には付けない（試し・echo.ECHO_MIN_SEC・0＝今のまま）')
    c.add_argument('--box-follow', type=float, default=0.0,
                   help='手本の箱の型どおりに置かせる（試し・0＝切）: 箱の型に tf_ease を掛けず、流れの計算のテーマに沿う重み（マス・向き）をこの倍に')
    c.add_argument('--box-follow-echo', action='store_true',
                   help='--box-follow の時、続けて左右反転の重み（w_echo 等）も同じ倍に（試し・既定は切＝テーマの重みだけ上げる）')
    c.add_argument('--ease-inner', choices=sorted(EASE_INNER_CHOICES), default='out31',
                   help='軽くする（theme.tf_ease）の 2 列目の上の段の振り上げの下げ先（試し・out31＝外の列の中段の ↗＝今のまま・up31＝外の列の中段の ↑・keep＝下げない）')
    c.add_argument('--rep-sets', action='store_true',
                   help='くり返しのセット（automap/rep_detect.py・nest.py・アプリの作り直しは必ず付ける＝新しい作り・2026-11-30）: 音楽から見つけた'
                        'すぐ後ろのくり返しを頭から 2 つずつのセット（元・左右逆）に組み、セットの 2 つ目を手を入れ替えた左右逆に（続けて左右反転の印の'
                        '代わり・同じ音楽の区間はどの組も 2 回目を左右反転）。CLI は引数がある時だけ（無ければ前と 1 ビットも同じ）')
    c.add_argument('--rep-sets-anchor', action='store_true',
                   help='比べ用（アプリは設定の rep_sets_anchor に手で書いた時だけ）: 前の作りの譜面に「変えた所だけ」をかける時も作り方の印の違いで'
                        '寄せをやめず、くり返しの所だけ自由に作る（組はまっさらに作る）＝試しの作り方（2026-11-29〜30）と同じ答え')
    c.add_argument('--loops', action=argparse.BooleanOptionalAction, default=True,
                   help='短い往復（automap/loops.py）: 曲の一部を同じ手の 2 つ前と同じ置き方の往復に（--no-loops で切る）')
    c.add_argument('--handoff', action=argparse.BooleanOptionalAction, default=True,
                   help='左右の受け渡し（automap/handoff.py）: 片手の打点が同じ間合いで続く所を手が 2 振りずつ交代する形に（一部は左右反転）・--no-handoff で切る')
    c.add_argument('--tough', type=int, default=0,
                   help='振りにくさの段（−2〜+3・既定 0＝振りにくい置き方を避ける既定の組・flow.TOUGH）。曲の全部の打点の段。区間の指示 set.tough は'
                        'この段からの差。--no-ease の時は使わない（前の作り）')
    c.add_argument('--ease', action=argparse.BooleanOptionalAction, default=True,
                   help='振りにくい置き方を避ける既定（EASE_TOP_DOWN・EASE_TOP_AGAIN・EASE_HABIT_K）: 上の段の振り下ろし・上の段が同じ手で'
                        '続くのを避け、曲ごとのマスの癖を強く散らす（--no-ease で前の作り）')
    c.add_argument('--theme-cont', action=argparse.BooleanOptionalAction, default=True,
                   help='型を使い切る（flow.Style.cont_bars・CONT_BARS）: 小節ごとのテーマが替わっても、手の型の 1 周の途中なら次の小節'
                        '（2 小節先まで・同じまとまりの中）でも前のテーマの型で続ける（--no-theme-cont で切る）')
    c.add_argument('--home', action=argparse.BooleanOptionalAction, default=True,
                   help='前の小節の居場所（flow.Style.w_home・重み HOME_W）: 同じまとまりの中の隣の小節は、同じ手の居場所（マスの重心）を'
                        '前の小節に弱く寄せる（--no-home で切る）')
    c.add_argument('--variant', type=int, default=0, help='試作5: 別の案「案 K」。--only の区間（無ければ曲の全部）と重なる小節の'
                                                         'テーマを、案 K の決まり（intent.variant_spec: ずらし 1+(K-1)%%5・種 1+(K-1)//5）で選ぶ。'
                                                         '意思入れの表の「案」より後に効く（0＝無し）')
    c.add_argument('--rare', action='store_true', help='除いた（2026-11-28・前は珍しい型まで広げて作る＝来ても効かない・報告の「除いた指示」の行）')
    c.add_argument('--no-kime', action='store_true', help='珍しい型の「決め」を入れない（kime.py）')
    c.add_argument('--pick', choices=['fit', 'lottery'], default='fit',
                   help='型の選び方（試し・2026-11-16）: fit＝今の選び方（合い方の点）・lottery＝元の音源の中身を種にしたくじ（automap/lottery.py）')
    c.add_argument('--rarity', choices=['定番', 'よくある', 'やや珍しい', '珍しい', 'ごく珍しい'], default=None,   # library_db.RARITY
                   help='--pick lottery: 使ってよい珍しさの段（一番盛り上がる所の上限・無ければ一番深い「ごく珍しい」）')
    c.add_argument('--wild', type=float, default=None, help='--pick lottery: 外れ（曲に合うかを見ない型）の割合（無ければ lottery.WILD）')
    c.add_argument('--rarity-lift', type=int, default=0,
                   help='--pick lottery: 盛り上がりで決まる珍しさの段のずらし（lottery.depth・アプリは振りにくさの段から＝library_setting.TOUGH_TYPES・'
                        '−＝どの所も定番寄り・＋＝静かな所まで珍しい型・0＝前と同じ）')
    c.add_argument('--melody-box', default=None,
                   help='手本の箱（automap/melody.py・アプリの作り直しは必ず付ける＝新しい作り・2026-11-28）: 手本の全部の所の表'
                        '（tools/library_build/melody_full.py が作る SQLite・アプリは melody.box_path）。小節のテーマを、メロディ・その他の楽器・'
                        'ドラムの運びの近い手本の場所の置き方の箱から種のくじで選ぶ。表が無い・版が合わなければ止まる（melody.box_problem）')
    c.add_argument('--fresh', action='store_true', help='結果のファイルが NLM で直されていても、入力を土台にする（控えは取る）')
    c.add_argument('--prev-intent', help='前の作り直しの時の意思入れの表（--intent と同じ形）。今の表と比べて指示が変わった所だけ自由に作り、'
                                         'ほかは前の譜面（結果のファイルの作ったノーツ）に弱く寄せる（アプリが履歴の版から渡す）')
    c.add_argument('--no-anchor', nargs='?', const='--no-anchor', help='前の譜面に寄せない（値＝報告に出す理由）')
    c.add_argument('--anchor-w', type=float, default=None, help='前の譜面に寄せる重み（既定は決めの外を留める重み kime.ANCHOR_W と同じ）・'
                                                                '派生では基準の置き方に寄せる重み（既定 derive.ANCHOR_W）')
    c.add_argument('--derive-from', help='派生（難易度の展開・automap/derive.py）: この基準の難易度（例 ExpertPlus）の今の譜面から、--diff の'
                                         '難易度を作る（下は打点を間引く・上は足す・置き方は基準に寄せて流れの計算をし直す）。基準・ほかの難易度は'
                                         '変えない。派生の難易度が無ければ足す。報告は <結果>.<派生の難易度>.report.md')
    c.add_argument('--ratio', type=float, help='派生の量＝基準の1秒のノーツに対する割合（既定は1段ごとに ±10%%・diffs.ratio）')
    c.add_argument('--derive-with', help='派生: 同じ展開で一緒に作るほかの派生「難易度=割合」をコンマで（アプリが並べて作る時）。'
                                         '入れ子の相手がこの中なら、できた譜面を待たずに同じ決まりで間引いた打点で見込む')
    c.add_argument('--base-report', help='派生: 基準の作り直しの報告（<結果>.report.md）。「同じ音楽の区間」の組を派生でもそろえる'
                                         '（無ければ結果のファイルの隣の報告・それも無ければこの作り直しで選び直した組）')
    c.add_argument('--nps-target', type=float, help='量の目安＝1秒のノーツの数（automap/amount.py）。自動の打点（意思入れの前）を小節ごとに'
                                                     '同じ倍率で足す・減らして合わせる。量のライン・区間の量 ±はこの量に対する割合。無い＝今のまま')
    c.add_argument('--nps-from', help='量の目安の出どころ（報告に出す説明。例「★6〜8 の人の譜面の中央値」）')
    c.add_argument('--allow-side', action='store_true', help='切りやすさの決まり（比べ・テスト用・アプリは渡さない）: 横の振りを曲全体で入れる'
                                                             '（既定は入れない＝型の横は同じ振りの側の隣の斜めに・振りにくさ +3 の所は少し入る。区間の指示「横の振り」が勝つ）')
    c.add_argument('--allow-skew', action='store_true', help='切りやすさの決まり（比べ・テスト用・アプリは渡さない）: 両手同時の 2 本の向きが'
                                                             '45°・135° ずれる組を曲全体で許す（既定は避ける・振りにくさ +2 から少し許す。区間の指示「両手の向き」が勝つ）')
    c.add_argument('--njs-base', type=float, help='3D で決めた基準の NJS（作業ファイルの njs.base・automap/njs.py）: 基準はこの値そのまま・'
                                                  '派生（--derive-from）はこの値＋（派生の式の値 − 基準の式の値）。無い＝式のまま')
    c.add_argument('--njs-base-formula', type=float, help='派生と --njs-base: 基準の式の値（アプリの展開が 1 回だけ測って渡す・無ければ基準の★を測る）')
    c.add_argument('--out')
    c.set_defaults(func=cmd_compose)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    a = p.parse_args(argv)
    a.func(a)


if __name__ == '__main__':
    main()
