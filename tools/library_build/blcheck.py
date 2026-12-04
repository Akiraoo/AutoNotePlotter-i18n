"""BeatLeader の基準の判定（NLM の BL 評価リスト＋譜面チェック）を型のライブラリの譜面にかけて、違反・要確認を記録する
（調べ・2026-11-16・docs/ライブラリ仕様.md 6.13）。**落とす処理はつながない**（利用者が結果を見てから決める）。

判定は NLM の tools/bl_ranked_check.py（見えない NLM・NLM の .venv-build の Python・ネットに出ない・NLM のフォルダには書かない）。
R5.A（見えにくさ）の★・Tech は、BL のランクの難易度は BL の値、ほかは nlm-rating の値（fetch.py rate）。

使い方（置き場は --root か app/config.local.json の library_root・NLM は環境変数 NLM_ROOT か設定の nlm_exe の 2 つ上）:
  python -I tools/library_build/blcheck.py list --source ss|bl [--sample N] [--seed 1] [--todo]
        判定にかける一覧 → <置き場>/blcheck/lists/<source>-<日時>.json（--todo は記録の無い譜面だけ）
  python -I tools/library_build/blcheck.py run <一覧.json> [--workers 4]
        判定 → <置き場>/blcheck/runs/<日時>/（NLM の出力そのまま）・譜面ごとの記録 <置き場>/blcheck/maps/<hash>.json（新しい方で置き換え）
  python -I tools/library_build/blcheck.py report [--line 99] [--mc] [--out <表.md>]
        記録のまとめ（決まりごとの出た割合・A の数の分布を BL と SS で比べる・BL の上位 --line % を超える SS の難易度＝落とす「候補」の一覧）
        → 既定 <置き場>/blcheck/report.md。候補は見せるだけで、データベースには何も入れない。

決まりの分け方（見るための分け方・2026-11-16 の案）:
  A 振りの無理さ（置き直しても型に残り得る）・B 置き直しで消える（タイミング・見えにくさ・壁・NJS・速さ）・C 型に関係ない（情報・ライト・カバー・音）
"""
import argparse
import bisect
import json
import os
import random
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

STD = 'Standard'


def nlm_root():
    p = os.environ.get('NLM_ROOT')
    if not p and C.config().get('nlm_exe'):
        p = str(Path(C.config()['nlm_exe']).parents[1])
    if not p or not (Path(p) / 'tools' / 'bl_ranked_check.py').exists():
        raise SystemExit('NLM の場所が分からない（環境変数 NLM_ROOT か app/config.local.json の nlm_exe）')
    return Path(p)


def _folders(root):
    """hash → 譜面のフォルダ（取った物を先に・無ければ手元）"""
    out = {}
    li = C.read_json(root / 'local' / 'index.json') or {'folders': []}
    for e in li['folders']:
        if e.get('hash'):
            out.setdefault(e['hash'], str(Path(li['root']) / e['name']))
    for h, e in (C.read_json(root / 'maps_index.json') or {}).items():
        out[h] = str(root / 'maps' / e['folder'])
    return out


def _rating(root, h):
    """nlm-rating の値 {難易度: (★, Tech, Pass)}（Standard だけ）"""
    r = C.read_json(root / 'rating' / f'{h}.json') or {}
    out = {}
    for x in r.get('results') or []:
        v = ((x.get('ratings') or {}).get('none') or {})
        if x.get('characteristic') == STD and v.get('stars') is not None:
            out[x['difficulty']] = (v['stars'], v.get('tech') or 0.0, v.get('pass') or 0.0)
    return out


def _meta(root, hashes, h):
    k = (hashes.get(h) or {}).get('key')
    return (C.read_json(root / 'meta' / f'{k}.json') if k else None) or {}


