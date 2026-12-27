# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""手本の譜面の全部の所の表（メロディの箱の元・試し・2026-11-27 利用者「型として取り込んでいない所も手本に」・automap/melody.py の kind 'full'）。

使い方: python -I tools/library_build/melody_full.py --manifest <一覧> [--manifest <一覧>…] --out <melody_full.sqlite> [--db <library.sqlite>] [--playlist 名前]
- 一覧・音源と拍の合わせ方・難易度の選び方は tools/library_build/melody_places.py と同じ（一覧の diff があればその難易度・無ければ Expert／Expert+ のランク）。
- 型のデータベース（読むだけ）の全部の振り（swings）から、打点ごとに「そこから続く打点 4 つのリズムと歌の高さ（melody.box_sigs）」と
  「そこから続く両手それぞれの 4 振りの置き方（右手の形・左手は左右反転）」を 1 行に。型のデータベースの型（2 曲以上でくり返された動き）とは
  独立＝珍しさの段は無い。
- 質の守り（テーマとして続けられて置ける形だけ）: 両手とも 4 振りが振り下ろし側と振り上げ側の交互・点ノーツ無し・置ける形（lottery.placeable＝
  腕の交差・中段の中央 2 列無し）・上の段の振り下ろし無し（振りにくさの段 0 の既定が避ける）・同じ手の続く振りの移動（輪にした時も）が
  melody.FULL_MAX_MOVE まで・4 振りが 2 小節（8 拍）の中。
- **compose が読む表（--out）は曲・作者・曲の中の位置を持たない**（2026-11-27 利用者「配布する型には曲や作者の情報・曲の中の位置を入れなければ
  十分ばらばらな情報として使える」）: 行は「リズム（打点 4 つの間・両手か）・歌の高さの分かる打点の並び・高さの差の並び（半音に丸める）・
  テンポの帯（5 BPM）・置き方（両手の 4 振り）」と数だけ。同じ中身はまとめ、行は中身の順に並べる（元の順が分からない）。生の高さ・時刻・譜面の番号は無い。
- 作者・曲での絞り込みは作る時だけ（--playlist・一覧を変えて別のファイルに）。場所をたどる控え（曲・拍つき）は --trace の別ファイル（手元だけ）。
- 作者が断っている譜面は一覧から外す（2026-12-21 利用者・tools/library_build/optout.py・make_dist.py と同じ記録と決まり）: 設定の library_optout
  が無ければ外さない＝前と同じ答え。表の info の optout に記録の指紋と数（名前・番号は入れない）。--optout <記録>・--no-optout（比べ用）。
- 行ごとに配置の段 lv（−2〜+3・place_level＝その配置を箱に入れてよい一番下の振りにくさの段・同じ行の場所で一番上）と珍しさ pn（その配置＝
  両手の 4 振りが表の全部で置かれた回数を melody.PN_BINS で 5 段に丸めた物）を持つ（2026-11-28・作り方の版 2）。どちらも粗い値で、曲・作者・
  位置は持たない。compose は小節の振りにくさの段以下の行だけを箱に入れる（melody.apply の tough）。--min-placed N＝表の全部で N 回以上
  置かれた配置の行だけ入れる（既定 1＝全部）。
