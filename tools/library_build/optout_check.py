# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""公開の前の確かめ: 型の元の譜面の作者の BeatSaver のプロフィールを取り直し、前回の控えと比べて、決めていない候補を一覧にする
（2026-12-21 利用者「公開前のチェックで行う・修正をしてから公開」・仕組みは tools/library_build/optout.py の頭・手順は tools/dist/README.md）。

使い方（開発の PC・設定の library_optout＝記録のフォルダが要る。無い PC では何もしない）:
  python -I tools/library_build/optout_check.py [--offline] [--gap 0.7] [--box-manifest <一覧>…]
      配る型のライブラリ（make_dist.pick_maps＝外す前）と手本の箱の元（記録のフォルダの sources.json の box_manifests か --box-manifest）の
      譜面の作者（上げた人・登録された共作者・作者の欄の名前を番号に引けた人）を集め、プロフィールを取り直し（1 秒に 1〜2 回）、確かめ済みの控え
      （profiles.json・maps.json）と比べる → 報告（記録のフォルダの reports/）と last_check.json。
      **決めていない候補**＝新しい作者・説明文が変わった作者（説明文のある人）・判断が pending の人・新しい譜面で説明文が断りの言葉に当たった物。
      言葉に当たっただけでは外さない（人が決める）。決めていない候補か取れなかったプロフィールがあれば 1 で終わる。
      番号に引けない作者の欄の名前は知らせ（数と新しく増えた物）だけで止めない。
      --offline は取らずに前回取った物（fetched.json）で比べ直す（判断を記録した後）。
  python -I tools/library_build/optout_check.py decide (--author <番号> | --map <key>) exclude|keep|pending [--kind 種類] [--quote 一文]
      [--memo メモ] [--alias 別名]…   判断を記録し、今の説明文を確かめ済みの控えにする（exclude を足したら make_dist.py・手本の箱を作り直す）。
  python -I tools/library_build/optout_check.py accept (<番号> | map:<key>)… | --rest
      候補を「確かめ済み・問題なし」にする（判断の記録には足さず、控えだけ今の説明文に・pending の人は decide で）。
  python -I tools/library_build/optout_check.py status   判断の記録の数と一覧。