def cmd_list(a, root):
    bl = (C.read_json(root / 'bl' / '_ranked.json') or {}).get('hashes', {})
    ss = (C.read_json(root / 'ss' / '_ranked.json') or {}).get('hashes', {})
    hashes = C.read_json(root / 'meta' / '_hashes.json') or {}
    folders = _folders(root)
    maps, miss = [], {'フォルダが無い': 0, '★が無い': 0}
    if a.source == 'ss':
        cand = {h: [x for x in v if x[0] == STD] for h, v in ss.items() if h not in bl}
    else:
        cand = {h: [x for x in v if x[0] == STD] for h, v in bl.items()}
    for h, lbs in cand.items():
        if not lbs:
            continue
        if h not in folders:
            miss['フォルダが無い'] += 1
            continue
        if a.todo and (root / 'blcheck' / 'maps' / f'{h}.json').exists():
            continue
        m = _meta(root, hashes, h)
        md = m.get('metadata') or {}
        diffs = []
        if a.source == 'ss':
            rt = _rating(root, h)
            for _, dn, ss_star, ranked, qual, _ in lbs:
                if dn in rt:
                    st, te, pa = rt[dn]
                    diffs.append({'mode': STD, 'difficulty': dn, 'stars': st, 'tech': te, 'pass': pa, 'ss_stars': ss_star})
            period = min((x[3] or x[4] or '')[:7] for x in lbs)
        else:
            blj = C.read_json(root / 'bl' / f'{h}.json') or {}
            for lb in blj.get('leaderboards') or []:
                d = lb['difficulty']
                if d['modeName'] == STD and d.get('stars'):
                    diffs.append({'mode': STD, 'difficulty': d['difficultyName'], 'stars': d['stars'],
                                  'tech': d.get('techRating') or 0.0, 'pass': d.get('passRating') or 0.0})
            ts = [x[3] for x in lbs if x[3]]
            period = time.strftime('%Y-%m', time.gmtime(min(ts))) if ts else 'initial'
        if not diffs:
            miss['★が無い'] += 1
            continue
        maps.append({'hash': h, 'key': (m.get('id') or (hashes.get(h) or {}).get('key') or h[:8]).lower(),
                     'song': md.get('songName'), 'mapper': md.get('levelAuthorName'), 'period': period,
                     'uploaded': (m.get('uploaded') or '')[:10], 'folder': folders[h], 'ranked_diffs': diffs})
    maps.sort(key=lambda m: m['hash'])
    if a.sample and a.sample < len(maps):
        maps = sorted(random.Random(a.seed).sample(maps, a.sample), key=lambda m: m['hash'])
    # NLM の台本は key で譜面を見分ける＝重なれば hash の頭を足す
    seen = {}
    for m in maps:
        if m['key'] in seen:
            m['key'] = f"{m['key']}.{m['hash'][:8]}"
        seen[m['key']] = 1
    out = root / 'blcheck' / 'lists' / f'{a.source}-{time.strftime("%Y%m%d-%H%M%S")}.json'
    C.write_json(out, {'source': a.source, 'made_at': C.now(), 'sample': a.sample, 'seed': a.seed, 'maps': maps}, indent=0)
    print(f'{a.source}: 一覧 {len(maps)} 譜面・{sum(len(m["ranked_diffs"]) for m in maps)} 難易度（入れなかった {miss}）→ {out}')


