# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""曲の終わりを詰める（2026-12-21 利用者・docs/アプリ仕様.md 28 節・automap/tail.py・app/tail.py・bs_export・compose）:
- 計算: NLM の song-tail.js と同じ答え（詰める前の形・詰めてあるか・切った形・下限・フェードの範囲）。
- 受け口: 書く形（musicSegs・fadeOut・元に戻すと null・キー無し）・ほかの所は変えない・こちらで書いた印と履歴の版・断る物（数でない・範囲の外・
  最後の物から 2 秒より前・作業中・開いた後に変わった・Music をずらした曲・結果のファイルが無い）。
- 書き出し: フェードアウトの位置と大きさ（soundfile の道・ffmpeg の道・リミッターの後）・印・フェード無しは前と同じ・後ろのノーツの注意。
- 作り直し: 切る所の 2 秒前より後ろに新しく打たない（全部・変えた所だけ・区間だけ・初めて・派生）・残したノーツはそのまま・詰めていない時は
  1 ビットも同じ・詰めて作り直した後で元に戻しても隙間（消した所）にならず、「変えた所だけ」でもそこを打つ。
画面（窓・試聴・再生・帯）は #tailtest（js/tail.js の selfTest・見えない Edge）。"""
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from automap import bs_export as B
from automap import diffs, new_project, nlmf, tail
from automap import __main__ as cli
from test_compose_regen import BPM, EMPTY, END, EP, NAME, _notes, _run, _work, song  # noqa: F401（song はフィクスチャ）

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'app'))
SR = 22050


# ---- 計算（NLM の song-tail.js の写し） ----

def _s(at, off, dur, **k):
    return {'beat': at * 2, 'off': off, 'dur': dur, 'at': at, **k}


def test_full_cut_and_trimmed():
    one = [_s(0, 0, 100.2)]   # 元の音源 100 秒・無音追加 0.2 秒
    assert not tail.is_trimmed(one, -0.2, 100) and tail.full_segs(one, -0.2, 100)[0]['dur'] == pytest.approx(100.2)
    cut = tail.cut_segs(one, 80.5)
    assert cut == [{'beat': 0, 'off': 0, 'dur': 80.5}]   # at は外す・ほかの項目はそのまま
    seg = [{**cut[0], 'at': 0}]
    assert tail.is_trimmed(seg, -0.2, 100) and tail.end_of(seg) == 80.5
    assert tail.full_segs(seg, -0.2, 100)[0]['dur'] == pytest.approx(100.2)
    assert not tail.is_trimmed([_s(0, 0, 100.19)], -0.2, 100)   # 0.02 秒までの違いは詰めたとみなさない
    assert not tail.is_trimmed([], 0, 100) and tail.end_of([]) == 0
    # 音源の終わりより後ろまで延ばしてある（無音）→ 音源の終わりまで
    assert tail.full_segs([_s(0, 0, 130)], 0, 100)[0]['dur'] == 100 and not tail.is_trimmed([_s(0, 0, 130)], 0, 100)


def test_segments():
    """途中を切った形: 後ろの区間は消し、またぐ区間は縮める・続きの音を別の区間が使っている並べ替えは詰めた物とみなさない"""
    two = [_s(0, 0, 40, x=1), _s(50, 50, 50)]
    assert tail.cut_segs(two, 45) == [{'beat': 0, 'off': 0, 'dur': 40, 'x': 1}] and tail.end_after(two, 45) == 40
    assert tail.cut_segs(two, 60)[1] == {'beat': 100, 'off': 50, 'dur': 10} and tail.end_after(two, 60) == 60 and tail.end_after(two, 200) == 100
    assert tail.is_trimmed([_s(0, 0, 40)], 0, 100) and not tail.is_trimmed(two, 0, 100)
    swap = [_s(0, 50, 50), _s(50, 0, 50)]   # 前半と後ろ半分を入れ替えた: 一番後ろで鳴る所の続きは、頭の区間が使っている
    assert tail.full_segs(swap, 0, 100) == swap and not tail.is_trimmed(swap, 0, 100)
    assert tail.same_time(two, 0) and not tail.same_time(swap, 0)
    assert tail.same_time([_s(0, 0, 10), _s(20, 20, 5)], -0.16) and not tail.same_time([_s(2, 0, 10)], -0.16) and not tail.same_time([_s(0, 0, 10)], 0.3)


