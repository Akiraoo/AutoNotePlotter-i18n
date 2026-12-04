"""くじで型を選ぶ（automap/lottery.py）: 段ごとの候補の数（窓の数・止める判定・2026-11-17 くじに一本化）"""
from automap import lottery

RAR = lottery.RARITY


def _lib(per_class=1, bad=0):
    """作り物の書き出し: 珍しさの段ごとに per_class 個の片手の型（置ける形）と、置けない形（左端の列）を bad 個"""
    hands, n = [], 0
    for r in RAR:
        for _ in range(per_class):
            n += 1
            hands.append({'cycle': [[3, 0, 1], [3, 2, 0], [2, 0, n % 8], [2, 2, n // 8]], 'maps': 2 + n, 'rarity': r, 'freq': r})
    for i in range(bad):
        hands.append({'cycle': [[0, 0, 1], [0, 2, 0], [0, 0, i % 8], [0, 2, 7]], 'maps': 9, 'rarity': RAR[0], 'freq': RAR[0]})
    return {'hands': hands, 'pairs': [], 'songs': 50}


def test_level_counts():
    """段を広げるほど候補は増える（入れ子）・置けない形は数えない"""
    c = lottery.level_counts(_lib(per_class=2, bad=3))
    assert c == [2, 4, 6, 8, 10]
    assert all(a <= b for a, b in zip(c, c[1:]))


def test_depth_and_flat():
    """盛り上がりで使える段（DEPTH）は選んだ段で止まる。区間の「ごく珍しい型まで」は flat＝盛り上がりで下げない（pick の中で level のまま）"""
    assert lottery.depth(4, 0) == 1 and lottery.depth(4, 3) == 4 and lottery.depth(1, 3) == 1
