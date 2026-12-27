# License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
"""型の元の譜面から、作者が断っている物を外す（2026-12-21 利用者・docs/開発メモ/配布と道具.md「型の元の作者の断り」）。

BeatSaver のプロフィールで AI への利用を断っている作者の譜面を、配る型のライブラリ（make_dist.py）と手本の箱（melody_full.py）の元から外す。
外す人・譜面の一覧（判断の記録）は**開発の PC だけ**に置く＝設定の `library_optout`（フォルダ・app/config.local.json＝git の管理外）。
**設定が無い時（配布物・ほかの人の PC）は何もしない**（除外なし＝今までと同じ答え）。公開のリポジトリ・配布物に名前や番号を書かない
（作った表の info には記録の指紋と数だけ）。

記録のフォルダの中身（どれも JSON・書くのは optout_check.py と人）:
  decisions.json   判断の記録: {"version": 1, "authors": {番号: {name, aliases, decision, kind, quote, date, memo}}, "maps": {key: {...}}}
                   decision は exclude（外す）・keep（残す）・pending（決めていない＝公開の確かめが止まる）
  profiles.json    確かめ済みのプロフィールの控え（番号 → name・description・at）＝前回との比べの基準
  maps.json        確かめ済みの譜面の説明文の控え（key → 説明文の指紋）
  names.json       作者の欄の名前（番号の登録と合わない名前）→ 番号の引き当ての控え
  sources.json     手本の箱の元の一覧（box_manifests）など、開発の PC の場所
  fetched.json・last_check.json・reports/   確かめの道具（optout_check.py）が最後に取ったプロフィール・結果・報告

外す決まり（RULE_VER）: 譜面の key が外す譜面・上げた人か登録された共作者に外す人がいる（共作は譜面ごと）・作者の欄（levelAuthorName）を
区切った名前が外す人の名前か別名と同じ（字の幅・大文字小文字・記号を除いて比べる）。どれも BeatSaver の譜面の情報（生データの meta/<key>.json）で見る。
標準ライブラリだけ（設定は automap.config から読む）。
"""
import hashlib
import json
import os
import re
import sqlite3
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

CONFIG_KEY = 'library_optout'   # 設定の項目（記録のフォルダ）
RULE_VER = 1                    # 外す決まりの版（決まりを変えたら上げる＝指紋が変わって作り直しを求める）
MAX_AGE_DAYS = 7                # 公開の確かめ: 確かめの道具の結果がこれより古ければ流し直す
DECISIONS, PROFILES, MAPS_SEEN, NAMES, SOURCES = 'decisions.json', 'profiles.json', 'maps.json', 'names.json', 'sources.json'
FETCHED, LAST = 'fetched.json', 'last_check.json'
VALUES = ('exclude', 'keep', 'pending')
FP_RE = re.compile(r'[0-9a-f]{64}')
RUN = 'python -I tools/library_build/optout_check.py'


# ---------------------------------------------------------------- 場所・読み書き

def _cfg(cfg):
    if cfg is None:
        from automap import config
        cfg = config.load()
    return cfg if isinstance(cfg, dict) else {}


def folder(cfg=None):
    """記録のフォルダ（設定の library_optout）か None（設定が無い＝除外なし）"""
    v = _cfg(cfg).get(CONFIG_KEY)
    return Path(v) if isinstance(v, str) and v.strip() else None


def meta_dir(cfg=None):
    """BeatSaver の譜面の情報の置き場（生データの meta/・環境変数 AUTOMAP_LIBRARY_RAW か設定の library_root）か None"""
    p = os.environ.get('AUTOMAP_LIBRARY_RAW') or _cfg(cfg).get('library_root')
    return Path(p) / 'meta' if p else None


def read_json(p, default=None):
    try:
        with open(p, 'rb') as f:
            return json.loads(f.read().decode('utf-8-sig'))
    except FileNotFoundError:
        return default


def write_json(p, obj, indent=1):
    """隣に書いてから置き換える（書き途中で止まっても壊れない）"""
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + '.part')
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)
        f.write('\n')
    os.replace(tmp, p)


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha(text):
    return hashlib.sha256((text or '').encode('utf-8')).hexdigest()


def decisions_sha(d):
    """判断の記録の中身の指紋（確かめの後に記録が変わったかを見る）"""
    return sha(json.dumps(d, ensure_ascii=False, sort_keys=True))


# ---------------------------------------------------------------- 名前