def _git_head(p):
    try:
        r = subprocess.run(['git', '-C', str(p), 'log', '-1', '--format=%h %cs'], capture_output=True, text=True, timeout=30)
        dirty = subprocess.run(['git', '-C', str(p), 'status', '--porcelain', '--', 'js/mapcheck'], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() + (' （js/mapcheck に未コミットの直しあり）' if dirty.stdout.strip() else '')
    except (OSError, subprocess.SubprocessError):
        return None


def cmd_run(a, root):
    lst = Path(a.list)
    data = json.loads(lst.read_text(encoding='utf-8'))
    nr = nlm_root()
    py = nr / '.venv-build' / 'Scripts' / 'python.exe'
    if not py.exists():
        raise SystemExit(f'NLM の Python が無い: {py}')
    run = root / 'blcheck' / 'runs' / f'{time.strftime("%Y%m%d-%H%M%S")}-{data["source"]}'
    run.mkdir(parents=True)
    shutil.copyfile(lst, run / 'list.json')
    head = _git_head(nr)
    info = {'source': data['source'], 'list': str(lst), 'maps': len(data['maps']), 'nlm': head, 'started_at': C.now(), 'workers': a.workers}
    C.write_json(run / 'run.json', info, indent=1)
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'NLM_NO_NET': '1', 'PYTHONIOENCODING': 'utf-8'}
    print(f'判定 {len(data["maps"])} 譜面（NLM {head}・作業 {a.workers}）→ {run}', flush=True)
    t0 = time.time()
    r = subprocess.run([str(py), str(nr / 'tools' / 'bl_ranked_check.py'), '--list', str(run / 'list.json'), '--out', str(run),
                        '--workers', str(a.workers)], cwd=str(nr), env=env)
    info.update(finished_at=C.now(), seconds=round(time.time() - t0), returncode=r.returncode)
    C.write_json(run / 'run.json', info, indent=1)
    # 譜面ごとの記録（新しい判定で置き換え）
    by_key = {m['key']: m for m in data['maps']}
    rows = {}
    for line in (run / 'nlm_results.jsonl').read_text(encoding='utf-8').splitlines() if (run / 'nlm_results.jsonl').exists() else []:
        if line.strip():
            x = json.loads(line)
            rows.setdefault(x['key'], []).append(x)
    n = 0
    for line in (run / 'nlm_results_maps.jsonl').read_text(encoding='utf-8').splitlines() if (run / 'nlm_results_maps.jsonl').exists() else []:
        if not line.strip():
            continue
        res = json.loads(line)
        m = by_key.get(res.get('key'))
        if not m:
            continue
        C.write_json(root / 'blcheck' / 'maps' / f'{m["hash"]}.json',
                     {'hash': m['hash'], 'key': m['key'], 'source': data['source'], 'checked_at': info['finished_at'], 'nlm': head,
                      'run': run.name, 'error': res.get('error'), 'diffs': rows.get(m['key'], []), 'map': {k: res.get(k) for k in ('mc', 'input', 'toast', 'wired', 'v4', 'ms', 'wall', 'pageErrors')}})
        n += 1
    print(f'記録 {n} 譜面・{(time.time() - t0) / 60:.1f} 分（終わりの値 {r.returncode}）')


# ---- まとめ ----

# BL の基準の決まり（NLM の blcriteria.js の id）
A_BL = {'R3.B', 'R3.C', 'R4.A.1', 'R4.A.2', 'R4.B.1', 'R4.B.2', 'R4.B.3', 'R4.C', 'R5.C', 'R7.A', 'R7.C'}
B_BL_PREFIX = ('R2.', 'R3.A', 'R4.A.3', 'R4.A.4', 'R4.A.5', 'R4.A.6', 'R5.A', 'R5.B', 'R6.', 'R8.', 'R9')
# 譜面チェック（BS Map Check と同じ項目・mapcheck-panel.js のキー）
A_MC = {'handclap', 'hitboxStair', 'hitboxReverseStair', 'hitboxInline', 'hitboxPath', 'parallelNotes', 'hammerHit', 'shradoAngle',
        'inlineAngle', 'doubleDirectional', 'stackedNote', 'excessiveDouble'}
B_MC = {'visionBlock', 'ebpm', 'ebpmSwing', 'acceptablePrec', 'slowSlider', 'varySwing', 'jdHigh', 'jdVeryHigh', 'jdVeryLow', 'njsHigh',
        'njsLow', 'njsUnset', 'rtQuick', 'negOffset', 'hotStart', 'shortObstacle', 'centerObstacle', 'zeroObstacle', 'timingDifference',
        'improperWindow', 'improperArc', 'improperChain', 'unrankableChain', 'stackedBomb', 'beforeStart', 'afterEnd'}
