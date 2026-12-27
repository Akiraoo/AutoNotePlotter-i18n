// License: GPLv3 + additional terms under section 7 - see LICENSE and ADDITIONAL_TERMS.md
// 分けた音（歌・ドラム・ベース・その他）を4つ同時に鳴らす。<audio> を4つ並べ、1つ目（歌）を時刻の基準にしてずれを直し続ける。
// 埋め込みのリプレイとつないでいる間（P.link・js/replaypane.js・2026-11-15）は、時刻の元はリプレイ: 自分の音は鳴らさず、リプレイの時刻に
// 合わせて S.t を動かす（follow）。再生・停止・位置を変える（seek・帯・キー・区間の再生）はリプレイへ送る（P.link.play／pause／seek）。
// そろえ方（2026-12-01・利用者「再生中に目盛り・帯で位置を動かすと音楽とノーツの同期が取れない」）: 再生中に 1 つの音だけ currentTime を
// 入れ直さない（入れたその音だけシークで止まり、止まった分また遅れて、次の直しでまた入れ直す、をくり返した＝見えない Edge で 0.3 秒ごとに
// 3 つの音を入れ直し続け、歌から 60〜73ms 遅れたまま・直す閾値 40ms 未満の 20ms のずれは残ったまま）。再生中の位置の変更・▶・大きなずれは
// 4 つを止めて同じ位置に入れ、4 つとも読めたら同じ処理の中で鳴らし始める（startAt）。小さなずれはその音の速さを少しだけ変えて寄せる。
import {S, emit} from './store.js';
import {fadeSpan, fadeGain} from './tailcalc.js';   // 曲の終わりを詰めた時のフェードアウト（docs/アプリ仕様.md 28 節）
import {W} from './uiwords.js';   // 画面の字（パートの名前＝共通の ui. の言葉・docs/開発メモ/多言語.md）

export const STEM = [{k: 'vocals', n: W.vocals(), c: '--voc'}, {k: 'drums', n: W.drums(), c: '--drm'},
                     {k: 'bass', n: W.bass(), c: '--bas'}, {k: 'other', n: W.other(), c: '--oth'}];   // n＝画面の名前
// link＝つないだリプレイ（{play(), pause(), seek(t)}・t＝この画面の時刻）・remote＝リプレイが再生中か（上の ▶ の形）
// wait＝4 つをそろえて鳴らし始めるのを待っている（startAt・playing は true のまま＝▶ の形は再生中・S.t は動かした先で止まる）
export const P = {au: [], on: [true, true, true, true], playing: false, stopAt: null, vol: 1, link: null, remote: false, wait: false};
let raf = 0;
// 曲の終わりを詰めてある時（S.D.tail・js/tail.js・時刻は元の音源の秒）: end＝詰めた終わり（詰めていなければ null＝音源の終わり）＝着いたら曲の終わりと
// 同じ動き（ended）・fade＝フェードアウトの範囲 {a, b} か null＝4 つの音の volume で下げる（曲の音量のつまみ P.vol との掛け算）
const TL = {end: null, fade: null};
let AUD = null;              // 終わりの試聴（下の audition）
const AUD_PRE = 3;           // 試聴はフェードの始まりのこの秒前から
// seq＝一番新しいそろえの番号（続けて動かした時は一番新しい物だけが鳴らし始める・止める・曲を開く・つなぐで取り消す）・
// from＝鳴らし始めた位置・steady＝鳴らし始めた後の時刻の進みが落ち着いた（sounding・watchSteady）・stat＝数（#pstest）
const SYNC = {seq: 0, from: 0, t0: 0, steady: false, q: null, n: 0, since: 0, stat: {starts: 0, resyncs: 0, timeouts: 0, lastWait: 0}};
const WAIT_MAX = 3000;       // 4 つが読めるのを待つ上限（ms）・過ぎたら読めた物から鳴らす（読めない音は下のずれ直しがそろえ直す）
const READY_EV = ['seeked', 'canplay', 'canplaythrough', 'loadeddata', 'error'];
const RESYNC_DRIFT = 0.15;   // 歌からこれより大きくずれた音があれば 4 つをそろえ直す（秒）
const RESYNC_WAIT = 1000;    // 再生中にどれかが読み込み待ち（readyState＜3）のままこれより長ければそろえ直す（ms）
// 小さなずれの寄せ方: ずれ RATE_ON 秒から寄せ始め RATE_OFF 秒で戻す・速さの差＝ずれ×RATE_GAIN（0.5% 刻み・上限 RATE_MAX）。鳴らし始めて
// 時刻の進みが落ち着くまで（steady）は寄せない（進み始めは音ごとに 10ms ほど前後する）。速さを 1 から変えた時、その音は 20〜30ms 遅れる
// （Chrome が音の高さを保って速さを変える処理に切り替わる・見えない Edge）＝遅れた音は一度さらに遅れてから寄る
const RATE_ON = 0.012, RATE_OFF = 0.004, RATE_GAIN = 2, RATE_MAX = 0.05;
// 落ち着いた: 歌の時刻と時計（performance.now）の差が STEADY_N コマ続けて STEADY_TOL 秒以内・進み始めて STEADY_MAX ms たったら必ず
const STEADY_TOL = 0.003, STEADY_N = 3, STEADY_MAX = 500;

