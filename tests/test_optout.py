# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""型の元の作者の断り（tools/library_build/optout.py・optout_check.py・2026-12-21）: 外す決まり（共作は譜面ごと・別名）・記録の指紋・
作った表の印・公開の確かめの関所・プロフィールの比べと言葉の拾い方・判断の記録・設定が無い時は何もしない。
取ってくる所は差し替える（ネットにつながない）。名前・番号はどれも作り物。"""
import json
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT), str(ROOT / 'tools' / 'library_build'), str(ROOT / 'tools' / 'dist')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import optout as OPT  # noqa: E402
import optout_check as OC  # noqa: E402

DEC = {'version': 1,
       'authors': {'900001': {'name': 'Alpha', 'aliases': ['OldAlpha'], 'decision': 'exclude', 'kind': 'ai-training'},
                   '900002': {'name': 'Bravo', 'decision': 'keep', 'kind': 'reuse'},
                   '900003': {'name': 'Charlie', 'decision': 'pending'}},
       'maps': {'ff01': {'decision': 'exclude', 'kind': 'map-license'}}}


def _meta(up, col=(), la=None, desc=''):
    return {'uploader': {'id': up[0], 'name': up[1]}, 'collaborators': [{'id': i, 'name': n} for i, n in col],
            'metadata': {'levelAuthorName': la if la is not None else up[1]}, 'description': desc}


def _folder(tmp_path, dec=DEC):
    f = tmp_path / 'optout'
    OPT.write_json(f / OPT.DECISIONS, dec)
    md = tmp_path / 'raw' / 'meta'
    md.mkdir(parents=True)
    return f, md


# ---------------------------------------------------------------- 外す決まり・指紋・印

def test_rules_why_and_fingerprint():
    r = OPT.Rules(DEC)
    assert r.why('aa01', _meta((900001, 'Alpha'))) == '上げた人'
    assert r.why('aa02', _meta((5, 'Delta'), [(900001, 'Alpha')], la='Delta & Alpha')) == '共作者'      # 共作は譜面ごと
    assert r.why('aa03', _meta((5, 'Delta'), la='Delta, old-alpha')) == '作者の欄'                      # 別名（字の幅・記号を除いて比べる）
    assert r.why('FF01', _meta((5, 'Delta'))) == '譜面'                                                 # 譜面ごとの決まり（key は大文字小文字によらない）
    assert r.why('aa04', _meta((900002, 'Bravo'))) is None and r.why('aa05', _meta((900003, 'Charlie'))) is None   # 残す・決めていないは外さない
    assert r.why('aa06', _meta((5, 'Delta'), la='Alphabet')) is None                                   # 名前の一部だけ当たる物は外さない
    assert r.why('aa07', None, 'Echo & Alpha') == '作者の欄'                                            # BeatSaver の情報が無い譜面は作者の欄で
    fp = r.fp()
    assert OPT.FP_RE.fullmatch(fp) and OPT.Rules(json.loads(json.dumps(DEC))).fp() == fp
    other = json.loads(json.dumps(DEC))
    other['authors']['900002']['decision'] = 'exclude'
    assert OPT.Rules(other).fp() != fp
    memo = json.loads(json.dumps(DEC))
    memo['authors']['900001']['memo'] = 'メモを足しても外す物は同じ'
    memo['authors']['900004'] = {'name': 'Golf', 'decision': 'keep'}
    assert OPT.Rules(memo).fp() == fp                                                                  # 外す物が同じなら指紋も同じ
    st = r.stamp(3)
    assert OPT.stamp_ok(st) and st == {'fp': fp, 'authors': 1, 'keys': 1, 'maps': 3}
    assert not OPT.stamp_ok(dict(st, names=['Alpha'])) and not OPT.stamp_ok(dict(st, fp='Alpha'))      # 名前が入る余地が無い


def test_load_needs_record_when_configured(tmp_path, monkeypatch):
    """設定が無ければ None（除外なし）・設定があるのに記録が無い・判断の字が違う時は止める（黙って除外なしで作らない）"""
    monkeypatch.delenv('AUTOMAP_LIBRARY_RAW', raising=False)
    assert OPT.load({}) is None and OPT.folder({}) is None and OPT.folder({'library_optout': ' '}) is None
    f, md = _folder(tmp_path)
    cfg = {'library_optout': str(f), 'library_root': str(md.parent)}
    ap = OPT.load(cfg)
    assert ap.rules.fp() == OPT.Rules(DEC).fp() and ap.mdir == md
    (md / 'aa01.json').write_text(json.dumps(_meta((900001, 'Alpha'))), encoding='utf-8')
    assert ap.why('aa01') == '上げた人' and ap.no_meta(['aa01', 'zz99']) == ['zz99']
    with pytest.raises(SystemExit, match='記録が無い'):
        OPT.load({'library_optout': str(tmp_path / 'none'), 'library_root': str(md.parent)})
    bad = json.loads(json.dumps(DEC))
    bad['authors']['900002']['decision'] = 'maybe'
    OPT.write_json(f / OPT.DECISIONS, bad)
    with pytest.raises(SystemExit, match='決まった物'):
        OPT.load(cfg)


# ---------------------------------------------------------------- 手本の箱（melody_full.build の一覧から外す・配る表の印）

def _row(mid, w0, a, b, v=(2, 2, 3)):
    """melody_full.song_rows の 1 行の形（作り物）"""
    sh = (([12, 12, 12], [1, 1, 1, 1]), ([True] * 4, list(v)), None, 'KSKS', (2, 2, 1, 2))
    return (mid, mid * 10, 'Expert', float(w0), 4.0, '[]', '[]', 120.0, json.dumps(a, separators=(',', ':')), json.dumps(b, separators=(',', ':')), sh, 0)


def test_box_build_drops_optout_songs(tmp_path, monkeypatch):
    import make_box_dist as MBD
    import melody_full as MF
    A = [[3, 0, 1], [3, 0, 0], [3, 0, 1], [3, 0, 0]]
    B = [[2, 0, 1], [2, 1, 0], [2, 0, 1], [2, 1, 0]]
    songs = {'aa01': (1, [_row(1, 0, A, B), _row(1, 4, B, A)]), 'bb02': (2, [_row(2, 0, A, B, (1, 2, 3))]), 'cc03': (3, [_row(3, 8, B, B)])}
    monkeypatch.setattr(MF, 'song_rows', lambda con, e, other_dir=None: (songs[e['key']][0], 120.0, songs[e['key']][1], None))
    monkeypatch.setattr(MF.DB, 'open_db', lambda db=None: SimpleNamespace(close=lambda: None))
    man = tmp_path / 'manifest.json'
    man.write_text(json.dumps([{'key': k, 'hash': f'h{k}', 'mapper': 'Someone'} for k in songs]), encoding='utf-8')
    f, md = _folder(tmp_path)
    (md / 'bb02.json').write_text(json.dumps(_meta((5, 'Delta'), [(900001, 'Alpha')])), encoding='utf-8')
    ap = OPT.Applied(OPT.Rules(DEC), md, f)
    quiet = dict(log=lambda *a: None, max_chain=8)
    i0 = MF.build([man], tmp_path / 'b0.sqlite', db='x', **quiet)
    i1 = MF.build([man], tmp_path / 'b1.sqlite', db='x', optout=ap, **quiet)
    assert i0['songs'] == 3 and 'optout' not in i0                       # 外さない時は前と同じ（印も無い）
    assert i1['songs'] == 2 and i1['optout'] == ap.rules.stamp(1)
    man2 = tmp_path / 'manifest2.json'
    man2.write_text(json.dumps([{'key': k, 'hash': f'h{k}'} for k in songs if k != 'bb02']), encoding='utf-8')
    MF.build([man2], tmp_path / 'b2.sqlite', db='x', **quiet)

    def rows(p):
        con = sqlite3.connect(p)
        try:
            return con.execute('SELECT * FROM shapes ORDER BY id').fetchall()
        finally:
            con.close()
    assert rows(tmp_path / 'b1.sqlite') == rows(tmp_path / 'b2.sqlite') != rows(tmp_path / 'b0.sqlite')   # 一覧から外したのと同じ答え
    for name in ('b0', 'b1'):   # 配る形にしても印はそのまま・形は確かめを通る
        MF.reindex(tmp_path / f'{name}.sqlite', log=lambda *a: None, fresh=True)
        out = tmp_path / f'{name}-dist.sqlite'
        MBD.make(tmp_path / f'{name}.sqlite', out, log=lambda *a: None)
        assert MBD.problems(out) == [] and MBD.check(tmp_path / f'{name}.sqlite', out, log=lambda *a: None) == []
        assert OPT.stamp_of(out) == (i1['optout'] if name == 'b1' else None)
    con = sqlite3.connect(tmp_path / 'b1-dist.sqlite')
    con.execute("UPDATE info SET v = ? WHERE k = 'optout'", (json.dumps(dict(i1['optout'], who='Alpha')),))
    con.commit()
    con.close()
    assert any('optout' in x for x in MBD.problems(tmp_path / 'b1-dist.sqlite'))   # 名前が入った印は配らない


# ---------------------------------------------------------------- 公開の確かめの関所

def _table(p, stamp=None):
    con = sqlite3.connect(p)
    con.execute('CREATE TABLE info (k TEXT PRIMARY KEY, v TEXT)')
    if stamp:
        con.execute("INSERT INTO info VALUES ('optout', ?)", (json.dumps(stamp),))
    con.commit()
    con.close()
    return p


def test_gate(tmp_path):
    assert OPT.gate({}) == (False, [])                                     # 設定が無い PC は飛ばす
    f, md = _folder(tmp_path)
    cfg = {'library_optout': str(f)}
    st = OPT.Rules(DEC).stamp(2)
    lib, box = _table(tmp_path / 'lib.sqlite', st), _table(tmp_path / 'box.sqlite', st)
    on, bad = OPT.gate(cfg, lib, box)
    assert on and len(bad) == 1 and 'まだ確かめていない' in bad[0]
    at = datetime(2026, 12, 21, tzinfo=timezone.utc)
    last = {'at': at.isoformat(), 'pending': 0, 'errors': 0, 'decisions': OPT.decisions_sha(DEC), 'report': 'r.md'}
    OPT.write_json(f / OPT.LAST, last)
    assert OPT.gate(cfg, lib, box, at=at + timedelta(days=6)) == (True, [])
    assert '7 日より古い' in OPT.gate(cfg, lib, box, at=at + timedelta(days=8))[1][0]
    OPT.write_json(f / OPT.LAST, dict(last, pending=2, errors=1))
    msgs = OPT.gate(cfg, lib, box, at=at)[1]
    assert len(msgs) == 2 and '決めていない候補が 2' in msgs[0] and '取れなかった' in msgs[1]
    OPT.write_json(f / OPT.LAST, last)
    dec2 = json.loads(json.dumps(DEC))
    dec2['authors']['900003']['decision'] = 'exclude'
    OPT.write_json(f / OPT.DECISIONS, dec2)
    msgs = OPT.gate(cfg, lib, box, at=at)[1]
    assert len(msgs) == 3 and '記録が変わった' in msgs[0] and all('違う記録' in m for m in msgs[1:])   # 外す人が増えた＝表を作り直す
    OPT.write_json(f / OPT.DECISIONS, DEC)
    plain = _table(tmp_path / 'plain.sqlite')
    msgs = OPT.gate(cfg, plain, box, at=at)[1]
    assert len(msgs) == 1 and '除外なしで作った' in msgs[0] and 'make_dist.py' in msgs[0]


def test_checkset_gate_step(tmp_path, monkeypatch):
    """checkset.py release の最初の段: 設定が無ければ飛ばす・関所が止めれば Fail・--no-optout-gate は公開に使えないと残す"""
    import checkset
    from automap import config
    R = checkset.Run(tmp_path, SimpleNamespace())
    monkeypatch.setattr(config, 'load', lambda p=None: {})
    checkset.optout_gate(R, SimpleNamespace(no_optout_gate=False))
    assert R.rows[-1][1] is None and 'library_optout' in R.rows[-1][3]
    f, md = _folder(tmp_path)
    monkeypatch.setattr(config, 'load', lambda p=None: {'library_optout': str(f), 'library_db': str(tmp_path / 'library.sqlite')})
    with pytest.raises(checkset.Fail, match='まだ確かめていない'):
        checkset.optout_gate(R, SimpleNamespace(no_optout_gate=False))
    checkset.optout_gate(R, SimpleNamespace(no_optout_gate=True))
    assert R.rows[-1][1] is None and '公開には使えない' in R.notes['型の元の作者の断り']


# ---------------------------------------------------------------- 確かめの道具（比べ・言葉・判断の記録）

def test_scan_words_languages():
    for text in ('please do not use my maps to train AI', 'AI学習への利用は禁止です', '禁止用于人工智能训练', '인공지능 학습에 사용 금지',
                 'Запрещено использовать для обучения ИИ', 'No uses mis mapas para IA', 'KI-Training verboten'):
        h = OC.scan(text)
        assert h['ai'], text
    assert OC.scan('Feel free to use my patterns')['use'] and not OC.scan('Feel free to use my patterns')['ai']
    assert OC.scan('Mapper since 2019. Hi!') == {'ai': [], 'use': []}
    assert OC.map_hits('This map set is licensed: any modification is prohibited without written permission')
    assert OC.map_hits('Expert+ 20 njs, thanks for playing') == []


def _src():
    maps = {'aa01': {'up': {'id': 1, 'name': 'Newbie'}, 'col': [], 'la': 'Newbie', 'desc': '', 'in': ['dist']},
            'aa02': {'up': {'id': 2, 'name': 'Same'}, 'col': [{'id': 3, 'name': 'Changed'}], 'la': 'Same & Changed & Mystery', 'desc': '', 'in': ['dist', 'box']},
            'aa03': {'up': {'id': 900001, 'name': 'Alpha'}, 'col': [{'id': 900002, 'name': 'Bravo'}], 'la': 'Alpha, Bravo', 'desc': '', 'in': ['box']},
            'aa04': {'up': {'id': 900003, 'name': 'Charlie'}, 'col': [{'id': 4, 'name': 'Empty'}], 'la': 'Charlie & Empty & Known', 'in': ['dist'],
                     'desc': 'Any modification of this map is prohibited without permission'},
            'aa05': {'up': {'id': 5, 'name': 'Gone'}, 'col': [{'id': 6, 'name': 'Broken'}], 'la': 'Gone', 'desc': '', 'in': ['dist']}}
    return maps


def test_evaluate_candidates_and_notes():
    maps = _src()
    authors, name_only = OC.authors_of(maps)
    assert set(authors) == {'1', '2', '3', '900001', '900002', '900003', '4', '5', '6'} and set(name_only) == {'Mystery', 'Known'}
    fetched = {'1': {'name': 'Newbie', 'description': 'Please do not use my maps for AI training'},
               '2': {'name': 'Same', 'description': 'hello'},
               '3': {'name': 'Changed', 'description': 'now with rules: no reuploads'},
               '900001': {'name': 'Alpha', 'description': 'changed text'},
               '900002': {'name': 'Bravo', 'description': 'reuse needs permission (edited)'},
               '900003': {'name': 'Charlie', 'description': 'x'},
               '4': {'name': 'Empty', 'description': ''},
               '5': {'error': 404}, '6': {'error': 'URLError'}}
    base = {'2': {'description': 'hello'}, '3': {'description': 'old'}, '900001': {'description': 'no AI'}, '900002': {'description': 'reuse needs permission'},
            '900003': {'description': 'x'}}
    names = {'Known': {'id': 7, 'name': 'Known'}, 'Mystery': {'error': 404}}
    res = OC.evaluate(authors, fetched, base, DEC, maps, {'aa01': OPT.sha('')}, name_only, names, names_base={'Known'})
    c = {x['id']: x for x in res['candidates']}
    assert c['1']['why'] == '新しい作者' and c['1']['hits']['ai']                       # 新しい作者・断りの言葉に印
    assert c['3']['why'] == '説明文が変わった'
    assert c['900002']['why'] == '説明文が変わった（残すと決めた後）'                    # 残すと決めた人も、説明文が変われば候補に戻る
    assert c['900003']['why'].startswith('判断が pending')                               # 決めていない人は止める
    assert c['aa04']['kind'] == 'map' and c['aa04']['why'] == '新しい譜面'               # 新しい譜面の使い方の決まり
    assert set(c) == {'1', '3', '900002', '900003', 'aa04'}                              # 変わっていない・説明文の無い・外した人は候補でない
    n = res['notes']
    assert [x['id'] for x in n['excluded_changed']] == ['900001'] and [x['id'] for x in n['new_empty']] == ['4']
    assert [x['id'] for x in n['not_found']] == ['5'] and [e['id'] for e in res['errors']] == ['6']
    assert n['name_only'] == {'names': 2, 'unresolved': 1, 'unresolved_maps': 1, 'new': ['Mystery']}   # 引けない名前は知らせ（止めない）
    imp = OC.impact(maps, OPT.Rules(DEC))
    assert imp['dist'] == 0 and imp['box'] == 1 and imp['why'] == {'上げた人': 1}


class _Http:
    """BeatSaver の差し替え（/users/id・/users/name）"""

    def __init__(self, users, by_name=None):
        self.users, self.by_name, self.fails, self.asked = users, by_name or {}, 0, []

    def json(self, url):
        self.asked.append(url)
        tail = url.rsplit('/', 1)[-1]
        if '/users/id/' in url:
            if tail not in self.users:
                raise OC.C.NotFound(url)
            return dict(self.users[tail], id=int(tail))
        if tail in self.by_name:
            return {'id': self.by_name[tail], 'name': tail}
        raise OC.C.NotFound(url)


def test_check_decide_accept_flow(tmp_path, monkeypatch):
    """確かめ（差し替えた BeatSaver）→ 候補で 1 → 判断を記録・確かめ済みにする → --offline で 0・関所が通る"""
    f, md = _folder(tmp_path, dec={'version': 1, 'authors': {}, 'maps': {}})
    cfg = {'library_optout': str(f), 'library_root': str(md.parent)}
    monkeypatch.setattr(OC.C, 'config', lambda: cfg)
    monkeypatch.setattr(OC, 'collect', lambda db, mdir, manifests: {'maps': {k: v for k, v in _src().items() if k in ('aa01', 'aa02')}, 'no_meta': []})
    monkeypatch.setattr(OC.C, 'db_path', lambda a=None: tmp_path / 'library.sqlite')
    OPT.write_json(f / OPT.PROFILES, {'2': {'name': 'Same', 'description': 'hello'}, '3': {'name': 'Changed', 'description': 'hi'}})
    http = _Http({'1': {'name': 'Newbie', 'description': 'Do not use my maps for AI training'}, '2': {'name': 'Same', 'description': 'hello'},
                  '3': {'name': 'Changed', 'description': 'hi'}}, by_name={'Mystery': 8})
    http.users['8'] = {'name': 'Mystery', 'description': ''}
    args = OC.argparse.Namespace(offline=False, gap=0, box_manifest=None)
    assert OC.cmd_check(args, http=http, log=lambda *a: None) == 1
    last = OPT.read_json(f / OPT.LAST)
    assert last['pending'] == 1 and last['candidates'][0]['id'] == '1' and Path(last['report']).is_file()
    assert any('/users/name/Mystery' in u for u in http.asked) and OPT.read_json(f / OPT.NAMES)['Mystery']['id'] == 8
    report = Path(last['report']).read_text(encoding='utf-8')
    assert '★AI の語' in report and 'Newbie' in report
    on, bad = OPT.gate(cfg)
    assert on and any('決めていない候補が 1' in m for m in bad)
    log = []
    OC.main(['decide', '--author', '1', 'exclude', '--kind', 'ai-training', '--quote', 'Do not use my maps for AI training'])
    dec = OPT.read_json(f / OPT.DECISIONS)
    assert dec['authors']['1']['decision'] == 'exclude' and dec['authors']['1']['name'] == 'Newbie'
    assert OPT.gate(cfg)[1]                                                             # 記録が変わった＝流し直すまで止める
    off = OC.argparse.Namespace(offline=True, gap=0, box_manifest=None)
    n_asked = len(http.asked)
    assert OC.cmd_check(off, http=http, log=log.append) == 0 and len(http.asked) == n_asked   # 取りに行かない
    assert OPT.gate(cfg) == (True, [])
    http.users['3'] = {'name': 'Changed', 'description': 'now: please ask before using my patterns'}   # 説明文が変わった → 候補
    assert OC.cmd_check(args, http=http, log=lambda *a: None) == 1
    with pytest.raises(SystemExit, match='候補に無い'):
        OC.main(['accept', '999'])
    OC.main(['accept', '--rest'])
    assert OPT.read_json(f / OPT.PROFILES)['3']['description'].startswith('now:')
    assert OC.cmd_check(off, http=http, log=lambda *a: None) == 0


def test_no_config_does_nothing(monkeypatch, capsys):
    monkeypatch.setattr(OC.C, 'config', lambda: {})
    with pytest.raises(SystemExit) as e:
        OC.main([])
    assert e.value.code == 0 and '何もしない' in capsys.readouterr().out
