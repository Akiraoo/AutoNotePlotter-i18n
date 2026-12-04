"""前の版から今の版へ更新しても困らないかの確かめ（2026-11-21 利用者「バージョンアップした場合に問題は起きないかチェックして」・
docs/アプリ仕様.md 23 節）。checkset.py release の「更新」の段は、今の版を次の番号にしただけの物（同じ中身）への更新＝前の版の更新の仕組みと、
前の版で作ったデータを今の版が読めるかは見ない。ここでは:

  1. 公開した前の版の zip を展開して入れる（使う人と同じ・作業フォルダと音を分ける部品は準備済みの形＝checkset の parts/cpu）
  2. 前の版で曲を作る: デモ曲の取り込み → ライブラリの設定・区間の指示・同じ振り・展開の設定（画面が保存する形）→ 作り直し（変えた所だけ）→
     難易度の展開（下へ 2 つ）→ ★ → Beat Saber に書き出す（置き場の中・プレイリスト）
  3. 前の版の「更新」（前の版の app/update.py と起動用の exe）で、今の版（checkset.py release が作った build/release）に差し替える
  4. 今の版で同じ曲を続ける: 更新の知らせ・準備（音を分ける部品を入れ直さない・同梱の型のライブラリ）・曲の一覧・曲のデータ・作業ファイル・
     履歴・未反映の知らせ（更新しただけで「未反映」が出ない）・型の数（止まらない）・★・作り直し（変えた所だけ＝前の譜面に寄せる・
     流れの計算をコンパイルしない）・展開・書き出し（同じフォルダ・プレイリストは 1 行のまま）・前の版で控えた履歴を戻す

使い方（.venv の Python・先に checkset.py release で今の版の配布物を作る）:
  .venv/Scripts/python.exe tools/dist/upgrade_check.py --from <前の版の zip か、zip と update.json のフォルダ> [--to <今の版の release>] [--port 8784]
置き場は checkset.py と同じ（--dir か app/config.local.json の check_dir）。結果は <置き場>/upgrade/report.md（upgrade/ は毎回まっさら・
通ったら入れたアプリの写しは消す）。前の版の zip は置き場の published/<版>/ に控えておく（release を流すと build/ は今の版で書き換わる）。"""
import argparse
import contextlib
import json
import os
import shutil
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import checkset as CS  # noqa: E402  （サーバー・配布元・環境・部品・デモ曲の関数）
from checkset import Fail, need, q, say  # noqa: E402

REPO = CS.REPO
SONG = CS.SONG
FOLDER = 'ANP-upgrade-demo'


class URun(CS.Run):
    def __init__(self, root, a):
        super().__init__(root, a)
        self.run = root / 'upgrade'
        self.logs = self.run / 'logs'

    def report(self, ok):
        p = super().report(ok)
        txt = p.read_text(encoding='utf-8').replace('# リリースの前の通しの確かめ', '# 前の版からの更新の確かめ', 1)
        p.write_text(txt, encoding='utf-8')
        return p


def kill_leftovers(d):
    import psutil
    me = {os.getpid(), *(x.pid for x in psutil.Process().parents())}
    pre = str(d).lower() + os.sep
    for p in psutil.process_iter(['exe']):
        with contextlib.suppress(psutil.Error, OSError):
            if p.pid not in me and (p.info['exe'] or '').lower().startswith(pre):
                p.kill()


def zip_of(p):
    p = Path(p)
    if p.is_dir():
        zs = sorted(p.glob('AutoNotePlotter-*.zip'))
        need(len(zs) == 1, f'zip が 1 つでない: {p}')
        return zs[0]
    return p


def notes_of(nlmf_path, diff=None):
    """結果のファイルの難易度のノーツ（拍・列・段・色・向き）"""
    from automap import nlmf
    proj = nlmf.load(nlmf_path)
    dk = nlmf.diff_key(proj, diff) if diff else nlmf.diff_key(proj)
    return [(round(n['beat'], 3), n['x'], n['y'], n['c'], n['d']) for n in nlmf.clip_notes(proj, dk)]