export function load(D) {
  stopAudition(); SYNC.seq++; P.wait = false;
  P.au.forEach(a => { a.pause(); a.src = ''; });
  P.au = STEM.map(s => { const a = new Audio(window.anpUrl(D.src[s.k])); a.preload = 'auto'; return a; });   // ?k=＝合言葉（js/key.js）
  P.au[0].addEventListener('ended', ended);
  P.au[0].addEventListener('loadedmetadata', () => emit('frame'));
  P.playing = false; P.link = null; P.remote = false; P.stopAt = null; setTail(D.tail); applyOn();
  emit('song');   // 曲を開いた（つないだリプレイは前の曲の物＝js/replaypane.js が外す）
}
export function now() { return P.link ? S.t : P.au[0] ? P.au[0].currentTime : 0; }
const volAt = s => P.vol * fadeGain(AUD ? AUD.fade : TL.fade, s);   // s 秒の所の音量（フェードアウトの間だけ下がる）
export function applyOn() { const v = volAt(now()); P.au.forEach((a, i) => { a.muted = !AUD && !P.on[i]; a.volume = v; }); emit('player'); }
function fadeVol(s) { if (!TL.fade && !AUD) return; const v = volAt(s); P.au.forEach(a => { if (a.volume !== v) a.volume = v; }); }   // 毎コマ・位置を動かした時
// 曲の終わり（元の音源の秒）: 詰めてあればその所・無ければ音源の終わり
export const songEnd = () => TL.end ?? (S.D ? S.D.dur : 0);
// 詰めた終わりとフェードを入れ替える（曲を開いた時・詰めた／元に戻した時）。再生中なら今の位置から新しい終わりで続く
export function setTail(t) {
  TL.end = t && t.cut ? t.end : null; TL.fade = t && t.fade > 0 ? fadeSpan(t.end, t.fade) : null;
  if (!P.au.length || P.link) return;
  const v = volAt(now()); P.au.forEach(a => { a.volume = v; });
  if (!P.playing && S.D && S.t > songEnd()) seek(S.t);   // 止まっている位置が切った所より後ろ → 終わりへ
}
export function setVolume(v) { P.vol = Math.max(0, Math.min(1, v)); applyOn(); }
export const busyPlaying = () => P.playing || (!!P.link && P.remote);   // 鳴っているか（自分の音かつないだリプレイ）
// 自分の音が本当に鳴っているか（切る音の予約・preview.js の clickTick）: 再生中で、そろえて待っている間でなく、鳴らし始めた後の時刻の進みが
// 落ち着いた（watchSteady）。play() の後しばらく時刻は止まり、進み始めの 0.1 秒ほどは時計より先に出てから止まる（見えない Edge で時計との差が
// 落ち着いた後より 40〜50ms 大きい）＝その間に時計の差を取ると、1.5 秒先まで予約した音が 20〜88ms 早く鳴った（再生の始め・動かした後）
export const sounding = () => P.playing && !P.wait && !P.link && !!P.au[0] && !P.au[0].paused && SYNC.steady;
function watchSteady() {   // 毎コマ（loop の step）
  const a0 = P.au[0];
  if (SYNC.steady || P.wait || !a0 || a0.paused || a0.currentTime <= SYNC.from + 0.002) return;
  const ms = performance.now(), q = a0.currentTime - ms / 1000;
  if (!SYNC.since) SYNC.since = ms;
  SYNC.n = SYNC.q != null && Math.abs(q - SYNC.q) < STEADY_TOL ? SYNC.n + 1 : 0;
  SYNC.q = q;
  if (SYNC.n >= STEADY_N || ms - SYNC.since > STEADY_MAX) SYNC.steady = true;
}