def test_lowest_and_its_inverse():
    assert tail.lowest(None) == 2
    for last in (10, 10.001, 256.24, 296.522667, 7.3333333):
        lo = tail.lowest(last)
        assert last + 2 < lo <= last + 2.02 + 1e-9
        # 下限ちょうどで切っても、その最後の物は「打ってよい所」に入る（作り直しで消えない）・逆に、打ってよい一番後ろの物なら下限を割らない
        assert tail.last_allowed(lo) >= last - 1e-6
        for end in (lo, lo + 0.05, lo + 0.1, lo + 3.3):
            assert tail.lowest(tail.last_allowed(end)) <= end + 1e-6


def test_fade_and_numbers():
    assert tail.fade_span(100, 2) == (98, 100) and tail.fade_span(1, 5) == (0, 1) and tail.fade_span(100, 0) is None and tail.fade_span(0, 2) is None
    f = lambda v: tail.fade_of({'graph': {'song': {'fadeOut': v}}})
    assert [f(v) for v in (2, 1.5, 9, 0, -1, None, 'x', '2', float('nan'))] == [2, 1.5, 5, 0, 0, 0, 0, 2, 0]
    assert tail.fade_of({}) == 0
    assert (tail.num(185.0), tail.num(250.4 + 0.16), type(tail.num(2.0))) == (185, 250.56, int)


def test_js_and_python_agree():
    """画面（js/tailcalc.js）とサーバーの決まりの数が同じ・ボタンの大きさは timeline.js の「全部消す」と同じ・派生を見ている間のロックに入っている"""
    js = (ROOT / 'app' / 'static' / 'js' / 'tailcalc.js').read_text(encoding='utf-8')
    n = lambda k: float(re.search(rf'\b{k} = (-?[\d.]+)', js).group(1))
    assert (n('TAIL_KEEP'), n('FADE_MAX')) == (tail.KEEP, tail.FADE_MAX)
    assert (n('DB_MIN'), n('DB_MAX'), n('DB_DEF'), n('AFTER_MIN'), n('AFTER_MAX'), n('AFTER_DEF'), n('FADE_DEF')) == (-50, -20, -30, 2, 15, 3, 2)
    css = (ROOT / 'app' / 'static' / 'tail.css').read_text(encoding='utf-8')
    tl = (ROOT / 'app' / 'static' / 'js' / 'timeline.js').read_text(encoding='utf-8')
    assert 'x: 10 * u, y: l.y + 30 * u, w: GUT - 20 * u, h: 22 * u' in tl
    assert 'left:calc(10px * var(--u))' in css and 'width:calc(112px * var(--u));height:calc(22px * var(--u))' in css   # GUT 132 − 20 ＝ 112
    assert "'tailBtn'" in re.search(r'const LOCKABLE = \[[^\]]*\]', (ROOT / 'app' / 'static' / 'js' / 'main.js').read_text(encoding='utf-8')).group(0)


# ---- 受け口（app/tail.py） ----

HD = diffs.key('Hard')


@pytest.fixture
def app(tmp_path, monkeypatch):
    """写しの場所で server と app/tail をつなぐ（30 秒の曲・BPM 120・無音追加 0.25 秒・Expert+ の最後のノーツは拍 40＝20 秒・Hard のアークの尾は
    拍 42）→ (server, app/tail, 結果のファイル)"""
    import server
    import tail as T
    monkeypatch.setattr(server, 'OUT', tmp_path / 'out')
    monkeypatch.setattr(server, 'CACHE', tmp_path / 'cache')
    monkeypatch.setattr(server, 'CONFIG', tmp_path / 'config.json')
    (tmp_path / 'out').mkdir()
    (tmp_path / 'cache' / 'T').mkdir(parents=True)
    (tmp_path / 'cache' / 'T' / 'separate.json').write_text('{"seconds": 30.0}', encoding='utf-8')
    wav = tmp_path / 'song.wav'
    sf.write(wav, np.zeros((SR * 30, 2), np.float32), SR)
    proj = new_project.build(wav, {'grid': {'bpm': 120, 'leadMs': 250}}, title='T', artist='だれか', diff='ExpertPlus')
    dk = diffs.key('ExpertPlus')
    nlmf.put_note_lane(proj, {dk: cli._cover_clips(proj, [{'beat': b + 0.0, 'x': 1, 'y': 0, 'c': b % 2, 'd': 1} for b in range(4, 41)], 64)})
    diffs.ensure(proj, 'Hard')
    light = [[10, 1, 1, 1], [50, 1, 1, 1], [56, 1, 1, 1]]
    proj['difficulties'][HD]['sections'] = [
        {'id': 'nx', 'beat': 32, 'len': 8, 'track': 0, 'label': 'x', 'content': {'arcs': [[4, 0, 1, 0, 1, 1, 10, 1, 1, 1, 1, 0]]}},
        {'id': 'l', 'lk': 'l', 'beat': 0, 'len': 64, 'track': 0, 'label': 'l', 'content': {'lights': light}}]
    proj['difficulties'][HD]['lightEvents'] = light
    p = tmp_path / 'out' / 'T.intent-s1.nlmf'
    cli._save(proj, p)
    T.routes(server)
    return server, T, p


