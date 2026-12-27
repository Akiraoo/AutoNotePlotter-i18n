# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""手本の箱の表（tools/library_build/melody_full.py --out の表・--max-chain で切った物）から、配布物に入れる表（data/melody-box.sqlite＝
automap/melody.BOX_FILE）を作る（docs/ライブラリ仕様.md 6.17・docs/アプリ仕様.md 21 節・2026-11-28）。

使い方: python -I tools/library_build/make_box_dist.py --src <手本の箱の表> [--out <melody-box.sqlite>] [--max-chain 8] [--no-check]
  --out の既定は元と同じフォルダの melody-box.sqlite。--src の既定は設定の melody_box（配布の形でない表の時だけ）。
  作るたびに元と同じ答えになるかを確かめる（--no-check で飛ばす）。tools/dist/build_embed.py はこの道具の problems で確かめてから入れる。

形（読む側の automap/melody.py は変えずにそのまま読む・2026-11-28 の測り＝docs/ライブラリ仕様.md 6.17）: 引く鍵の列（打点の間・両手・高さの
分かる打点の並び・ドラムの種類の並び）を辞書の番号にした表 shapes_t と辞書の表 dict_<列>、元と同じ名前・同じ列・同じ字・同じ型を返す VIEW shapes。
索引は元と同じ名前（shapes_v・shapes_o・shapes_d）を shapes_t の番号に（索引の字が番号になって小さい）・ページは 16KB。行・列・順（id）は元のまま
＝読む側の問い合わせの答えは 1 行も変わらない（作り直しの問い合わせはむしろ 1〜2 割速い）。181MB → 132MB（zip 23.0 → 22.7MB）。
元の表の作り方の版（info の version・full_ver・lv・index・consts）はそのまま写す＝表の作り方は変わっていない（形の印は info.dist だけ）。

確かめ:
- 元の表（src_problems）: 手本の全部の所の表で、版と見出しが今のコード（melody.box_problem が None・索引の版 INDEX_VER）・配布の形でない・
  つながりを切った長さ（info.max_chain・info.chain.max_chain）が --max-chain（既定 MAX_CHAIN＝8・2026-11-28 利用者が決めた）
- 作った表（problems・build_embed.py・checkset.py・tests/test_box_dist.py も使う）: 上と同じ版と切った長さ・配布の形の版（info.dist.version）・
  **辿れる物が無い**＝表は決まった物だけ（info・shapes_t・dict_*・VIEW shapes）・shapes の列は決まった 15 列・info の項目は決まった物だけ・
  辞書の字と行の値は列ごとの決まった形だけ（数の並び・真偽の並び・置き方の 3 つ組の並び・ドラムの字＝曲名・作者・hash・時刻・拍が入る余地が無い）・
  行は中身の順（melody_full.write_shapes と同じ並べ方＝曲・譜面・曲の中の位置の順が残らない）・作者の断りの印（info.optout）は指紋と数だけ
  （optout.stamp_ok・2026-12-21＝外した人の名前・番号は入らない）
- 同じ答え（check）: 読む側から見た全部の行（全部の列・型まで）が元と同じ・読む側の問い合わせ（melody._Lazy.rows＝3 つの索引）の全部の鍵で
  同じ答え・melody.load が索引の道で読める（知らせが無い）・info は dist の外が元と同じ