// 4 つを止めて同じ位置 t に入れ、4 つとも読めたら（seeked かつ readyState≥3・上限 WAIT_MAX）同じ処理の中で鳴らし始める
function startAt(t) {
  const my = ++SYNC.seq, au = P.au;
  P.wait = true; SYNC.from = t; SYNC.t0 = performance.now(); SYNC.stat.starts++;
  SYNC.steady = false; SYNC.q = null; SYNC.n = 0; SYNC.since = 0;
  au.forEach(a => { a.pause(); a.playbackRate = 1; a.currentTime = t; });
  fadeVol(t);
  let timer = 0;
  const ready = a => !!a.error || (!a.seeking && a.readyState >= 3);
  const quit = () => { clearTimeout(timer); au.forEach(a => READY_EV.forEach(ev => a.removeEventListener(ev, check))); };
  function check() {
    clearTimeout(timer);
    if (my !== SYNC.seq || au !== P.au) { quit(); return; }   // 新しいそろえ・止めた・曲を開いた・つないだ
    const waited = performance.now() - SYNC.t0;
    if (waited < WAIT_MAX && !au.every(ready)) { timer = setTimeout(check, 40); return; }
    quit();
    if (waited >= WAIT_MAX) SYNC.stat.timeouts++;
    SYNC.stat.lastWait = waited;
    P.wait = false;
    au.forEach(a => a.play().catch(() => {}));
  }
  au.forEach(a => READY_EV.forEach(ev => a.addEventListener(ev, check)));
  timer = setTimeout(check, 0);
}
export function play() {
  stopAudition();
  if (P.link) { P.link.play(); return; }
  if (!P.au.length || P.playing) return;
  P.playing = true; emit('player'); loop();
  startAt(now());
}
// 曲の終わりまで鳴らしたら頭に戻って続ける（停止するまでくり返す・2026-11-02 利用者）。区間の再生（playRange）は区間の終わりで止める。
// 曲の終わりを詰めてある時は、詰めた終わりに着いた時にここへ来る（毎コマの loop と、窓が隠れて描き直しが止まっている間は下の 200ms の見張り）
function ended() {
  if (AUD) { stopAudition(); return; }
  if (!P.playing || P.stopAt != null) { pause(); return; }
  seek(0);   // 再生中＝4 つをそろえて頭から（startAt）
}
export function pause() {
  stopAudition();
  if (P.link) P.link.pause();
  SYNC.seq++; P.wait = false;
  P.au.forEach(a => { a.pause(); a.playbackRate = 1; }); P.playing = false; P.stopAt = null; emit('player'); emit('frame');
}
export function toggle() { busyPlaying() ? pause() : play(); }
export function seek(t) {
  if (!S.D) return;
  stopAudition();
  t = Math.max(0, Math.min((P.link ? S.D.dur : songEnd()) - 0.05, t));   // つないだリプレイの曲は、詰める前に書き出した物の事がある
  if (P.link) P.link.seek(t);
  else if (P.playing) startAt(t);   // 再生中: 4 つを止めてそろえ、読めたら同時に鳴らし始める（続けて動かしたら一番新しい所から）
  else { P.au.forEach(a => { a.currentTime = t; }); fadeVol(t); }
  S.t = t; emit('frame');
}
export function playRange(t0, t1) { seek(Math.max(0, t0 - 0.3)); P.stopAt = t1 + 0.2; if (!busyPlaying()) play(); }
// つなぐ・外す（js/replaypane.js）。つなぐ時は自分の音を止める。外す時は今の位置から自分の音で続けられるようにする（再生はしない）
export function setLink(L) {
  stopAudition(); SYNC.seq++; P.wait = false;
  if (L) { P.au.forEach(a => { a.pause(); a.playbackRate = 1; }); P.playing = false; cancelAnimationFrame(raf); }
  P.link = L || null; P.remote = false;
  if (!L) { P.stopAt = null; if (S.t > songEnd()) S.t = songEnd() - 0.05; P.au.forEach(a => { a.currentTime = S.t; }); fadeVol(S.t); }
  emit('player'); emit('frame');
}
// リプレイの時刻に合わせる（t＝この画面の時刻・playing＝リプレイが再生中か）。区間の再生の終わり（stopAt）でリプレイを止める
export function follow(t, playing) {
  if (!S.D || !P.link) return;
  S.t = Math.max(0, Math.min(S.D.dur - 0.05, t));
  if (P.stopAt != null && playing && S.t >= P.stopAt) { P.stopAt = null; P.link.pause(); }
  if (!playing && P.remote) P.stopAt = null;   // リプレイの側で止めた
  if (P.remote !== !!playing) { P.remote = !!playing; emit('player'); }
  emit('frame');
}
function loop() {
  cancelAnimationFrame(raf);
  const step = () => {
    S.t = now(); watchSteady(); fadeVol(S.t);
    if (P.stopAt != null && S.t >= P.stopAt) { pause(); return; }
    if (TL.end != null && !P.wait && S.t >= TL.end) { ended(); if (!P.playing) return; }   // 詰めた終わり
    emit('frame');
    if (P.playing) raf = requestAnimationFrame(step);
  };
  raf = requestAnimationFrame(step);
}
// ---- 終わりの試聴（js/tail.js の窓・まだ決めていない値で鳴らす） ----
// cut＝切る所・fade＝フェードアウトの秒。フェードの始まりの AUD_PRE 秒前から cut まで、パートの入り切りに関係なく 4 つとも鳴らす。再生中なら止める。
// 終わった・止めた・ほかの再生の操作をしたら、入り切り・音量・位置を元に戻して onEnd を呼ぶ。S.t・P.playing は動かさない＝帯は送られず、切る音も鳴らない。
// リプレイとつないでいる間（P.link）は鳴らせない（null）→ {pos(): 今鳴っている秒, stop()}
export function audition(cut, fade, onEnd) {
  if (P.link || !P.au.length) return null;
  pause();
  const a0 = P.au[0], from = Math.max(0, cut - fade - AUD_PRE), X = AUD = {fade: fadeSpan(cut, fade), back: a0.currentTime, onEnd, raf: 0, timer: 0};
  const pos = () => Math.max(from, Math.min(cut, a0.currentTime));
  P.au.forEach(a => { a.muted = false; });
  const tick = () => { if (AUD !== X || P.wait) return; fadeVol(a0.currentTime); if (a0.currentTime >= cut || a0.ended) stopAudition(); };
  const step = () => { tick(); if (AUD === X) X.raf = requestAnimationFrame(step); };
  X.timer = setInterval(tick, 100);   // 窓が隠れて描き直しが止まっている時も止まる
  startAt(from); X.raf = requestAnimationFrame(step);
  return {pos, stop: () => { if (AUD === X) stopAudition(); }};
}
export function stopAudition() {
  const X = AUD; if (!X) return;
  AUD = null; cancelAnimationFrame(X.raf); clearInterval(X.timer);
  SYNC.seq++; P.wait = false;
  P.au.forEach(a => { a.pause(); a.playbackRate = 1; a.currentTime = X.back; });
  applyOn(); X.onEnd && X.onEnd();
}
// 4 つの音のずれを直す（歌が基準）: 小さなずれはその音の速さを少しだけ変えて寄せ（currentTime は入れない）、大きなずれ・長い読み込み待ちは
// 4 つをそろえ直す（startAt）
const WAITING = new WeakMap();   // 音 → 読み込み待ちになった時刻（ms）
setInterval(() => {
  if (!P.playing || P.wait || P.link || !P.au.length) return;
  const au = P.au, a0 = au[0];
  if (a0.paused || a0.ended) return;
  const t = a0.currentTime, ms = performance.now();
  fadeVol(t);
  if (TL.end != null && t >= TL.end) { ended(); return; }   // 窓が隠れて loop が止まっている時も、詰めた終わりを越えて鳴り続けない
  let resync = false;
  au.forEach((a, i) => {
    if (a.error) return;
    if (a.seeking || a.readyState < 3) {
      if (!WAITING.has(a)) WAITING.set(a, ms); else if (ms - WAITING.get(a) > RESYNC_WAIT) resync = true;
      return;
    }
    WAITING.delete(a);
    if (i === 0 || a.ended || a.paused) return;
    const d = a.currentTime - t;   // 正＝歌より進んでいる
    if (Math.abs(d) > RESYNC_DRIFT) { resync = true; return; }
    if (!SYNC.steady && ms - SYNC.t0 < WAIT_MAX + 1000) return;
    const r = Math.abs(d) <= RATE_OFF || (a.playbackRate === 1 && Math.abs(d) < RATE_ON) ? 1
      : 1 - Math.max(-RATE_MAX, Math.min(RATE_MAX, Math.round(d * RATE_GAIN * 200) / 200));
    if (a.playbackRate !== r) a.playbackRate = r;
  });
  if (resync) { SYNC.stat.resyncs++; startAt(t); }
}, 200);