def _g(p):
    q = nlmf.load(p)
    return q.get('musicSegs'), q['graph']['song'].get('fadeOut', 'なし')


def test_get(app):
    server, T, p = app
    r = T.get({'file': p.name})
    assert (r['ok'], r['on'], r['cut'], r['end'], r['fade'], r['full']) == (True, False, False, 30, 0, 30)
    assert r['segs'] == [{'at': -0.25, 'dur': 30.25}] and r['last'] == 20.75   # Hard のアークの尾＝拍 42＝21 秒 − 0.25
    assert r['lo'] == pytest.approx(tail.lowest(21) - 0.25) and r['lights'] == [24.75, 27.75]   # 最後の物より後ろのライト（拍 50・56）だけ
    assert server.chart(p)['tail'] == {'ok': True, 'on': False, 'cut': False, 'end': 30, 'fade': 0, 'full': 30}
    assert json.loads(json.dumps(r)) == r


def test_trim_and_restore(app):
    """詰める → 形は NLM と同じ（区間 1 本の dur だけ縮む・フェードは fadeOut）・ノーツもほかの項目も変えない → 元に戻すと null・キー無し"""
    server, T, p = app
    before = nlmf.load(p)
    r = T.post({'file': p.name, 'cut': 25.5, 'fade': 2, 'stamp': T.get({'file': p.name})['stamp']})
    assert r['wrote'] and r['tail'] == {'ok': True, 'on': True, 'cut': True, 'end': 25.5, 'fade': 2, 'full': 30} and r['was']['end'] == 30
    assert _g(p) == ([{'beat': 0, 'off': 0, 'dur': 25.75}], 2) and not cli._edited_since_written(p)
    assert '"dur":25.75' in p.read_text(encoding='utf-8') and re.search(r'"fadeOut":2[,}]', p.read_text(encoding='utf-8'))   # 2.0 と書かない（JS と同じ）
    after = nlmf.load(p)
    for q in (before, after):
        q.pop('savedAt', None)
        q.pop('musicSegs', None)
        q['graph']['song'].pop('fadeOut', None)
    assert before == after
    assert server.chart(p)['tail'] == r['tail'] and server.chart(p, 'ExpertPlus')['holes'] == []
    assert not T.post({'file': p.name, 'cut': 25.5, 'fade': 2})['wrote']   # 同じなら書かない
    # 伸ばす・フェード無し
    assert T.post({'file': p.name, 'cut': 27, 'fade': 0})['tail']['end'] == 27 and _g(p) == ([{'beat': 0, 'off': 0, 'dur': 27.25}], 'なし')
    r = T.post({'file': p.name, 'restore': True})
    assert r['tail'] == {'ok': True, 'on': False, 'cut': False, 'end': 30, 'fade': 0, 'full': 30} and _g(p) == (None, 'なし')
    # 終わりまで（切らない）＋フェードだけ
    r = T.post({'file': p.name, 'cut': 30, 'fade': 1.5})
    assert _g(p) == (None, 1.5) and r['tail']['on'] and not r['tail']['cut'] and r['tail']['end'] == 30