"""
import argparse
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from automap import melody as M  # noqa: E402  （頭は標準の部品だけ）
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import optout as OPT  # noqa: E402  （作者の断りの印の形・標準の部品だけ）

DIST_VERSION = 1   # 配布の形の版（入れ方・形を変えたら上げる・info.dist.version）
MAX_CHAIN = 8      # 配る表のつながりを切った長さ（melody_full.py --max-chain・2026-11-28 利用者が決めた・docs/方針.md 6.46）
COLS = ('id', 'ioi', 'hands', 'mask', 'iv', 'bpm', 'a', 'b', 'n', 'omask', 'oiv', 'dseq', 'acc', 'lv', 'pn')   # melody_full.SHAPES の列
DECL = {'id': 'INTEGER PRIMARY KEY', 'bpm': 'REAL', 'n': 'INTEGER', 'lv': 'INTEGER', 'pn': 'INTEGER'}   # 番号にしない列（元の宣言のまま）
DICT = {'ioi': 'ioi', 'hands': 'hands', 'mask': 'mask', 'omask': 'mask', 'dseq': 'dseq'}   # 番号にする列 → 辞書の名前（鍵の列だけ・
# 真偽の並び mask・omask は 1 つの辞書）。置き方 a・b・高さの並び iv・oiv・強さの形 acc は字のまま（読む側が行ごとに読む列＝辞書を引くと行ごとに
# 引き直して作り直しの問い合わせが 2 割遅くなった・docs/ライブラリ仕様.md 6.17）
PAGE = 16384   # ページの大きさ（4096 より問い合わせが速い・65536 は zip が大きい）
KEY_DICTS = ('ioi', 'hands', 'mask', 'dseq')   # 字で引く辞書（読む側の WHERE の列＝字の索引を付ける・両手は BOX_HANDS の時）
INDEXES = (('shapes_v', 'mask'), ('shapes_o', 'omask'), ('shapes_d', 'dseq'))   # melody.FULL_CUES の索引の名前と鍵の列（名前は読む側が確かめる）
INFO_KEYS = {'version', 'kind', 'songs', 'places', 'rows', 'max_move', 'bpm_band', 'built_at', 'lv', 'pn_bins', 'min_placed', 'max_chain', 'chain',
             'full_ver', 'consts', 'index', 'cue_rows', 'lv_rows', 'dist', 'optout'}   # 配る表の info の項目（melody_full.write_shapes・reindex が書く物＋dist）
_INT = r'-?\d{1,3}'
FORMATS = {   # 列の字の決まった形（json.dumps の字・melody_full.py が書く形）
    'ioi': re.compile(r'\[\d{1,3}(, \d{1,3}){0,7}\]'),
    'hands': re.compile(r'\[[12](, [12]){0,7}\]'),
    'mask': re.compile(r'\[(true|false)(, (true|false)){0,7}\]'),
    'iv': re.compile(rf'\[{_INT}(, {_INT}){{0,7}}\]|\[\]'),
    'ab': re.compile(r'\[\[\d,\d,\d\](,\[\d,\d,\d\]){0,7}\]'),
    'dseq': re.compile(r'[KSH\-]{1,8}'),
    'acc': re.compile(r'\[\d(, \d){0,7}\]'),
}
TEXT = {'ioi': 'ioi', 'hands': 'hands', 'mask': 'mask', 'iv': 'iv', 'a': 'ab', 'b': 'ab', 'omask': 'mask', 'oiv': 'iv', 'dseq': 'dseq',
        'acc': 'acc'}   # 字の列 → 形（FORMATS）
DATE = re.compile(r'\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2})?')   # info の作った日の形
CONST_MORE = ('BPM_BAND', 'SPAN', 'T90')   # info.consts の melody.full_consts の外（melody_full.head_consts の道具だけの決まり＝数）
RANGES = {'bpm': (1.0, 2000.0), 'n': (1, 10 ** 7), 'lv': (-2, M.LV_TOP), 'pn': (0, len(M.PN_BINS) - 1)}   # 番号にしない列の値の範囲


def log_print(msg):
    print(msg, flush=True)


def _ro(p):
    return sqlite3.connect(f'file:{Path(p).as_posix()}?mode=ro', uri=True)


def _info(con):
    return {k: json.loads(v) for k, v in con.execute('SELECT k, v FROM info')}


def _chain_problems(info, max_chain):
    out = []
    if info.get('max_chain') != max_chain or (info.get('chain') or {}).get('max_chain') != max_chain:
        out.append(f'つながりを切った長さが {max_chain} でない（表 {info.get("max_chain")}・{(info.get("chain") or {}).get("max_chain")}）'
                   f'→ tools/library_build/melody_full.py --max-chain {max_chain} で作る')
    return out


def _version_problems(path, info):
    out = []
    why = M.box_problem(path)
    if why:
        out.append(why)
    if info.get('index') != M.INDEX_VER:
        out.append(f'索引の版が合わない（表 {info.get("index")}・この版は {M.INDEX_VER}）')
    return out


def src_problems(src, max_chain=MAX_CHAIN):
    """元の表（melody_full.py --out）を配る表の元に使えない訳の並び（空なら使える）"""
    p = Path(src)
    if not p.is_file():
        return [f'元の表が無い（{p}）']
    try:
        con = _ro(p)
        try:
            info = _info(con)
            tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        finally:
            con.close()
    except (sqlite3.Error, ValueError) as e:
        return [f'元の表が読めない（{e}）']
    if 'dist' in info or 'shapes_t' in tables:
        return ['元の表がもう配布の形（make_box_dist.py で作った物）＝melody_full.py --out の表を渡す']
    return _version_problems(p, info) + _chain_problems(info, max_chain)


def _key(r):
    """行（COLS の順）→ melody_full.write_shapes の並べ方の鍵（(ioi, hands, mask, iv, bpm, a, b, omask, oiv, dseq, acc) の字）"""
    _, ioi, hands, mask, iv, bpm, a, b, _n, omask, oiv, dseq, acc, _lv, _pn = r
    return tuple('' if v is None else str(v) for v in (ioi, hands, mask, iv, bpm, a, b, omask, oiv, dseq, acc))


def make(src, out, max_chain=MAX_CHAIN, log=log_print):
    """元の表 → 配る表（out）→ 書いた info。元の表を使えなければ SystemExit"""
    t0 = time.time()
    bad = src_problems(src, max_chain)
    if bad:
        raise SystemExit('元の表を使えない:\n  ' + '\n  '.join(bad))
    src, out = Path(src), Path(out)
    if src.resolve() == out.resolve():
        raise SystemExit('元の表と同じ場所には書かない（--out を変える）')
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + '.tmp')
    tmp.unlink(missing_ok=True)
    s = _ro(src)
    o = sqlite3.connect(tmp)
    try:
        o.execute(f'PRAGMA page_size = {PAGE}')
        o.execute('PRAGMA journal_mode = OFF')
        o.execute('PRAGMA synchronous = OFF')
        info = _info(s)
        cols = [r[1] for r in s.execute('PRAGMA table_info(shapes)')]
        if tuple(cols) != COLS:
            raise SystemExit(f'元の表の列が決まった物でない: {cols}')
        o.execute('CREATE TABLE info (k TEXT PRIMARY KEY, v TEXT)')
        dicts = {nm: {} for nm in dict.fromkeys(DICT.values())}
        for nm in dicts:   # 宣言の型を書かない＝字・数・NULL を元のまま（字は字・REAL は REAL）
            o.execute(f'CREATE TABLE dict_{nm} (id INTEGER PRIMARY KEY, s{" UNIQUE" if nm in KEY_DICTS else ""})')
        o.execute('CREATE TABLE shapes_t (' + ', '.join(f'{c} {DECL.get(c, "INTEGER" if c in DICT else "TEXT")}' for c in COLS) + ')')
        rows = []
        for r in s.execute('SELECT ' + ', '.join(COLS) + ' FROM shapes ORDER BY id'):
            r = list(r)
            for i, c in enumerate(COLS):
                nm = DICT.get(c)
                if nm and r[i] is not None:
                    d = dicts[nm]
                    v = d.get(r[i])
                    if v is None:
                        v = d[r[i]] = len(d) + 1
                    r[i] = v
            rows.append(r)
        for nm, d in dicts.items():
            o.executemany(f'INSERT INTO dict_{nm} (id, s) VALUES (?, ?)', [(v, k) for k, v in d.items()])
        o.executemany('INSERT INTO shapes_t VALUES (' + ','.join('?' * len(COLS)) + ')', rows)
        sel, joins = [], []
        for c in COLS:   # LEFT JOIN＝NULL の列は NULL のまま・使わない列の辞書は SQLite が引かない（主キーで 1 行）
            if c in DICT:
                joins.append(f'LEFT JOIN dict_{DICT[c]} d_{c} ON d_{c}.id = t.{c}')
                sel.append(f'd_{c}.s AS {c}')
            else:
                sel.append(f't.{c} AS {c}')
        o.execute('CREATE VIEW shapes AS SELECT ' + ', '.join(sel) + ' FROM shapes_t t ' + ' '.join(joins))
        for name, col in INDEXES:
            o.execute(f'CREATE INDEX {name} ON shapes_t (ioi, {col}) WHERE {col} IS NOT NULL')
        info = {k: v for k, v in info.items() if k in INFO_KEYS}
        info['dist'] = {'version': DIST_VERSION, 'made_at': time.strftime('%Y-%m-%dT%H:%M:%S'), 'rows': len(rows),
                        'dicts': {nm: len(d) for nm, d in dicts.items()}}
        o.executemany('INSERT INTO info VALUES (?,?)', [(k, json.dumps(v, ensure_ascii=False)) for k, v in info.items()])
        o.commit()
        o.execute('VACUUM')   # ANALYZE はしない（測った問い合わせの道のまま）
    finally:
        o.close()
        s.close()
    try:
        os.replace(tmp, out)
    except PermissionError:
        raise SystemExit(f'前の表を使っているプロセスがあって置き換えられない（アプリ等を閉じてから）。作った物は {tmp}')
    log(f'できた: 行 {len(rows)}・辞書 {info["dist"]["dicts"]}・{src.stat().st_size / 1e6:.1f}MB → {out.stat().st_size / 1e6:.1f}MB・'
        f'{time.time() - t0:.0f} 秒 → {out}')
    return info


def problems(path, max_chain=MAX_CHAIN, deep=True):
    """配る表（make の out）を配布物に入れられない訳の並び（空なら入れてよい）: 版（今のコードと同じ）・配布の形の版・切った長さ・辿れる物が無い
    （表・列・info の項目・字の形・値の範囲・行の順）。deep＝行の順も見る（全部の行を読む・数秒）"""
    p = Path(path)
    if not p.is_file():
        return [f'配る手本の箱の表が無い（{p}）']
    try:
        con = _ro(p)
    except sqlite3.Error as e:
        return [f'配る手本の箱の表が読めない（{e}）']
    out = []
    try:
        info = _info(con)
        out += _version_problems(p, info) + _chain_problems(info, max_chain)
        if (info.get('dist') or {}).get('version') != DIST_VERSION:
            out.append(f'配布の形の版が合わない（表 {(info.get("dist") or {}).get("version")}・この版は {DIST_VERSION}）→ make_box_dist.py で作り直す')
            return out
        objs = {(t, n) for t, n in con.execute("SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'")}
        want = ({('table', 'info'), ('table', 'shapes_t'), ('view', 'shapes')} | {('table', f'dict_{nm}') for nm in dict.fromkeys(DICT.values())}
                | {('index', n) for n, _ in INDEXES})
        if objs != want:
            out.append(f'表が決まった物でない（多い {sorted(objs - want)}・無い {sorted(want - objs)}）')
        cols = tuple(r[1] for r in con.execute('PRAGMA table_info(shapes)'))
        if cols != COLS:
            out.append(f'shapes の列が決まった物でない: {cols}')
        extra = set(info) - INFO_KEYS
        if extra:
            out.append(f'info に決まった物の外の項目がある: {sorted(extra)}')
        for k, v in info.items():   # 見出しの値は数・決まった字だけ（曲・作者・場所の字を入れない）
            if k == 'optout':   # 作者の断りの記録の指紋と数（melody_full.py の --optout・tools/library_build/optout.py）
                if not OPT.stamp_ok(v):
                    out.append('info の optout が決まった形（指紋と数）でない')
            elif k not in ('kind', 'built_at', 'dist', 'consts') and not _plain_nums(v):
                out.append(f'info の {k} に数の外の値がある')
        dist = info.get('dist') or {}
        if not (isinstance(info.get('built_at'), str) and DATE.fullmatch(info['built_at'])) or not (
                isinstance(dist.get('made_at'), str) and DATE.fullmatch(dist['made_at'])) or not _plain_nums({k: v for k, v in dist.items() if k != 'made_at'}):
            out.append('info の作った日・配布の形の印が決まった形でない')
        consts = info.get('consts') if isinstance(info.get('consts'), dict) else {}
        known = json.loads(json.dumps(M.full_consts()))
        if set(consts) - set(known) - set(CONST_MORE) or any(not _plain_nums(consts[k]) for k in CONST_MORE if k in consts) or any(
                consts.get(k) != v for k, v in known.items()):
            out.append('info の consts が決まった物でない（melody.full_consts と道具だけの決まり）')
        for c, fk in TEXT.items():   # 字の列は決まった形だけ（番号の列は辞書・字の列は表の字）
            fm = FORMATS[fk]
            if c in DICT:
                vals = con.execute(f'SELECT s FROM dict_{DICT[c]}').fetchall()
                lost = con.execute(f'SELECT COUNT(*) FROM shapes_t t LEFT JOIN dict_{DICT[c]} d ON d.id = t.{c} '
                                   f'WHERE t.{c} IS NOT NULL AND d.id IS NULL').fetchone()[0]
                if lost:
                    out.append(f'列 {c} の番号に辞書に無い物がある（{lost}）')
            else:
                vals = con.execute(f'SELECT DISTINCT {c} FROM shapes_t WHERE {c} IS NOT NULL').fetchall()
            bad = [v for (v,) in vals if not (isinstance(v, str) and fm.fullmatch(v))]
            if bad:
                out.append(f'列 {c} に決まった形でない字がある（{len(bad)}・例 {str(bad[0])[:40]!r}）')
        for c, (lo, hi) in RANGES.items():
            t, mn, mx, nn = con.execute(f'SELECT GROUP_CONCAT(DISTINCT typeof({c})), MIN({c}), MAX({c}), SUM({c} IS NULL) FROM shapes_t').fetchone()
            want_t = 'real' if c == 'bpm' else 'integer'
            if t != want_t or nn or mn < lo or mx > hi:
                out.append(f'列 {c} の値が決まった範囲でない（型 {t}・{mn}〜{mx}・NULL {nn}）')
        if deep:
            last, n = None, 0
            for r in con.execute('SELECT ' + ', '.join(COLS) + ' FROM shapes ORDER BY id'):
                k = _key(r)
                if last is not None and not last < k:
                    out.append(f'行が中身の順でない（id {r[0]}）＝元の順が残っているかもしれない')
                    break
                last, n = k, n + 1
            if n and n != info.get('rows'):
                out.append(f'行の数が見出しと違う（{n}・見出し {info.get("rows")}）')
    except (sqlite3.Error, ValueError, TypeError) as e:
        out.append(f'配る手本の箱の表を確かめられない（{e}）')
    finally:
        con.close()
    return out


def _plain_nums(v):
    if isinstance(v, bool) or v is None:
        return True
    if isinstance(v, (int, float)):
        return True
    if isinstance(v, list):
        return all(_plain_nums(x) for x in v)
    if isinstance(v, dict):
        return all(isinstance(k, str) and len(k) <= 20 and re.fullmatch(r'[A-Za-z0-9_\-]+', k) and _plain_nums(x) for k, x in v.items())
    return False


def _rows(p):
    con = _ro(p)
    try:
        yield from con.execute('SELECT ' + ', '.join(COLS) + ' FROM shapes ORDER BY id')
    finally:
        con.close()


def _keys(src):
    """読む側の鍵の全部 {手がかり: [鍵]}（melody._Lazy.rows の鍵の形＝(((打点の間, 両手 if BOX_HANDS else ()), BOX_HITS), 並び)）"""
    con = _ro(src)
    out = {}
    try:
        for cue, (_, col, _v) in M.FULL_CUES.items():
            ks = []
            seen = set()
            for ioi, hands, k in con.execute(f'SELECT DISTINCT ioi, hands, {col} FROM shapes WHERE {col} IS NOT NULL ORDER BY 1, 2, 3'):
                key = (((tuple(json.loads(ioi)), tuple(json.loads(hands)) if M.BOX_HANDS else ()), M.BOX_HITS),
                       k if cue == 'd' else tuple(json.loads(k)))
                if key not in seen:
                    seen.add(key)
                    ks.append(key)
            out[cue] = ks
    finally:
        con.close()
    return out


def _lazy(p):
    """読む側（melody._Lazy）と同じ問い合わせで引く口（表ごとにつなぐ）"""
    con = sqlite3.connect(f'file:{Path(p).as_posix()}?mode=ro', uri=True, check_same_thread=False)
    info = _info(con)
    cols = {r[1] for r in con.execute('PRAGMA table_info(shapes)')}
    why = M._index_why(con, info, cols)
    if why:
        con.close()
        raise SystemExit(f'索引で引けない（{Path(p).name}・{why}）')
    return M._Lazy(con, info, cols)


def check(src, out, log=log_print):
    """元と配る表で答えが同じか → 違った所の並び（空なら同じ）"""
    t0 = time.time()
    bad = []
    n = 0
    try:
        for x, y in zip(_rows(src), _rows(out), strict=True):
            if x != y or [type(v) for v in x] != [type(v) for v in y]:
                bad.append(f'行が違う（id {x[0]}）')
                break
            n += 1
    except ValueError:
        bad.append('行の数が違う')
    log(f'  全部の行（読む側から見た全部の列・型まで）: {n} 行{"・同じ" if not bad else ""}（{time.time() - t0:.0f} 秒）')
    a, b = _info(_ro(src)), _info(_ro(out))
    if {k: v for k, v in a.items() if k in INFO_KEYS} != {k: v for k, v in b.items() if k != 'dist'}:
        bad.append('info が元と違う（dist の外）')
    t1 = time.time()
    M.forget()
    try:
        tb = M.load(out)   # 作り直しと同じ読み方で読めるか（索引の道・知らせが無い）
        if tb.get('lazy') is None or tb.get('notes'):
            bad.append(f'melody.load が索引の道で読めない（{tb.get("notes")}）')
    finally:
        M.forget()   # melody.load は表を 1 つだけ覚える（前の表を閉じる）＝比べは表ごとにつなぐ
    la, lb = _lazy(src), _lazy(out)
    try:
        nq = nr = 0
        for cue, ks in _keys(src).items():
            for k in ks:
                ra, rb = la.rows(cue, k), lb.rows(cue, k)
                la.cache.clear()
                lb.cache.clear()
                nq += 1
                nr += len(ra)
                if ra != rb:
                    bad.append(f'読む側の問い合わせの答えが違う（{cue} {k}）')
                    break
        log(f'  読む側の問い合わせ（melody._Lazy.rows・3 つの索引の全部の鍵）: {nq} 鍵・{nr} 行{"・同じ" if not bad else ""}'
            f'（{time.time() - t1:.0f} 秒）')
    finally:
        la.close()
        lb.close()
    return bad


def _default_src():
    from automap import config
    v = config.load().get('melody_box')
    if isinstance(v, str) and v.strip() and Path(v.strip()).is_file():
        p = Path(v.strip())
        con = _ro(p)
        try:
            if 'dist' not in _info(con):
                return p
        finally:
            con.close()
    raise SystemExit('--src（melody_full.py --out の表）を渡す（設定の melody_box が無いか、もう配布の形）')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', help='元の表（melody_full.py --out・省略は設定の melody_box）')
    ap.add_argument('--out', help='配る表（省略は元と同じフォルダの melody-box.sqlite）')
    ap.add_argument('--max-chain', type=int, default=MAX_CHAIN, help=f'元の表のつながりを切った長さ（既定 {MAX_CHAIN}）')
    ap.add_argument('--no-check', action='store_true', help='元と同じ答えになるかを確かめない')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    src = Path(a.src) if a.src else _default_src()
    out = Path(a.out) if a.out else src.parent / M.BOX_FILE
    make(src, out, a.max_chain)
    bad = problems(out, a.max_chain)
    if bad:
        print('配れない:\n' + '\n'.join('  ' + b for b in bad))
        raise SystemExit(1)
    print('辿れる物が無い・版と切った長さが合う')
    if not a.no_check:
        print('元と同じ答えになるかを確かめる:')
        bad = check(src, out)
        if bad:
            print('違った:\n' + '\n'.join('  ' + b for b in bad))
            raise SystemExit(1)
        print('全部同じ')


if __name__ == '__main__':
    main()