SEP = re.compile(r'(?i)\s*(?:&|＆|,|，|、|/|／|\||;|×|\sx\s|\sand\s|\svs\.?\s|\sfeat\.?\s|\sft\.?\s|\swith\s)\s*')


def norm(s):
    """比べる形（字の幅をそろえ・小文字・字と数字だけ）"""
    s = unicodedata.normalize('NFKC', s or '').lower()
    return ''.join(ch for ch in s if ch.isalnum())


def tokens(level_author):
    """作者の欄 → 区切った名前の並び（括弧の中も・「lights by」などの前置きは外す）"""
    s = unicodedata.normalize('NFKC', level_author or '')
    out = []
    for p in re.split(r'[()\[\]{}]', s):
        p = re.sub(r'(?i)\b(?:lights?|lighting|lit|mapped|maps?|edit(?:ed)?|remap(?:ped)?)\s+by\b\s*:?|\b(?:lights?|lighting)\s*:', ' ', p)
        for t in SEP.split(p):
            t = t.strip(' .:-_~*\'"')
            if t:
                out.append(t)
    return out


def matched(tok, names):
    """作者の欄の名前が登録された名前のどれかに当たるか（同じか、3 字以上で片方がもう片方を含む＝名前だけの作者を見つける緩い決まり）"""
    n = norm(tok)
    if not n:
        return True
    for x in names:
        m = norm(x)
        if m and (n == m or (len(n) >= 3 and len(m) >= 3 and (n in m or m in n))):
            return True
    return False


# ---------------------------------------------------------------- 譜面の情報

def read_meta(mdir, key):
    if not mdir or not key:
        return None
    return read_json(Path(mdir) / f'{str(key).lower()}.json')


def people(meta, level_author=None):
    """BeatSaver の譜面の情報 → (上げた人 {id, name}, 共作者 [{id, name}], 作者の欄)"""
    meta = meta or {}
    up = meta.get('uploader') or {}
    col = [c for c in meta.get('collaborators') or [] if isinstance(c, dict)]
    la = (meta.get('metadata') or {}).get('levelAuthorName') or level_author or ''
    return up, col, la


# ---------------------------------------------------------------- 外す決まり

class Rules:
    """判断の記録（decisions.json の中身）から外す決まり"""

    def __init__(self, decisions):
        d = decisions or {}
        self.authors = {str(k): v for k, v in (d.get('authors') or {}).items() if (v or {}).get('decision') == 'exclude'}
        self.keys = {str(k).lower() for k, v in (d.get('maps') or {}).items() if (v or {}).get('decision') == 'exclude'}
        self.names = {norm(n) for v in self.authors.values() for n in [v.get('name')] + list(v.get('aliases') or []) if norm(n)}

    def fp(self):
        """記録の指紋（外す人の番号・名前と別名・外す譜面・決まりの版）＝作った表の info に入れて、今の記録と同じかを見る"""
        body = {'rule': RULE_VER, 'authors': sorted(self.authors, key=lambda x: (len(x), x)), 'names': sorted(self.names), 'maps': sorted(self.keys)}
        return sha(json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(',', ':')))

    def why(self, key, meta, level_author=None):
        """譜面を外す訳（'譜面'・'上げた人'・'共作者'・'作者の欄'）か None"""
        if key and str(key).lower() in self.keys:
            return '譜面'
        up, col, la = people(meta, level_author)
        if str(up.get('id')) in self.authors:
            return '上げた人'
        if any(str(c.get('id')) in self.authors for c in col):
            return '共作者'
        if self.names and any(norm(t) in self.names for t in tokens(la)):
            return '作者の欄'
        return None

    def stamp(self, removed):
        """作った表の info['optout']（名前・番号は入れない＝指紋と数だけ）"""
        return {'fp': self.fp(), 'authors': len(self.authors), 'keys': len(self.keys), 'maps': int(removed)}


class Applied:
    """作る道具に渡す除外（決まり＋譜面の情報の置き場）"""

    def __init__(self, rules, mdir, where=None):
        self.rules, self.mdir, self.where = rules, Path(mdir) if mdir else None, where

    def why(self, key, level_author=None):
        return self.rules.why(key, read_meta(self.mdir, key), level_author)

    def no_meta(self, keys):
        """譜面の情報が無い key（作者の欄の名前と key でしか見られない）"""
        return [k for k in keys if not (self.mdir and k and (self.mdir / f'{str(k).lower()}.json').is_file())]