取ってくる所（BeatSaver の /users/id・/users/name）は読むだけ。名前・番号・説明文は記録のフォルダ（開発の PC）にだけ書く。
"""
import argparse
import json
import re
import sys
import time
import urllib.parse
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import common as C  # noqa: E402  （UA と間を空けて取る HTTP）
import optout as OPT  # noqa: E402

GAP = 0.7   # 1 秒に 1.4 回まで

# 断り・AI に触れる言葉（英語のほか日本語・中国語・韓国語・ロシア語・欧州の言葉）。当たった物は報告で印を付ける（外すかは人が決める）
AI_WORDS = [
    (r'(?<![A-Za-z])A\.?I(?![A-Za-z])', 0),
    (r'(?<![A-Za-z])ai(?=[\s\-]?(slop|gen|map|art|train|model|tool|use|generated|mapping))', re.I),
    (r'artificial intelligence|machine[\s-]?learning|neural|deep[\s-]?learning|\bLLMs?\b|chat\s?gpt|\bgpt|openai|midjourney|stable diffusion', re.I),
    (r'\bslop\b', re.I),
    (r'\btrain(ing|ed)?\b|\bdata\s?sets?\b|\bscrap(e|ing|ed)\b|\bcrawl', re.I),
    (r'auto[\s-]?map|beat\s?sage|\bgenerat(e|ed|ion|or|ive)\b|algorithm|procedural', re.I),
    (r'\bIA\b|\bKI\b|inteligencia artificial|intelig[eê]ncia artificial|intelligence artificielle|k[üu]nstliche intelligenz|sztuczn', 0),
    (r'人工知能|機械学習|学習|自動生成|自動作成|生成AI|生成ＡＩ|ＡＩ|ＡＩ', 0),
    (r'人工智能|人工智慧|训练|訓練|自动生成|生成式', 0),
    (r'인공지능|학습|자동\s?생성|생성형', 0),
    (r'ИИ|нейросет|нейронн|обучен|искусственн|генерац|автомап', re.I),
]
USE_WORDS = [
    (r'feel free|free to use|use my maps?|use (any|all) (of )?my|can use|may use|you\'?re free|permission|do not use|don\'?t use|dont use|'
     r'not allowed|without (my )?(consent|permission)|consent|re-?upload|steal|credit me|give credit|proper(ly)? credit|edit my maps?|'
     r'remap|copy(ing)? my|use them|prohibit|forbid|patterns?', re.I),
    (r'prohibid|proibid|interdit|verboten|nicht erlaubt|sin permiso|sem permiss|sans (mon )?autorisation|bez zgody', re.I),
    (r'無断|転載|使用|利用|許可|禁止|ご自由', 0),
    (r'允许|允許|转载|轉載|随意|隨意', 0),
    (r'허락|허가|금지|사용|자유롭게', 0),
    (r'разреш|запрещ|использ', re.I),
]
MAP_WORDS = re.compile(
    r'(?<![A-Za-z])A\.?I(?![A-Za-z])|artificial intelligence|machine[\s-]?learning|\bslop\b|\btrain(ing)?\b.{0,20}(data|model|ai)|'
    r'generative|data\s?set|scrap(e|ing)|auto[\s-]?map|beat\s?sage|人工知能|機械学習|学習|自動生成|人工智能|训练|訓練|인공지능|학습|ИИ|нейросет|'
    r'without (my |prior |written )*(permission|consent)|do not (re)?upload|don\'?t (re)?upload|no (re)?uploads?|do not use|don\'?t use|not allowed|'
    r'prohibit|forbid|license|licence|無断|転載|禁止|금지|запрещ', re.I)


def scan(text):
    """説明文 → {'ai': [当たった字], 'use': [...]}（どちらも空なら当たり無し）"""
    def find(pats):
        return sorted({m.group(0) for p, fl in pats for m in re.finditer(p, text or '', fl)})
    return {'ai': find(AI_WORDS), 'use': find(USE_WORDS)}


def map_hits(text):
    return sorted({m.group(0) for m in MAP_WORDS.finditer(text or '')})


# ---------------------------------------------------------------- 集める

def box_entries(manifests):
    """手本の箱の元の一覧 → [{key, hash, mapper}]（melody_full.build と同じ決まり＝使える物・前の一覧の曲が勝つ）"""
    import melody_places as MP
    out, got = [], set()
    for mf in manifests or []:
        for e in MP.entries(json.loads(Path(mf).read_text(encoding='utf-8'))):
            if not (e.get('ok', True) and e.get('key')):
                continue
            k = (e.get('hash') or '').lower() or e['key']
            if k in got or e['key'] in got:
                continue
            got |= {k, e['key']}
            out.append({'key': str(e['key']).lower(), 'hash': e.get('hash'), 'mapper': e.get('mapper')})
    return out


def collect(db, mdir, manifests):
    """型の元の譜面（外す前）→ {'maps': {key: {...}}, 'no_meta': [key]}。譜面ごとに上げた人・共作者・作者の欄・説明文・どちらの元か"""
    import make_dist
    from automap import library_db as DB
    con = DB.open_db(db)
    try:
        ids = make_dist.pick_maps(con)
        rows = []
        for ch in make_dist._chunks(ids):
            rows += con.execute(f'SELECT key, level_author FROM maps WHERE id IN ({",".join("?" * len(ch))})', ch).fetchall()
    finally:
        con.close()
    maps, no_meta = {}, []

    def add(key, la, where):
        key = str(key or '').lower()
        if not key:
            return
        m = maps.get(key)
        if m is None:
            meta = OPT.read_meta(mdir, key)
            if meta is None:
                no_meta.append(key)
            up, col, lan = OPT.people(meta, la)
            m = maps[key] = {'up': {'id': up.get('id'), 'name': up.get('name')}, 'col': [{'id': c.get('id'), 'name': c.get('name')} for c in col],
                             'la': lan, 'desc': (meta or {}).get('description') or '', 'in': []}
        if where not in m['in']:
            m['in'].append(where)

    for key, la in rows:
        add(key, la, 'dist')
    for e in box_entries(manifests):
        add(e['key'], e.get('mapper'), 'box')
    return {'maps': maps, 'no_meta': sorted(set(no_meta))}


def authors_of(maps):
    """譜面 → 作者（番号）{uid: {name, maps}} と、作者の欄にしか無い名前 {名前: [key]}"""
    authors, name_only = {}, {}
    for key, m in maps.items():
        known = []
        for u in [m['up']] + m['col']:
            if u.get('id') is None:
                continue
            a = authors.setdefault(str(u['id']), {'name': u.get('name'), 'maps': [], 'via': 'id'})
            if key not in a['maps']:
                a['maps'].append(key)
            known.append(u.get('name'))
        for t in OPT.tokens(m['la']):
            if not OPT.matched(t, known):
                name_only.setdefault(t, []).append(key)
    return authors, name_only


def lookup_names(names, cache, http, log):
    """作者の欄の名前 → 番号（控えに無い名前だけ /users/name で引く・見つからなければ空白・_・.・- を外して引き直す）。cache を書き換える"""
    todo = [n for n in names if n not in cache]
    for i, n in enumerate(todo):
        tries = [n] + ([re.sub(r'[\s_.\-]', '', n)] if re.sub(r'[\s_.\-]', '', n) not in ('', n) else [])
        res = {'error': 404}
        for t in tries:
            try:
                d = http.json(f'{C.BS_API}/users/name/{urllib.parse.quote(t, safe="")}')
                res = {'id': d.get('id'), 'name': d.get('name')} if d.get('id') is not None else {'error': 404}
                if t != n and 'id' in res:
                    res['tried'] = t
                break
            except C.NotFound:
                continue
            except Exception as e:  # noqa: BLE001
                res = {'error': repr(e)[:200]}
                break
        cache[n] = dict(res, at=OPT.now())
        if i % 20 == 19:
            log(f'  名前 {i + 1}/{len(todo)}')
    return len(todo)


def fetch_profiles(ids, http, log):
    """番号 → プロフィール（name・description・at・取れなければ error）"""
    out = {}
    for k, uid in enumerate(ids):
        if http.fails >= 5:
            out[uid] = {'error': '続けて失敗が多いので取らなかった', 'at': OPT.now()}
            continue
        try:
            d = http.json(f'{C.BS_API}/users/id/{uid}')
            out[uid] = {'name': d.get('name'), 'description': d.get('description') or '', 'at': OPT.now()}
        except C.NotFound:
            out[uid] = {'error': 404, 'at': OPT.now()}
        except Exception as e:  # noqa: BLE001
            out[uid] = {'error': repr(e)[:200], 'at': OPT.now()}
        if k % 50 == 49:
            log(f'  プロフィール {k + 1}/{len(ids)}')
    return out


# ---------------------------------------------------------------- 比べる

def evaluate(authors, fetched, base, dec, maps, maps_seen, name_only, names, names_base):
    """集めた作者・取ったプロフィール・確かめ済みの控え・判断の記録 → 結果（candidates＝決めていない候補・errors・notes）。取りに行かない（テスト用に分けた）"""
    da, dm = dec.get('authors') or {}, dec.get('maps') or {}
    cands, errors = [], []
    notes = {'excluded_changed': [], 'new_empty': [], 'not_found': [], 'hit_checked': 0}
    for uid, a in sorted(authors.items(), key=lambda kv: (-len(kv[1]['maps']), kv[0])):
        p = fetched.get(uid) or {'error': '取っていない'}
        d = da.get(uid) or {}
        if 'error' in p:
            if p['error'] == 404:
                notes['not_found'].append({'id': uid, 'name': a.get('name'), 'maps': len(a['maps'])})
            else:
                errors.append({'id': uid, 'name': a.get('name'), 'error': p['error']})
            if d.get('decision') == 'pending':
                cands.append({'kind': 'author', 'id': uid, 'name': a.get('name'), 'why': '判断が pending（決めていない）', 'desc': '',
                              'hits': {'ai': [], 'use': []}, 'maps': len(a['maps']), 'via': a.get('via')})
            continue
        desc = (p.get('description') or '').strip()
        b = base.get(uid)
        changed = b is None or (b.get('description') or '').strip() != desc
        hits = scan(desc)
        row = {'kind': 'author', 'id': uid, 'name': p.get('name') or a.get('name'), 'desc': desc, 'hits': hits, 'maps': len(a['maps']),
               'via': a.get('via'), 'decision': d.get('decision')}
        if d.get('decision') == 'pending':
            cands.append(dict(row, why='判断が pending（決めていない）'))
        elif d.get('decision') == 'exclude':
            if changed:
                notes['excluded_changed'].append(row)
        elif changed and desc:
            why = '新しい作者' if b is None else '説明文が変わった' + ('（残すと決めた後）' if d.get('decision') == 'keep' else '')
            cands.append(dict(row, why=why))
        elif changed:
            notes['new_empty'].append({'id': uid, 'name': row['name'], 'maps': row['maps']})
        elif hits['ai'] or hits['use']:
            notes['hit_checked'] += 1
    for key, m in sorted(maps.items()):
        d = dm.get(key) or {}
        s = OPT.sha(m['desc'])
        if d.get('decision') == 'pending':
            cands.append({'kind': 'map', 'id': key, 'name': m['la'], 'why': '判断が pending（決めていない）', 'desc': m['desc'], 'hits': map_hits(m['desc'])})
        elif d.get('decision') == 'exclude':
            continue
        elif maps_seen.get(key) != s:
            h = map_hits(m['desc'])
            if h:
                cands.append({'kind': 'map', 'id': key, 'name': m['la'], 'why': '新しい譜面' if key not in maps_seen else '説明文が変わった',
                              'desc': m['desc'], 'hits': h})
    unres = {t: k for t, k in name_only.items() if (names.get(t) or {}).get('id') is None}
    notes['name_only'] = {'names': len(name_only), 'unresolved': len(unres), 'unresolved_maps': len({x for v in unres.values() for x in v}),
                          'new': sorted(t for t in unres if t not in names_base)}
    return {'candidates': cands, 'errors': errors, 'notes': notes}


def impact(maps, rules):
    """今の判断の記録で外れる譜面の数（元ごと・訳ごと）"""
    out = {'dist': 0, 'box': 0, 'why': {}}
    for key, m in maps.items():
        meta = {'uploader': m['up'], 'collaborators': m['col'], 'metadata': {'levelAuthorName': m['la']}}
        w = rules.why(key, meta)
        if w:
            out['why'][w] = out['why'].get(w, 0) + 1
            for x in m['in']:
                out[x] += 1
    return out


# ---------------------------------------------------------------- 報告

def _q(s, n=500):
    s = (s or '').replace('\r', '').replace('\n', ' / ')
    return s if len(s) <= n else s[:n] + '…'


def report(res, stamp, folder, info):
    lines = [f'# 型の元の作者の確かめ（{stamp}）', '',
             f'- 結果: **{"決めていない候補なし" if not res["candidates"] and not res["errors"] else "止める（決めていない候補・取れなかった物がある）"}**'
             f'（候補 {len(res["candidates"])}・取れなかった {len(res["errors"])}）',
             f'- 集めた譜面 {info["maps"]}（型のライブラリ {info["dist"]}・手本の箱 {info["box"]}）・作者（番号）{info["authors"]}'
             f'（作者の欄の名前で引いた {info["by_name"]}）・プロフィールを{"取らずに前回の物で比べた" if info["offline"] else "取り直した"}',
             f'- 今の判断の記録で外れる譜面: 型のライブラリ {info["impact"]["dist"]}・手本の箱 {info["impact"]["box"]}（{info["impact"]["why"]}）', '']
    if res['candidates']:
        lines += ['## 決めていない候補（利用者が決める → `optout_check.py decide` か `accept` → `--offline` で流し直す）', '']
        for c in res['candidates']:
            if c['kind'] == 'author':
                h = c['hits']
                mark = ('★AI の語 ' + '・'.join(h['ai']) + ' ' if h['ai'] else '') + ('☆利用の語 ' + '・'.join(h['use']) if h['use'] else '')
                lines.append(f'- 作者 {c["id"]} {c["name"]}（譜面 {c["maps"]}・{c["why"]}{"・名前で引いた＝別人かも" if c.get("via") == "name" else ""}）'
                             f'{"　" + mark if mark else ""}')
            else:
                lines.append(f'- 譜面 {c["id"]}（作者の欄 {c["name"]!r}・{c["why"]}）　語 {"・".join(c["hits"])}')
            lines.append(f'  > {_q(c["desc"])}')
        lines.append('')
    if res['errors']:
        lines += ['## 取れなかったプロフィール（流し直す）', ''] + [f'- {e["id"]} {e["name"]}: {e["error"]}' for e in res['errors']] + ['']
    n = res['notes']
    lines += ['## 知らせ（止めない）', '',
              f'- 外した人の説明文が変わった: {len(n["excluded_changed"])}' + ''.join(f'\n  - {x["id"]} {x["name"]}: {_q(x["desc"], 300)}'
                                                                     for x in n['excluded_changed']),
              f'- 新しい作者で説明文が無い: {len(n["new_empty"])}' + (f'（{"・".join(x["name"] or "?" for x in n["new_empty"][:30])}）' if n['new_empty'] else ''),
              f'- プロフィールが無い（404）: {len(n["not_found"])}',
              f'- 言葉に当たるが確かめ済みで変わっていない: {n["hit_checked"]}',
              f'- 番号に引けない作者の欄の名前: {n["name_only"]["unresolved"]}（関わる譜面 {n["name_only"]["unresolved_maps"]}）・'
              f'前回から増えた名前 {len(n["name_only"]["new"])}' + (f'（{"・".join(n["name_only"]["new"][:40])}）' if n['name_only']['new'] else ''),
              f'- BeatSaver の譜面の情報が無い譜面: {info["no_meta"]}（作者を見られない）', '']
    p = Path(folder) / 'reports' / f'check-{stamp}.md'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return p


# ---------------------------------------------------------------- コマンド

def _need_folder():
    f = OPT.folder(C.config())
    if f is None:
        print(f'設定の {OPT.CONFIG_KEY}（作者の断りの記録のフォルダ）が無い＝開発の PC でない。何もしない')
        raise SystemExit(0)
    if not (f / OPT.DECISIONS).is_file():
        raise SystemExit(f'判断の記録が無い: {f / OPT.DECISIONS}')
    return f


def cmd_check(a, http=None, log=print):
    f = _need_folder()
    cfg = C.config()
    dec = OPT.read_json(f / OPT.DECISIONS)
    srcs = OPT.read_json(f / OPT.SOURCES, {}) or {}
    manifests = a.box_manifest or srcs.get('box_manifests') or []
    mdir = OPT.meta_dir(cfg)
    if not manifests:
        log('知らせ: 手本の箱の元の一覧（sources.json の box_manifests・--box-manifest）が無い＝型のライブラリの譜面だけを見る')
    got = collect(C.db_path(None), mdir, manifests)
    maps = got['maps']
    authors, name_only = authors_of(maps)
    names = OPT.read_json(f / OPT.NAMES, {}) or {}
    names_base = set(names)
    http = http or C.Http(gap=a.gap)
    if not a.offline:
        n = lookup_names(list(name_only), names, http, log)
        if n:
            OPT.write_json(f / OPT.NAMES, names)
    by_name = 0
    for t, keys in name_only.items():
        r = names.get(t) or {}
        if r.get('id') is not None:
            uid = str(r['id'])
            if uid not in authors:
                authors[uid] = {'name': r.get('name'), 'maps': [], 'via': 'name'}
                by_name += 1
            for k in keys:
                if k not in authors[uid]['maps']:
                    authors[uid]['maps'].append(k)
    if a.offline:
        fetched = OPT.read_json(f / OPT.FETCHED)
        if not isinstance(fetched, dict):
            raise SystemExit(f'前回取ったプロフィール（{OPT.FETCHED}）が無い → --offline を外して流す')
        fetched = fetched.get('profiles') or {}
    else:
        ids = sorted(authors, key=lambda x: (len(x), x))
        log(f'プロフィールを取る: {len(ids)}（{a.gap} 秒ごと・{len(ids) * a.gap / 60:.0f} 分ほど）')
        fetched = fetch_profiles(ids, http, log)
        OPT.write_json(f / OPT.FETCHED, {'at': OPT.now(), 'profiles': fetched}, indent=0)
    base = OPT.read_json(f / OPT.PROFILES, {}) or {}
    seen = OPT.read_json(f / OPT.MAPS_SEEN, {}) or {}
    res = evaluate(authors, fetched, base, dec, maps, seen, name_only, names, names_base)
    rules = OPT.Rules(dec)
    info = {'maps': len(maps), 'dist': sum('dist' in m['in'] for m in maps.values()), 'box': sum('box' in m['in'] for m in maps.values()),
            'authors': len(authors), 'by_name': by_name, 'offline': bool(a.offline), 'impact': impact(maps, rules), 'no_meta': len(got['no_meta'])}
    stamp = time.strftime('%Y%m%d-%H%M%S')
    rp = report(res, stamp, f, info)
    last = {'at': OPT.now(), 'offline': bool(a.offline), 'pending': len(res['candidates']), 'errors': len(res['errors']),
            'decisions': OPT.decisions_sha(dec), 'fp': rules.fp(), 'report': str(rp), 'info': info,
            'candidates': [{'kind': c['kind'], 'id': c['id'], 'name': c['name'], 'why': c['why'], 'desc_sha': OPT.sha(c['desc'])}
                           for c in res['candidates']]}
    OPT.write_json(f / OPT.LAST, last)
    log(f'候補 {last["pending"]}・取れなかった {last["errors"]}・外れる譜面 型のライブラリ {info["impact"]["dist"]}・手本の箱 {info["impact"]["box"]}'
        f'・番号に引けない名前 {res["notes"]["name_only"]["unresolved"]}（新しく増えた {len(res["notes"]["name_only"]["new"])}）→ {rp}')
    return 1 if last['pending'] or last['errors'] else 0


def _fetched(f):
    return (OPT.read_json(f / OPT.FETCHED, {}) or {}).get('profiles') or {}


def cmd_decide(a, log=print):
    f = _need_folder()
    dec = OPT.read_json(f / OPT.DECISIONS)
    today = datetime.now().strftime('%Y-%m-%d')
    if a.author:
        uid = str(a.author)
        p = _fetched(f).get(uid) or {}
        e = dict((dec.setdefault('authors', {})).get(uid) or {})
        e.update(name=p.get('name') or e.get('name'), decision=a.decision, date=today)
        for k in ('kind', 'quote', 'memo'):
            if getattr(a, k) is not None:
                e[k] = getattr(a, k)
        if a.alias:
            e['aliases'] = sorted(set(e.get('aliases') or []) | set(a.alias))
        dec['authors'][uid] = e
        if 'error' not in p and p:
            base = OPT.read_json(f / OPT.PROFILES, {}) or {}
            base[uid] = {'name': p.get('name'), 'description': p.get('description') or '', 'at': p.get('at')}
            OPT.write_json(f / OPT.PROFILES, base, indent=0)
        log(f'作者 {uid} {e.get("name")}: {a.decision}')
    else:
        key = str(a.map).lower()
        e = dict((dec.setdefault('maps', {})).get(key) or {})
        e.update(decision=a.decision, date=today)
        for k in ('kind', 'quote', 'memo'):
            if getattr(a, k) is not None:
                e[k] = getattr(a, k)
        dec['maps'][key] = e
        meta = OPT.read_meta(OPT.meta_dir(C.config()), key)
        if meta is not None:
            seen = OPT.read_json(f / OPT.MAPS_SEEN, {}) or {}
            seen[key] = OPT.sha(meta.get('description') or '')
            OPT.write_json(f / OPT.MAPS_SEEN, seen, indent=0)
        log(f'譜面 {key}: {a.decision}')
    OPT.write_json(f / OPT.DECISIONS, dec)
    if a.decision == 'exclude':
        log('外す物を足した → make_dist.py と手本の箱（melody_full.py → make_box_dist.py）を作り直す')
    log(f'判断を記録した → `{OPT.RUN} --offline` で流し直す')
    return 0


def cmd_accept(a, log=print):
    f = _need_folder()
    last = OPT.read_json(f / OPT.LAST) or {}
    dec = OPT.read_json(f / OPT.DECISIONS)
    cands = last.get('candidates') or []
    want = set(a.ids or [])
    pick = [c for c in cands if a.rest or (c['id'] if c['kind'] == 'author' else f'map:{c["id"]}') in want]
    pend = [c for c in pick if ((dec.get('authors' if c['kind'] == 'author' else 'maps') or {}).get(c['id']) or {}).get('decision') == 'pending']
    if pend:
        log(f'判断が pending の候補は accept しない（decide で決める）: {[c["id"] for c in pend]}')
    pick = [c for c in pick if c not in pend]
    unknown = want - {c['id'] if c['kind'] == 'author' else f'map:{c["id"]}' for c in cands}
    if unknown:
        raise SystemExit(f'最後の確かめの候補に無い: {sorted(unknown)}')
    fetched = _fetched(f)
    base = OPT.read_json(f / OPT.PROFILES, {}) or {}
    seen = OPT.read_json(f / OPT.MAPS_SEEN, {}) or {}
    mdir = OPT.meta_dir(C.config())
    for c in pick:
        if c['kind'] == 'author':
            p = fetched.get(c['id']) or {}
            if OPT.sha((p.get('description') or '').strip()) != c['desc_sha']:
                raise SystemExit(f'候補 {c["id"]} の説明文が最後の確かめの後に変わった → 流し直す')
            base[c['id']] = {'name': p.get('name'), 'description': p.get('description') or '', 'at': p.get('at')}
        else:
            meta = OPT.read_meta(mdir, c['id']) or {}
            seen[c['id']] = OPT.sha(meta.get('description') or '')
    OPT.write_json(f / OPT.PROFILES, base, indent=0)
    OPT.write_json(f / OPT.MAPS_SEEN, seen, indent=0)
    log(f'確かめ済み・問題なしにした: {len(pick)} → `{OPT.RUN} --offline` で流し直す')
    return 0


def cmd_status(a, log=print):
    f = _need_folder()
    dec = OPT.read_json(f / OPT.DECISIONS)
    for what in ('authors', 'maps'):
        xs = dec.get(what) or {}
        log(f'{what}: ' + '・'.join(f'{v} {sum(1 for e in xs.values() if e.get("decision") == v)}' for v in OPT.VALUES))
        for k, e in sorted(xs.items(), key=lambda kv: (kv[1].get('decision'), kv[0])):
            log(f'  {e.get("decision"):8} {k} {e.get("name") or ""} {("別名 " + "・".join(e["aliases"])) if e.get("aliases") else ""}'
                f' {e.get("kind") or ""} {e.get("date") or ""}')
    last = OPT.read_json(f / OPT.LAST)
    log(f'記録の指紋 {OPT.Rules(dec).fp()[:16]}…・最後の確かめ ' + (f'{last["at"]}（候補 {last["pending"]}・取れなかった {last["errors"]}）' if last else 'まだ'))
    return 0


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd')
    ap.add_argument('--offline', action='store_true', help='取らずに前回取ったプロフィールで比べ直す')
    ap.add_argument('--gap', type=float, default=GAP, help=f'取る間（秒・既定 {GAP}＝1 秒に 1.4 回まで）')
    ap.add_argument('--box-manifest', action='append', help='手本の箱の元の一覧（省略は記録のフォルダの sources.json の box_manifests）')
    d = sub.add_parser('decide', help='判断を記録する')
    g = d.add_mutually_exclusive_group(required=True)
    g.add_argument('--author', help='BeatSaver の利用者の番号')
    g.add_argument('--map', help='譜面の key')
    d.add_argument('decision', choices=OPT.VALUES)
    d.add_argument('--kind', help='種類（例 ai-training・ai-use・reuse・map-license）')
    d.add_argument('--quote', help='該当の一文（原文のまま）')
    d.add_argument('--memo', help='メモ（決めた訳など）')
    d.add_argument('--alias', action='append', help='前の名前など（作者の欄の名前と比べる）')
    c = sub.add_parser('accept', help='候補を確かめ済み・問題なしにする')
    c.add_argument('ids', nargs='*', help='作者の番号か map:<key>')
    c.add_argument('--rest', action='store_true', help='最後の確かめの候補の全部（pending の外）')
    sub.add_parser('status', help='判断の記録の数と一覧')
    a = ap.parse_args(argv)
    if a.cmd == 'accept' and not (a.ids or a.rest):
        ap.error('accept は番号か --rest')
    return {'decide': cmd_decide, 'accept': cmd_accept, 'status': cmd_status}.get(a.cmd, cmd_check)(a)


if __name__ == '__main__':
    sys.exit(main())