def test_trimmed_in_nlm_keeps_its_mark(app):
    """NLM で詰めて保存した物（書いた後に保存し直された）も詰めて見え、ここで変えても「NLM で直された」の印は消さない"""
    server, T, p = app
    proj = nlmf.load(p)
    proj['musicSegs'] = [{'beat': 0, 'off': 0, 'dur': 26.123}]
    proj['graph']['song']['fadeOut'] = 3
    nlmf.save(dict(proj, note='NLM で直した'), p)
    r = T.get({'file': p.name})
    assert r['on'] and r['end'] == 25.873 and r['fade'] == 3 and r['segs'] == [{'at': -0.25, 'dur': 30.25}]
    T.post({'file': p.name, 'cut': 26, 'fade': 3})
    assert cli._edited_since_written(p) and _g(p)[0][0]['dur'] == 26.25


@pytest.mark.parametrize('b', [{'cut': '25'}, {'cut': True}, {'cut': None}, {}, {'cut': float('nan')}, {'cut': float('inf')}, {'cut': -1}, {'cut': 30.5},
                               {'cut': 25, 'fade': 5.5}, {'cut': 25, 'fade': -1}, {'cut': 25, 'fade': '2'}, {'cut': 25, 'fade': None},
                               {'cut': 22.7}, {'cut': 1}, {'cut': 25, 'stamp': '1-2'}], ids=str)
def test_refuse(app, b):
    server, T, p = app
    raw = p.read_bytes()
    with pytest.raises(ValueError):
        T.post({'file': p.name, 'fade': 2, **b})
    assert p.read_bytes() == raw


def test_last_object_is_kept(app):
    """下限ちょうどでは切れる・少し前では断る（最後の物は全部の難易度の一番後ろ＝Hard のアークの尾）"""
    server, T, p = app
    lo = T.get({'file': p.name})['lo']
    with pytest.raises(ValueError, match='2 秒'):
        T.post({'file': p.name, 'cut': lo - 0.02, 'fade': 0})
    assert T.post({'file': p.name, 'cut': lo, 'fade': 0})['wrote']


def test_refuse_while_busy_and_missing(app, monkeypatch):
    server, T, p = app
    monkeypatch.setattr(server, 'busy', lambda f: True)
    assert T.get({'file': p.name})['busy']
    with pytest.raises(ValueError, match='作り直して'):
        T.post({'file': p.name, 'cut': 25, 'fade': 2})
    with pytest.raises(FileNotFoundError):
        T.post({'file': 'ない.intent-s1.nlmf', 'cut': 25, 'fade': 2})
    r = T.get({'file': 'ない.intent-s1.nlmf'})
    assert not r['exists'] and not r['ok'] and r['why']
    with pytest.raises(ValueError):
        T.get({'file': '../x.nlmf'})


@pytest.mark.parametrize('change', [
    {'musicSegs': [{'beat': 0, 'off': 10, 'dur': 5}, {'beat': 10, 'off': 0, 'dur': 5}]},   # 並べ替え
    {'musicBeat': 4}, {'musicSegs': [{'beat': 0, 'off': 1, 'dur': 20}]},                    # ずらした・頭を切って詰めた
    {'musicSegs': [{'beat': 0, 'off': 'x', 'dur': 5}]}, {'tempoParts': [{'beat': 8, 'bpm': 100}]}], ids=['並べ替え', 'ずらした', '頭を詰めた', '形が違う', 'テンポ'])
def test_moved_music_is_left_to_nlm(app, change):
    server, T, p = app
    proj = nlmf.load(p)
    proj.update(change)
    cli._save(proj, p)
    r = T.get({'file': p.name})
    assert not r['ok'] and 'NLM の［終わりを詰める］' in r['why'] and 'segs' not in r
    st = server.chart(p)['tail']
    assert not st['ok'] and not st['on'] and st['end'] == 30   # 画面は詰めていない時と同じに動く
    with pytest.raises(ValueError, match='NLM の'):
        T.post({'file': p.name, 'cut': 25, 'fade': 2})


def test_middle_cut_is_fine(app):
    """途中を切っただけ（拍の時刻と元の音源の秒の対応は一定）なら扱う: 切った所より後ろの区間は消す・区間の間で切れば前の区間の終わり"""
    server, T, p = app
    proj = nlmf.load(p)
    proj['musicSegs'] = [{'beat': 0, 'off': 0, 'dur': 24}, {'beat': 52, 'off': 26, 'dur': 4.25}]
    cli._save(proj, p)
    r = T.get({'file': p.name})
    assert r['ok'] and not r['cut'] and r['segs'] == [{'at': -0.25, 'dur': 24}, {'at': 25.75, 'dur': 4.25}]
    assert T.post({'file': p.name, 'cut': 27, 'fade': 0})['tail']['end'] == 27
    assert _g(p)[0] == [{'beat': 0, 'off': 0, 'dur': 24}, {'beat': 52, 'off': 26, 'dur': 1.25}]
    r = T.post({'file': p.name, 'cut': 25, 'fade': 0})
    assert _g(p)[0] == [{'beat': 0, 'off': 0, 'dur': 24}] and r['tail']['end'] == 23.75


