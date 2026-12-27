# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""曲の終わりを詰める（2026-12-21 利用者「NLM に曲の最後の無音の所を切り捨てる機能を入れたので、ANP にも。実際に譜面を開いた状態で後ろを
切り捨てることができるように」・docs/アプリ仕様.md 28 節）。server.py の connect() が routes(ctx) を呼んでつなぐ（ctx＝server モジュール）。
画面は static/js/tail.js（下の帯「全体」の左の「✂ 終わりを詰める」と窓）・計算は automap/tail.py（NLM の song-tail.js の写し）。

- 書くのは結果のファイル（out/<曲>.intent-s1.nlmf）の `musicSegs`（終わりを縮めた形）と `graph.song.fadeOut`（秒・0 はキー無し）だけ＝NLM の
  「終わりを詰める」と同じ持ち方（どちらのアプリで詰めても、もう片方で詰めて見え、変える・元の長さに戻す事ができる）。元の音源のファイル・
  作業ファイル・ノーツは変えない。自動では切らない。
- 全部の難易度の一番後ろの物（ノーツ・ボム・壁・アーク・チェーン）の終わりから tail.KEEP 秒は必ず残す（ここでも確かめて断る）。
- 保存の仕方は njsbase と同じ（NLM で直された後のファイルなら書いた時の指紋は残さない＝「NLM で直された」の判定をそのままに）。書いた後の中身も
  履歴の同じ版とみなす（versions.adopt＝次の作り直しの前に「アプリの外で作り直した版」を控えない）。
- 作り直し・展開・書き出しの間（busy）は断る。開いてから結果のファイルが変わっていた時（stamp が違う）も断る。
- NLM で Music を並べ替え・ずらしてある（拍の時刻と元の音源の秒の対応が一定でない）曲は扱わない（ok が False・why に訳）。

時刻は全部、元の音源の秒（画面の上の目盛りと同じ・曲頭からの秒 − 無音追加）。
受け口:
  GET  /api/tail?file=   今の様子と、窓が要る物 → {file, exists, busy, ok, why, on, cut, end, fade, full（tail.state）, stamp,
                         segs（詰める前の区間 [{at, dur}]）, last（最後の物の終わり・無ければ null）, lo（これより前では切れない）,
                         lights（最後の物より後ろのライトの時刻）, prev_end（書き出しに繋がった試聴の区間の終わり・無ければ null）}
  POST /api/tail {file, cut, fade, stamp?}   cut の所で切る（full 以上なら切らない）・フェードアウト fade 秒 → {wrote, was, tail（tail.state）, stamp}
  POST /api/tail {file, restore: true, stamp?}   元の長さに戻す（フェードアウトも 0 に）
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from automap import nlmf  # noqa: E402
from automap import tail as TL  # noqa: E402
from automap.i18n import T  # noqa: E402  （画面に出る文・docs/開発メモ/多言語.md）

C = None   # server モジュール（out_file・busy・cli・song_seconds は呼ばれた時に読む）


def _bs():
    from automap import bs_export
    return bs_export


def _stamp(p):
    st = p.stat()
    return f'{st.st_mtime_ns}-{st.st_size}'   # 画面はそのまま返すだけ（JS の数では桁が落ちる＝文字）


def last_beat(flats):
    """難易度ごとのフラット（bs_export.open_diffs の形）→ 一番後ろの物の終わりの拍（NLM の lastObjectBeat・無ければ None）"""
    n, out = _bs().js_tonum, []

    def put(*vs):
        v = max((x for x in map(n, vs) if math.isfinite(x)), default=None)
        if v is not None:
            out.append(v)
    for f in flats:
        for o in (f.get('notes') or []) + (f.get('bombs') or []):
            put(o.get('beat'))
        for o in f.get('walls') or []:
            put(o.get('beat'), n(o.get('beat')) + max(0, n(o.get('dur') or 0)))
        for o in (f.get('arcs') or []) + (f.get('chains') or []):
            put(o.get('b'), o.get('tb') or 0)
    return max(out, default=None)