def same_rate(a, b):
    """同じノーツ（拍・置き方とも）の割合（前の数に対して）"""
    if not a:
        return 0.0
    return sum((Counter(a) & Counter(b)).values()) / len(a)


def export(srv, file, levels, n):
    p = srv.get(f'/api/bsexport/plan?file={q(file)}')
    plan = p['plan']
    ch = dict(plan['info'], levelAuthorName='ANP の確かめ')
    for k in ('bpm', 'environment', 'cover', 'cover_embedded'):
        ch.pop(k, None)
    ds = [d['diff'] for d in plan['diffs'] if not d['empty']]
    r = srv.post('/api/bsexport/run', {'file': file, 'changes': ch, 'folder': FOLDER, 'diffs': ds, 'playlist': {'title': 'Auto Note Plotter'},
                                       'levels': str(levels), 'save_info': True})
    j = srv.wait_job(r['id'], timeout=600, what=f'書き出し {n}: ')
    return ds, (j.get('result') or {})


def bs_hash(dst):
    import hashlib
    infod = json.loads((dst / 'Info.dat').read_text(encoding='utf-8'))
    names = [bm['_beatmapFilename'] for st_ in infod['_difficultyBeatmapSets'] for bm in st_['_difficultyBeatmaps']]
    return hashlib.sha1((dst / 'Info.dat').read_bytes() + b''.join((dst / x).read_bytes() for x in names)).hexdigest().upper(), names


HARD_LAST = '難しい'   # 置き方の難しさの一番上（＝絞らない・library_db.HARD の最後）


def lib_of(t, pl, lib_default):
    """展開の窓（app/static/js/expand.js の libOf）と同じ決まりで、保存した行の型の範囲: 既定の行（plan）は今の既定・★の帯の行は今の既定に
    行の★・全部の行は★を外す・行の型の頻度（over.freq・over.rarity）と置き方の難しさ（over.hard）を重ねる"""
    import copy
    mode = t.get('mode') if t.get('mode') in ('band', 'all') else 'plan'
    over = t.get('over') or {}
    if mode == 'band' and (t.get('library') or {}).get('stars'):
        f = dict(copy.deepcopy((pl or {}).get('library') or lib_default or {}), stars=list(t['library']['stars']))
    elif mode == 'all':
        f = copy.deepcopy((pl or {}).get('library') or lib_default or {})
        f.pop('stars', None)
    else:
        f = copy.deepcopy(pl['library']) if pl and pl.get('library') else None
    if not f:
        return f
    if 'freq' in over:
        f.pop('rarity', None)
        if over['freq']:
            f['freq'] = over['freq']
        else:
            f.pop('freq', None)
        if over.get('rarity'):
            f['rarity'] = over['rarity']
    if 'hard' in over:
        if over['hard'] and over['hard'] != HARD_LAST:
            f['hard'] = over['hard']
        else:
            f.pop('hard', None)
    return f


