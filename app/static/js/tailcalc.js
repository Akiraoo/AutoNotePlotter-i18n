// License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
// 曲の終わりを詰める（2026-12-21・docs/アプリ仕様.md 28 節）の、画面の側の計算（DOM を使わない）。窓は tail.js・再生のフェードは player.js・
// 書く側（区間の形）は automap/tail.py。
// NLM（Non-Linear Mapper Oz-Co2版・GPLv3）の js/audio/song-tail.js の写し（元のコミットは ef9f13c・7b01f2a）。違う所:
// - 時刻は ANP の時刻＝元の音源の秒（上の目盛りと同じ・NLM は曲頭からの秒＝無音追加の分だけ大きい）。区間 segs は {at: 頭の秒, dur} だけ
// - 音の大きさの表（levels）は、曲のデータの S.D.env（分けた 4 つの音の 50ms ごとの大きさ・dB）を強さで足して作る（NLM は元の音源を 10ms ごとに
//   見て 50ms の平均）＝サーバーで音源を読み直さない。切る所の違いは docs/開発メモ/アプリの画面と窓.md「曲の終わりを詰める」

export const DB_MIN = -50, DB_MAX = -20, DB_DEF = -30;   // ①「音が小さくなった所」: 曲の大きい所より何 dB 小さければ切るか
export const AFTER_MIN = 2, AFTER_MAX = 15, AFTER_DEF = 3, AFTER_STEP = 0.5;   // ②「最後のノーツの後」に残す秒
export const FADE_MAX = 5, FADE_STEP = 0.5, FADE_DEF = 2;                      // フェードアウトの秒
export const TAIL_KEEP = 2;   // 最後の物の終わりから必ず残す秒（automap/tail.KEEP・確かめるのはサーバー・ここは注意の字だけ）
const LOUD = 0.95;         // 曲の大きい所＝鳴っているコマを小さい順に並べた 95% の所（一番大きい一瞬では決めない）
const SILENT = 1e-7;       // これ以下の強さ（−70dB）は鳴っていない
const PIECE = 0.1;         // 区間の頭のすぐ後ろで切る時に、残す一番短い長さ（秒）
const EPS = 1e-6;

/** 音の大きさの表。env＝{パート: [dB…]}・fps＝1 秒のコマの数 → {hop, pw: コマごとの強さ, pk: 波形の絵の高さ, ref: 曲の大きい所の強さ（全部無音なら 0）, top: 高さの最大} */
export function levels(env, fps) {
  const parts = Object.values(env), n = Math.max(0, ...parts.map(e => e.length)), pw = new Float64Array(n);
  for (const e of parts) for (let k = 0; k < e.length; k++) pw[k] += 10 ** (e[k] / 10);
  const pk = pw.map(Math.sqrt), on = pw.filter(v => v > SILENT).sort();
  return {hop: 1 / fps, pw, pk, top: pk.reduce((m, v) => Math.max(m, v), 0), ref: on.length ? on[Math.min(on.length - 1, Math.floor(on.length * LOUD))] : 0};
}

/** 区間の終わりの秒の一番後ろ（曲の終わり）。区間が無ければ 0 */
export const endOf = segs => segs.reduce((m, s) => Math.max(m, s.at + s.dur), 0);

/** 0.1 秒の目盛りへ切り上げる（画面に出す値＝本当の値。切り上げ＝残す秒が足りなくならない） */
const up = x => Math.ceil(x * 10 - 1e-4) / 10;
/** 切る所 x を、切れる範囲（lo〜曲の終わり）と 0.1 秒の目盛りへ。区間の間（音の無い所）なら前の区間の終わりへ＝切った後の曲の終わりと同じ値になる
 *  （それが lo より前なら、次の区間の頭のすぐ後ろへ） */
export function fitCut(segs, x, lo) {
  const E = endOf(segs), c = Math.max(lo, up(x));
  if (!(c < E)) return E;
  if (segs.some(s => c >= s.at + PIECE - EPS && c <= s.at + s.dur + EPS)) return c;
  const prev = Math.max(0, ...segs.map(s => s.at + s.dur).filter(e => e <= c + EPS));
  if (prev >= lo - EPS) return prev;
  return Math.min(E, ...segs.filter(s => s.at + PIECE > c).map(s => s.at + PIECE));
}

/** 鳴る所 [[開始秒, 終了秒], …]（元の音源の秒・時刻の順）。dur＝元の音源の長さ */
export function piecesOf(segs, dur) {
  return segs.map(s => [Math.max(0, s.at), Math.min(dur, s.at + s.dur)]).filter(([a, b]) => b - a > 0.001).sort((p, q) => p[0] - q[0]);
}

/** ①: 曲の大きい所より db（負の dB）を超えて鳴る音が、そこから後ろにもう無い所（秒）。1 つも無い（全部無音）なら null */
export function quietFrom(L, pieces, db) {
  if (!(L.ref > 0)) return null;
  const th = L.ref * 10 ** (db / 10);
  for (let i = pieces.length - 1; i >= 0; i--) {
    const [s, e] = pieces[i];
    for (let k = Math.min(L.pw.length, Math.ceil(e / L.hop - EPS)) - 1; k >= 0 && (k + 1) * L.hop > s; k--) if (L.pw[k] > th) return Math.min(e, (k + 1) * L.hop);
  }
  return null;
}

/** 曲の終わり end の手前 sec 秒のフェードの範囲 {a, b}（秒）。0 なら null。曲より長ければ曲の頭から */
export function fadeSpan(end, sec) { return sec > 0 && end > 0 ? {a: Math.max(0, end - sec), b: end} : null; }
/** フェードの大きさ（0〜1・まっすぐ下がる＝書き出しの ffmpeg の afade curve=tri と同じ形）。f＝fadeSpan */
export function fadeGain(f, s) { return !f || s <= f.a ? 1 : s >= f.b ? 0 : (f.b - s) / (f.b - f.a); }

/** 秒 → 「3:05.2」 */
export function fmtSec(sec) { const n = Math.round(Math.max(0, sec) * 10), m = Math.floor(n / 600); return `${m}:${String(Math.floor(n % 600 / 10)).padStart(2, '0')}.${n % 10}`; }
/** 欄の字 → 秒。「3:05.2」「185.2」（全角・コンマの小数点も）。ほかは null */
export function parseSec(s) {
  const v = String(s ?? '').normalize('NFKC').trim().replace(/^([\d:]*)[,、。](\d+)$/, '$1.$2'), m = v.match(/^(?:(\d{1,3}):)?(\d{1,5}(?:\.\d*)?|\.\d+)$/);
  if (!m || (m[1] != null && +m[2] >= 60)) return null;
  return (+m[1] || 0) * 60 + parseFloat(m[2]);
}
