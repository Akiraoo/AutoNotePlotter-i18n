// License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
// 曲の終わりを詰める（2026-12-21 利用者「曲の最後の無音の所を切り捨てる機能を ANP にも。譜面を開いた状態で後ろを切り捨てることができるように」・
// docs/アプリ仕様.md 28 節）: 下の帯「全体」の左の見出しの列にいつも出るボタン（#tailBtn）と、押した時の窓。
// NLM（Non-Linear Mapper Oz-Co2版・GPLv3）の js/audio/song-tail-dialog.js の写し（元のコミットは ef9f13c・7b01f2a）を、ANP の見た目（.modal・.dlg・
// css/ の代わりに tail.css）と ANP の時刻（元の音源の秒＝上の目盛りと同じ）に合わせた物。計算は tailcalc.js・書くのは app/tail.py（結果のファイルの
// musicSegs と fadeOut＝NLM と同じ持ち方）・再生は player.js（setTail・audition）・帯を暗くするのは timeline.js（S.D.tail）。
// 切る所は 3 つから選ぶ: ①音が小さくなった所 ②最後のノーツの後 ③手で（線を動かす・秒を打ち込む）。初めは①と②の短くなる方・もう詰めてある時は今の値（③）。
// キー: Esc＝やめる・Enter＝詰める（秒の欄では打った値の確定・ボタンの上ではそのボタン）・Space＝試聴（再生と同じ感覚で押して［詰める］が押されない
// ように。main.js の Space＝再生は、窓が開いている間は isOpen() で譲る）。裏の操作のキーへは渡さない。
import {$, S, api, css, UI, on, emit} from './store.js';
import * as player from './player.js';
import * as tl from './timeline.js';
import {t, tf} from './i18n.js';   // 画面の字（docs/開発メモ/多言語.md・キーの頭 tail.・英語は NLM の en.json の tail.* を元に）
import {TAIL_KEEP, DB_MIN, DB_MAX, DB_DEF, AFTER_MIN, AFTER_MAX, AFTER_DEF, AFTER_STEP, FADE_MAX, FADE_STEP, FADE_DEF,
  levels, endOf, fitCut, piecesOf, quietFrom, fadeSpan, fadeGain, fmtSec, parseSec} from './tailcalc.js';

let A = null;                      // main.js から渡された口
const DG = {ctl: null, opening: false, gen: false};   // 開いている窓・開いている途中・作り直し／展開の間
const LV = {D: null, v: null};     // 音の大きさの表（曲ごとに 1 回だけ作る）
const mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const lv = () => { if (LV.D !== S.D) { LV.D = S.D; LV.v = levels(S.D.env, S.D.fps); } return LV.v; };

export function init(app) {
  A = app;
  $('tailBtn').addEventListener('click', () => { $('tailBtn').blur(); open(); });
  on('song', sync); on('chart', sync);   // 曲を開いた・作り直した後や難易度を変えた時の読み直し（結果のファイルが無い → ある も）
  on('generating', v => { DG.gen = !!v; sync(); });
  sync();
}
export const isOpen = () => !!DG.ctl;

/** 今の様子（server.chart の tail）を画面へ: 再生の終わりとフェード・帯の暗い所・ボタン（曲を開き直さない） */
export function apply(tail) { S.D.tail = tail || null; player.setTail(S.D.tail); sync(); emit('frame'); }   // frame＝時刻の表示と帯を描き直す

/** 見出しの列のボタン: 詰めてある間は色と ✓・title に終わりの時刻とフェード・押せない時は title に訳 */
export function sync() {
  const b = $('tailBtn'); if (!b) return;
  const T = S.D && S.D.tail, on_ = !!(T && T.on), s = S.songs.find(q => q.song === S.song);
  const why = !S.D ? t('tail.noSong', '曲を開いてください') : !(s && s.app_exists) ? t('tail.noFile', '結果のファイルがまだ無い曲は詰められません（先に作り直してください）')
    : DG.gen ? t('tail.busy', '作り直し・展開をしている間は変えられません') : '';
  b.classList.toggle('trimmed', on_);
  b.textContent = on_ ? t('tail.btnOn', '✓ 終わりを詰めた') : t('tail.btn', '✂ 終わりを詰める');
  b.disabled = !!why;
  b.title = why || (on_ ? tf('tail.btnOnTip', '曲の終わりを詰めてあります（終わりは {end}・フェードアウト {n} 秒）。押すと、切る所を変える・元の長さに戻す事ができます', {end: fmtSec(T.end), n: T.fade.toFixed(1)})
    : t('tail.btnTip', '曲の終わりの、無音・小さな音・もうノーツの無い所を切ります（元の音源のファイルは変えません）'));
}