def _objects(proj, tempo):
    """全部の難易度の (一番後ろの物の終わりの秒（曲頭から）か None, ライトの秒の並び)。保存された一覧（フラット）とクリップの中身の両方を見る
    ＝合わないファイルでも、どちらかにある物を切らない"""
    bs = _bs()
    ds = bs.open_diffs(proj)[0]
    b = last_beat([f for d in ds.values() for f in (d['flat'], bs.flat_from_sections(d['sections']))])
    lights = [tempo.sec(x) for d in ds.values() for x in (bs.js_tonum(e.get('beat')) for e in d['flat']['lightEvents']) if math.isfinite(x)]
    return (None if b is None else tempo.sec(b)), lights


def _prev_end(proj, segs, off0, dur):
    """書き出しに繋がった試聴の区間（選曲画面で流れる所）の終わり（元の音源の秒）。無い・区間の頭が鳴らない所なら None"""
    bs = _bs()
    try:
        ig = bs.info_graph(proj)
        pid = bs.connected(ig, 'prev')
        if not pid:
            return None
        ib, _ = bs.info_base(proj, ig)
    except bs.BsExportError:   # INFO の図が古い形
        return None
    a, n = bs.numv(ib.get('_previewStartTime'), 0), bs.numv(ib.get('_previewDuration'), 0)
    on = any(max(0, off0 + s['off']) - TL.EPS <= a < min(dur, off0 + s['off'] + s['dur']) for s in segs)
    return a + n if on else None


def _why(proj, st):
    if st is None:
        return T('srv.tail.noLen', '曲の長さが分かりません（分けた音のフォルダの separate.json が読めません）')
    if not st['ok']:
        return T('srv.tail.moved', 'NLM で Music の並びを変えてあるので、NLM の［終わりを詰める］を使ってください')
    return ''


def _view(proj, dur):
    """窓が要る物（時刻は元の音源の秒）。扱えない形なら空"""
    bs = _bs()
    segs, off0 = TL.segs_of(proj, dur)
    lead, tempo = max(0, -off0), bs.Tempo(proj)
    full = TL.full_segs(segs, off0, dur)
    last, lights = _objects(proj, tempo)
    pe = _prev_end(proj, full, off0, dur)
    return {'segs': [{'at': TL.num(s['at'] - lead), 'dur': TL.num(s['dur'])} for s in full],
            'last': None if last is None else TL.num(last - lead), 'lo': TL.num(TL.lowest(last) - lead),
            'lights': sorted(TL.num(x - lead) for x in lights if last is None or x > last), 'prev_end': None if pe is None else TL.num(pe)}


def get(q):
    p = C.out_file(q['file'])
    out = {'file': p.name, 'exists': p.exists(), 'busy': C.busy(p.name), 'ok': False, 'why': ''}
    if not p.exists():
        return dict(out, why=T('srv.tail.noFile', '結果のファイルがまだ無い曲は詰められません（先に作り直してください）'))
    stamp = _stamp(p)   # 読む前（読んだ後に変わったら、書く時に断る）
    proj, dur = nlmf.load(p), C.song_seconds(p)
    st = TL.state(proj, dur)
    out.update(st or {}, stamp=stamp, why=_why(proj, st))
    return dict(out, **_view(proj, dur)) if out['ok'] else out


def _number(v, lo, hi, msg):
    """数（有限・範囲の中）だけを受ける（真偽・文字・NaN は断る）"""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError(msg)
    return float(v)


def _save(p, proj):
    before = C.cli._sha(p)
    if C.cli._edited_since_written(p):
        nlmf.save(proj, p)   # NLM で直された後のファイル＝書いた時の指紋は残さない
    else:
        C.cli._save(proj, p)
    try:
        import versions
        versions.adopt(p, before)
    except Exception:   # noqa: BLE001  （履歴の印を直せなくても、詰めた事は残る＝次の作り直しで控えが 1 つ増えるだけ）
        pass


