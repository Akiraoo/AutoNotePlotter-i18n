"""Beat Saber に書き出す窓の「同じ名前のフォルダがあります」（app/bsexport.exists・GET /api/bsexport/exists・2026-11-17）:
書き出す先（<曲のフォルダ>\\<フォルダ名>）にもうフォルダがあれば知らせ、読めればその Info.dat の曲名も返す。
守り: フォルダ名は書き出しと同じ決まり（sanitize_folder）で 1 つの名前だけ・曲のフォルダは設定の書き出し先・候補・窓に出した物だけ
（違えば場所に触らずに断る＝UNC を開きに行かない）・Info.dat は大きさの上限まで"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'app'))
import bsexport  # noqa: E402


@pytest.fixture
def levels(tmp_path, monkeypatch):
    """設定の書き出し先（CustomLevels）と、その中の譜面 2 つ（v2・ANP の印つき／v4）"""
    lv = tmp_path / 'CustomLevels'
    (lv / 'yama-togenkyo').mkdir(parents=True)
    (lv / 'yama-togenkyo' / 'Info.dat').write_text(json.dumps({
        '_version': '2.1.0', '_songName': '桃源郷', '_songAuthorName': 'yama', '_levelAuthorName': 'Oz',
        '_customData': {'_editors': {'_lastEditedBy': 'Auto Note Plotter', 'Auto Note Plotter': {'version': 'v1.0.0'}}}}), encoding='utf-8-sig')
    (lv / 'other-v4').mkdir()
    (lv / 'other-v4' / 'Info.dat').write_text(json.dumps({'version': '4.0.1', 'song': {'title': 'Someone Song', 'author': 'Band'}}), encoding='utf-8')
    (lv / 'no-info').mkdir()
    cfg = tmp_path / 'config.json'
    cfg.write_text(json.dumps({'bs_levels': str(lv)}), encoding='utf-8')
    monkeypatch.setattr(bsexport, 'candidates', lambda cfg=None: [])   # この PC の Beat Saber のフォルダを探さない
    monkeypatch.setattr(bsexport, '_SHOWN', set())
    return SimpleNamespace(CONFIG=cfg, OUT=tmp_path / 'out'), lv


def test_exists_and_song_name(levels):
    ctx, lv = levels
    r = bsexport.exists(ctx, {'levels': str(lv), 'folder': 'yama-togenkyo'})
    assert r == {'folder': 'yama-togenkyo', 'exists': True, 'song': '桃源郷', 'author': 'yama', 'anp': True}
    r = bsexport.exists(ctx, {'levels': str(lv), 'folder': 'other-v4'})   # v4 の Info.dat（song.title）
    assert r['exists'] and r['song'] == 'Someone Song' and r['author'] == 'Band' and not r['anp']
    r = bsexport.exists(ctx, {'levels': str(lv), 'folder': 'no-info'})   # Info.dat の無いフォルダ（ある・曲名は無い）
    assert r == {'folder': 'no-info', 'exists': True}
    assert bsexport.exists(ctx, {'levels': str(lv), 'folder': 'new-folder'}) == {'folder': 'new-folder', 'exists': False}
    # 字の違い（大文字小文字・区切り・後ろの \）は同じ場所
    assert bsexport.exists(ctx, {'levels': str(lv).upper().replace('\\', '/') + '/', 'folder': 'yama-togenkyo'})['exists']


def test_folder_name_rule(levels):
    """フォルダ名は書き出しと同じ決まりを通す（使えない字は落とす）・1 つの名前でなければ探さない"""
    ctx, lv = levels
    r = bsexport.exists(ctx, {'levels': str(lv), 'folder': 'yama-桃源郷togenkyo'})   # 日本語は落とす＝書き出すのは yama-togenkyo
    assert r['folder'] == 'yama-togenkyo' and r['exists']
    for bad in ('..', '.', '', '桃源郷', '..\\..\\Windows', '../x'):
        r = bsexport.exists(ctx, {'levels': str(lv), 'folder': bad})
        assert not r['exists'] and '\\' not in r['folder'] and '/' not in r['folder'], bad
    assert not bsexport.exists(ctx, {'levels': '', 'folder': 'yama-togenkyo'})['exists']


def test_only_known_levels(levels, tmp_path, monkeypatch):
    """設定の書き出し先・候補・窓に出した物でない曲のフォルダには答えない（場所に触る前に断る）"""
    ctx, lv = levels
    other = tmp_path / 'Elsewhere'
    (other / 'x').mkdir(parents=True)
    touched = []
    real = Path.is_dir
    monkeypatch.setattr(Path, 'is_dir', lambda self: touched.append(str(self)) or real(self))
    for bad in (str(other), r'\\attacker\share\CustomLevels', str(lv / 'yama-togenkyo')):
        with pytest.raises(ValueError, match='候補にない'):
            bsexport.exists(ctx, {'levels': bad, 'folder': 'x'})
    assert not any('attacker' in t or 'Elsewhere' in t for t in touched)
    monkeypatch.setattr(bsexport, 'candidates', lambda cfg=None: [{'levels': str(other), 'playlists': '', 'kind': 'Steam'}])   # 候補なら答える
    assert bsexport.exists(ctx, {'levels': str(other), 'folder': 'x'})['exists']
    monkeypatch.setattr(bsexport, 'candidates', lambda cfg=None: [])
    bsexport._SHOWN.add(str(other))   # 窓に出した物（NLM で決めた書き出し先など）も答える
    assert bsexport.exists(ctx, {'levels': str(other), 'folder': 'x'})['exists']


def test_info_size_limit(levels, monkeypatch):
    """Info.dat は大きさの上限まで（大きすぎれば曲名を読まない・フォルダがあることは知らせる）・壊れた中身でも止まらない"""
    ctx, lv = levels
    monkeypatch.setattr(bsexport, 'INFO_MAX', 64)
    r = bsexport.exists(ctx, {'levels': str(lv), 'folder': 'yama-togenkyo'})
    assert r == {'folder': 'yama-togenkyo', 'exists': True}
    monkeypatch.setattr(bsexport, 'INFO_MAX', 1 << 20)
    (lv / 'no-info' / 'Info.dat').write_bytes(b'\xff\xfe{not json')
    assert bsexport.exists(ctx, {'levels': str(lv), 'folder': 'no-info'}) == {'folder': 'no-info', 'exists': True}
    (lv / 'no-info' / 'Info.dat').write_text('[1, 2]', encoding='utf-8')
    assert bsexport.exists(ctx, {'levels': str(lv), 'folder': 'no-info'}) == {'folder': 'no-info', 'exists': True}


def test_plan_remembers_shown_levels(levels, monkeypatch):
    """窓を開く（plan）と、窓に出した曲のフォルダ（書き出し先・候補）を覚える"""
    ctx, lv = levels
    monkeypatch.setattr(bsexport, 'candidates', lambda cfg=None: [{'levels': r'Z:\BS\CustomLevels', 'playlists': '', 'kind': 'BSManager'}])
    ctx.out_file = lambda f: ctx.OUT / Path(f).name
    bsexport.plan(ctx, 'none.nlmf')   # 結果のファイルが無くても窓は開く（error に理由）
    assert str(lv) in bsexport._SHOWN and r'Z:\BS\CustomLevels' in bsexport._SHOWN