// ---- 確かめ（#pstest・見えない Edge で実時間に・音の自動再生を許す起動の引数が要る） ----
// 再生 → 再生中に位置を動かす（1 回・続けて 1 秒に 10 回）・▶・区間の再生・待っている間に止める・曲の終わり → 落ち着いた後（最後に
// 動かしてから 2〜5 秒）の 4 つのずれの最大・動かしてから鳴り始める（sounding）までの時間・動かした後の currentTime の入れ直しの回数・
// そろえ直しの回数 → document.title と #pstestOut
export async function selfTest() {
  const out = [], sleep = ms => new Promise(r => setTimeout(r, ms));
  const until = async (fn, ms) => { const t0 = performance.now(); while (!fn()) { if (performance.now() - t0 > ms) return false; await sleep(10); } return true; };
  const show = () => { const el = document.createElement('pre'); el.id = 'pstestOut'; el.style.display = 'none'; el.textContent = out.join('\n'); document.body.appendChild(el); document.title = 'pstest ' + out[0]; };
  if (!S.D || !P.au.length || P.link) { out.push(P.link ? 'リプレイとつないでいる' : '曲が無い'); show(); return; }
  let sets = 0;   // この 4 つの currentTime を入れた回数（入れ物の上に数える口をかぶせる・終わりに外す）
  const desc = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, 'currentTime');
  const au = P.au;
  au.forEach(a => Object.defineProperty(a, 'currentTime', {configurable: true, get() { return desc.get.call(this); }, set(v) { sets++; desc.set.call(this, v); }}));
  const ready = () => P.au.every(a => !a.seeking && a.readyState >= 3);
  const dur = S.D.dur;
  const settle = async tAct => {   // 動かしてから鳴り始めるまで・2〜5 秒の 4 つのずれの最大・その間の入れ直し
    const moved = () => P.playing && !P.wait && !P.au[0].paused && P.au[0].currentTime > SYNC.from + 0.002;
    const ok = await until(moved, 5000), startMs = Math.round(performance.now() - tAct);
    const okS = await until(sounding, 5000), steadyMs = Math.round(performance.now() - tAct);
    const sets0 = sets, rs0 = SYNC.stat.resyncs;
    await until(() => performance.now() - tAct >= 2000, 3000);
    let dev = 0, n = 0, rate = 0;
    while (performance.now() - tAct < 5000) {
      if (!P.wait && P.au.every(a => !a.seeking && !a.paused)) {
        const t = P.au[0].currentTime; n++;
        P.au.forEach(a => { dev = Math.max(dev, Math.abs(a.currentTime - t)); rate = Math.max(rate, Math.abs(a.playbackRate - 1)); });
      }
      await sleep(50);
    }
    return `鳴り始めるまで ${ok ? startMs + 'ms' : '鳴らない'}（切る音の予約を始めるまで ${okS ? steadyMs + 'ms' : '始めない'}）・2〜5 秒のずれの最大 ${(dev * 1000).toFixed(1)}ms（${n} 回）・その後の入れ直し ${sets - sets0} 回・そろえ直し ${SYNC.stat.resyncs - rs0} 回・速さの差の最大 ${(rate * 100).toFixed(1)}%`;
  };
  const from = async t => { pause(); seek(t); await until(ready, 5000); await sleep(300); };
  let bad = 0;
  try {
    await from(30);
    let t = performance.now(); play();
    out.push(`▶: ${await settle(t)}`);
    t = performance.now(); seek(60);
    out.push(`再生中に 1 回動かす: ${await settle(t)}`);
    for (let k = 0; k <= 20; k++) { seek(80 + k * 0.15); t = performance.now(); if (k < 20) await sleep(100); }
    const sc = await settle(t), el = (performance.now() - t) / 1000;
    out.push(`続けて動かす（1 秒に 10 回・2 秒）: ${sc}・位置 ${P.au[0].currentTime.toFixed(2)}（最後に動かした 83.00 から ${el.toFixed(2)} 秒）`);
    // 1 つの音だけ遅らせる（作り物＝前のずれ直しと同じくその音だけ currentTime を入れる）→ 速さで寄せて 10ms 以内に戻るまで
    const a3 = P.au[3], rs1 = SYNC.stat.resyncs;
    t = performance.now(); a3.currentTime = P.au[0].currentTime - 0.03;
    let mx = 0, back = null;
    while (performance.now() - t < 5000) {
      await sleep(50);
      if (P.wait || a3.seeking) continue;
      const d = Math.abs(a3.currentTime - P.au[0].currentTime); mx = Math.max(mx, d);
      if (d > 0.01) back = null; else if (back == null) back = performance.now() - t;
    }
    if (back == null) bad++;
    out.push(`1 つの音を 30ms 遅らせる（作り物）: ずれの最大 ${(mx * 1000).toFixed(0)}ms・10ms 以内に戻った ${back != null ? (back / 1000).toFixed(1) + ' 秒後' : '戻らない NG'}・そろえ直し ${SYNC.stat.resyncs - rs1} 回`);
    seek(100); pause(); await sleep(500);
    const stopOk = !P.playing && !P.wait && P.au.every(a => a.paused) && Math.abs(S.t - 100) < 0.05;
    if (!stopOk) bad++;
    out.push(`待っている間に止める: 再生中=${P.playing} 待ち=${P.wait} 4 つとも止まった=${P.au.every(a => a.paused)} S.t=${S.t.toFixed(2)}${stopOk ? '' : ' NG'}`);
    await from(70); playRange(70.3, 71.5); await until(() => !P.playing, 5000);
    const rgOk = !P.playing && S.t >= 71.6 && S.t < 72.0 && P.au.every(a => a.paused);
    if (!rgOk) bad++;
    out.push(`区間の再生（70〜71.5 秒）: 止まった位置 ${S.t.toFixed(2)}（71.7 前後）${rgOk ? '' : ' NG'}`);
    await from(dur - 3); play(); t = performance.now();
    await until(() => P.au[0].currentTime < 2 && sounding(), 8000);
    await sleep(500);
    const endOk = P.playing && S.t > 0.2 && S.t < 3;
    if (!endOk) bad++;
    out.push(`曲の終わりで頭へ: 再生中=${P.playing} S.t=${S.t.toFixed(2)}（${((performance.now() - t) / 1000).toFixed(1)} 秒後）${endOk ? '' : ' NG'}`);
    pause();
  } finally {
    au.forEach(a => { delete a.currentTime; });
  }
  out.unshift(`${bad ? 'NG' : 'ok'} そろえた回数 ${SYNC.stat.starts}・読み込みの待ちの上限を過ぎた ${SYNC.stat.timeouts} 回`);
  show();
}