def put(proj, dur, cut, fade):
    """プロジェクトに詰めた形を書く（cut＝曲頭からの秒・None は元の長さ・fade＝秒）→ 変わったか。形は NLM の openSongTail と同じ:
    切っていない 1 本なら musicSegs は null（musicBeat にその拍）・フェードアウトが 0 ならキー無し"""
    bs = _bs()
    segs, off0 = TL.segs_of(proj, dur)
    full = TL.full_segs(segs, off0, dur)
    out = [{k: (TL.num(v) if k == 'dur' else v) for k, v in s.items() if k != 'at'} for s in full] if cut is None else TL.cut_segs(full, cut)
    sn = bs.song_node(proj)
    was = (proj.get('musicSegs') or None, proj.get('musicBeat'), sn.get('fadeOut'))
    if len(out) == 1 and abs(out[0]['off']) < 1e-9 and abs(out[0]['dur'] - (dur - off0)) < 1e-6:   # 切っていない 1 本＝未分割
        proj['musicBeat'], proj['musicSegs'] = out[0]['beat'], None
    else:
        proj['musicSegs'] = out
    if fade > 0:
        sn['fadeOut'] = TL.num(fade)
    else:
        sn.pop('fadeOut', None)
    return was != (proj['musicSegs'], proj.get('musicBeat'), sn.get('fadeOut'))


def post(b):
    p = C.out_file(b['file'])
    if not p.exists():
        raise FileNotFoundError(T('srv.tail.noFile', '結果のファイルがまだ無い曲は詰められません（先に作り直してください）'))
    if C.busy(p.name):
        raise ValueError(T('srv.tail.busy', 'この曲は今作り直しているか、展開・書き出しをしています（終わってから変えてください）'))
    if b.get('stamp') and b['stamp'] != _stamp(p):
        raise ValueError(T('srv.tail.changed', '画面を出している間に結果のファイルが変わったため、詰めませんでした（もう一度開いてください）'))
    proj, dur = nlmf.load(p), C.song_seconds(p)
    st = TL.state(proj, dur)
    why = _why(proj, st)
    if why:
        raise ValueError(why)
    if b.get('restore') is True:
        cut, fade = None, 0
    else:
        segs, off0 = TL.segs_of(proj, dur)
        lead, full = max(0, -off0), TL.full_segs(segs, off0, dur)
        end = TL.end_of(full)
        bad = T('srv.tail.badCut', '切る所は、元の音源の秒（0〜{end}）で送ってください', end=f'{st["full"]:g}')
        cut = _number(b.get('cut'), 0, st['full'] + 0.001, bad) + lead
        fade = _number(b.get('fade', 0), 0, TL.FADE_MAX, T('srv.tail.badFade', 'フェードアウトは 0〜{n} 秒です', n=TL.FADE_MAX))
        if cut >= end - TL.EPS:   # 切らない（フェードアウトだけ）
            cut = None
        elif TL.end_after(full, cut) < TL.lowest(_objects(proj, _bs().Tempo(proj))[0]) - TL.EPS:
            raise ValueError(T('srv.tail.tooEarly', '最後のノーツの {n} 秒後より前では切れません', n=TL.KEEP))
    wrote = put(proj, dur, cut, fade)
    if wrote:
        _save(p, proj)
    return {'wrote': wrote, 'was': st, 'tail': TL.state(proj, dur), 'stamp': _stamp(p)}


def _guard(fn):
    """思わぬ失敗も 400（server は ValueError・FileNotFoundError・KeyError だけを 400 にする）"""
    def w(arg):
        try:
            return fn(arg)
        except (ValueError, FileNotFoundError, KeyError):
            raise
        except Exception as e:   # noqa: BLE001
            raise ValueError(f'{type(e).__name__}: {e}')
    return w


def routes(ctx):
    """({GET のパス: fn(問い合わせ)}, {POST のパス: fn(本文)})"""
    global C
    C = ctx
    return {'/api/tail': _guard(get)}, {'/api/tail': _guard(post)}