"""
import argparse
import json
import os
import sqlite3
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import library_themes as LT  # noqa: E402
import map_tempo as TP  # noqa: E402
import melody_places as MP  # noqa: E402
import optout as OPT  # noqa: E402
from automap import library_db as DB  # noqa: E402
from automap import lottery  # noqa: E402
from automap import melody as M  # noqa: E402

SCHEMA = """
CREATE TABLE info (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE songs (key TEXT PRIMARY KEY, hash TEXT, map_id INTEGER, bpm REAL, places INTEGER, why TEXT);
CREATE TABLE places4 (id INTEGER PRIMARY KEY, song TEXT, map_id INTEGER, diff_id INTEGER, difficulty TEXT, w0 REAL, wlen REAL,
  notes TEXT, hits TEXT, bpm REAL, a TEXT, b TEXT, UNIQUE (song, w0, a, b));
"""
SHAPES = """
CREATE TABLE info (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE shapes (id INTEGER PRIMARY KEY, ioi TEXT, hands TEXT, mask TEXT, iv TEXT, bpm REAL, a TEXT, b TEXT, n INTEGER,
  omask TEXT, oiv TEXT, dseq TEXT, acc TEXT, lv INTEGER, pn INTEGER);
"""
BPM_BAND = 5.0   # テンポの帯（BPM・compose はテンポの比 ×0.8〜1.25 で見る＝帯の幅は効かない）


# ---- 配置の段（2026-11-28・melody.LV_VER）: 振りにくさの段の表（automap/library_setting.TOUGH_GUIDE・flow.TOUGH）の向きに合わせて、
# その配置を箱に入れてよい一番下の段。横（+3 から）→ 3／両手同時の斜めのずれ（+2 から）・手首の苦しい斜め 2 つ以上・90° の曲がり 2 つ以上（+2 で
# 増やす）→ 2／90° の曲がりか手首の苦しい斜めが 1 つ（+1 で少し）→ 1／3 マスの移動・同じ手の 2 つの振り上げがどちらも上の段（−1 で減らす）→ 0／
# 両手同時の段違い（−2 で減らす）→ −1／どれも無い → −2。調べ役の試し（段 0 で 90° 1.3 → 0.8%・上の段の振り下ろし 0.9 → 0.3%）に、上の段が続くを足した
T90 = 67      # 前の振りの真逆からのずれがこれより大きい曲がり＝90° の曲がり（flow.TOUGH の表の区切りと同じ）


def place_level(a, b, ta, tb):
    """配置（右手の形の両手の 4 振り a＝右手・b＝左手）と振りの拍（ta・tb）→ 段 −2〜+3"""
    from automap import flow
    side = strain = t90 = big3 = top2 = prow = skew = 0
    for seq in (a, b):
        top2 += sum(1 for x, y, d in seq if y == 2 and LT.parity(1, d) == 1) >= 2
        for i, (x, y, d) in enumerate(seq):
            side += d in (2, 3)
            strain += d in (7, 4)
            if i:
                px, py, pd = seq[i - 1]
                big3 += abs(px - x) + abs(py - y) >= 3
                t90 += 180 - flow.angle_between(pd, d) > T90
    for i, u in enumerate(ta):
        for j, v in enumerate(tb):
            if abs(u - v) < 1e-3:
                prow += a[i][1] != b[j][1]
                skew += bool(flow.skew_pair(flow.MIRROR_D[b[j][2]], a[i][2]))
    if side:
        return 3
    if skew or strain >= 2 or t90 >= 2:
        return 2
    if t90 or strain:
        return 1
    if big3 or top2:
        return 0
    return -1 if prow else -2


def pn_of(n):
    """配置の置かれた回数 → 珍しさの段（melody.PN_BINS の何番目まで届くか・0＝1 回きり〜4＝10 回以上）"""
    return sum(1 for t in M.PN_BINS if n >= t) - 1


def rhythm_of(hits, w0):
    """その場所から続く打点 4 つ → (間（1/12 拍）, 両手か) か None（4 つが小節の長さに収まらない）"""
    w = [(h.beat - w0, h.hands) for h in hits[:M.BOX_HITS]]
    if len(w) < M.BOX_HITS or w[-1][0] >= M.BAR:
        return None
    return [int(round((b - a) * M.SELF_Q)) for (a, _), (b, _) in zip(w, w[1:])], [h for _, h in w]


def pitch_of(notes, hits, w0):
    """高さの流れ（歌・その他の楽器）と打点 4 つ → (高さの分かる打点の並び, 高さの差の並び（半音に丸める）) か None"""
    ns = M.bar_notes(notes or [], w0, w0 + M.BAR)
    if not ns:
        return None
    ps = [M.hit_pitch(ns, h.beat - w0) for h in hits[:M.BOX_HITS]]
    if sum(1 for p in ps if p is not None) < M.SELF_MIN:
        return None
    pp = [p for p in ps if p is not None]
    return [p is not None for p in ps], [int(round(b - a)) for a, b in zip(pp, pp[1:])]


def shape_of(voc, hits, w0):
    """（前の形・歌だけ）→ (間, 両手か, 高さの分かる打点の並び, 高さの差の並び) か None"""
    r, v = rhythm_of(hits, w0), pitch_of(voc, hits, w0)
    return (*r, *v) if r and v else None


def ons_of(stems_dir, bpm_map):
    """onsets.json の全部の種類 → {種類: [{beat, s}]}（譜面の BPM の拍・拍 0＝音源の頭・melody_places.vocal_of と同じ直し方）か None"""
    p = Path(stems_dir) / 'onsets.json'
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding='utf-8'))
    key = d.get('key') or {}
    bpm_on, lead = float(key.get('bpm') or bpm_map), float(key.get('lead_ms') or 0)
    return {k: [{'beat': (o['beat'] * 60 / bpm_on - lead / 1000) * bpm_map / 60, 's': o.get('s') or 0} for o in lst]
            for k, lst in (d.get('onsets') or {}).items()}


# ---- BPM が途中で変わる譜面（2026-11-28・map_tempo.py）: manifest の曲の tempo（難易度ごとの区分）がある時だけこの道を通る＝無い曲の答えは前と同じ ----

def tempo_of(e, rank):
    """manifest の曲・難易度 → map_tempo.Tempo（区分で直す）・None（Info.dat の BPM のまま）・'?'（区分が分からない＝使わない）"""
    t = e.get('tempo')
    if not t:
        return None
    x = t.get(rank)
    if not x:
        return '?'
    return None if x.get('kind') == 'const' else TP.Tempo(x)


def grid_ons(stems_dir, bpm_map, tm):
    """onsets.json（Info.dat の BPM の拍・拍 0＝音源の頭）→ 型の拍の {種類: [{beat, s, midi, length}]}。rhythm.analyze をその所の BPM の目盛りで
    やり直す: 寄せる前の拍（raw）は Info.dat の BPM の目盛りに対するずれ（drum_bias_ms・歌とベースの遅れ）を差し引いてある＝元の音の秒に戻し、
    型の拍に直してから、同じ決まりでずれ（_bias）・歌とベースの遅れ（vocal_lag）を測り直して寄せる（歌・ベース＝snap_vocals をその所の BPM で・
    ほか＝audio.snap の 1/4・1/3 拍）。Info.dat の BPM の目盛りに寄せた拍をそのまま直すと、区分で目盛りがずれる譜面（BPM 100000 で拍を飛ばす等）では
    ずれの分だけ Info.dat の目盛りの向きに寄り、BPM の違う区分では目盛りの半分までずれる。無ければ None"""
    import numpy as np
    from automap import audio, rhythm
    p = Path(stems_dir) / 'onsets.json'
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding='utf-8'))
    key, inf = d.get('key') or {}, d.get('info') or {}
    bpm_on, lead = float(key.get('bpm') or bpm_map), float(key.get('lead_ms') or 0)
    db = float(inf.get('drum_bias_ms') or 0) / 1000
    off = {'vocal': db + float(inf.get('vocal_bias_ms') or 0) / 1000, 'bass': db + float(inf.get('bass_bias_ms') or 0) / 1000}
    ons = d.get('onsets') or {}
    gs = {k: [tm.sec_to_grid(float(o.get('raw', o['beat'])) * 60 / bpm_on - lead / 1000 + off.get(k, db)) for o in lst] for k, lst in ons.items()}
    bias = rhythm._bias([g for k in ('kick', 'snare') for g, o in zip(gs.get(k, []), ons.get(k, [])) if (o.get('s') or 0) > 0.4], 2)
    out = {}
    for k, lst in ons.items():
        rs = [g - bias for g in gs[k]]
        if k in ('vocal', 'bass'):
            lim = (0.04 if k == 'vocal' else 0.05) * bpm_map / 60
            lag = rhythm.vocal_lag([r for r, o in zip(rs, lst) if (o.get('s') or 0) >= 0.3]) if rs else 0.0
            rs = [r - float(np.clip(lag, -lim, lim)) for r in rs]
            q = [0.0] * len(lst)
            by = {}
            for i, r in enumerate(rs):
                by.setdefault(tm.seg(r), []).append(i)
            for si, idx in by.items():
                co = [bool(lst[i].get('weak')) for i in idx] if k == 'vocal' else None
                for i, v in zip(idx, rhythm.snap_vocals(np.array([rs[i] for i in idx]), tm.segs[si][3], coarse=co)):
                    q[i] = float(v)
        else:
            q = [audio.snap(r, (4, 3))[0] for r in rs]
        out[k] = [{'beat': float(b), 's': o.get('s') or 0, 'midi': o.get('midi') or 0,
                   'length': (o.get('length') or 0) * 60 / bpm_on * tm.bpm_at(r) / 60}
                  for b, r, o in zip(q, rs, lst)]
    return out


def grid_notes(notes, bpm, tm):
    """Info.dat の BPM の拍の高さの流れ（other_notes の形・寄せていない拍）→ 型の拍"""
    out = []
    for n in notes or []:
        g = tm.sec_to_grid(float(n['beat']) * 60 / bpm)
        out.append(dict(n, beat=g, length=float(n.get('length') or 0) * 60 / bpm * tm.bpm_at(g) / 60))
    return out


def grid_swings(cnt_sw, tm):
    """_swings の答え（ファイルの拍）→ 型の拍"""
    _, sw = cnt_sw
    out, c = {}, {}
    for hand, lst in sw.items():
        out[hand] = [(tm.file_to_grid(b), s) for b, s in lst]
        for b, _ in out[hand]:
            c[round(b, 3)] = c.get(round(b, 3), 0) + 1
    return c, out


def _other_job(job):
    """（裏のプロセス）手本の曲のその他の楽器の高さの流れを控えに"""
    stems, bpm, path = job
    try:
        M.other_notes(stems, bpm, 0.0, path)
        return None
    except Exception as e:   # 読めない音は「その他の楽器の高さ」無しのまま
        return f'{stems}: {e!r}'[:200]

SPAN = 8.0   # 4 振りが収まる長さ（拍）


def placement(seq, hand):
    """その手の続く 4 振り [(拍, (x, y, d))] → 右手の形の 4 振りか None（質の守りに合わない）"""
    if len(seq) < 4 or any(s[2] == 8 for _, s in seq):
        return None
    ps = [LT.parity(hand, s[2]) for _, s in seq]
    if None in ps or any(ps[i] == ps[i + 1] for i in range(3)):
        return None
    r = [LT.to_r(hand, s) for _, s in seq]
    if any(y == 2 and LT.parity(1, d) == 0 for _, y, d in r):   # 上の段の振り下ろし
        return None
    if any(abs(r[i][0] - r[(i + 1) % 4][0]) + abs(r[i][1] - r[(i + 1) % 4][1]) > M.FULL_MAX_MOVE for i in range(4)):
        return None
    if not lottery.placeable(r):
        return None
    return [[int(x), int(y), int(d)] for x, y, d in r]


def song_rows(con, e, ranks=('Expert', 'ExpertPlus'), other_dir=None):
    h = (e.get('hash') or '').lower()
    row = con.execute('SELECT id, bpm FROM maps WHERE lower(hash) = ? ORDER BY ord LIMIT 1', (h,)).fetchone() if h else None
    if not row:
        return None, None, [], '型のデータベースに版が無い'
    mid, bpm = row
    bpm = float(bpm or e.get('bpm') or 0)
    if bpm <= 0:
        return mid, None, [], 'BPM が無い'
    md = e.get('map_dir') or (str(Path(e['song']).parent) if e.get('song') else None)
    if abs(MP._info_offset(md)) > 1e-6:
        return mid, bpm, [], '_songTimeOffset がある'
    sd = e.get('stems_dir') or e.get('stems') or ''
    voc = MP.vocal_of(sd, bpm)
    if voc is None:
        return mid, bpm, [], 'onsets.json が無い'
    ss = 'COALESCE(d.ss_ranked, 0)' if DB._has_col(con, 'diffs', 'ss_ranked') else '0'
    rk = f'AND (d.bl_ranked = 1 OR {ss} = 1)'
    if e.get('diff'):
        ranks, rk = (e['diff'],), ''
    q = (f"SELECT d.id, d.difficulty FROM diffs d WHERE d.map_id = ? AND d.characteristic = 'Standard' "
         f"AND d.difficulty IN ({','.join('?' * len(ranks))}) {rk} AND d.err IS NULL ORDER BY d.id")
    other = M.other_notes(sd, bpm, 0.0, Path(other_dir) / f'{e["key"]}.json') if other_dir else None
    on = M.Onsets(ons_of(sd, bpm) or {})
    voc0, other0, on0 = voc, other, on
    out = []
    for did, rank in con.execute(q, (mid, *ranks)).fetchall():
        tm = tempo_of(e, rank)
        if tm == '?':   # BPM が変わる曲の、区分の分からない難易度
            continue
        if tm is None:
            voc, other, on = voc0, other0, on0
            cnt, sw = MP._swings(con, did)
        else:   # BPM が途中で変わる: 振り・打点・高さの流れを型の拍（その所の BPM の拍）に直す
            go = grid_ons(sd, bpm, tm) or {}
            voc, on = go.get('vocal') or [], M.Onsets(go)
            other = grid_notes(other0, bpm, tm) if other0 is not None else None
            cnt, sw = grid_swings(MP._swings(con, did), tm)
        beats = sorted(cnt)
        hits = [SimpleNamespace(beat=b, hands=min(2, cnt[b])) for b in beats]
        for k, w0 in enumerate(beats):
            hw = hits[k:k + M.BOX_HITS]
            r = rhythm_of(hw, w0)
            if not r:
                continue
            v, o = pitch_of(voc, hw, w0), pitch_of(other, hw, w0)
            ds, acc = M.drum_shape(on, [h.beat for h in hw])
            if v is None and o is None and ds == '-' * M.BOX_HITS:
                continue
            sh = (r, v, o, ds, acc)
            ab, tb, end = [], [], w0 + M.BAR
            for hand in (1, 0):
                seq = [s for s in sw.get(hand, []) if s[0] >= w0 - 1e-6][:4]
                pl = placement(seq, hand) if seq and seq[-1][0] - w0 <= SPAN else None
                if pl is None:
                    break
                ab.append(pl)
                tb.append([s[0] for s in seq])
                end = max(end, seq[-1][0])
            if len(ab) < 2:
                continue
            bpm_w = bpm
            if tm is not None:   # テンポの変わり目をまたぐ場所（小節と両手の 4 振り）は手本にしない・テンポの帯はその所の BPM
                if tm.crosses(w0, end):
                    continue
                bpm_w = tm.bpm_at(w0)
            ns = M.bar_notes(voc, w0, w0 + M.BAR)
            notes = [[round(x, 4), round(m, 2), round(ln, 4), round(s, 3)] for x, m, ln, s in ns]
            hs = [[round(b - w0, 4), min(2, cnt[b])] for b in beats[k:k + 16] if b < w0 + M.BAR - 1e-6]
            out.append((mid, did, rank, w0, M.BAR, json.dumps(notes, separators=(',', ':')), json.dumps(hs, separators=(',', ':')), bpm_w,
                        json.dumps(ab[0], separators=(',', ':')), json.dumps(ab[1], separators=(',', ':')), sh,
                        place_level(ab[0], ab[1], tb[0], tb[1])))   # 末尾＝配置の段（前からの 11 個の並びは変えない）
    return mid, bpm, out, None


def build(manifests, out_path, db=None, log=print, playlist=None, trace=None, other_dir=None, jobs=12, min_placed=1, max_chain=0, dump=None,
          optout=None):
    """min_placed＝表の全部で何回以上置かれた配置（両手の 4 振り）の行だけ入れるか（1＝全部）・max_chain＝表だけから 1 つに決まって
    つなげられる道の上限（つなぎの数・0＝切らない・cut_chains）・dump＝集めた行の控え（pickle・write_shapes に渡せる形）・
    optout＝作者の断り（optout.load の答え・None＝外さない＝前と同じ答え）"""
    t0 = time.time()
    es, got_k = [], set()
    for mf in manifests:
        for e in MP.entries(json.loads(Path(mf).read_text(encoding='utf-8'))):
            if not (e.get('ok', True) and e.get('key')) or (playlist and playlist not in (e.get('playlists') or [e.get('playlist')])):
                continue
            k = (e.get('hash') or '').lower() or e['key']
            if k in got_k or e['key'] in got_k:
                continue
            got_k |= {k, e['key']}
            es.append(e)
    stamp = None
    if optout is not None:   # 作者の断り（一覧の重なりを除いた後に外す＝外した曲を後ろの一覧の同じ曲で拾い直さない）
        why = {e['key']: optout.why(e['key'], e.get('mapper')) for e in es}
        gone = {k: w for k, w in why.items() if w}
        es = [e for e in es if not gone.get(e['key'])]
        nm = optout.no_meta([e['key'] for e in es])
        stamp = optout.rules.stamp(len(gone))
        log(f'作者の断りで外す曲: {len(gone)}（{"・".join(f"{w} {list(gone.values()).count(w)}" for w in sorted(set(gone.values())))}）'
            + (f'・BeatSaver の情報が無い曲 {len(nm)}（作者の欄でだけ見た）' if nm else ''))
    src = DB.open_db(db)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if other_dir:   # 手本の曲のその他の楽器の高さの流れ（無い物だけ裏で並べて取る・控えは曲ごとの JSON）
        Path(other_dir).mkdir(parents=True, exist_ok=True)
        todo = []
        for e in es:
            row = src.execute('SELECT bpm FROM maps WHERE lower(hash) = ? ORDER BY ord LIMIT 1', ((e.get('hash') or '').lower(),)).fetchone()
            sd = e.get('stems_dir') or e.get('stems') or ''
            if row and row[0] and (Path(sd) / 'other.flac').exists():
                todo.append((sd, float(row[0]), str(Path(other_dir) / f'{e["key"]}.json')))
        from multiprocessing import Pool
        with Pool(jobs) as pool:
            for err in pool.imap_unordered(_other_job, todo):
                if err:
                    log('その他の楽器の高さが取れない: ' + err)
    tr = Path(trace) if trace else out_path.with_name(out_path.stem + '.trace.tmp-unused')
    tmp = tr.with_name(tr.name + '.tmp')
    if tmp.exists():
        tmp.unlink()
    dst = sqlite3.connect(tmp)   # 曲・位置つきの控え（--trace の時だけ残す）
    dst.executescript(SCHEMA)
    agg, lvs, placed = {}, {}, {}   # 行の数・行の配置の段（同じ行の場所で一番上）・配置（両手の 4 振り）ごとの置かれた回数
    n_pl, n_ok, skipped = 0, 0, {}
    for e in es:
        try:
            mid, bpm, rows, why = song_rows(src, e, other_dir=other_dir)
        except (OSError, ValueError, KeyError) as ex:
            mid, bpm, rows, why = None, None, [], f'読めない（{ex}）'
        before = dst.total_changes
        seen_r = set()
        for r in rows:
            k_ = (r[3], r[8], r[9])   # 同じ曲の同じ拍の同じ置き方は 1 つ（Expert と Expert+ の同じ所）
            if k_ in seen_r:
                continue
            seen_r.add(k_)
            (ioi, hands), v, o, ds, acc = r[10]
            sk = (json.dumps(ioi), json.dumps(hands), json.dumps(v[0]) if v else None, json.dumps(v[1]) if v else None,
                  round(r[7] / BPM_BAND) * BPM_BAND, r[8], r[9], json.dumps(o[0]) if o else None, json.dumps(o[1]) if o else None,
                  ds if ds != '-' * M.BOX_HITS else None, json.dumps(list(acc)))
            agg[sk] = agg.get(sk, 0) + 1
            lvs[sk] = max(lvs.get(sk, r[11]), r[11])
            placed[(r[8], r[9])] = placed.get((r[8], r[9]), 0) + 1
        dst.executemany('INSERT OR IGNORE INTO places4 (song, map_id, diff_id, difficulty, w0, wlen, notes, hits, bpm, a, b) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                        [(e['key'], *r[:10]) for r in rows])
        got = dst.total_changes - before
        dst.execute('INSERT OR REPLACE INTO songs VALUES (?,?,?,?,?,?)', (e['key'], e.get('hash'), mid, bpm, got, why))
        if why:
            skipped[why] = skipped.get(why, 0) + 1
        else:
            n_ok += 1
        n_pl += got
    info = {'version': M.VERSION, 'kind': 'full', 'playlist': playlist, 'shapes': len(agg), 'built_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'manifest': [str(m) for m in manifests], 'db': str(DB.db_path(db)), 'songs': n_ok, 'places': n_pl, 'max_move': M.FULL_MAX_MOVE,
            'skipped': skipped}
    if stamp:
        info['optout'] = stamp
    dst.executemany('INSERT INTO info VALUES (?,?)', [(k, json.dumps(v, ensure_ascii=False)) for k, v in info.items()])
    dst.commit()
    dst.close()
    src.close()
    if trace:
        os.replace(tmp, tr)
    else:
        tmp.unlink()
    if dump:   # 集めた行の控え（試しで切り方を何通りも書く時・write_shapes にそのまま渡せる）
        import pickle
        with open(dump, 'wb') as f:
            pickle.dump({'agg': agg, 'lvs': lvs, 'placed': placed, 'n_ok': n_ok}, f)
    oinfo = write_shapes(agg, lvs, placed, out_path, n_ok, min_placed=min_placed, max_chain=max_chain, log=log, optout=stamp)
    log(f'手本の全部の所の表: 曲 {n_ok}（一覧 {len(es)}・飛ばした {skipped}）・場所 {oinfo["places"]}・行 {oinfo["rows"]}'
        + (f'（{oinfo["min_placed"]} 回以上置かれた配置だけ）' if oinfo['min_placed'] > 1 else '')
        + (f'（つながりを {max_chain} 行で切った・抜いた行 {oinfo["chain"]["cut_rows"]}）' if max_chain else '')
        + f'・全部は場所 {sum(agg.values())}・行 {len(agg)} → {out_path}' + (f'（控え {tr}）' if trace else '') + f'（{time.time() - t0:.1f} 秒）')
    return oinfo


def write_shapes(agg, lvs, placed, out_path, n_ok, min_placed=1, max_chain=0, log=print, cut_log=None, optout=None):
    """集めた行（agg＝鍵 → 場所の数・lvs＝鍵 → 配置の段・placed＝配置 → 置かれた回数）→ compose が読む表（--out の形）。
    min_placed＝何回以上置かれた配置の行だけ・max_chain＝表だけから 1 つに決まってつなげられる道を何行までにするか（0＝切らない・cut_chains）。
    珍しさ（pn）は絞る・切る前の全部の場所で数える（同じ配置は同じ珍しさの段）。行の数（n）は残した行の場所の数のまま（行は丸ごと抜く）"""
    out_path = Path(out_path)
    # compose が読む表: 曲・作者・位置を持たない（同じ中身はまとめて数・中身の順）。info にも曲の名前・一覧の場所を入れない
    otmp = out_path.with_name(out_path.name + '.tmp')
    if otmp.exists():
        otmp.unlink()
    min_placed = max(1, int(min_placed or 1))
    keep = {k: n for k, n in agg.items() if placed[(k[5], k[6])] >= min_placed}   # 何回以上置かれた配置だけ（既定は全部）
    chain = None
    if max_chain:
        cut, chain = cut_chains(keep, int(max_chain), log=log, cut_log=cut_log)
        keep = {k: n for k, n in keep.items() if k not in cut}
    o = sqlite3.connect(otmp)
    o.executescript(SHAPES)
    o.executemany('INSERT INTO shapes (ioi, hands, mask, iv, bpm, a, b, omask, oiv, dseq, acc, n, lv, pn) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                  [(*k, n, lvs[k], pn_of(placed[(k[5], k[6])])) for k, n in sorted(keep.items(), key=lambda x: tuple('' if v is None else str(v) for v in x[0]))])
    oinfo = {'version': M.VERSION, 'kind': 'shapes', 'songs': n_ok, 'places': sum(keep.values()), 'rows': len(keep), 'max_move': M.FULL_MAX_MOVE,
             'bpm_band': BPM_BAND, 'built_at': time.strftime('%Y-%m-%d'), 'lv': M.LV_VER, 'pn_bins': list(M.PN_BINS), 'min_placed': min_placed,
             'max_chain': int(max_chain or 0)}
    if chain:
        oinfo['chain'] = chain
    if optout:   # 作者の断りの記録の指紋と数（optout.Rules.stamp・名前・番号は入れない）
        oinfo['optout'] = optout
    o.executemany('INSERT INTO info VALUES (?,?)', [(k, json.dumps(v, ensure_ascii=False)) for k, v in oinfo.items()])
    o.commit()
    o.close()
    os.replace(otmp, out_path)
    return oinfo


# ---- 表だけからつなげて戻せる長さを切る（2026-11-28 利用者「つながりが長くなってしまう所だけ途切れるように、そこでは重なりを持たせない形で
# 行を用意すればよい」・--max-chain N・docs/方針.md 6.46） ----
# 行は続く打点 4 つの形と両手の 4 振り＝打点 1 つずつずれた行どうしは 3 打点（振り）が重なる。表だけで「次の行」が 1 つに決まる所を前へ・
# 「前の行」が 1 つに決まる所を後ろへたどると、1 曲の 1 か所の本物の続きが長く戻せた（調べ役: 最長 120 行≒17 小節）。→ どの行から前後へ
# たどっても N 行（つなぎの数）を超えないように、超える道の中で続く CUT_GAP 行を丸ごと抜く（抜いた前後の残した行は 1 振りも重ならない）。
# 抜くと別の所が新しく 1 つに決まる事があるので、抜いた後の表でつなげ直し、超える道が無くなるまでくり返す。抜く行は場所の数の少ない物を先に。
CUT_GAP = M.BOX_HITS - 1   # 続けて抜く行の数（4 打点の行なら 3＝前後の残した行が重ならない）
CUT_ROUNDS = 12            # つなげ直す回数の上限


def _shape_of(k):
    """行の鍵 → (打点の間, 両手か, テンポの帯, ドラムの字, 右手の 4 振り, 左手の 4 振り, 歌の高さの分かる打点の並び)"""
    ioi, hands, mask, iv, bpm, a, b, omask, oiv, dseq, acc = k
    return (tuple(json.loads(ioi)), tuple(json.loads(hands)), bpm, dseq or '-' * M.BOX_HITS,
            tuple(map(tuple, json.loads(a))), tuple(map(tuple, json.loads(b))), tuple(json.loads(mask)) if mask else None)


def next_rows(keys, shapes=None):
    """行の鍵の集まり → {鍵: [次の行の候補の鍵]}（表だけで分かる「打点 1 つ後の行」: 後ろの 3 打点の間・両手か・ドラムの字・テンポの帯が同じで、
    頭の打点で振った手（両手なら両方・片手ならどちらか）の振りが 1 つ進んだ置き方。調べ役の study_c.py と同じ決まり・歌の高さの印は使わない）"""
    import collections
    S = shapes if shapes is not None else {k: _shape_of(k) for k in keys}
    ix = {'both': collections.defaultdict(list), 'a': collections.defaultdict(list), 'b': collections.defaultdict(list)}
    for k in keys:
        ioi, hands, bpm, ds, A, B, _ = S[k]
        h = (ioi[:2], hands[:3], bpm, ds[:3])
        ix['both'][h + (A[:3], B[:3])].append(k)
        ix['a'][h + (A[:3], B)].append(k)
        ix['b'][h + (A, B[:3])].append(k)
    out = {}
    for k in keys:
        ioi, hands, bpm, ds, A, B, _ = S[k]
        h = (ioi[1:], hands[1:], bpm, ds[1:])
        if hands[0] == 2:
            c = ix['both'].get(h + (A[1:], B[1:]), [])
        else:
            c = ix['a'].get(h + (A[1:], B), []) + ix['b'].get(h + (A, B[1:]), [])
        out[k] = list(dict.fromkeys(c))
    return out


def chain_runs(keys, nxt=None, shapes=None):
    """表だけで前後へ 1 つに決まってつなげられる長さ → ({鍵: 前へ}, {鍵: 後ろへ}, 次の行・前の行の 1 つに決まる物 (U, V))。長さはつなぎの数（行の数−1）"""
    nxt = nxt if nxt is not None else next_rows(keys, shapes)
    prv = {}
    for k, cs in nxt.items():
        for j in cs:
            prv.setdefault(j, []).append(k)
    U = {k: cs[0] for k, cs in nxt.items() if len(cs) == 1 and cs[0] != k}
    V = {k: ps[0] for k, ps in prv.items() if len(ps) == 1 and ps[0] != k}

    def runs(G):
        """G（行 → 1 つに決まる隣の行）でたどれるつなぎの数 L[行]（輪は輪の長さで止める）"""
        L = {}
        for s in G:
            if s in L:
                continue
            path, pos = [], {}
            cur = s
            while cur in G and cur not in L and cur not in pos:
                pos[cur] = len(path)
                path.append(cur)
                cur = G[cur]
            if cur in pos:   # 輪
                cyc = path[pos[cur]:]
                for p in cyc:
                    L[p] = len(cyc)
                path, t = path[:pos[cur]], len(cyc)
            else:
                t = L.get(cur, 0)
            for p in reversed(path):
                t += 1
                L[p] = t
        return L
    return runs(U), runs(V), U, V


def chain_path(s, U, V):
    """行 s から、前の行が 1 つに決まる間は後ろへ・次の行が 1 つに決まる間は前へたどった行の並び（同じ行は 2 度通らない＝輪は 1 周で止める）"""
    back, cur, seen = [], s, {s}
    while cur in V and V[cur] not in seen:
        cur = V[cur]
        seen.add(cur)
        back.append(cur)
    fwd, cur = [], s
    while cur in U and U[cur] not in seen:
        cur = U[cur]
        seen.add(cur)
        fwd.append(cur)
    return back[::-1] + [s] + fwd


def chain_stats(keys, nxt=None, shapes=None):
    """表だけで戻せる長さの物差し（どの行から前後へたどっても・つなぎの数＝chain_path の行の数−1）: {rows, median, p90, p99, max, ge8, ge16}"""
    import statistics
    F, B, U, V = chain_runs(keys, nxt, shapes)
    xs = sorted((len(chain_path(k, U, V)) - 1) if F.get(k, 0) + B.get(k, 0) else 0 for k in keys)
    if not xs:
        return {'rows': 0}
    q = lambda p: xs[min(len(xs) - 1, int(p * len(xs)))]
    return {'rows': len(xs), 'median': statistics.median(xs), 'p90': q(0.9), 'p99': q(0.99), 'max': xs[-1],
            'ge8': round(sum(1 for x in xs if x >= 8) / len(xs), 4), 'ge16': round(sum(1 for x in xs if x >= 16) / len(xs), 4)}


def cut_chains(agg, max_chain, log=print, cut_log=None):
    """表（agg＝鍵 → 場所の数）から、前後へ 1 つに決まってつなげられる道が max_chain を超える所の行を抜く → (抜く鍵の集まり, 見出しの物差し)。
    道（前へ U・後ろへ V でたどった行の並び）を頭から、max_chain つなぎ以内の所で続く CUT_GAP 行（場所の数の合計が一番少ない所・同じなら後ろ）を
    抜き、その後ろから同じに。抜いた後の表でつなげ直し、超える道が無くなるまで（CUT_ROUNDS 回まで）。cut_log＝抜いた所の記録
    [(前の残した行, [抜いた行], 後ろの残した行)] を足すリスト（抜け道の確かめ用）"""
    left = set(agg)
    cut = set()
    S = {k: _shape_of(k) for k in left}
    before = chain_stats(left, shapes=S)
    rounds = 0
    for rounds in range(1, CUT_ROUNDS + 1):
        F, B, U, V = chain_runs(left, shapes=S)
        over = [k for k in left if F.get(k, 0) + B.get(k, 0) > max_chain]   # 輪は前後で二重に数える＝下でたどり直して確かめる
        done = set()
        n_cut, n_over = 0, 0
        for s in sorted(over, key=lambda k: -(F.get(k, 0) + B.get(k, 0))):
            if s in done:
                continue
            path = chain_path(s, U, V)
            if len(path) - 1 <= max_chain:
                continue
            n_over += 1
            done |= set(path)
            p = 0
            while len(path) - 1 - p > max_chain:
                lo, hi = p + max(1, max_chain - 2), p + max_chain + 1
                best = None
                for q in range(lo, min(hi, len(path) - 1) + 1):
                    w = sum(agg[path[j]] for j in range(q, min(q + CUT_GAP, len(path))))
                    if best is None or w <= best[0]:
                        best = (w, q)
                q = best[1]
                gone = path[q:q + CUT_GAP]
                n_cut += len(set(gone) - cut)
                cut.update(gone)
                if cut_log is not None:
                    cut_log.append((path[q - 1], list(gone), path[q + CUT_GAP] if q + CUT_GAP < len(path) else None))
                p = q + CUT_GAP
        if not n_over:
            rounds -= 1
            break
        left -= cut
        log(f'つながりを切る（{max_chain} 行まで）: {rounds} 回目・超える道 {n_over}・抜いた行 {n_cut}（合わせて {len(cut)}）')
    after = chain_stats(left, shapes=S)
    return cut, {'max_chain': max_chain, 'gap': CUT_GAP, 'rounds': rounds, 'cut_rows': len(cut), 'cut_places': sum(agg[k] for k in cut),
                 'before': before, 'after': after}


# ---- 表の索引と見出し（2026-11-28・automap/melody.py の load が読む） ----
# compose は小節ごとに、鍵（打点の間と、高さの分かる打点の並び｜ドラムの種類の並び）が同じ行だけを索引で引く（前は表を全部読んで、作り直しの
# プロセスごとに 12.4 秒・1.18GB）。見出し（info）に作り方の版（full_ver）・作る側と一致が要る定数（consts）・索引の版（index）・手がかりごとの
# 行の数（cue_rows）・行の数（rows）・場所の数（places）。元の曲の数（songs）は build が書く。場所・曲の名前は入れない。
# 作り方（この道具の決まり・melody.full_consts の定数）を変えたら melody.FULL_VER を上げる（今ある表は作り直し）。

def head_consts():
    """表の info の consts: 作る側と一致が要る定数（melody.full_consts・作る側が読む時に比べる）＋この道具だけの決まり（テンポの帯・4 振りが収まる長さ）"""
    return dict(json.loads(json.dumps(M.full_consts())), BPM_BAND=BPM_BAND, SPAN=SPAN, T90=T90)


def reindex(path, log=print, fresh=False):
    """表（--out の形）に索引と見出しを付ける（行の中身と順は変えない・何度でも）→ 書いた見出し。見出しのある表は作り方の版と定数が今と
    同じ時だけ（違えば作り直しが要る）・見出しの無い前の表は今の決まりで作った物とみなす（fresh＝今 build が作った表・知らせを出さない）"""
    t0 = time.time()
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f'表が無い: {p}')
    con = sqlite3.connect(p)
    try:
        info = {k: json.loads(v) for k, v in con.execute('SELECT k, v FROM info')}
        if info.get('kind') != 'shapes':
            raise SystemExit(f'手本の全部の所の表（--out の形）でない: {p.name}（kind {info.get("kind")}）')
        if info.get('version') != M.VERSION:
            raise SystemExit(f'表の版が合わない（{info.get("version")}・この版は {M.VERSION}）→ 表を作り直す')
        consts = head_consts()
        if 'full_ver' in info:
            if info['full_ver'] != M.FULL_VER or info.get('consts') != consts:
                diff = [k for k in sorted(set(consts) | set(info.get('consts') or {})) if (info.get('consts') or {}).get(k) != consts.get(k)]
                raise SystemExit(f'表を作った決まりが今と違う（作り方の版 表 {info["full_ver"]}・今 {M.FULL_VER}・違う定数 {diff}）→ 表を作り直す')
        elif info.get('max_move', M.FULL_MAX_MOVE) != M.FULL_MAX_MOVE or info.get('bpm_band', BPM_BAND) != BPM_BAND:
            raise SystemExit(f'表を作った決まりが今と違う（max_move {info.get("max_move")}・bpm_band {info.get("bpm_band")}）→ 表を作り直す')
        elif not fresh:
            log('見出しの無い前の表＝今の決まり（melody.full_consts）で作った物とみなして見出しを付ける')
        cols = {r[1] for r in con.execute('PRAGMA table_info(shapes)')}
        # compose は鍵の列を json.dumps の字で引く＝字の形が違う行があれば索引で引けない（build は json.dumps で書く）
        bad = {}
        for c in ['ioi', 'hands'] + [col for _, col, _ in M.FULL_CUES.values() if col != 'dseq' and col in cols]:
            for (x,) in con.execute(f'SELECT DISTINCT {c} FROM shapes WHERE {c} IS NOT NULL'):
                if json.dumps(json.loads(x)) != x:
                    bad[c] = bad.get(c, 0) + 1
        if bad:
            raise SystemExit(f'鍵の列の字の形が json.dumps と違う（{bad}）→ 表を作り直す')
        for sql in M.index_sql(cols):
            con.execute(sql)
        cue_rows = {c: (con.execute(f"SELECT COUNT(*) FROM shapes WHERE {col} IS NOT NULL AND {col} NOT IN ('', '[]', 'null')").fetchone()[0]
                        if col in cols else 0) for c, (_, col, _v) in M.FULL_CUES.items()}
        rows, places = con.execute('SELECT COUNT(*), COALESCE(SUM(n), 0) FROM shapes').fetchone()
        head = {'full_ver': M.FULL_VER, 'consts': consts, 'index': M.INDEX_VER, 'cue_rows': cue_rows, 'rows': rows, 'places': places}
        if 'lv' in cols:   # 配置の段ごとの行の数（段の列の無い前の表・段の決め方の印 lv の無い表は compose が段で絞らない）
            head['lv_rows'] = {str(k): n for k, n in con.execute('SELECT lv, COUNT(*) FROM shapes WHERE lv IS NOT NULL GROUP BY lv ORDER BY lv')}
        con.executemany('INSERT OR REPLACE INTO info VALUES (?,?)', [(k, json.dumps(v, ensure_ascii=False)) for k, v in head.items()])
        con.commit()
    finally:
        con.close()
    log(f'索引と見出しを付けた: {p.name}（行 {rows}・手がかりごとの行 {cue_rows}・{time.time() - t0:.1f} 秒）')
    return head


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--manifest', action='append', help='一覧（何度でも・前の一覧の曲が勝つ）')
    ap.add_argument('--out')
    ap.add_argument('--db', default=None)
    ap.add_argument('--playlist', default=None)
    ap.add_argument('--trace', default=None, help='曲・位置つきの控え（場所をたどる時だけ・手元だけ・compose は読まない）')
    ap.add_argument('--other-cache', default=None, help='手本の曲のその他の楽器の高さの控えのフォルダ（無ければ表の隣の other_notes）')
    ap.add_argument('--no-other', action='store_true', help='その他の楽器の高さを取らない（歌とドラムだけ）')
    ap.add_argument('--jobs', type=int, default=12)
    ap.add_argument('--min-placed', type=int, default=1, metavar='N',
                    help='表の全部で N 回以上置かれた配置（両手の 4 振り）の行だけ入れる（既定 1＝全部・珍しさ pn は絞る前の回数で数える）')
    ap.add_argument('--max-chain', type=int, default=0, metavar='N',
                    help='表だけから前後へ 1 つに決まってつなげられる道を N 行（つなぎの数）までに切る（超える所で続く 3 行を抜く・0＝切らない）')
    ap.add_argument('--optout', default=None, help='作者の断りの記録のフォルダ（省略は設定の library_optout・無ければ外さない）')
    ap.add_argument('--no-optout', action='store_true', help='作者の断りで外さない（比べ用・公開には使えない）')
    ap.add_argument('--reindex', default=None, metavar='表',
                    help='今ある表（--out の形）に索引と見出しを付けるだけ（行の中身は変えない・--manifest・--out は要らない）')
    a = ap.parse_args()
    if a.reindex:
        reindex(a.reindex)
        return
    if not a.manifest or not a.out:
        ap.error('--manifest と --out が要る（--reindex の時は要らない）')
    od = None if a.no_other else (a.other_cache or str(Path(a.out).parent / 'other_notes'))
    applied = None if a.no_optout else OPT.load(path=a.optout)
    build(a.manifest, a.out, a.db, playlist=a.playlist, trace=a.trace, other_dir=od, jobs=a.jobs, min_placed=a.min_placed, max_chain=a.max_chain,
          optout=applied)
    reindex(a.out, fresh=True)   # 索引と見出し（compose が小節ごとに要る行だけ引く）


if __name__ == '__main__':
    main()
