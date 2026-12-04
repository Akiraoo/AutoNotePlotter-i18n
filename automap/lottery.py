"""くじで型を選ぶ（試し・2026-11-16 利用者・docs/ライブラリ仕様.md 6.13）。compose の `--pick lottery`（既定は今の選び方＝style.pick）。

利用者「曲の組み立て（くり返し・テーマの使い回し）はそのまま、その中に入れる型は、ある程度混ざった候補から曲を元にしたくじで選ぶ。
同じ曲を入れれば同じ結果。盛り上がりで珍しい型が出る。2 割（→ 1 割）ほどは曲に合うかを見ない外れを混ぜて意外性を。主テーマは外れを引かない」。
- 種は元の音源の中身（`audio_seed`＝ファイルの中身の sha256・無ければ曲の名前の種 style.habit_seed）。
- くじは場所ごと（`draw`＝種と場所の名前から決まる乱数・曲の頭からの 1 本の列にしない＝1 か所の変更で後ろが全部変わらない）。
- 盛り上がりで箱を変える（`DEPTH`＝まとまりの盛り上がりの段階 → 使える珍しさの段・選んだ段 `level` で止める）。
- 箱＝その所で許した段の型のうち、置けない形（腕の交差・真ん中の段の中央 2 列）を除いた物。当たりは性格と曲の個性に近い上位 `BOX` 個
  （theme.fit）、外れは箱の全部（合い方を見ない）から。外れかどうかは場所ごとの値 u が `wild` 未満（10% の外れは 20% の外れに含まれる）。
"""
import hashlib
import os
import random
from pathlib import Path

from . import library_db

RARITY = library_db.RARITY
# まとまりの盛り上がりの段階（form の level 0〜3）→ 使える珍しさの段（RARITY の番号まで）。0 静か＝定番・よくある／1 ふつう＝＋やや珍しい／
# 2 盛り上がり＝＋珍しい／3 一番の山＝＋ごく珍しい。選んだ段（level）で止める
DEPTH = {0: 1, 1: 2, 2: 3, 3: 4}
BOX = 12      # 当たりの箱の大きさ（曲に合う上位）
WILD = 0.1    # 外れの割合の既定（利用者・10% と 20% を比べてから決める）
POP = 0.15    # 当たりの箱を決める時のよく使われる型の重み（style.pick と同じ）
_SEEDS = {}


def audio_seed(path):
    """元の音源の中身 → 種（int）。読めなければ None"""
    try:
        st = os.stat(path)
    except (OSError, TypeError, ValueError):
        return None
    k = (str(path), st.st_size, st.st_mtime_ns)
    if k not in _SEEDS:
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                h.update(b)
        _SEEDS[k] = int(h.hexdigest()[:15], 16)
    return _SEEDS[k]


def draw(seed, *key):
    """種と場所の名前から決まる乱数（random.Random）"""
    d = hashlib.sha256(repr((seed,) + tuple(key)).encode('utf-8')).digest()
    return random.Random(int.from_bytes(d[:8], 'big'))


def depth(level, top):
    """その所の盛り上がりの段階 → 使える珍しさの段の番号（選んだ段 level で止める）"""
    return min(level, DEPTH.get(top if top is not None else 1, 2))


def placeable(cyc):
    """右手の形の型が置ける形か（腕の交差＝左端の列・真ん中の段の中央 2 列を含まない）"""
    return not any(x == 0 or (y == 1 and x in (1, 2)) for x, y, _ in cyc)


def rarity_index(lib):
    """書き出し（library_db.export_themes）→ {Theme.key(): 珍しさの段の番号}（片手の型は左右対称のテーマ・両手の組）"""
    out = {}
    for h in lib.get('hands') or []:
        c = tuple(map(tuple, h['cycle']))
        out[(c, c)] = RARITY.index(h.get('rarity') or h.get('freq'))
    for q in lib.get('pairs') or []:
        out[(tuple(map(tuple, q['a'])), tuple(map(tuple, q['b'])))] = RARITY.index(q.get('rarity') or q.get('freq'))
    return out


def candidates(lib):
    """くじの候補（2 曲以上・置ける形・珍しさの段が分かる型）→ ([Theme…], {Theme.key(): 段の番号})"""
    from . import theme
    rar = rarity_index(lib)
    return [th for th in theme.load_themes(lib, hand_min=2, pair_min=2) if th.key() in rar and placeable(th.a) and placeable(th.b)], rar


