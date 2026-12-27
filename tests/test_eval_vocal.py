# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""歌の打点の比べの道具（tools/eval_vocal.py）: 譜面の全部のノーツが目盛りから一定にずれている曲でも、同じ拍かを比べられる（2026-12-19）"""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import eval_vocal as ev  # noqa: E402
from automap import audio  # noqa: E402

# 半拍の目盛りが多く、1/4 拍・1/3 拍も混じる譜面（拍の頭より裏拍の方が多い＝拍の頭の数では決められない）
CLEAN = sorted({round(x, 3) for x in [*np.arange(4, 60, 1.0), *(np.arange(4, 90, 1.0) + 0.5), 20.25, 20.75, 33.25, 40.333, 40.667]})


def test_on_grid_charts_are_left_alone():
    assert ev.grid_shift(CLEAN) == 0.0
    assert ev.on_grid(CLEAN, 0.0) is CLEAN
    assert ev.grid_shift([]) == 0.0


@pytest.mark.parametrize('shift', [0.002, -0.004, 0.073, -0.091, 0.146, -0.217])
def test_constant_shift_is_found_and_removed(shift):
    beats = [round(b + shift, 3) for b in CLEAN]
    got = ev.grid_shift(beats)
    assert got == pytest.approx(shift, abs=0.001)
    assert ev.on_grid(beats, got) == CLEAN


def test_last_digit_jitter_still_lands_on_the_grid():
    beats = sorted(round(b + 0.146 + (i % 2) * 0.001, 3) for i, b in enumerate(CLEAN))
    assert ev.on_grid(beats, ev.grid_shift(beats)) == CLEAN


def test_scattered_chart_is_not_shifted():
    """目盛りに乗らない譜面（速さが揺れる曲）は、たまたま多い端数に合わせて動かさない"""
    beats = sorted({round(float(b), 3) for b in np.random.default_rng(1).uniform(4, 200, 400)})
    assert ev.grid_shift(beats) == 0.0


def test_map_of_moves_chart_and_audio_together(tmp_path):
    """ノーツから引いた分を音の側（lead_ms）からも引く＝同じ時刻に鳴った音とノーツは同じ拍のまま"""
    bpm, shift = 130.0, 0.146
    notes = [{'_time': round(b + shift, 3), '_type': i % 2, '_lineIndex': 1, '_lineLayer': 0, '_cutDirection': 1} for i, b in enumerate(CLEAN)]
    (tmp_path / 'ExpertPlus.dat').write_text(json.dumps({'_notes': notes}), encoding='utf-8')
    (tmp_path / 'song.egg').write_bytes(b'')
    (tmp_path / 'Info.dat').write_text(json.dumps({
        '_beatsPerMinute': bpm, '_songFilename': 'song.egg', '_difficultyBeatmapSets': [
            {'_beatmapCharacteristicName': 'Standard', '_difficultyBeatmaps': [{'_difficulty': 'ExpertPlus', '_beatmapFilename': 'ExpertPlus.dat'}]}]}), encoding='utf-8')
    m = ev.map_of(str(tmp_path), 'ExpertPlus')
    assert m['beats'].tolist() == CLEAN
    heard = (CLEAN[10] + shift) * 60 / bpm   # そのノーツの時刻（元の音源の秒）
    assert audio.sec_to_beat(heard, bpm, m['lead_ms']) == pytest.approx(CLEAN[10], abs=0.001)