/** 窓を開く。サーバーに今の様子と、最後の物・ライト・試聴の区間を聞く。扱えない・作業中の時は開かずに訳を知らせる */
export async function open() {
  if (DG.ctl || DG.opening || !S.D || $('tailBtn').disabled) return;
  const file = S.file, D = S.D;
  DG.opening = true;
  try {
    const I = await api('GET', '/api/tail?file=' + encodeURIComponent(file));
    if (S.file !== file || S.D !== D) return;   // 待っている間に別の曲を開いた
    if (!I.ok || I.busy) { A.status(I.why || t('tail.busy', '作り直し・展開をしている間は変えられません'), true); return; }
    if (S.D.tail && (S.D.tail.end !== I.end || S.D.tail.fade !== I.fade)) apply({ok: I.ok, on: I.on, cut: I.cut, end: I.end, fade: I.fade, full: I.full});   // 開いてから NLM で変えた
    dialog(I, file);
  } catch (e) { A.status(e.message, true); }
  finally { DG.opening = false; }
}

/** I＝GET /api/tail の答え（時刻は元の音源の秒）。決めたら POST して、うまく書けたら閉じる（だめなら窓の中に訳） */
function dialog(I, file) {
  const {segs, lo, last} = I, L = lv(), E = endOf(segs), now = Math.min(I.end, E), dur = S.D.dur, P = piecesOf(segs, dur), quiet = new Map();
  const quietAt = db => { if (!quiet.has(db)) quiet.set(db, quietFrom(L, P, db)); return quiet.get(db); };
  const V = {mode: 'hand', db: DB_DEF, after: AFTER_DEF, hand: now, fade: I.on ? I.fade : FADE_DEF, bad: false, err: '', busy: false, aud: null};
  const can = {quiet: quietAt(DB_DEF) != null, after: last != null, hand: true};
  const cutOf = m => (m === 'quiet' ? fitCut(segs, quietAt(V.db) ?? E, lo) : m === 'after' ? fitCut(segs, (last ?? E) + V.after, lo)
    : V.hand === now && now >= lo - 1e-6 ? now : fitCut(segs, V.hand, lo));   // 今の値のまま（NLM で決めた、0.1 秒の目盛りに乗っていない値も動かさない）
  if (!I.on && (can.quiet || can.after)) V.mode = !can.after || (can.quiet && cutOf('quiet') < cutOf('after')) ? 'quiet' : 'after';

  const bg = mk('div', 'modal tail'); bg.id = 'tailDlg';
  const dlg = mk('div', 'dlg tailDlg'); dlg.setAttribute('role', 'dialog'); dlg.setAttribute('aria-modal', 'true'); dlg.setAttribute('aria-labelledby', 'tailHead'); bg.appendChild(dlg);
  const head = mk('div', 'dlgHead'), title = mk('b', '', t('tail.title', '曲の終わりを詰める')); title.id = 'tailHead'; head.appendChild(title); dlg.appendChild(head);
  const body = mk('div', 'tailBody'); dlg.appendChild(body);
  body.appendChild(mk('div', 'sub', t('tail.note', 'ここでの再生と、Beat Saber に書き出す曲（song.egg）が短くなります。元の音源のファイルは変えません。')));
  const cv = mk('canvas', 'tailWave'), g = cv.getContext('2d'); cv.title = t('tail.waveTip', '黄色の線＝切る所（ドラッグで動かす）'); body.appendChild(cv);

  // ---- 切る所の選び方 ----
  const opts = mk('div', 'tailOpts'), row = {}; body.appendChild(opts);
  const addRow = (m, label, tip) => {
    const el = mk('div', 'tailOpt' + (can[m] ? '' : ' dis')), lab = mk('label', 'tailPick'), r = mk('input'); r.type = 'radio'; r.name = 'tailMode'; r.value = m; r.disabled = !can[m];
    lab.append(r, mk('span', '', label)); lab.title = tip; const bd = mk('span', 'tailCtl'), at = mk('span', 'tailAt'); el.append(lab, bd, at); opts.appendChild(el);
    r.addEventListener('change', () => { if (r.checked) pick(m); });
    return row[m] = {el, r, bd, at};
  };
  const slider = (to, id, min, max, step, val, tip, fn) => {
    const s = mk('input'); s.type = 'range'; s.id = id; s.min = min; s.max = max; s.step = step; s.value = val; s.title = tip; const v = mk('span', 'tailVal'); to.append(s, v);
    s.addEventListener('input', () => fn(+s.value)); return {s, v};
  };
  const qTip = t('tail.quietTip', '曲の大きい所と比べて、この大きさより小さい音しか残っていない所で切ります');
  addRow('quiet', t('tail.quiet', '音が小さくなった所'), qTip);
  const db = slider(row.quiet.bd, 'tailDb', DB_MIN, DB_MAX, 1, V.db, qTip, v => { V.db = v; pick('quiet'); });
  const aTip = t('tail.afterTip', '全部の難易度のノーツ・ボム・壁・アーク・チェーンのうち、一番後ろの物が終わってから、残す長さ');
  addRow('after', t('tail.after', '最後のノーツの後'), aTip);
  const af = slider(row.after.bd, 'tailAfter', AFTER_MIN, AFTER_MAX, AFTER_STEP, V.after, aTip, v => { V.after = v; pick('after'); });
  const hTip = t('tail.handTip', '波形の黄色の線を動かすか、曲の終わりの時刻（画面の上の目盛りと同じ）を打ち込みます（例 3:05.2 か 185.2）');
  addRow('hand', t('tail.hand', '手で決める'), hTip);
  const inp = mk('input', 'tailSec'); inp.type = 'text'; inp.id = 'tailSec'; inp.spellcheck = false; inp.autocomplete = 'off'; inp.title = hTip;
  row.hand.bd.append(inp, mk('span', 'tailHint', t('tail.handHint', '線をドラッグしても動かせます')));
  db.s.disabled = !can.quiet; af.s.disabled = !can.after;
  if (!can.quiet) row.quiet.at.textContent = t('tail.noSound', '音がありません');
  if (!can.after) row.after.at.textContent = t('tail.noNotes', 'ノーツがありません');

  // ---- フェードアウト・試聴 ----
  const fr = mk('div', 'tailFade'), fTip = t('tail.fadeTip', '切る所の手前から、だんだん小さくします'), fl = mk('span', 'tailPick', t('tail.fade', 'フェードアウト')), fb = mk('span', 'tailCtl');
  fl.title = fTip; body.appendChild(fr);
  const fd = slider(fb, 'tailFadeSl', 0, FADE_MAX, FADE_STEP, V.fade, fTip, v => { V.fade = v; change(); });
  const aud = mk('button', 'tailAud'); aud.type = 'button'; aud.id = 'tailAud'; aud.disabled = !!player.P.link;
  aud.title = player.P.link ? t('tail.audLink', '左下の「リプレイ」とつないでいる間は試聴できません')
    : t('tail.audTip', '切る所の数秒前から終わりまでを、今の値で鳴らします（Space・パートの入り切りに関係なく全部のパート）');
  fr.append(fl, fb, aud);

  const len = mk('div', 'tailLen'), warn = mk('div', 'tailWarns'); body.append(len, warn);
  const btns = mk('div', 'tailBtns'); body.appendChild(btns);
  const btn = (label, cls, id, fn) => { const b = mk('button', cls, label); b.type = 'button'; b.id = id; b.addEventListener('click', fn); btns.appendChild(b); return b; };
  const back = I.on ? btn(t('tail.restore', '元の長さに戻す'), 'tailRestore', 'tailRestore', () => send({restore: true})) : null;
  if (back) back.title = t('tail.restoreTip', '元の音源の終わりまで伸ばし、フェードアウトを 0 にします');
  btn(t('ui.cancel', 'やめる'), '', 'tailNo', () => close());
  const ok = btn(t('tail.ok', '詰める'), 'main', 'tailOk', () => { commitSec(); if (!ok.disabled) send({cut: cutOf(V.mode), fade: V.fade}); });

  // ---- 選ぶ・変える ----
  function pick(m) { if (m === 'hand' && V.mode !== 'hand') V.hand = cutOf(V.mode); V.mode = m; change(); }
  function change(dragging) { stopAud(); V.err = ''; if (!dragging) fitView(); sync_(); }
  function sync_(keepText) {
    const cut = cutOf(V.mode), f = fadeSpan(cut, V.fade);
    for (const m in row) { row[m].r.checked = V.mode === m; row[m].el.classList.toggle('on', V.mode === m); if (can[m] && m !== 'hand') row[m].at.textContent = '→ ' + fmtSec(cutOf(m)); }
    db.v.textContent = `${V.db} dB`.replace('-', '−'); af.v.textContent = tf('ui.seconds', '{n} 秒', {n: V.after.toFixed(1)}); fd.v.textContent = tf('ui.seconds', '{n} 秒', {n: V.fade.toFixed(1)});
    if (!keepText) { inp.value = fmtSec(cut); V.bad = false; }
    inp.classList.toggle('bad', V.bad);
    const d = Math.round(cut * 10) / 10 - Math.round(now * 10) / 10, v = {from: fmtSec(now), to: fmtSec(cut), n: Math.abs(d).toFixed(1)};
    len.textContent = Math.abs(d) < 0.05 ? tf('tail.lenSame', '曲の終わり: {from}（変わりません）', v)
      : d < 0 ? tf('tail.lenCut', '曲の終わり: {from} → {to}（{n} 秒短く）', v) : tf('tail.lenLong', '曲の終わり: {from} → {to}（{n} 秒長く）', v);
    len.classList.toggle('cut', d <= -0.05);
    const list = [], nL = I.lights.filter(x => x > cut + 1e-6).length;
    if (V.err) list.push(['bad', V.err]);
    if (V.bad) list.push(['warn', t('tail.badSec', '3:05.2 か 185.2 のように、曲の終わりの時刻を入れてください')]);
    if (last != null && cut < E && cut <= lo + 0.02) list.push(['info', tf('tail.floor', '最後のノーツの {n} 秒後より前では切れません（譜面の最後の後に、{n} 秒は必ず残します）', {n: TAIL_KEEP})]);
    else if (last != null && cut >= E && lo >= E) list.push(['info', tf('tail.noRoom', '最後のノーツの後に {n} 秒より長い余りが無いので、これより短くできません', {n: TAIL_KEEP})]);
    if (last != null && f && f.a < last - 0.005) list.push(['warn', t('tail.fadeNotes', 'フェードアウトが、最後のノーツに掛かります（ノーツのある所の音も小さくなります）')]);
    if (nL) list.push(['warn', tf('tail.lights', '切る所より後ろにライトが {n} 個あります（全難易度の合計）。消しませんが、書き出す譜面には入りません', {n: nL})]);
    if (I.prev_end != null && I.prev_end > cut + 0.05) list.push(['warn', t('tail.preview', '試聴の区間（選曲画面で流れる所）の終わりが、切る所を越えています。「Beat Saber に書き出す」の窓で直せます')]);
    warn.replaceChildren(...list.map(([k, s]) => mk('div', 'tailWarn ' + k, (k === 'info' ? '' : '⚠ ') + s)));
    ok.disabled = V.busy || V.bad || (Math.abs(cut - now) < 0.005 && Math.abs(V.fade - I.fade) < 1e-9);
    if (back) back.disabled = V.busy;
    draw();
  }
  inp.addEventListener('input', () => { const v = parseSec(inp.value); V.bad = v == null; V.err = ''; if (v != null) { V.mode = 'hand'; V.hand = v; } stopAud(); fitView(); sync_(true); });
  const commitSec = () => { if (document.activeElement === inp || V.bad) sync_(); };
  inp.addEventListener('blur', () => sync_());

  // ---- 波形（大きさは表示の大きさに合わせる＝canvas の中の字も UI.s 倍） ----
  const view = {a: 0, b: E}, size = () => ({W: cv.clientWidth || 640, H: cv.clientHeight || 132}), AXIS = 15 * UI.s;   // AXIS＝下の時刻の段の高さ
  function fitView() {   // 最後のノーツの少し前から曲の終わりまで（ノーツが無ければ、切る所の手前から）
    const cut = cutOf(V.mode), from = last != null ? Math.min(last, E) : Math.min(E - 20, cut - FADE_MAX);
    view.a = Math.max(0, Math.min(from - Math.max(4, (E - from) * 0.15), cut - FADE_MAX - 1));
  }
  const xOf = (s, W = size().W) => (s - view.a) / (view.b - view.a) * W, sOf = (x, W = size().W) => view.a + x / W * (view.b - view.a);
  let peaks = null, peaksFor = '';
  function wave(W) {   // 1 px ごとの高さ（0〜1）
    const key = [view.a, view.b, W].join(); if (peaksFor === key) return peaks;
    peaksFor = key; peaks = new Float32Array(Math.ceil(W));
    for (const [s, e] of P) for (let x = Math.max(0, Math.floor(xOf(s, W))); x < peaks.length; x++) {
      const s0 = Math.max(s, sOf(x, W)), s1 = Math.min(e, sOf(x + 1, W)); if (s0 >= e) break;
      for (let k = Math.floor(s0 / L.hop), z = Math.max(k + 1, Math.ceil(s1 / L.hop)); k < z && k < L.pk.length; k++) if (L.pk[k] > peaks[x]) peaks[x] = L.pk[k];
    }
    if (L.top > 0) for (let x = 0; x < peaks.length; x++) peaks[x] = (peaks[x] / L.top) ** 0.8;
    return peaks;
  }
  function draw() {
    const {W, H} = size(), u = UI.s, dpr = devicePixelRatio || 1;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    g.setTransform(cv.width / W, 0, 0, cv.height / H, 0, 0);
    const cut = cutOf(V.mode), f = fadeSpan(cut, V.fade), pk = wave(W), h = H - AXIS, mid = h / 2, amp = h / 2 - 8 * u, xc = xOf(cut, W), line = css('--cut');
    g.fillStyle = css('--bg'); g.fillRect(0, 0, W, h); g.fillStyle = css('--panel2'); g.fillRect(0, h, W, AXIS);
    const bars = (x0, x1, col, al, k) => { g.fillStyle = col; g.globalAlpha = al; for (let x = x0; x < x1; x++) { const v = Math.max(0.5, pk[x] * amp * k(x)); g.fillRect(x, mid - v, 1, v * 2); } g.globalAlpha = 1; };
    const xe = Math.max(0, Math.min(pk.length, Math.round(xc)));
    bars(0, xe, css('--textdim'), 0.25, () => 1);                                    // フェードで小さくなる前の形
    bars(0, xe, css('--accent-text'), 0.75, x => fadeGain(f, sOf(x + 0.5, W)));      // 鳴る音
    bars(xe, pk.length, css('--textdim'), 0.45, () => 1);
    g.fillStyle = css('--cutDim'); g.fillRect(xe, 0, W - xe, h);                      // 切った後ろは暗く
    if (f) { const xa = xOf(f.a, W); g.beginPath(); g.moveTo(xa, mid - amp - 2); g.lineTo(xc, mid); g.lineTo(xa, mid + amp + 2); g.strokeStyle = line; g.lineWidth = 1.5; g.stroke(); }
    g.font = (10 * u).toFixed(1) + 'px ' + css('--font'); g.textBaseline = 'middle';
    const span = view.b - view.a, step = [0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600].find(v => v / span * W >= 58 * u) || 1200;   // 下の時刻
    g.fillStyle = css('--textmute'); g.textAlign = 'center';
    for (let s = Math.ceil(view.a / step) * step; s <= view.b; s += step) { const x = xOf(s, W); g.fillRect(Math.round(x), h, 1, 3); if (x > 16 * u && x < W - 16 * u) g.fillText(step < 1 ? fmtSec(s) : fmtSec(s).slice(0, -2), x, h + 9 * u); }
    if (last != null && last <= view.b) {   // 最後のノーツの終わり
      const x = Math.round(xOf(last, W)), s = t('tail.lastMark', '最後のノーツ'); g.fillStyle = css('--red'); g.fillRect(x - 1, 0, 2, h);
      const w = g.measureText(s).width, x0 = Math.max(0, x - w - 9 * u); g.textAlign = 'left'; g.fillStyle = css('--panel'); g.globalAlpha = 0.85; g.fillRect(x0, 3 * u, w + 6 * u, 14 * u); g.globalAlpha = 1;
      g.fillStyle = css('--text'); g.fillText(s, x0 + 3 * u, 10.5 * u);
    }
    g.fillStyle = line; g.fillRect(xc - 1, 0, 2, h);                                 // 切る所
    g.beginPath(); g.moveTo(xc - 7 * u, 0); g.lineTo(xc + 7 * u, 0); g.lineTo(xc, 9 * u); g.fill();
    if (V.aud) { const x = xOf(V.aud.pos(), W); if (x >= 0 && x <= W) { g.fillStyle = css('--head'); g.fillRect(Math.round(x) - 1, 0, 2, h); } }
  }
  let drag = false;
  const at = e => { const r = cv.getBoundingClientRect(); return sOf(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * size().W); };
  const toHand = e => { V.mode = 'hand'; V.hand = at(e); change(true); };
  cv.addEventListener('pointerdown', e => { if (e.button !== 0 || V.busy) return; e.preventDefault(); if (document.activeElement === inp) inp.blur(); drag = true; try { cv.setPointerCapture(e.pointerId); } catch (_) {} toHand(e); });
  cv.addEventListener('pointermove', e => { if (drag) toHand(e); });
  for (const ev of ['pointerup', 'pointercancel']) cv.addEventListener(ev, () => { if (drag) { drag = false; fitView(); draw(); } });
  const onSize = () => draw();
  addEventListener('resize', onSize);

  // ---- 試聴（player.audition＝4 つのパート全部・終わったら入り切りと位置を元に戻す） ----
  function audText() { aud.textContent = V.aud ? t('tail.audStop', '■ 止める') : t('tail.aud', '▶ 終わりを試聴'); aud.classList.toggle('on', !!V.aud); }
  function stopAud() { if (V.aud) { const a = V.aud; V.aud = null; a.stop(); audText(); draw(); } }
  function toggleAud() {
    if (V.aud) { stopAud(); return; }
    if (V.bad || V.busy || player.P.link) return;
    V.aud = player.audition(cutOf(V.mode), V.fade, () => { if (V.aud) { V.aud = null; audText(); draw(); } }); audText();
    const tick = () => { if (!V.aud) return; draw(); requestAnimationFrame(tick); }; tick();
  }
  aud.addEventListener('click', toggleAud); audText();

  // ---- 決める・閉じる ----
  async function send(b) {
    if (V.busy) return;
    stopAud(); V.busy = true; V.err = ''; sync_(true);
    try {
      const r = await api('POST', '/api/tail', {file, stamp: I.stamp, ...b});
      close();
      if (S.file === file) apply(r.tail);
      const v = {from: fmtSec(r.was.end), to: fmtSec(r.tail.end)};
      A.status(b.restore ? tf('tail.restored', '曲の終わりを元に戻しました: {from} → {to}', v)
        : r.tail.cut ? tf('tail.done', '曲の終わりを詰めました: {from} → {to}（もう一度押すと、切る所を変える・元の長さに戻す事ができます）', v)
        : tf('tail.fadeOnly', 'フェードアウトを {n} 秒にしました（曲の終わりは {to} のまま）', {n: r.tail.fade.toFixed(1), to: v.to}));
    } catch (e) { V.busy = false; V.err = e.message; sync_(true); }
  }
  function close() {
    stopAud(); removeEventListener('keydown', onKey, true); removeEventListener('resize', onSize); bg.remove(); DG.ctl = null;
  }
  const onKey = e => {
    const text = e.target === inp;
    e.stopPropagation();   // 裏の操作のキー（矢印＝再生位置・Delete・Ctrl+Z 等）を動かさない
    if (e.key === 'Escape') { e.preventDefault(); if (!V.busy) close(); }
    else if (e.key === ' ' && !text) { e.preventDefault(); if (!e.repeat) toggleAud(); }
    else if (e.key === 'Enter') { if (text) { e.preventDefault(); inp.blur(); } else if (e.target.tagName !== 'BUTTON') { e.preventDefault(); ok.click(); } }
  };
  addEventListener('keydown', onKey, true);
  DG.ctl = {state: () => ({mode: V.mode, db: V.db, after: V.after, fade: V.fade, bad: V.bad, err: V.err, cut: cutOf(V.mode), cuts: {quiet: can.quiet ? cutOf('quiet') : null, after: can.after ? cutOf('after') : null},
    now, end: E, lo, last, view: {...view}, aud: V.aud ? V.aud.pos() : null}),   // 確かめ用（selfTest）
    x: s => { const r = cv.getBoundingClientRect(); return {x: r.left + xOf(s) / size().W * r.width, y: r.top + r.height * 0.4}; }, close};
  document.body.appendChild(bg);
  bg.style.display = 'flex';
  fitView(); sync_(); (ok.disabled ? $('tailNo') : ok).focus();
}