def level_counts(lib):
    """選んだ段ごとのくじの候補の数 [定番まで, よくあるまで, やや珍しいまで, 珍しいまで, ごく珍しいまで]（アプリの窓・止める判定・
    2026-11-17 くじに一本化）"""
    cands, rar = candidates(lib)
    return [sum(1 for th in cands if rar[th.key()] <= L) for L in range(len(RARITY))]


def pick(blocks, onsets, bpm, lib, seed, k, level, wild=WILD, sps=None, step=0, flat=False):
    """style.pick と同じ形 (記号 → Theme, 記号 → Theme の並び, {性格: [Theme…]}, 性格の順, 特徴, 傾き) と、くじの記録 [{性格, 枠, 外れ, 段, 型}]。
    level＝選んだ段（RARITY の番号）・step＝案 k の種のずらし・flat＝盛り上がりで段を下げない（区間の「ごく珍しい型まで」＝どの所も level まで）"""
    from . import form, style, theme
    chars = form.character(blocks)
    f = style.features(onsets, bpm)
    t = style.tilt(f)
    order = form.palette_order(blocks, chars)
    top = {}
    for b in blocks:
        c = chars[b.base]
        top[c] = max(top.get(c, 0), b.level)
    cands, rar = candidates(lib)
    used, pal, log = set(), {}, []
    for c in order:
        d = level if flat else depth(level, top.get(c))
        pool = [th for th in cands if rar[th.key()] <= d]
        want = style.want(theme.WANT[c], t, sps=sps)
        ranked = sorted(pool, key=lambda th: (theme.fit(th, want, POP), th.key()))
        pal[c] = []
        for i in range(k):
            u = draw(seed, 'wild', c, i, step).random()
            w = i > 0 and u < wild   # 主テーマ（各性格の 1 つ目）は外れを引かない
            src = list(pool if w else ranked[:BOX])
            draw(seed, 'pick', c, i, step, w).shuffle(src)
            got = next((th for th in src if th.key() not in used and all(theme._similar(th, o) < 0.6 for o in pal[c])), None) \
                or next((th for th in src if th.key() not in used), None) \
                or next((th for th in ranked if th.key() not in used), None) or (ranked[0] if ranked else None)
            if got is None:
                continue
            used.add(got.key())
            pal[c].append(got)
            log.append({'char': c, 'slot': i, 'wild': w, 'u': round(u, 4), 'depth': d, 'rarity': RARITY[rar[got.key()]], 'maps': got.maps,
                        'a': [list(s) for s in got.a], 'b': [list(s) for s in got.b]})
        if not pal[c]:   # 箱が空（型の少ない絞り込み）＝今の選び方の束から
            pal[c] = ranked[:k] or cands[:k]
    first, seq = form.palette_assign(blocks, chars, pal)
    return first, seq, pal, order, f, t, log


def bar_themes(blocks, mu, seq):
    """小節ごとのテーマ（form.mix_guides と同じ決まりで、変え方を通す前の Theme）→ {小節の番号: Theme}（報告の数え用）"""
    out = {}
    for b in blocks:
        ts = seq[b.base]
        seen, k = {}, 0
        for i in range(b.i0, b.i1):
            lab = mu['lab']['mel'][i] if b.vocal and mu['lab']['mel'][i] >= 0 else mu['lab']['acc'][i]
            if lab >= 0 and lab in seen:
                j = seen[lab]
            else:
                j = k % len(ts)
                k += 1
                if lab >= 0:
                    seen[lab] = j
            out[i] = ts[j]
    return out


ARROW = {0: '↑', 1: '↓', 2: '←', 3: '→', 4: '↖', 5: '↗', 6: '↙', 7: '↘', 8: '・'}


def _cyc(c):
    return ' '.join(f'{ARROW.get(d, "?")}{x}{y}' for x, y, d in c)


def _mmss(s):
    return f'{int(s // 60)}:{s % 60:04.1f}'


def wild_spans(lot, blocks, mu, seq, sec=None):
    """外れの型を使った小節のまとまり → [{拍 b0, b1, 秒 s0, s1, 性格, 珍しさ, 右手の型}]（同じ型が続く小節はまとめる）。sec＝拍 → 譜面の秒"""
    log = lot.get('log') or []
    info = {(tuple(map(tuple, x['a'])), tuple(map(tuple, x['b']))): x for x in log if x['wild']}
    bars = mu.get('bars') or []
    bt = bar_themes(blocks, mu, seq)
    out = []
    for i in sorted(bt):
        x = info.get(bt[i].key())
        if not x or i >= len(bars):
            continue
        b0 = bars[i]
        b1 = bars[i + 1] if i + 1 < len(bars) else b0 + 4
        if out and out[-1]['key'] == bt[i].key() and abs(out[-1]['b1'] - b0) < 1e-6:
            out[-1]['b1'] = b1
            out[-1]['bars'] += 1
            continue
        out.append({'key': bt[i].key(), 'b0': b0, 'b1': b1, 'bars': 1, 'char': x['char'], 'slot': x['slot'], 'rarity': x['rarity'],
                    'a': _cyc(x['a']), 'b': _cyc(x['b'])})
    for r in out:
        if sec:
            r['s0'], r['s1'] = sec(r['b0']), sec(r['b1'])
    return out