def test_history_version_is_the_same(app):
    """詰めた後も履歴の同じ版とみなす（次の作り直しの前に「アプリの外で作り直した版」を控えない）"""
    import versions
    server, T, p = app
    versions.routes(server)
    e = versions.snapshot(p, 'gen')
    T.post({'file': p.name, 'cut': 25, 'fade': 2})
    items = versions._index(p)
    assert len(items) == 1 and items[0]['id'] == e['id'] and versions._is(items[0], cli._sha(p))


# ---- 書き出し（bs_export） ----

def _export(tmp_path, seconds=12.0, amp=0.3):
    """作り物の曲（一定の大きさの音・WAV）と、詰めた結果のファイル（無音追加 0.25 秒・元の音源の 9 秒で切り、2 秒のフェード）"""
    t = np.arange(int(SR * seconds)) / SR
    x = np.stack([amp * np.sin(2 * np.pi * 440 * t), amp * np.sin(2 * np.pi * 660 * t)], axis=1).astype(np.float32)
    wav = tmp_path / 'song.wav'
    sf.write(wav, x, SR)
    proj = new_project.build(wav, {'grid': {'bpm': 120, 'leadMs': 250}}, title='T', artist='だれか', diff='ExpertPlus')
    dk = diffs.key('ExpertPlus')
    nlmf.put_note_lane(proj, {dk: [{'beat': 0, 'len': 24, 'label': '自動', 'colHex': None,
                                    'notes': [{'beat': b, 'x': b % 4, 'y': 0, 'c': b % 2, 'd': 1} for b in range(2, 14)]}]})
    diffs.set_export(proj, 'ExpertPlus')
    B.apply_info(proj, {'folder': 'tail', 'levelAuthorName': 'ANP'})
    proj['musicSegs'] = [{'beat': 0, 'off': 0, 'dur': 9.25}]
    proj['graph']['song']['fadeOut'] = 2
    return proj, wav, x


def _gain(y, sr, t, w=0.02):
    """t 秒の所の大きさ（作り物の音の大きさ 0.3 に対する倍率）"""
    a = int((t - w / 2) * sr)
    return float(np.sqrt((y[a:a + int(w * sr)] ** 2).mean()) / (0.3 / np.sqrt(2)))


def test_egg_fade(tmp_path):
    """詰めた終わりで切れ、その手前 2 秒でまっすぐ下がる（song.egg の秒＝元の音源の秒＋無音追加 0.25）"""
    proj, wav, x = _export(tmp_path)
    egg = B.egg_plan(proj, B.Tempo(proj), 12.0)
    assert egg['segs'] == [[0, 9.0, 0.25]] and egg['fade'] == [7.25, 2] and egg['lead_in_ms'] == 0
    out = tmp_path / 'a.ogg'
    n, sr = B.write_egg_sf(wav, out, egg)
    y, _ = sf.read(out, dtype='float32', always_2d=True)
    assert abs(len(y) / sr - 9.25) < 0.001 and len(y) == n
    for t, g in ((5, 1), (7.2, 1), (7.75, 0.75), (8.25, 0.5), (8.75, 0.25), (9.15, 0.05)):
        assert _gain(y, sr, t) == pytest.approx(g, abs=0.03), t


