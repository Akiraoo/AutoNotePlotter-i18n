# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""曲の終わりを詰める（2026-12-21 利用者「NLM に曲の最後の無音の所を切り捨てる機能を入れたので、ANP にも。譜面を開いた状態で後ろを切り捨てる」・
docs/アプリ仕様.md 28 節）の計算。アプリ（app/tail.py・app/server.py の chart）・書き出し（automap/bs_export.py）・作り直し（compose）が使う。

NLM（Non-Linear Mapper Oz-Co2版・GPLv3）の js/audio/song-tail.js の写し（元のコミットは `ef9f13c`・`7b01f2a`・2026-12-21。画面の側の
計算＝切る所の選び方・波形は app/static/js/tailcalc.js）。持ち方も NLM と同じ:
- 元の音源のファイルは変えない。切る所は結果のファイルの Music の区間 `musicSegs`（[{beat, off, dur}]・null＝切っていない 1 本）の終わりを
  縮めた形。フェードアウトは曲のノードの `graph.song.fadeOut`（秒・0 はキー無し）で、いつも曲の終わりの手前に掛かる。
- 「詰めてある」は区間の形で決める（is_trimmed）＝NLM で詰めた物も、NLM で Music の右端を縮めた物も同じ。

時刻は 2 通り: **曲頭からの秒**（拍 0 からの秒・NLM の画面・song.egg の秒）と**元の音源の秒**（ANP の画面の目盛り＝曲頭からの秒 − 無音追加）。
ここの区間・終わりは曲頭からの秒、state と app/tail.py が画面へ渡す時に元の音源の秒へ直す。
"""
import math

KEEP = 2                 # 最後の物の終わりから必ず残す秒（AutoModder の Cold End は 2 秒以上を求める・NLM の TAIL_KEEP）
FADE_MAX = 5             # フェードアウトの秒の上限（NLM の FADE_MAX）
EPS = 1e-6
TRIM_MIN = 0.02          # 元の音源の終わりよりこれより短ければ「詰めてある」（NLM の isTrimmed）
SHIFT_MAX = 0.005        # 拍の時刻と元の音源の秒の対応が一定とみる幅（秒・これより違えば Music をずらしてある）


# ---- 区間（NLM の song-tail.js の endOf・fullSegs・isTrimmed・cutSegs・lowest・fadeSpan） ----

def end_of(segs):
    """区間の終わりの秒の一番後ろ（曲の終わり）。区間が無ければ 0"""
    return max([s['at'] + s['dur'] for s in segs] or [0])


def full_segs(segs, off0, dur):
    """詰める前の形: 一番後ろで鳴り終わる区間を、元の音源の終わりまで延ばした区間の並び（その続きの音を別の区間が使っていれば、その手前まで
    ＝同じ音を 2 回鳴らさない）。音源の終わりより後ろまで延ばしてあれば音源の終わりまでに直す。off0＝曲のノードの offset・dur＝元の音源の長さ"""
    if not segs:
        return []
    i = 0
    for j, s in enumerate(segs):
        if s['at'] + s['dur'] > segs[i]['at'] + segs[i]['dur'] + EPS:
            i = j
    src = off0 + segs[i]['off']
    end, lim = src + segs[i]['dur'], dur
    for j, o in enumerate(segs):
        os_ = max(0, off0 + o['off'])
        if j != i and os_ >= end - 1e-3:
            lim = min(lim, os_)
    d = lim - src
    return [{**s, 'dur': d} if j == i and d > 0 else dict(s) for j, s in enumerate(segs)]


def is_trimmed(segs, off0, dur):
    """今、曲の終わりが詰めてあるか（右端を手で縮めた・後ろの区間を消した時も）"""
    return bool(segs) and end_of(full_segs(segs, off0, dur)) - end_of(segs) > TRIM_MIN


def cut_segs(segs, x):
    """曲頭から x 秒で切った区間の並び: 後ろの区間は消し、またぐ区間は縮める（at は外す＝musicSegs にそのまま入る形）"""
    out = []
    for s in segs:
        n = x - s['at']
        if n > EPS:
            out.append({**{k: v for k, v in s.items() if k != 'at'}, **({'dur': num(n)} if n < s['dur'] else {})})
    return out


def end_after(segs, x):
    """x 秒で切った後の曲の終わり（区間の間＝音の無い所で切れば、その前の区間の終わり）"""
    return max([min(s['at'] + s['dur'], x) for s in segs if x - s['at'] > EPS] or [0])


def lowest(last):
    """これより前では切れない秒: 最後の物の終わり（last・無ければ None）から KEEP 秒。計算の端数・書き出しの 1ms の丸めで 2 秒を割らないよう、
    1/100 秒だけ足す"""
    return KEEP if last is None else math.ceil((last + KEEP) * 100 - 1e-4) / 100 + 0.01


def last_allowed(end):
    """終わりが end 秒の曲で、最後の物があってよい一番後ろの秒（lowest の逆＝ここまでなら lowest(最後の物) が end を越えない）"""
    return math.floor((end - 0.01) * 100 + 1e-3) / 100 - KEEP


def fade_span(end, sec):
    """曲の終わり end の手前 sec 秒のフェードの範囲 (始まり, 終わり)。0 なら None。曲より長ければ曲の頭から"""
    return (max(0, end - sec), end) if sec > 0 and end > 0 else None


def num(v):
    """JSON に書く数（NLM と同じ＝整数なら小数点なし・計算の端数は 1/1000000 秒で切る）"""
    v = round(float(v), 6)
    return int(v) if v.is_integer() else v


# ---- 結果のファイル（.nlmf）から ----

def fade_of(proj):
    """フェードアウトの秒（NLM の getSongFade: 数でない・0 以下は 0・上限 FADE_MAX）"""
    from . import bs_export as bs
    f = bs.js_tonum((bs.song_node(proj) or {}).get('fadeOut') or 0)
    return min(f, FADE_MAX) if math.isfinite(f) and f > 0 else 0


def segs_of(proj, dur):
    """今の区間に、頭の秒 at（曲頭から）を足した物（NLM の tailSegs）→ (区間, 曲のノードの offset)。形が違えば bs_export.BsExportError"""
    from . import bs_export as bs
    t = bs.Tempo(proj)
    return [{**s, 'at': t.sec(s['beat'])} for s in bs.msegs(proj, dur)], bs.song_off(bs.song_node(proj))


def song_fade(proj, dur):
    """書き出しのフェードの範囲（曲頭からの秒・NLM の songFade）か None"""
    return fade_span(end_of(segs_of(proj, dur)[0]), fade_of(proj))


def same_time(segs, off0):
    """拍の時刻と元の音源の秒の対応が曲の全部で一定か（Music を並べ替えていない・ずらしていない。途中を切っただけなら一定）＝ANP は
    元の音源の秒＝拍の時刻 − 無音追加 で全部を計算する"""
    lead = max(0, -off0)
    return all(abs(off0 + s['off'] - s['at'] + lead) <= SHIFT_MAX for s in segs)


def state(proj, dur):
    """画面へ渡す今の様子（時刻は元の音源の秒）→ {ok, on, cut, end, fade, full} か None（音源の長さが分からない）。ok＝ANP で扱える形・on＝詰めてあるか
    フェードがある（NLM の tailOn）・cut＝終わりを詰めてある・end＝曲の終わり・full＝詰めていない時の曲の終わり"""
    from . import bs_export as bs
    if not dur:
        return None
    try:
        segs, off0 = segs_of(proj, dur)
    except bs.BsExportError:
        return {'ok': False, 'on': False, 'cut': False, 'end': num(dur), 'fade': 0, 'full': num(dur)}
    if proj.get('tempoParts') or not segs or not bs.song_node(proj) or not same_time(segs, off0):
        return {'ok': False, 'on': False, 'cut': False, 'end': num(dur), 'fade': 0, 'full': num(dur)}
    lead, fade, cut = max(0, -off0), fade_of(proj), is_trimmed(segs, off0, dur)
    full = end_of(full_segs(segs, off0, dur)) - lead
    end = min(end_of(segs) - lead, full)
    return {'ok': True, 'on': cut or fade > 0, 'cut': cut, 'end': num(end), 'fade': num(fade), 'full': num(full)}


# ---- 作り直し（compose）: 切った所の KEEP 秒前より後ろに新しく打たない ----

def hit_limit(proj, dur):
    """新しく打ってよい一番後ろの拍（詰めていない・区間が読めなければ None＝今までどおり曲の終わりまで）"""
    if not proj.get('musicSegs'):   # 切っていない 1 本
        return None
    from . import bs_export as bs
    try:
        segs, off0 = segs_of(proj, dur)
    except bs.BsExportError:
        return None
    if not is_trimmed(segs, off0, dur):
        return None
    return max(0.0, bs.Tempo(proj).beat(max(0.0, last_allowed(end_of(segs)))))


# 報告の行（次の作り直しが読む＝parse_line。形を変えたら parse_line とテストも直す）: 詰めている間に作った譜面は、拍 X より後ろを打っていない。
# 後で曲の長さを元に戻した（切る所を後ろへ動かした）時、「変えた所だけ」でもそこを新しく作る所に数えるため
LINE = '- 曲の終わりを詰めてある: 拍 '


def report_line(limit, now):
    """limit＝ここより後ろをまだ打っていない拍（None＝行なし）・now＝今も詰めてあるか（偽＝元の長さに戻した後に、一部だけを作り直した）"""
    if limit is None:
        return ''
    return LINE + (f'{limit:.3f} より後ろには新しく打っていない（切る所の {KEEP} 秒前まで・残したノーツはそのまま）' if now else
                   f'{limit:.3f} より後ろは、詰めていた時に作ったままでまだ打っていない（次に曲の全部を作り直すと打つ）')


def parse_line(md):
    """報告 → ここより後ろをまだ打っていない拍（行が無ければ None）"""
    for ln in (md or '').splitlines():
        if ln.startswith(LINE):
            try:
                return float(ln[len(LINE):].split(' ', 1)[0])
            except ValueError:
                return None
    return None