// ---- 確かめ（見えない Edge・#tailtest・写しの場所だけ＝結果のファイルに書いて元に戻す・実時間に鳴らす＝音の自動再生を許す起動の引数が要る） ----
// ボタン → 窓（初めの選び・つまみ・線のドラッグ・秒の打ち込み・注意）→ 試聴（Space・入り切りに関係なく 4 つ・終わったら元に戻る）→ Esc＝変わらない →
// 詰める → 帯・全体・時刻の表示・ボタン → 再生（フェード・終わりで頭へ・区間の再生・描き直しを止めても終わる・位置は終わりまで）→ 元に戻す →
// 作り直しの間・派生を見ている間は押せない。結果は document.title と #tailtestOut。=open＝窓を開いたまま・=look＝曲の全体を見せる（どちらも画像用）
export async function selfTest(arg) {
  const out = [], sleep = ms => new Promise(r => setTimeout(r, ms));
  let good = true; const chk = (name, c) => { out.push((c ? 'OK ' : 'NG ') + name); good = good && !!c; };
  const until = async (fn, ms) => { const t0 = performance.now(); while (!fn()) { if (performance.now() - t0 > ms) return false; await sleep(20); } return true; };
  const near = (a, b, e = 0.06) => Math.abs(a - b) <= e, P = player.P, b = $('tailBtn');
  const key = (k, code, el = document.body) => el.dispatchEvent(new KeyboardEvent('keydown', {key: k, code: code || k, bubbles: true, cancelable: true}));
  const set = (id, v) => { $(id).value = v; $(id).dispatchEvent(new Event('input', {bubbles: true})); };
  const show = async () => { b.click(); return until(() => DG.ctl, 5000); };
  const st = () => DG.ctl.state();
  if (arg === 'look') { tl.showRange(0, S.D.dur, false); player.seek(player.songEnd() - 6); return; }
  if (arg === 'open') { tl.showRange(0, S.D.dur, false); await show(); return; }
  S.readonly = true;
  const file = S.file, dur = S.D.dur, get = () => api('GET', '/api/tail?file=' + encodeURIComponent(file));
  try {
    if (S.D.tail.on) apply((await api('POST', '/api/tail', {file, restore: true})).tail);
    // ボタン
    const rb = b.getBoundingClientRect(), gut = Math.round(132 * UI.s), ov = $('ovw').getBoundingClientRect();
    chk(`ボタン「${b.textContent}」は見出しの列の中（右の端 ${(rb.right - ov.left).toFixed(1)}／${gut}・下の端 ${(rb.bottom - ov.top).toFixed(1)}／${ov.height}）・字は切れていない（${b.scrollWidth}／${b.clientWidth}）`,
        rb.right - ov.left < gut && rb.bottom <= ov.bottom && b.scrollWidth <= b.clientWidth && !b.disabled && !b.classList.contains('trimmed'));
    // 窓・初めの選び
    chk('押すと窓が開く', await show());
    let s = st(); const s0 = s, lo = s.lo;
    chk(`初めは①${s.cuts.quiet} と②${s.cuts.after} の短くなる方: ${s.mode} ${s.cut}・フェード ${s.fade}`, near(s.cut, Math.min(s.cuts.quiet ?? 1e9, s.cuts.after ?? 1e9), 1e-6) && s.mode !== 'hand' && s.fade === 2);
    set('tailDb', -20); chk(`①を −20dB に: ${st().cut}（−30 で ${s0.cuts.quiet}）`, st().mode === 'quiet' && st().cut <= s0.cuts.quiet && st().cut >= lo - 1e-6);
    set('tailAfter', 6); s = st(); chk(`②を 6 秒に: ${s.cut}（最後のノーツ ${s.last}）`, s.mode === 'after' && s.cut >= Math.min(s.end, s.last + 6) - 1e-6 && s.cut <= s.last + 6.1 + 1e-6);
    // 線のドラッグ
    const cv = document.querySelector('.tailWave'), pe = (ty, x, y) => cv.dispatchEvent(new PointerEvent(ty, {clientX: x, clientY: y, button: 0, pointerId: 1, bubbles: true, cancelable: true}));
    const want = Math.min(s.end - 0.5, lo + 1.5);
    let p = DG.ctl.x(s.cut), q = DG.ctl.x(want); pe('pointerdown', p.x, p.y); pe('pointermove', q.x, q.y); pe('pointerup', q.x, q.y);
    s = st(); chk(`線を ${want.toFixed(2)} へドラッグ: ${s.mode} ${s.cut}`, s.mode === 'hand' && near(s.cut, want, 0.16));
    p = DG.ctl.x(s.view.a + 0.1); pe('pointerdown', p.x, p.y); pe('pointerup', p.x, p.y);
    chk(`最後のノーツより前へは行かない: ${st().cut}（下限 ${lo}）・注意 ${document.querySelectorAll('.tailWarn.info').length}`, near(st().cut, lo, 0.11) && st().cut >= lo - 1e-6 && document.querySelectorAll('.tailWarn.info').length === 1);
    // 秒の打ち込み
    set('tailSec', 'abc'); chk('数でない字は［詰める］を押せない', st().bad && $('tailOk').disabled && $('tailSec').classList.contains('bad'));
    const typed = Math.ceil((lo + 2) * 10) / 10; set('tailSec', fmtSec(typed)); s = st();
    chk(`${fmtSec(typed)} と打つ: ${s.cut}`, !s.bad && s.mode === 'hand' && near(s.cut, typed, 1e-6));
    // 試聴（Space）
    player.seek(5); await sleep(100); P.on[1] = false; player.applyOn(); set('tailFadeSl', 1);
    key(' ', 'Space'); const vols = [];
    chk('Space で試聴が始まる（再生は始まらない）', st().aud != null && !P.playing);
    chk('4 つのパート全部が鳴る', await until(() => !P.wait && P.au.every(a => !a.paused && !a.muted), 5000));
    const t0 = performance.now(), from = P.au[0].currentTime;
    while (DG.ctl && st().aud != null && performance.now() - t0 < 9000) { vols.push([P.au[0].currentTime, P.au[0].volume]); await sleep(40); }
    const fd = vols.filter(([x]) => x > typed - 0.9 && x < typed - 0.1), off = fd.map(([x, v]) => Math.abs(v - P.vol * (typed - x)));
    chk(`終わりまで鳴って自分で止まる: ${from.toFixed(2)} から ${((performance.now() - t0) / 1000).toFixed(1)} 秒・フェードの音量の差の最大 ${Math.max(0, ...off).toFixed(3)}（${fd.length} 回）`, st().aud == null && near(from, typed - 4, 0.3) && fd.length > 3 && Math.max(...off) < 0.08);
    chk(`試聴の後は元のまま: 位置 ${P.au[0].currentTime.toFixed(2)}・S.t ${S.t.toFixed(2)}・ドラムは切ったまま ${P.au[1].muted}・音量 ${P.au[0].volume}`, near(P.au[0].currentTime, 5) && near(S.t, 5) && P.au[1].muted && !P.au[0].muted && P.au[0].volume === P.vol && P.au.every(a => a.paused));
    P.on[1] = true; player.applyOn();
    key('Escape'); chk('Esc で閉じる・結果のファイルは変わらない', !DG.ctl && !(await get()).on);
    // 詰める
    const px = () => { const c = $('ovw'), k = c.width / c.clientWidth, x = gut + (dur - 0.3) / dur * (c.clientWidth - gut - 8); return [...c.getContext('2d').getImageData(Math.round(x * k), Math.round(3 * k), 1, 1).data].slice(0, 3); };
    tl.showRange(0, dur, false); const px0 = px(), lanes = () => { const c = $('lanes'), k = c.width / c.clientWidth; return c.getContext('2d').getImageData(c.width - Math.round(30 * k), 0, Math.round(16 * k), c.height).data.reduce((a, v, i) => i % 4 === 3 ? a : a + v, 0); }, ln0 = lanes();
    await show(); set('tailSec', fmtSec(typed)); set('tailFadeSl', 1); key('Enter', 'Enter', $('tailSec')); chk('秒の欄の Enter は値の確定だけ（閉じない）', !!DG.ctl); key('Enter');
    chk('Enter で詰めて閉じる', await until(() => !DG.ctl, 8000));
    const T = S.D.tail, I = await get();
    chk(`曲のデータと結果のファイル: ${JSON.stringify(T)}`, T.on && T.cut && near(T.end, typed, 1e-6) && T.fade === 1 && I.end === T.end && I.fade === 1);
    chk(`ボタンは「${b.textContent}」・字は切れていない（${b.scrollWidth}／${b.clientWidth}）・${b.title}`, b.classList.contains('trimmed') && b.scrollWidth <= b.clientWidth && b.title.includes(fmtSec(typed)));
    chk(`時刻の表示 ${$('time').textContent}`, $('time').textContent.includes('/ ' + fmtSec(typed)));
    const px1 = px(), ln1 = lanes(); chk(`全体の後ろが暗い ${px0} → ${px1}・帯の後ろも ${ln0} → ${ln1}`, px1[0] < px0[0] - 5 && ln1 < ln0 * 0.75);
    // 再生
    player.seek(typed - 1.6); player.play(); const seen = [];
    await until(() => { const a = P.au[0]; if (!P.wait && P.playing) seen.push([a.currentTime, a.volume]); return seen.length > 5 && a.currentTime < 3; }, 9000);
    const mx = Math.max(...seen.map(x => x[0])), f2 = seen.filter(([x]) => x > typed - 0.9 && x < typed - 0.1).map(([x, v]) => Math.abs(v - P.vol * (typed - x)));
    chk(`詰めた終わりで頭に戻って続ける: 一番後ろ ${mx.toFixed(2)}（終わり ${typed}）・再生中 ${P.playing}・フェードの差の最大 ${Math.max(0, ...f2).toFixed(3)}`, P.playing && mx <= typed + 0.15 && f2.length > 3 && Math.max(...f2) < 0.08);
    await until(() => player.sounding(), 4000); chk(`頭では元の音量 ${P.au[0].volume}`, P.au[0].volume === P.vol);
    const raf = window.requestAnimationFrame; window.requestAnimationFrame = () => 0;   // 窓が隠れて描き直しが止まっている時（200ms の見張りだけ）
    player.seek(typed - 1.2); let far = 0; const h0 = performance.now();
    await until(() => { if (!P.wait) far = Math.max(far, P.au[0].currentTime); return performance.now() - h0 > 1500 && !P.wait && P.au[0].currentTime < 3; }, 9000);
    chk(`描き直しが止まっていても終わりを越えて鳴り続けない: 一番後ろ ${far.toFixed(2)}・今 ${P.au[0].currentTime.toFixed(2)}`, far <= typed + 0.45 && P.au[0].currentTime < 3);
    window.requestAnimationFrame = raf; player.pause();
    player.playRange(typed - 1, typed + 4); chk('終わりをまたぐ区間の再生は、終わりで止まる', await until(() => !P.playing, 6000) && S.t <= typed + 0.15);
    player.seek(dur - 0.2); chk(`切った所より後ろへ動かすと終わりへ: ${S.t.toFixed(2)}`, near(S.t, typed - 0.05, 0.01));
    // もう一度開く（今の値）・元に戻す
    await show(); s = st(); chk(`もう一度開くと今の値: ${s.mode} ${s.cut}・フェード ${s.fade}・［詰める］は押せない ${$('tailOk').disabled}`, s.mode === 'hand' && s.cut === T.end && s.fade === 1 && $('tailOk').disabled && !!$('tailRestore'));
    $('tailRestore').click(); chk('元の長さに戻す', await until(() => !DG.ctl, 8000) && !S.D.tail.on && near(S.D.tail.end, dur, 1e-6) && !b.classList.contains('trimmed') && !(await get()).on);
    // 押せない時
    emit('generating', true); const dis = b.disabled; emit('generating', false); chk(`作り直しの間は押せない ${dis} → ${b.disabled}`, dis && !b.disabled);
    let locked = 0; on('locked', () => { locked++; }); S.view = 'Expert'; b.click(); await sleep(400); S.view = null; chk(`派生を見ている間は開かず知らせる（知らせ ${locked}）`, !DG.ctl && locked === 1);
  } catch (e) { out.push('エラー ' + e.message + ' ' + (e.stack || '').split('\n')[1]); good = false; }
  document.title = 'tailtest ' + (good ? 'OK' : 'NG') + ' ' + out.length;
  const pre = document.createElement('pre'); pre.id = 'tailtestOut'; pre.style.display = 'none'; pre.textContent = (good ? 'OK' : 'NG') + '\n' + out.join('\n'); document.body.appendChild(pre);
}