def load(cfg=None, path=None):
    """設定（か path）の記録 → Applied か None（設定が無い＝除外なし）。設定があるのに記録が読めない時は止める（黙って除外なしで作らない）"""
    cfg = _cfg(cfg)
    f = Path(path) if path else folder(cfg)
    if f is None:
        return None
    d = read_json(f / DECISIONS)
    if not isinstance(d, dict):
        raise SystemExit(f'型の元の作者の断りの記録が無い・読めない（{f / DECISIONS}）: 設定の {CONFIG_KEY} を見直すか --no-optout')
    bad = [k for k, v in list((d.get('authors') or {}).items()) + list((d.get('maps') or {}).items())
           if (v or {}).get('decision') not in VALUES]
    if bad:
        raise SystemExit(f'判断の記録に決まった物（{"・".join(VALUES)}）でない判断がある: {bad[:5]}')
    md = meta_dir(cfg)
    if md is None or not md.is_dir():
        raise SystemExit(f'BeatSaver の譜面の情報の置き場が無い（{md}）: 設定の library_root（生データ）を見直す')
    return Applied(Rules(d), md, f)


def stamp_of(path):
    """作った表（型のライブラリ・手本の箱）の info['optout'] か None（除外なしで作った表・読めない）"""
    try:
        con = sqlite3.connect(f'file:{Path(path).as_posix()}?mode=ro', uri=True)
        try:
            row = con.execute("SELECT v FROM info WHERE k = 'optout'").fetchone()
        finally:
            con.close()
        v = json.loads(row[0]) if row else None
        return v if isinstance(v, dict) else None
    except (sqlite3.Error, ValueError):
        return None


def stamp_ok(v):
    """info['optout'] の形（指紋と数だけ＝名前・番号が入る余地が無い）"""
    return (isinstance(v, dict) and set(v) == {'fp', 'authors', 'keys', 'maps'} and isinstance(v['fp'], str) and bool(FP_RE.fullmatch(v['fp']))
            and all(isinstance(v[k], int) and not isinstance(v[k], bool) and 0 <= v[k] < 10 ** 7 for k in ('authors', 'keys', 'maps')))


# ---------------------------------------------------------------- 公開の確かめの関所（tools/dist/checkset.py release）

def gate(cfg=None, lib=None, box=None, at=None, max_age=MAX_AGE_DAYS):
    """公開の前の関所 → (設定があるか, 止める訳の並び)。設定が無い PC は (False, [])＝飛ばす（知らせだけ）。
    見る物: 確かめの道具の最後の結果が max_age 日より新しく・決めていない候補と取れなかったプロフィールが 0・その後に記録が変わっていない／
    同梱する型のライブラリ（lib）と手本の箱（box）の info の指紋が今の記録と同じ"""
    f = folder(cfg)
    if f is None:
        return False, []
    out = []
    d = read_json(f / DECISIONS)
    if not isinstance(d, dict):
        return True, [f'判断の記録が無い・読めない（{f / DECISIONS}）']
    fp = Rules(d).fp()
    last = read_json(f / LAST)
    at = at or datetime.now(timezone.utc)
    if not isinstance(last, dict):
        out.append(f'型の元の作者のプロフィールをまだ確かめていない → {RUN} を流す')
    else:
        try:
            when = datetime.fromisoformat(last['at'])
        except (KeyError, TypeError, ValueError):
            when = None
        if when is None or at - when > timedelta(days=max_age):
            out.append(f'型の元の作者のプロフィールの確かめが {max_age} 日より古い（{last.get("at")}）→ {RUN} を流し直す')
        if last.get('pending'):
            out.append(f'決めていない候補が {last["pending"]} ある（報告 {last.get("report")}）→ 利用者が決めて '
                       f'`optout_check.py decide`／`accept` で記録 → `{RUN} --offline` で流し直す')
        if last.get('errors'):
            out.append(f'取れなかったプロフィールが {last["errors"]} ある → {RUN} を流し直す')
        if last.get('decisions') != decisions_sha(d):
            out.append(f'確かめの後に判断の記録が変わった → `{RUN} --offline` で流し直す')
    for what, p, how in (('型のライブラリ', lib, 'make_dist.py で作り直す'),
                         ('手本の箱の表', box, 'melody_full.py（--max-chain 8）→ make_box_dist.py で作り直す')):
        if p is None:
            continue
        st = stamp_of(p)
        if not st:
            out.append(f'同梱する{what}（{Path(p).name}）が除外なしで作った物 → {how}')
        elif st.get('fp') != fp:
            out.append(f'同梱する{what}（{Path(p).name}）が今の判断の記録と違う記録で作った物 → {how}')
    return True, out
