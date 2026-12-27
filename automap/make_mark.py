# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""作り方の印（2026-11-28）: 置き方の作り方（--drum-map・--melody-box＝新しい作り・同じ日からアプリの作り直しの既定・2026-11-30 から
くり返しのセット --rep-sets も）を報告の 1 行に書き、次の作り直しとアプリの
未反映の知らせが読む。前の版と作り方が違う時は「曲の全体の設定を変えた」時と同じに扱う（前の譜面に寄せない＝NLM で直した所・固定・
そのまま残す・「ここから」は今まで通り残す）。前は前の作りの譜面に新しい作りの「変えた所だけ」をかけると、両手は新しく・置き方は前に
半分寄せた混ざった譜面になり（前のまま BURN 55.9%・U&I 54.9%・桃源郷 72.0%）、知らせも出なかった。

軽い部品（標準ライブラリだけ・アプリのサーバーが読む）。手本の箱の表は見出し（info）だけを読む。
報告の行の形（LINE・text の字）は作る側が読む＝変えたらテスト（tests/test_compose_regen.py・test_versions.py）も直す。
"""
import json
import re
import sqlite3
from pathlib import Path

LINE = '- 作り方: '   # 報告の行の頭（compose が書く・of_report が読む）
OLD = '前の作り（ドラムの種類で両手・手本の箱は使わない）'   # 新しい作りを 1 つも使わない＝この印より前の版の報告（行が無い）も同じ
# compose の引数 → 字（並びはこの順）。ドラムの種類で段・ドラムの型でテーマを切り替え・同じ曲の中のメロディの組（--drum-rows・--drum-switch・
# --melody-self）は 2026-11-28 に除いた（前の版の報告にその字があれば、今の作りと違う＝前の譜面に寄せない）
FLAGS = (('drum_map', 'ドラムの種類で両手（--drum-map）'),
         ('rep_sets', 'くり返しのセット（--rep-sets）'))   # 2026-11-30 から（automap/nest.py・docs/方針.md 6.50）＝この字の無い前の版の報告とは違う作り


def box_text(path):
    """手本の箱の表 → 字（名前・表の版・作った日・場所の数）。無い・読めない・形の版が違う表は None（compose は箱を使わない）"""
    if not path:
        return None
    p = Path(path)
    try:
        con = sqlite3.connect(f'file:{p.as_posix()}?mode=ro', uri=True)
        try:
            info = {k: json.loads(v) for k, v in con.execute('SELECT k, v FROM info')}
        finally:
            con.close()
    except (sqlite3.Error, OSError, ValueError):
        return None
    from .melody import VERSION   # 形の版が違う表は melody.load が断る（箱を使わない）＝印にも書かない
    if info.get('version') != VERSION:
        return None
    more = '・'.join(x for x in (f'表の版 {info.get("version")}', str(info.get('built_at') or ''),
                                  f'場所 {info["places"]}' if info.get('places') is not None else '') if x)
    return f'手本の箱（{p.name}・{more}）'


DBL = '両手も量に合わせる（--dbl-scale）'   # 量の目安で打点を増やした倍率に両手も（2026-11-28 利用者が採用・既定は入り）＝この字の無い前の版の報告とは違う作り


def _trial(erun=0.0, echo=0.0, follow=0.0, follow_echo=False, ease_inner=None):
    """試しの切り替え（2026-11-28・どれも既定は切＝字も無い）→ 字の並び"""
    out = []
    if erun or echo:
        out.append(f'速い所の片手・反転を外す（--erun-min-sec {erun:g}・--echo-min-sec {echo:g}）')
    if follow:
        out.append(f'箱の型どおり ×{follow:g}（--box-follow' + ('・--box-follow-echo' if follow_echo else '') + '）')
    if ease_inner and ease_inner != 'out31':
        out.append(f'軽くする時の下げ先 {ease_inner}（--ease-inner）')
    return out


def text(drum_map=False, melody_box=None, dbl_scale=False, rep_sets=False, **trial):
    """作り方 → 報告の行の字（新しい作りが無ければ OLD）。dbl_scale＝量の目安で両手も増やす（新しい作りの時だけ字に入れる＝前の作りの字は OLD のまま）"""
    on = {'drum_map': drum_map, 'rep_sets': rep_sets}
    parts = [t for k, t in FLAGS if on[k]]
    box = box_text(melody_box)
    if box:
        parts.append(box)
    if parts and dbl_scale:
        parts.append(DBL)
    if parts:
        parts += _trial(**trial)
    return '・'.join(parts) or OLD


def of_args(a):
    """compose の引数（argparse の答え）→ 字"""
    return text(drum_map=getattr(a, 'drum_map', None), melody_box=getattr(a, 'melody_box', None), dbl_scale=getattr(a, 'dbl_scale', True),
                rep_sets=bool(getattr(a, 'rep_sets', False)),
                erun=getattr(a, 'erun_min_sec', 0.0) or 0.0, echo=getattr(a, 'echo_min_sec', 0.0) or 0.0, follow=getattr(a, 'box_follow', 0.0) or 0.0,
                follow_echo=bool(getattr(a, 'box_follow_echo', False)), ease_inner=getattr(a, 'ease_inner', None))


def of_argv(argv):
    """compose の引数の並び（アプリの library.melody_extra の答え）→ 字"""
    argv = list(argv)

    def val(k, default=None):
        return argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else default
    num = lambda k: float(val(k, 0) or 0)
    return text(drum_map='--drum-map' in argv, melody_box=val('--melody-box'), dbl_scale='--no-dbl-scale' not in argv,
                rep_sets='--rep-sets' in argv,
                erun=num('--erun-min-sec'), echo=num('--echo-min-sec'), follow=num('--box-follow'), follow_echo='--box-follow-echo' in argv,
                ease_inner=val('--ease-inner'))


def of_report(md):
    """報告の中身 → 作り方の字（行が無い・報告が無い＝この印より前の版＝OLD）"""
    for ln in (md or '').splitlines():
        if ln.startswith(LINE):
            return ln[len(LINE):].strip()
    return OLD


def line(t):
    return LINE + t


SHORT = (('--drum-map', 'ドラムの両手'), ('--rep-sets', 'くり返しのセット'), ('--drum-rows', 'ドラムの段'), ('--drum-switch', 'ドラムの型で切り替え'),
         ('--melody-self', 'メロディの組'), ('手本の箱（', '手本の箱'), ('--dbl-scale', '両手も量に'), ('--erun-min-sec', '速い所の片手'),
         ('--box-follow', '箱の型どおり'), ('--ease-inner', '下げ先'))   # 除いた 3 つも前の版の報告の字を読むために残す


def short(t):
    """作り方の字 → 画面の短い言い方（「ドラムの両手・手本の箱」・前の作り）"""
    if t == OLD:
        return '前の作り'
    return '・'.join(s for k, s in SHORT if k in (t or '')) or t


_BOX_DATA = re.compile(r'(手本の箱（[^（）]*?・表の版 \d+)(?:・\d{4}-\d\d-\d\d)?(?:・場所 \d+)?）')


def core(t):
    """作り方の字 → 比べる字: 手本の箱の表の作った日・場所の数を外す（2026-12-27）。元の譜面を見直して表を作り直しただけ（作り方の版は同じ）なら
    作り方は同じ＝知らせを出さず、前の譜面にも寄せる。作り方を変えた時は表の版（melody.VERSION）を上げる"""
    return _BOX_DATA.sub(r'\1）', t or '')


def changed(was, now):
    """前の版の作り方 was と今の作り方 now → 画面・報告の言い方（同じなら None・表の中身だけの違いも同じ＝core）: 新しくなった（前の作りから）・変わった"""
    if core(was) == core(now):
        return None
    return '作り方が新しくなった' if was == OLD else '作り方が変わった'