@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='ffmpeg が無い')
def test_egg_fade_same_as_ffmpeg(tmp_path):
    """soundfile の道と ffmpeg の道（NLM と同じ命令）でフェードの位置と大きさが同じ。圧縮の違いを除くため、大きさは 20ms ごとに比べる"""
    proj, wav, x = _export(tmp_path)
    for k, extra in enumerate(({}, {'gain_db': -3.0}, {'segs': None, 'lead_in_ms': 250, 'fade': [10.25, 2]}, {'segs': [[0, 4, 0.25], [5, 9, 5.25]]})):
        egg = {**B.egg_plan(proj, B.Tempo(proj), 12.0), **extra}
        a, b = tmp_path / f'a{k}.ogg', tmp_path / f'b{k}.ogg'
        B.write_egg_sf(wav, a, egg)
        B.write_egg_ffmpeg(wav, b, egg)
        (y, sr), (z, sr2) = (sf.read(q, dtype='float32', always_2d=True) for q in (a, b))
        assert sr == sr2 and abs(len(y) - len(z)) <= 64
        w = int(sr * 0.02)
        e = [np.sqrt((v[:len(v) // w * w].reshape(-1, w * 2) ** 2).mean(axis=1)) for v in (y, z)]
        m = min(map(len, e))
        assert np.abs(e[0][:m] - e[1][:m]).max() < 0.01, k


def test_fade_samples_like_afade():
    """サンプルごとの倍率（ffmpeg の afade curve=tri: (終わり − 今) / 長さ を 0〜1 に切った物）・途中から渡しても同じ（ブロックの境目）"""
    buf = np.ones((1000, 2), np.float32)
    y = B.fade_out(buf.copy(), 0, [0.2, 0.5], 1000)
    assert y[199, 0] == 1 and y[200, 0] == 1 and y[201, 0] == pytest.approx(499 / 500) and y[450, 1] == pytest.approx(0.5) and y[700, 0] == 0 and y[999, 0] == 0
    parts = np.concatenate([B.fade_out(buf[a:a + 90].copy(), a, [0.2, 0.5], 1000) for a in range(0, 1000, 90)])
    assert np.array_equal(parts, y)


def test_no_fade_is_as_before(tmp_path):
    """フェードが無い書き出しは、命令も印も前と同じ（キーごと無し）"""
    egg = {'lead_in_ms': 0, 'segs': [[0, 9.0, 0.25]], 'gain_db': 2.0}
    p0 = '[0:a]atrim=start=0.000000:end=9.000000,asetpts=PTS-STARTPTS,adelay=250:all=1[p0];[p0]volume=2.00dB[vol]'
    want = ['ff', '-y', '-i', 'a', '-vn', '-filter_complex', p0, '-map', '[vol]', '-c:a', 'libvorbis', '-q:a', '5', 'b']
    assert B.ffmpeg_cmd('ff', 'a', 'b', egg) == B.ffmpeg_cmd('ff', 'a', 'b', {**egg, 'fade': None}) == want
    c = B.ffmpeg_cmd('ff', 'a', 'b', {**egg, 'fade': [7.25, 2]})
    assert c[6] == p0 + ';[vol]afade=t=out:st=7.250:d=2.000:curve=tri[fade]' and c[8] == '[fade]'
    c = B.ffmpeg_cmd('ff', 'a', 'b', {'lead_in_ms': 250, 'segs': None, 'gain_db': 0, 'fade': [1, 2]})
    assert c[5:7] == ['-af', 'adelay=250:all=true,afade=t=out:st=1.000:d=2.000:curve=tri']
    f = tmp_path / 'a.flac'
    f.write_bytes(b'x')
    m0, m1 = B.egg_mark(f, egg), B.egg_mark(f, {**egg, 'fade': [7.25, 2]})
    assert list(m0) == ['name', 'size', 'mtime', 'leadInMs', 'segs', 'gainDb'] and list(m1) == [*m0, 'fade'] and m1['fade'] == [7.25, 2]
    assert B.js_dumps(m1).endswith('"gainDb":2,"fade":[7.25,2]}')
    assert B.egg_same(json.loads(B.js_dumps(m1)), m1) and not B.egg_same(m0, m1) and not B.egg_same(m1, m0)
    assert not B.egg_same({**m1, 'fade': [7.25, 3]}, m1)


def test_write_with_fade(tmp_path):
    """書き出しの本物の道: 印に fade・同じなら作り直さない・元が OGG でもフェードがあれば写さない・リミッターの後に下げる"""
    proj, wav, x = _export(tmp_path, amp=0.1)
    ogg = tmp_path / 'src.ogg'
    sf.write(ogg, x, SR, format='OGG', subtype='VORBIS')
    dest = tmp_path / 'CL'
    dest.mkdir()
    p = tmp_path / 't.nlmf'
    nlmf.save(proj, p)
    assert B.write(p, dest)['egg'] == 'written'
    mark = json.loads((dest / 'tail' / '.nlm-egg.json').read_text(encoding='utf-8'))
    assert mark['fade'] == [7.25, 2] and mark['segs'] == [[0, 9, 0.25]] and B.write(p, dest)['egg'] == 'kept'
    r = B.write(p, dest, limiter=(-9.0, -1.0))
    y, sr = sf.read(dest / 'tail' / 'song.egg', dtype='float32', always_2d=True)
    full = _gain(y, sr, 5)
    assert r['egg'] == 'written' and full > 0.5   # リミッターで持ち上がった（元は 0.1／0.3）
    assert _gain(y, sr, 8.25) / full == pytest.approx(0.5, abs=0.05) and _gain(y, sr, 9.15) / full < 0.1
    proj['graph']['song'].update(nativePath=str(ogg), offset=0)   # 無音追加も切り貼りも無い・フェードだけ
    proj['musicSegs'] = None
    nlmf.save(proj, p)
    B.write(p, dest, folder='o')
    y, sr = sf.read(dest / 'o' / 'song.egg', dtype='float32', always_2d=True)
    assert abs(len(y) / sr - 12) < 0.01 and _gain(y, sr, 11) / _gain(y, sr, 5) == pytest.approx(0.5, abs=0.04)


def test_warns_about_notes_after_the_end(tmp_path):
    """切った所より後ろのノーツは書き出さない（NLM と同じ）＝窓に数を出す"""
    proj, wav, x = _export(tmp_path)
    assert not any('より後ろのノーツ' in w for w in B.plan_proj(proj)['warnings'])
    proj['musicSegs'] = [{'beat': 0, 'off': 0, 'dur': 5.25}]   # 拍 10.5 まで（拍 11・12・13 の 3 つが後ろ）
    pl = B.plan_proj(proj)
    assert [w for w in pl['warnings'] if 'より後ろのノーツ 3 個は書き出さない' in w] and next(d for d in pl['diffs'] if d['diff'] == 'ExpertPlus')['notes'] == 9
    assert len(json.loads(B.build(proj)['files']['ExpertPlusStandard.dat'])['colorNotes']) == 9


# ---- 作り直し（compose） ----

CUT = 24.3                                                     # 切る所（曲頭からの秒・作り物の曲は 32 秒・無音追加なし）
LIM = tail.last_allowed(CUT) * BPM / 60                        # 新しく打ってよい一番後ろの拍


def _trim(p, sec, **graph):
    q = nlmf.load(p)
    q['musicSegs'] = None if sec is None else [{'beat': 0, 'off': 0, 'dur': sec}]
    q['graph'].setdefault('song', {}).update(graph)
    cli._save(q, p)


def _all(p, d=EP):
    return nlmf.clip_notes(nlmf.load(p), d, include_muted=True)


def _last(p, d=EP):
    return max(n['beat'] for n in _all(p, d))


def _key(ns):
    return {(n['beat'], n['c'], n['x'], n['y'], n['d']) for n in ns}


def _empty(tmp_path):
    it = tmp_path / 'e.intent.json'
    it.write_text(json.dumps(EMPTY), encoding='utf-8')
    return it


def test_hit_limit():
    p = {'bpm': 120, 'musicSegs': [{'beat': 0, 'off': 0, 'dur': 20}]}
    assert tail.hit_limit(p, 32) == pytest.approx((20 - 2.01) * 2) and tail.hit_limit({'bpm': 120}, 32) is None
    assert tail.hit_limit({'bpm': 120, 'musicSegs': [{'beat': 0, 'off': 0, 'dur': 32}]}, 32) is None      # 切ってあるが詰めていない
    assert tail.hit_limit({'bpm': 120, 'musicSegs': [{'beat': 0}]}, 32) is None                           # 読めない形＝今までどおり
    assert tail.hit_limit({'bpm': 120, 'musicSegs': [{'beat': 0, 'off': 0, 'dur': 1}]}, 32) == 0
    for now in (True, False):
        assert tail.parse_line('# x\n' + tail.report_line(12.375, now) + '\n- y') == 12.375
    assert tail.report_line(None, True) == '' and tail.parse_line('- 打点 3') is None and tail.parse_line(None) is None


def test_no_new_notes_after_the_cut(song, tmp_path, monkeypatch):   # noqa: F811
    """詰めて作り直す → 切る所の 2 秒前より後ろに打たない・クリップは元の長さまで敷く → 指示を変えない作り直しで動かない → 元の長さに戻しても
    隙間（消した所）にならず、「変えた所だけ」でもそこを打つ → 全部作り直すと詰める前と同じ"""
    d, p = _work(song / 'settled' / f'{NAME}.intent-s1.nlmf', tmp_path, monkeypatch)
    it = _empty(tmp_path)
    rep = _run(song, p, p, it)
    n0 = _all(p)
    assert tail.LINE not in rep and _last(p) > LIM + 8
    _trim(p, CUT, fadeOut=2)
    rep = _run(song, p, p, it, '--prev-intent', str(it))
    assert LIM - 6 < _last(p) <= LIM + 1e-6 and tail.parse_line(rep) == pytest.approx(LIM, abs=1e-3)
    assert nlmf.coverage_holes(nlmf.load(p), EP, 0, END) == []                       # クリップは曲の終わりまで
    q = nlmf.load(p)
    assert q['musicSegs'] == [{'beat': 0, 'off': 0, 'dur': CUT}] and q['graph']['song']['fadeOut'] == 2   # 詰めた形は引き継ぐ
    n1 = _all(p)
    _run(song, p, p, it, '--prev-intent', str(it))
    assert len(_key(n1) & _key(_all(p))) >= 0.9 * len(n1) and _last(p) <= LIM + 1e-6
    # 元の長さに戻す: 隙間にならない・別の区間だけ作り直しても、まだ打っていない印は残る・「変えた所だけ」で打つ
    _trim(p, None)
    assert nlmf.coverage_holes(nlmf.load(p), EP, 0, END) == []
    rep = _run(song, p, p, it, '--prev-intent', str(it), '--only', '8,16')
    assert _last(p) <= LIM + 1e-6 and tail.parse_line(rep) == pytest.approx(LIM, abs=1e-3)
    rep = _run(song, p, p, it, '--prev-intent', str(it))
    assert _last(p) > LIM + 8 and tail.LINE not in rep and '曲の終わりを延ばした所' in rep
    _run(song, p, p, it)
    assert _key(_all(p)) == _key(n0)


def test_kept_notes_after_the_cut_stay(song, tmp_path, monkeypatch):   # noqa: F811
    """残すノーツ（名前に「固定」のクリップ）は、切った所より後ろでも落とさない"""
    d, p = _work(song / 'first' / f'{NAME}.intent-s1.nlmf', tmp_path, monkeypatch)
    q = nlmf.load(p)
    s = next(s for s in q['difficulties'][EP]['sections'] if s.get('lk') != 'l' and s['beat'] == 48)
    s['label'] += ' 固定'
    cli._save(q, p)
    keep = [n for n in _all(p) if n['beat'] >= 48]
    _trim(p, CUT)
    _run(song, p, p, _empty(tmp_path))
    got = _all(p)
    assert keep and _key(n for n in got if n['beat'] >= 48) == _key(keep)
    assert all(n['beat'] <= LIM + 1e-6 or n['beat'] >= 48 for n in got)


def test_first_make_and_derive(song, tmp_path, monkeypatch):   # noqa: F811
    """初めて作る時（入力の元のプロジェクトが詰めてある）・派生（--derive-from・下と上）も後ろに打たない"""
    d, p = _work(song / 'first' / f'{NAME}.intent-s1.nlmf', tmp_path, monkeypatch)
    src, it = tmp_path / 'src.nlmf', _empty(tmp_path)
    shutil.copy2(song / f'{NAME}.nlmf', src)
    _trim(src, CUT)
    out = tmp_path / 'new' / f'{NAME}.intent-s1.nlmf'
    rep = _run(song, src, out, it)
    assert _last(out) <= LIM + 1e-6 and tail.LINE in rep and nlmf.coverage_holes(nlmf.load(out), EP, 0, END) == []
    _trim(p, CUT)   # 基準は詰める前のまま（後ろにもノーツがある＝履歴から前の版を戻した時など）
    assert _last(p) > LIM + 8
    for name, r in (('Hard', '0.7'), ('Expert', '1.3')):
        _run(song, p, p, it, '--derive-from', 'ExpertPlus', '--diff', diffs.dat(name), '--ratio', r)
        assert 8 < _last(p, diffs.key(name)) <= LIM + 1e-6, name
        assert tail.LINE in diffs.report_path(p, name).read_text(encoding='utf-8')
    assert _last(p) > LIM + 8   # 基準は変えない