def expand(srv, file, base, downs, what):
    pl = srv.post('/api/expand/plan', {'file': file, 'base': base, 'targets': downs}, timeout=600)
    tg = [{'diff': d, 'ratio': pl['plans'][d]['ratio'], 'library': pl['plans'][d].get('library')} for d in downs]
    r = srv.post('/api/expand/start', {'file': file, 'from': base, 'base': base, 'targets': tg})
    j = srv.wait_job(r['id'], timeout=1800, what=what)
    res = {x['diff']: x for x in j.get('results') or []}
    need(all(res.get(d, {}).get('notes') for d in downs), f'派生ができていない: {[(d, res.get(d, {}).get("notes"), res.get(d, {}).get("error")) for d in downs]}')
    return pl, res


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='前の版から今の版へ更新しても困らないかの確かめ')
    ap.add_argument('--from', dest='old', required=True, help='前の版の zip か、zip と update.json のフォルダ（公開した物）')
    ap.add_argument('--to', help='今の版の release（zip と update.json）・既定は置き場の build/release')
    ap.add_argument('--dir', help='置き場（既定は app/config.local.json の check_dir）')
    ap.add_argument('--port', type=int, default=8784)
    a = ap.parse_args(argv)
    import psutil  # noqa: F401  （後片付けに使う）
    root = CS.check_root(a.dir)
    R = URun(root, a)
    kill_leftovers(R.run)
    CS.rmtree(R.run)
    R.logs.mkdir(parents=True)
    old_zip = zip_of(a.old)
    to_rel = Path(a.to) if a.to else root / 'build' / 'release'
    work = R.run / '作業 フォルダ'
    cfgp, lad = R.run / 'config.json', R.run / 'lad'
    levels, playlists = R.run / 'levels', R.run / 'playlists'
    file = f'{SONG}.intent-s1.nlmf'
    srv = rels = None
    ok = False
    try:
        new_m = json.loads((to_rel / 'update.json').read_text(encoding='utf-8'))
        B = new_m['version']

        # 1. 前の版を入れる（zip を展開＝使う人と同じ）
        with R.step('前の版を入れる（公開した zip を展開）') as s:
            with zipfile.ZipFile(old_zip) as z:
                z.extractall(R.run / 'app')
            infos = list((R.run / 'app').glob('*/build-info.json'))
            need(len(infos) == 1, f'展開した中に build-info.json が 1 つでない: {infos}')
            app = infos[0].parent
            A = CS.ver_of(app)
            need(A and A != B, f'前の版 {A}・今の版 {B}')
            R.notes.update({'前の版': f'{A}（{old_zip.name}）', '今の版': f'{B}（{to_rel}）'})
            nb_old = CS.flow_cache(app)
            s['note'] = f'{A}・{app}'

        pack = CS.ensure_parts(root, 'cpu')
        for x in (work / 'out', work / 'cache', levels, playlists, lad):
            x.mkdir(parents=True, exist_ok=True)
        cfgp.write_text(json.dumps({'bs_levels': str(levels), 'bs_playlists': str(playlists), 'work_dir': str(work), 'sep_dir': str(pack),
                                    'sep_variant': 'cpu', 'setup_done': True}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        rels = CS.Releases(a.port + 1)
        old_rel = old_zip.parent
        if (old_rel / 'update.json').exists() and json.loads((old_rel / 'update.json').read_text(encoding='utf-8')).get('version') == A:
            rels.publish(old_rel)   # 前の版を使っている間の最新＝前の版（起動した時の更新の確かめは「最新です」）
        env = CS.dist_env(cfgp, lad, rels.url)
        srv = CS.Server('old', app / 'runtime' / 'python.exe', app, env, a.port, R.logs)

        # 2. 前の版で曲を作る
        with R.step(f'前の版（{A}）で起動') as s:
            st = srv.start()
            need(st['ready'] and not st['need_setup'], f'準備が揃っていない: {st.get("work")} {st.get("sep")}')
            up = srv.get('/api/update/status')
            need(up['current'] == A, f'版: {up}')
            s['note'] = f'型のライブラリ {st["library"].get("maps")} 曲'

        song, _ = CS.ensure_demo(root)
        with R.step(f'前の版でデモ曲を取り込む（ライブラリは前の版でよく使う形＝時期自動・★〜8.5・珍しいまで・置き方はふつうまで）') as s:
            pr = srv.post('/api/import/probe', {'path': str(song)})
            lib = srv.get('/api/library')
            lib0 = dict(lib['default'], stars=[0, 8.5], freq='珍しい', hard='ふつう')
            r = srv.post('/api/import/start', {'path': pr['path'], 'name': SONG, 'title': pr['title'], 'artist': pr.get('artist') or '',
                                                'cover': pr['covers'][0], 'library': lib0})
            srv.wait_job(r['id'], timeout=3600, what='取り込み: ')
            need((work / 'out' / file).exists(), '結果のファイルが無い')
            ex = srv.get(f'/api/expand?file={q(file)}')
            base = ex['base']
            order = ex['order']
            downs = [d for d in reversed(order[:order.index(base)])][:2]
            s['note'] = f'基準 {base}・ライブラリ {json.dumps(srv.get(f"/api/work?file={q(file)}").get("library"), ensure_ascii=False)}'

        with R.step('前の版で意思入れ（区間の指示・同じ振り・展開の設定を画面と同じ形で保存）→ 作り直し（変えた所だけ）') as s:
            w = srv.get(f'/api/work?file={q(file)}')
            last = max(n[0] for n in notes_of(work / 'out' / file, base))
            need(last > 96, f'デモ曲の譜面が短い（最後のノーツ {last} 拍）')
            w['ranges'] = [{'b0': 16, 'b1': 24, 'set': {'amount': 1, 'rare': 1}},
                           {'b0': 32, 'b1': 40, 'set': {'motif': {'group': '確かめ', 'mode': 'same'}}},
                           {'b0': 64, 'b1': 72, 'set': {'motif': {'group': '確かめ', 'mode': 'same'}}},
                           {'b0': 80, 'b1': 88, 'set': {'amount': -1, 'speed': 1}}]
            # 展開の設定（前の版の画面が保存する形）: 1 つ目は既定（plan）・2 つ目は★の帯を選んで型の頻度を重ねた行（前の版の頻度は 3 段）
            w['expand'] = {'at': time.strftime('%Y-%m-%dT%H:%M:%S'), 'from': base, 'base': base, 'up': 0, 'down': 2, 'step_pct': 10,
                           'targets': [{'diff': downs[0], 'ratio': None, 'auto_ratio': True, 'mode': 'plan', 'library': w.get('library')},
                                       {'diff': downs[1], 'ratio': None, 'auto_ratio': True, 'mode': 'band',
                                        'library': dict(w.get('library') or {}, stars=[0, 6.5]), 'over': {'freq': 'よくある'}}]}
            CS.api(srv.base, 'PUT', f'/api/work?file={q(file)}', w)
            r = srv.post('/api/generate', {'file': file})
            srv.wait_job(r['id'], timeout=1800, what='作り直し: ')
            rp = (work / 'out' / f'{SONG}.intent-s1.report.md').read_text(encoding='utf-8')
            need('データベースが使えない' not in rp, '型のデータベースが使えなかった')
            s['note'] = f'区間の指示 {len(w["ranges"])}・展開の設定 {len(w["expand"]["targets"])} 行'

        with R.step('前の版で難易度の展開（下へ 2 つ）・★・Beat Saber に書き出す') as s:
            _, res = expand(srv, file, base, downs, '展開: ')
            rt = srv.get(f'/api/rating?file={q(file)}&wait=120', timeout=180)
            need(rt.get('ok'), f'★を測れない: {rt.get("error") or rt}')
            ds, _ = export(srv, file, levels, 1)
            h_old, _ = bs_hash(levels / FOLDER)
            vers_old = srv.get(f'/api/versions?file={q(file)}')['versions']
            work_old = srv.get(f'/api/work?file={q(file)}')
            notes_old = notes_of(work / 'out' / file, base)
            derived_old = {d: notes_of(work / 'out' / file, d) for d in downs}
            s['note'] = (f'{"・".join(f"{d} {res[d]["notes"]}" for d in downs)} ノーツ・★{rt.get("stars")}・書き出し {len(ds)} 難易度・'
                         f'履歴 {len(vers_old)} 版・基準 {len(notes_old)} ノーツ')

        # 3. 前の版の「更新」で今の版へ
        with R.step(f'前の版の「更新」で今の版へ（{A} → {B}・手元の配布元・前の版の更新の仕組みと起動用の exe）') as s:
            rels.publish(to_rel)
            c = srv.get('/api/update/check')
            need(c['newer'] and c['latest'] == B and c['auto'] == 'ok', f'新しい版が見つからない: {c}')
            shown = [n['version'] for n in c.get('notes') or []]
            need(B in shown and A not in shown, f'更新の窓に出る変更点の版: {shown}')
            r = srv.post('/api/update/download')
            srv.wait_job(r['id'], timeout=900, what='更新: ')
            need((app / '_update' / 'new' / CS.BE.NAME / CS.BE.EXE).is_file(), '展開した新しい版が無い')
            r = srv.post('/api/update/apply')
            need(r.get('ok'), f'差し替えを始められない: {r}')
            srv.stop()
            logf = app / '_update' / 'apply.log'
            t = time.time()
            while time.time() - t < 300:
                txt = logf.read_text(encoding='utf-8', errors='replace') if logf.exists() else ''
                if 'できた:' in txt or '失敗' in txt:
                    break
                time.sleep(0.3)
            time.sleep(1.5)
            txt = logf.read_text(encoding='utf-8', errors='replace') if logf.exists() else ''
            (R.logs / 'apply.log').write_text(txt, encoding='utf-8')
            need('できた:' in txt, f'差し替えに失敗: {txt[-600:]}')
            need(CS.ver_of(app) == B and CS.ver_of(app / f'_previous_{A}') == A, f'差し替えた後の版: {CS.ver_of(app)}・前の版 {CS.ver_of(app / f"_previous_{A}")}')
            s['note'] = f'zip {CS.mb(new_m["zip"]["size"])}・変更点 {len(c.get("notes")[0].get("ja") or [])} 行・配布元への要求 {len(rels.hits)}'

        # 4. 今の版で同じ曲を続ける
        with R.step(f'今の版（{B}）で起動（更新の知らせ・準備・同梱物・曲の一覧）') as s:
            st = srv.start()
            u = srv.get('/api/update/status')
            need(u['current'] == B and u['justUpdated'] == {'from': A, 'to': B}, f'起動し直した版: {u}')
            need(st['ready'] and not st['need_setup'], f'準備が揃っていない（入れ直しを求める？）: work={st.get("work")} sep={st.get("sep")}')
            need(st['sep'].get('ok') and not st['sep'].get('stage') in ('must',), f'音を分ける部品: {st["sep"]}')
            lib = st['library']
            need(lib['ok'] and lib.get('dist') and Path(lib['path']).resolve() == (app / 'data' / 'library-dist.sqlite').resolve(), f'型のライブラリ: {lib}')
            need(st['rating'].get('ok') and st['rating'].get('bundled'), f'★を測る部品: {st["rating"]}')
            t = time.time()
            while (app / '_update').exists() and time.time() - t < 60:
                time.sleep(0.3)
            need(not (app / '_update').exists(), '_update が片付かない')
            need(any(x['song'] == SONG for x in srv.get('/api/songs')), '曲の一覧にデモ曲が無い')
            nb_new = CS.flow_cache(app)
            need(any(k.endswith('.nbi') for k in nb_new), '流れの計算（Numba）のコンパイル済みの控えが無い')
            s['note'] = (f'型のライブラリ {lib.get("maps")} 曲（ScoreSaber {"あり" if lib.get("ss") else "なし"}）・音を分ける部品 {st["sep"].get("stage") or "ok"}・'
                         f'流れの計算の控え {len(nb_old)} → {len(nb_new)} 個')

        with R.step('前の版で作った曲を開く（曲のデータ・作業ファイル・履歴・未反映の知らせ・型の数）') as s:
            t = time.time()
            sd = srv.get(f'/api/song?file={q(file)}', timeout=600)
            took = time.time() - t
            need(sd.get('bpm'), f'曲のデータ: {list(sd)[:10]}')
            w2 = srv.get(f'/api/work?file={q(file)}')
            for k in ('ranges', 'library', 'expand', 'line'):
                need(json.dumps(w2.get(k), sort_keys=True, ensure_ascii=False) == json.dumps(work_old.get(k), sort_keys=True, ensure_ascii=False),
                     f'作業ファイルの {k} が変わった: {json.dumps(work_old.get(k), ensure_ascii=False)[:200]} → {json.dumps(w2.get(k), ensure_ascii=False)[:200]}')
            vers = srv.get(f'/api/versions?file={q(file)}')
            need(len(vers['versions']) == len(vers_old) and vers['current'], f'履歴: {len(vers_old)} → {len(vers["versions"])}・今の版 {vers.get("current")}')
            pend = srv.get(f'/api/versions/pending?file={q(file)}')
            need(pend.get('state') == 'none', f'更新しただけで未反映の知らせが出る: {pend}')
            cnt = srv.post('/api/library/count', {'library': w2.get('library'), 'file': file})
            need(cnt.get('available') is not False and not cnt.get('block'), f'型が足りなくて作れない: {cnt.get("warns")} {cnt.get("error")}')
            ch = srv.get(f'/api/chart?file={q(file)}')
            need(len(ch.get('notes') or []) == len(notes_old), f'帯の作った譜面: {len(ch.get("notes") or [])}・前 {len(notes_old)}')
            s['note'] = (f'曲のデータを作り直して {took:.0f} 秒・作業ファイルはそのまま・履歴 {len(vers["versions"])} 版・未反映なし・'
                         f'テーマに使える型 {cnt.get("themes")}（{cnt.get("pick")}・前の選び方なら {cnt.get("fit_themes")}）・知らせ {cnt.get("warns") or "なし"}')

        with R.step('今の版で ★・作り直し（変えた所だけ＝前の譜面に寄せる）') as s:
            rt = srv.get(f'/api/rating?file={q(file)}&wait=120', timeout=180)
            need(rt.get('ok'), f'★を測れない: {rt.get("error") or rt}')
            r = srv.post('/api/generate', {'file': file})
            srv.wait_job(r['id'], timeout=1800, what='作り直し: ')
            rp = (work / 'out' / f'{SONG}.intent-s1.report.md').read_text(encoding='utf-8')
            need('データベースが使えない' not in rp, '型のデータベースが使えなかった')
            notes_new = notes_of(work / 'out' / file, base)
            beats = lambda ns: [n[0] for n in ns]
            nb2 = CS.flow_cache(app)
            need(nb2 == nb_new, f'流れの計算をコンパイルした（控えが変わった: {sorted(set(nb2.items()) ^ set(nb_new.items()))[:6]}）')
            lot = [ln for ln in rp.splitlines() if 'くじ' in ln][:1]
            s['note'] = (f'★{rt.get("stars")}・基準 {len(notes_old)} → {len(notes_new)} ノーツ・前と同じ置き方 {same_rate(notes_old, notes_new):.0%}・'
                         f'同じ打点 {same_rate(beats(notes_old), beats(notes_new)):.0%}・流れの計算はコンパイルしなかった・{lot[0][:80] if lot else "くじの行なし"}')

        with R.step('今の版で難易度の展開（前の版の画面が保存した展開の設定を、展開の窓と同じ決まりで読む）・書き出し（同じフォルダ）') as s:
            ex2 = srv.get(f'/api/expand?file={q(file)}')
            last_t = [t for t in (ex2.get('expand') or {}).get('targets') or [] if t.get('diff') != base]
            need([t['diff'] for t in last_t] == downs, f'作業ファイルの展開の設定: {last_t}')
            plans = srv.post('/api/expand/plan', {'file': file, 'base': base, 'targets': downs, 'step_pct': ex2.get('step_pct') or 10}, timeout=600)['plans']
            tg, rows = [], []
            for t in last_t:
                pl = plans.get(t['diff'])
                lib_t = lib_of(t, pl, srv.get('/api/library').get('default'))
                ratio = pl['ratio'] if (t.get('auto_ratio') or t.get('ratio') is None) else t['ratio']
                c = srv.post('/api/library/count', {'library': lib_t, 'file': file})
                need(c.get('available') is not False and not c.get('block'), f'{t["diff"]} の型が足りなくて作れない: {lib_t} {c.get("warns")}')
                tg.append({'diff': t['diff'], 'ratio': round(ratio, 4), 'library': lib_t})
                rows.append(f'{t["diff"]}（{t.get("mode")}）{c.get("short")} 型 {c.get("themes")}' + (f' 知らせ {len(c.get("warns"))}' if c.get('warns') else ''))
            r = srv.post('/api/expand/start', {'file': file, 'from': base, 'base': base, 'targets': tg})
            j = srv.wait_job(r['id'], timeout=1800, what='展開: ')
            res = {x['diff']: x for x in j.get('results') or []}
            need(all(res.get(d, {}).get('notes') for d in downs), f'派生ができていない: {[(d, res.get(d, {}).get("notes"), res.get(d, {}).get("error")) for d in downs]}')
            ts = downs
            ds, _ = export(srv, file, levels, 2)
            dst = levels / FOLDER
            h_new, names = bs_hash(dst)
            bp = json.loads((playlists / 'AutoNotePlotter.bplist').read_text(encoding='utf-8'))
            need(len(bp['songs']) == 1 and bp['songs'][0]['hash'] == h_new, f'プレイリスト: 曲 {len(bp["songs"])}・hash が合う {bp["songs"][0]["hash"] == h_new if bp["songs"] else None}')
            lt = []
            for n_ in names:
                d = json.loads((dst / n_).read_text(encoding='utf-8'))
                if str(d.get('version', '')).startswith('3.2'):
                    lt.append('lightTranslationEventBoxGroups' in d)
            need(all(lt), f'v3.2.0 の難易度に lightTranslationEventBoxGroups が無い物がある: {lt}')
            der_new = {d: notes_of(work / 'out' / file, d) for d in downs}
            s['note'] = (f'{" ／ ".join(rows)}・{"・".join(f"{d} {res[d]["notes"]}" for d in ts)} ノーツ（前の版の派生と同じ置き方 '
                         f'{"・".join(f"{d} {same_rate(derived_old[d], der_new[d]):.0%}" for d in downs)}）・書き出し {len(ds)} 難易度・'
                         f'hash {h_old[:8]} → {h_new[:8]}・プレイリスト 1 行・v3.2.0 の必須の項目 {sum(lt)}/{len(lt)}')

        with R.step('前の版で控えた履歴を戻す（一番古い版）') as s:
            vers = srv.get(f'/api/versions?file={q(file)}')['versions']
            first = min(vers, key=lambda v: v.get('at') or '')
            srv.post('/api/versions/restore', {'file': file, 'id': first['id']})
            ch = srv.get(f'/api/chart?file={q(file)}')
            need(ch.get('notes'), '戻した後の帯の作った譜面が空')
            pend = srv.get(f'/api/versions/pending?file={q(file)}')
            s['note'] = f'「{first.get("kind")}」{first.get("at")} の版に戻した・{len(ch["notes"])} ノーツ・未反映の知らせ {pend.get("state")}'
        srv.stop()
        ok = True
    except Fail as e:
        if not R.rows or R.rows[-1][1] is not False:
            R.rows.append(('（準備）', False, 0, str(e)))
    except Exception as e:   # noqa: BLE001
        if not R.rows or R.rows[-1][1] is not False:
            R.rows.append(('（思わぬエラー）', False, 0, f'{type(e).__name__}: {e}'))
        import traceback
        traceback.print_exc()
    finally:
        if srv:
            srv.stop()
            srv.kill()
        if rels:
            rels.close()
    if ok:
        with contextlib.suppress(Fail):
            CS.rmtree(R.run / 'app')
    p = R.report(ok)
    say(('通った' if ok else '通らなかった') + f': {p}')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