JA = {'R3.B': '振り始めを反対色がふさぐ', 'R3.C': '当たり判定の悪用', 'R4.A.1': '振りを引き延ばす余分なノーツ', 'R4.A.2': '複数ノーツの振りの速さが一定でない',
      'R4.B.1': '1 振りで 45°以内に切れない', 'R4.B.2': '振りの軌道が両側に曲がる', 'R4.B.3': '振りの曲がりの半径', 'R4.C': '手拍子を誘う配置',
      'R5.C': '曖昧なリセット', 'R7.A': '振りの軌道上のボム', 'R7.C': 'ボムが枠の外へ追い出す',
      'handclap': '手拍子になる配置', 'hitboxStair': 'ヒットボックスの階段', 'hitboxReverseStair': 'ヒットボックスの逆階段',
      'hitboxInline': 'ヒットボックスの重なり（同じ列）', 'hitboxPath': '振りの経路のヒットボックスの重なり', 'parallelNotes': '平行ノーツ',
      'hammerHit': 'ボムに向かって振る', 'shradoAngle': 'シュラド角', 'inlineAngle': '同じ位置での急な角度変化',
      'doubleDirectional': '同じ向きへの連続スイング', 'stackedNote': '重なったノーツ', 'excessiveDouble': '両手同時が多すぎる',
      'R1.A.4': 'カバー画像', 'R1.D.1': '最初のノーツまで 1.5 秒', 'R1.D.2': '最後のノーツの後 2 秒', 'R1.F': '45 秒以上', 'R1.G': '他の譜面と 40% 同じ',
      'R2.A': 'タイミング 12ms', 'R3.A.1': '奥行きの重なり', 'R3.A.2': '壁と重なる', 'R4.A.3': 'スライダーの精度', 'R4.A.6': 'チェーンの長さ',
      'R5.A': '見えにくさ（式）', 'R5.B.3': '壁が出現を隠す', 'R7.B': 'ボムのライト', 'R8.A.2': '壁をよける時間', 'R8.A.3': '頭を動かす回数',
      'R8.B': '壁が外の列へ追い出す', 'R8.D.1': 'しゃがむ壁の下段', 'R10.A': 'ライトの数', 'R11.B': '曲名の文字', 'R11.C': '特殊文字',
      'R11.D.2': '曲名のタグ', 'R11.H.1': '難易度名', 'R11.H.5': '★の順',
      'visionBlock': '視界妨害', 'ebpm': '実効 BPM が高い', 'ebpmSwing': '実効 BPM が高い（振り）', 'acceptablePrec': '1/8・1/6 に乗らない',
      'slowSlider': '遅いスライダー', 'varySwing': 'スライダーの速さ', 'jdHigh': 'JD が長め', 'jdVeryHigh': 'JD がとても長い', 'jdVeryLow': 'JD がとても短い',
      'rtQuick': '反応時間が短い', 'hotStart': '開始直後のノーツ', 'insufficientLight': 'ライトが足りない', 'unlitBomb': '照らされないボム',
      'timingDifference': '拍の目盛りとのずれ'}
MIN_HITS = 3   # 候補にする時の最小の数（1〜2 か所は誤検出と見分けにくい）


def cat_bl(rid):
    if rid in A_BL:
        return 'A'
    return 'B' if rid.startswith(B_BL_PREFIX) else 'C'


def cat_mc(k):
    return 'A' if k in A_MC else 'B' if k in B_MC else 'C'


def _n(beats):
    return len(beats) if beats else 1


def diff_rows(root, mc=False):
    """記録 → 難易度ごとの行 {source, hash, key, song, mapper, diff, stars, notes, bl: {id: (状態, 数)}, mc: {key: (状態, 数)}, a: A の数}"""
    out = []
    for f in sorted((root / 'blcheck' / 'maps').glob('*.json')):
        d = C.read_json(f)
        notes = {x['d']: x.get('notes') for x in ((d.get('map') or {}).get('input') or {}).get('diffs') or []}
        for r in d.get('diffs') or []:
            row = {'source': d['source'], 'hash': d['hash'], 'key': d['key'], 'song': r.get('song'), 'mapper': r.get('mapper'),
                   'diff': r['difficulty'], 'stars': r.get('stars'), 'period': r.get('period'), 'error': r.get('error') or d.get('error'),
                   'notes': notes.get(r['difficulty']), 'bl': {}, 'mc': {}}
            for b in r.get('bl') or []:
                row['bl'][b['id']] = (b['status'], sum(_n(x['beats']) for x in b['findings'] if x['status'] in ('fail', 'check')))
            for x in (r.get('mc') or {}).get('results') or []:
                if x['status'] in ('rank', 'error', 'warn'):
                    row['mc'][x['key']] = (x['status'], _n(x['beats']))
            # A の項目ごとの数。既定は BL の基準の決まりだけ（利用者「BS Map Check は BL より古い基準なので選抜に使わない」・2026-11-16）。
            # NLM の BL の実装は R3.C（ヒットボックス 4 種）・R4.C（手拍子）・R4.A.2（スライダーの速さ）で譜面チェックの判定を借りている＝その分は BL の決まりの名で入る。
            # mc=True は譜面チェックの A の項目も足す（R3.C・R4.C は譜面チェックの写しなので重ねない）
            if mc:
                row['A'] = {('mc', k): n for k, (s, n) in row['mc'].items() if cat_mc(k) == 'A'}
                row['A'].update({('bl', k): n for k, (s, n) in row['bl'].items() if cat_bl(k) == 'A' and k not in ('R3.C', 'R4.C')})
            else:
                row['A'] = {('bl', k): n for k, (s, n) in row['bl'].items() if cat_bl(k) == 'A'}
            out.append(row)
    return out