def report(lot, blocks, mu, seq, kimes, sec=None):
    """報告の行（くじの記録・小節のうち外れの型の割合・小節と決めの珍しさの内訳・外れの型を使った小節）。sec＝拍 → 譜面の秒（時刻を出す）"""
    log = lot.get('log') or []
    wild = {(tuple(map(tuple, x['a'])), tuple(map(tuple, x['b']))) for x in log if x['wild']}
    rar = {(tuple(map(tuple, x['a'])), tuple(map(tuple, x['b']))): x['rarity'] for x in log}
    bt = bar_themes(blocks, mu, seq)
    n = len(bt) or 1
    nw = sum(1 for t in bt.values() if t.key() in wild)
    by = {}
    for t in bt.values():
        r = rar.get(t.key(), '?')
        by[r] = by.get(r, 0) + 1
    kr = {}
    for k in kimes or []:
        r = (k.item or {}).get('rarity') or (k.item or {}).get('freq') or '?'
        kr[r] = kr.get(r, 0) + 1
    kw = sum(1 for k in kimes or [] if (k.item or {}).get('lottery_wild'))
    order = [r for r in RARITY if r in by] + [r for r in by if r not in RARITY]
    korder = [r for r in RARITY if r in kr] + [r for r in kr if r not in RARITY]
    return [f'- くじで選んだ（--pick lottery・種は{lot["src"]}・使える段は「{RARITY[lot["level"]]}」まで・外れ {lot["wild"]:.0%}）: '
            f'テーマの外れ {sum(1 for x in log if x["wild"])} / {len(log)}・外れの型の小節 {nw} / {len(bt)}（{nw * 100 / n:.0f}%）・'
            f'決めの外れ {kw} / {len(kimes or [])}',
            '- 小節のテーマの珍しさ: ' + '・'.join(f'{r} {by[r] * 100 / n:.0f}%' for r in order)
            + '／決めの珍しさ: ' + ('・'.join(f'{r} {kr[r]}' for r in korder) or 'なし'),
            '- くじのテーマ（性格ごと・枠の順）: ' + ' ／ '.join(
                f'{c} ' + '・'.join(f'{x["rarity"]}{"（外れ）" if x["wild"] else ""}' for x in log if x['char'] == c)
                for c in dict.fromkeys(x['char'] for x in log))] + [
            '- 外れの型を使った小節（拍・譜面の時刻・性格・珍しさ・右手の型 ／ 左手の型は左右反転して使う）: ' + ('・'.join(
                f'拍 {r["b0"]:g}〜{r["b1"]:g}' + (f'（{_mmss(r["s0"])}〜{_mmss(r["s1"])}）' if 's0' in r else '')
                + f' {r["char"]} {r["rarity"]} {r["a"]}' + (f' ／ {r["b"]}' if r['b'] != r['a'] else '')
                for r in wild_spans(lot, blocks, mu, seq, sec)) or 'なし')] + (
            ['- 外れの決め: ' + '・'.join(f'拍 {k.beats[0]:g}〜{k.beats[-1]:g}' + (f'（{_mmss(sec(k.beats[0]))}）' if sec else '')
                                          + f' {"右" if k.hand == 1 else "左"}手 {(k.item or {}).get("rarity") or ""} {_cyc(k.seq)}'
                                          for k in kimes or [] if (k.item or {}).get('lottery_wild'))]
            if any((k.item or {}).get('lottery_wild') for k in kimes or []) else [])


def song_seed(proj, fallback):
    """プロジェクト（.nlmf）の元の音源の中身から種（無い・読めなければ fallback）→ (種, 何から作ったか)"""
    from . import bs_export
    p = bs_export.audio_path(proj)
    s = audio_seed(p) if p and Path(p).exists() else None
    return (s, '元の音源の中身') if s is not None else (fallback, '曲の名前（元の音源を読めない）')