def _per100(r, k):
    return r['A'].get(k, 0) * 100 / r['notes']


def _pct(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    return xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))]


def cmd_report(a, root):
    rows = diff_rows(root, mc=a.mc)
    ok = [r for r in rows if not r['error'] and r['notes']]
    src = {s: [r for r in ok if r['source'] == s] for s in ('bl', 'ss')}
    L = []
    p = L.append
    p('# BL の基準の判定のまとめ（調べ・何も落としていない）')
    p('')
    p(f'作った日 {C.now()}・記録 {len({r["hash"] for r in rows})} 譜面・{len(rows)} 難易度（判定できなかった {len(rows) - len(ok)}）')
    for s, xs in src.items():
        p(f'- {s.upper()}: {len({r["hash"] for r in xs})} 譜面・{len(xs)} 難易度')
    p('')
    p('## 決まりごとの出た割合（難易度のうち 1 つ以上出た %・出た物の数の中央値）')
    p('')
    p('| 分け | 決まり | 内容 | BL | SS |')
    p('|---|---|---|---|---|')
    keys = sorted({('bl', k) for r in ok for k in r['bl']} | {('mc', k) for r in ok for k in r['mc']},
                  key=lambda t: ((cat_bl if t[0] == 'bl' else cat_mc)(t[1]), t[0], t[1]))

    def cell(xs, kind, k):
        hit = [r[kind][k] for r in xs if k in r[kind]]
        if not xs:
            return '-'
        fails = sum(1 for s, _ in hit if s in ('fail', 'rank', 'error'))
        med = _pct([n for _, n in hit], 50) if hit else 0
        return f'{len(hit) * 100 / len(xs):.0f}%（違反 {fails * 100 / len(xs):.0f}%・{med}）'
    for kind, k in keys:
        c = (cat_bl if kind == 'bl' else cat_mc)(k)
        if kind == 'mc' and not a.mc:
            c += '（参考・選抜に使わない）'
        p(f'| {c} | {"BL " if kind == "bl" else "譜面チェック "}{k} | {JA.get(k, "")} | {cell(src["bl"], kind, k)} | {cell(src["ss"], kind, k)} |')
    p('')
    akeys = sorted({k for r in ok for k in r['A']})
    p('## A（振りの無理さ）の項目ごとの 100 ノーツあたりの数（BL のランク譜面の分布と SS）')
    p('')
    p(f'| 項目 | 内容 | BL 中央 | BL 95% | BL {a.line:g}% | BL 一番多い | SS 中央 | SS 95% | SS {a.line:g}% | SS 一番多い |')
    p('|---|---|---|---|---|---|---|---|---|---|')
    lines = {}
    for k in akeys:
        bv = [_per100(r, k) for r in src['bl']]
        sv = [_per100(r, k) for r in src['ss']]
        lines[k] = _pct(bv, a.line) if bv else None
        f = lambda v, q: f'{_pct(v, q):.2f}' if v else '-'   # noqa: E731
        p(f'| {k[1]} | {JA.get(k[1], "")} | {f(bv, 50)} | {f(bv, 95)} | {f(bv, a.line)} | {f(bv, 100)} | {f(sv, 50)} | {f(sv, 95)} | {f(sv, a.line)} | {f(sv, 100)} |')
    p('')
    if not src['bl']:
        p('BL の記録が無いので線を引けない。')
    else:
        blv = {k: sorted(_per100(r, k) for r in src['bl']) for k in akeys}

        def share(k, v):
            """BL のランク譜面のうち、100 ノーツあたりの数が v 以上の難易度の %"""
            xs = blv[k]
            return (len(xs) - bisect.bisect_left(xs, v - 1e-12)) * 100 / len(xs)

        def over(r, q):
            out = []
            for k, n in r['A'].items():
                v = _per100(r, k)
                if n >= MIN_HITS and v > _pct(blv[k], q):
                    out.append((share(k, v), k, n))
            return out

        def year(r):
            return (r.get('period') or '')[:4] or '日付なし'
        p('## 線の位置ごとの数（A のどれかの項目が、BL のランク譜面のその位置を超え、しかも 3 か所以上）')
        p('')
        p('| 線（BL の分布の） | SS の難易度 | SS の譜面 | BL の難易度（比べの目安） |')
        p('|---|---|---|---|')
        for q in (99, 99.5, 99.9, 100):
            cs = [r for r in src['ss'] if over(r, q)]
            bs = [r for r in src['bl'] if over(r, q)]
            p(f'| {"一番多い物" if q == 100 else f"{q:g}%"} | {len(cs)} / {len(src["ss"])}（{len(cs) * 100 / max(len(src["ss"]), 1):.1f}%） | '
              f'{len({r["hash"] for r in cs})} | {len(bs)} / {len(src["bl"])}（{len(bs) * 100 / len(src["bl"]):.1f}%） |')
        cand = sorted([(r, over(r, a.line)) for r in src['ss'] if over(r, a.line)], key=lambda t: min(x[0] for x in t[1]))
        p('')
        p(f'## 落とす「候補」の一覧（線 {a.line:g}%・まだ何も落としていない）')
        p('')
        p(f'SS {len(cand)} / {len(src["ss"])} 難易度（{len({r["hash"] for r, _ in cand})} 譜面）。超えた項目（項目ごとの難易度の数）: '
          + '・'.join(f'{JA.get(k[1], k[1])} {n}' for k, n in sorted(Counter(k for _, o in cand for _, k, _ in o).items(), key=lambda t: -t[1])))
        p('')
        p('SS でランクになった年ごとの候補: ' + '・'.join(
            f'{y} {sum(1 for r, _ in cand if year(r) == y)}/{sum(1 for r in src["ss"] if year(r) == y)}'
            for y in sorted({year(r) for r in src['ss']})))
        p('')
        p('並びは目立つ順（「BL で x% だけ」は、BL のランク譜面のうち 100 ノーツあたりでそれ以上の難易度の割合。0% は BL のどの譜面よりも多い）。')
        p('')
        p('| key | 曲 | 作者 | 難易度 | SS でランク | ★（nlm-rating） | ノーツ | 超えた項目（か所・BL で何 % だけ） |')
        p('|---|---|---|---|---|---|---|---|')
        for r, o in cand[:a.top]:
            p(f'| {r["key"]} | {r["song"]} | {r["mapper"]} | {r["diff"]} | {r.get("period") or "-"} | {r["stars"]:.2f} | {r["notes"]} | '
              + '・'.join(f'{JA.get(k[1], k[1])} {n}（BL で {s:.1f}%）' for s, k, n in sorted(o)) + ' |')
        if len(cand) > a.top:
            p(f'| … | ほか {len(cand) - a.top} 難易度 | | | | | | |')
    out = Path(a.out) if a.out else root / 'blcheck' / 'report.md'
    out.write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'まとめ → {out}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['list', 'run', 'report'])
    ap.add_argument('--line', type=float, default=99)
    ap.add_argument('--top', type=int, default=200)
    ap.add_argument('--mc', action='store_true', help='譜面チェック（BS Map Check）の項目も選抜の候補に使う（既定は BL の基準だけ）')
    ap.add_argument('--out')
    ap.add_argument('list', nargs='?')
    ap.add_argument('--root')
    ap.add_argument('--source', choices=['ss', 'bl'], default='ss')
    ap.add_argument('--sample', type=int)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--todo', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    root = C.raw_root(a.root)
    if a.cmd == 'run' and not a.list:
        raise SystemExit('一覧の .json を渡す')
    globals()[f'cmd_{a.cmd}'](a, root)


if __name__ == '__main__':
    main()
