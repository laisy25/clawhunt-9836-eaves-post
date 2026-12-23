/* EAVES POST — 檐上邮差 · DOM / input / persistence shell.
 * The engine is pure; this file wires keyboard, pointer, buttons, localStorage,
 * WebAudio blips (no audio files) and keeps HUD + canvas in lock-step with
 * snapshot(). MIT licensed.
 */
import { EavesEngine } from './engine.js';
import { drawScene } from './render.js';

const TEST_MODE = new URLSearchParams(location.search).get('test') === '1';
const PHASE_TITLES = {
  idle: 'READY',
  paused: 'PAUSED',
  levelclear: 'LEVEL CLEAR',
  gameover: 'GAME OVER',
  victory: 'ALL DELIVERED',
};
const PHASE_KICKERS = {
  idle: 'EAVES POST // STANDBY',
  paused: 'EAVES POST // HOLD',
  levelclear: 'EAVES POST // ROOF CLEAR',
  gameover: 'EAVES POST // LOST',
  victory: 'EAVES POST // COMPLETE',
};
const START_LABELS = {
  idle: '开始投递',
  paused: '继续投递',
  levelclear: '下一站',
  gameover: '再来一次',
  victory: '再送一轮',
};

const $ = (id) => document.querySelector(`[data-testid="${id}"]`);

const els = {};
let config = null;
let levelsData = null;
let tokens = null;
let engine = null;
let ctx = null;
let lastSnap = null;
let soundOn = true;
let storedBest = 0;
let sfxSeen = 0;
let uiLevelId = '';
let audioCtx = null;
let rafId = 0;

// ── small utils ────────────────────────────────────────────────────────────
function pad6(n) {
  return String(Math.max(0, Math.floor(Number(n) || 0))).padStart(6, '0');
}
function fmtSeconds(ticks) {
  return `${(Math.max(0, Number(ticks) || 0) / 60).toFixed(1)}s`;
}
function storageGet(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}
function storageSet(key, value) {
  try { localStorage.setItem(key, value); } catch { /* private mode: keep playing */ }
}
function clone(obj) {
  return obj == null ? obj : JSON.parse(JSON.stringify(obj));
}

// ── tokens / motion ────────────────────────────────────────────────────────
function applyTokens(t) {
  const root = document.documentElement;
  for (const [k, v] of Object.entries(t.color || {})) root.style.setProperty(`--c-${k}`, v);
  if (t.font) root.style.setProperty('--font-ui', t.font);
  if (t.fontMono) root.style.setProperty('--font-mono', t.fontMono);
}

function applyRuleNotes() {
  const { letterScore, perfectBonus } = config.rules;
  const rail = document.querySelector('.rail-note');
  if (rail) {
    rail.textContent = `一封信 +${letterScore}；三封全收过关触发「完美投递」+${perfectBonus}。掉下屋檐或被风鸦撞到会失去一颗心，回到最近亮起的检查灯。`;
  }
  const panel = document.querySelector('.panel-note');
  if (panel) panel.textContent = `每封 +${letterScore}；三封全收过关 +${perfectBonus} 完美奖励。`;
}

function applyMotionPreference() {
  const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
  const set = () => { document.documentElement.dataset.motion = mq.matches ? 'reduced' : 'full'; };
  set();
  if (mq.addEventListener) mq.addEventListener('change', set);
  else if (mq.addListener) mq.addListener(set);
}

// ── audio: tiny synthesized blips, no asset files ──────────────────────────
const SFX = {
  jump: [250, 430, 0.07, 'triangle', 0.035],
  spring: [330, 640, 0.12, 'sine', 0.045],
  letter: [720, 1080, 0.1, 'triangle', 0.05],
  check: [520, 780, 0.12, 'sine', 0.04],
  hurt: [190, 70, 0.16, 'sawtooth', 0.035],
  clear: [660, 990, 0.22, 'triangle', 0.05],
  win: [660, 1320, 0.34, 'triangle', 0.055],
  over: [220, 56, 0.42, 'sawtooth', 0.045],
};
function sfx(kind) {
  if (!soundOn || TEST_MODE) return;
  const spec = SFX[kind];
  if (!spec) return;
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    audioCtx = audioCtx || new AC();
    if (audioCtx.state === 'suspended') audioCtx.resume();
    const [f1, f2, dur, type, gain] = spec;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const g = audioCtx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(f1, t0);
    osc.frequency.exponentialRampToValueAtTime(Math.max(30, f2), t0 + dur);
    g.gain.setValueAtTime(gain, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g);
    g.connect(audioCtx.destination);
    osc.start(t0);
    osc.stop(t0 + dur + 0.03);
  } catch { /* audio is garnish; never break the game for it */ }
}
function playSfxForEvents(snap) {
  const events = snap.events || [];
  if (events.length < sfxSeen) sfxSeen = 0;
  const fresh = events.slice(sfxSeen);
  sfxSeen = events.length;
  for (const ev of fresh) {
    if (ev.type === 'jump') sfx('jump');
    else if (ev.type === 'spring') sfx('spring');
    else if (ev.type === 'letter') sfx('letter');
    else if (ev.type === 'checkpoint') sfx('check');
    else if (ev.type === 'hurt') sfx('hurt');
    else if (ev.type === 'clear') sfx('clear');
    else if (ev.type === 'victory') sfx('win');
    else if (ev.type === 'game_over') sfx('over');
  }
}

// ── level furniture (rebuilt whenever the roof changes) ────────────────────
function buildLevelChrome(snap) {
  const level = levelsData.levels[snap.levelIndex] || levelsData.levels[0];
  uiLevelId = level.id;
  els.levelList.innerHTML = levelsData.levels.map((lv, i) => `
    <li class="level-row" data-level="${lv.id}">
      <span class="lv-no">0${i + 1}</span>
      <span class="lv-name">${lv.name}<em>${lv.nameEn}</em></span>
      <span class="lv-state">·</span>
    </li>`).join('');
  els.letterTracker.innerHTML = level.letters.map((l) => `<span class="stamp" data-letter="${l.id}">${l.id}</span>`).join('');
  els.stageTitle.textContent = `${level.name} · ${level.nameEn}`;
}

// ── UI sync ────────────────────────────────────────────────────────────────
function updateUI(snap) {
  const level = levelsData.levels[snap.levelIndex] || levelsData.levels[0];
  if (uiLevelId !== level.id) buildLevelChrome(snap);

  // HUD
  els.hudScore.textContent = pad6(snap.score);
  els.hudBest.textContent = pad6(snap.best);
  els.hudLevel.textContent = `${snap.levelIndex + 1}/${snap.levelCount}`;
  els.hudTime.textContent = fmtSeconds(snap.timeTicks);
  els.hudLetters.textContent = `${snap.letters.length}/${snap.totalLetters}`;
  els.hudHearts.textContent = '♥'.repeat(snap.hearts) + '♡'.repeat(Math.max(0, snap.maxHearts - snap.hearts));
  els.hudHearts.dataset.hearts = String(snap.hearts);

  // progress meter
  els.progressMeter.dataset.value = String(snap.progress);
  els.progressMeter.setAttribute('aria-valuenow', String(snap.progress));
  els.progressFill.style.width = `${snap.progress}%`;

  // roof list
  Array.from(els.levelList.children).forEach((row, i) => {
    const done = i < snap.levelIndex || snap.phase === 'victory';
    const current = i === snap.levelIndex && snap.phase !== 'victory';
    row.classList.toggle('is-done', done);
    row.classList.toggle('is-current', current);
    row.dataset.state = done ? 'done' : current ? 'current' : 'todo';
    const st = row.querySelector('.lv-state');
    if (st) st.textContent = done ? '✓' : current ? '▶' : '·';
  });

  // letter stamps
  els.letterTracker.dataset.count = String(snap.letters.length);
  els.letterTracker.dataset.total = String(snap.totalLetters);
  els.letterTracker.dataset.level = level.id;
  Array.from(els.letterTracker.children).forEach((stamp) => {
    stamp.classList.toggle('is-stamped', snap.letters.includes(stamp.dataset.letter));
  });

  // overlay + its copy
  const showOverlay = snap.phase !== 'playing';
  els.overlay.hidden = !showOverlay;
  if (showOverlay) {
    const phase = snap.phase;
    els.overlayKicker.textContent = PHASE_KICKERS[phase] || PHASE_KICKERS.idle;
    els.overlayTitle.textContent = PHASE_TITLES[phase] || PHASE_TITLES.idle;
    els.btnStart.textContent = START_LABELS[phase] || START_LABELS.idle;
    let detail = '';
    if (phase === 'idle') {
      detail = '三张屋檐、九封急信、三次心跳。按 Enter 开始投递。';
    } else if (phase === 'paused') {
      detail = '投递暂停 · 按 P 或 Enter 继续';
    } else if (phase === 'levelclear') {
      const lc = snap.lastClear || { name: level.name, letters: snap.letters.length, totalLetters: snap.totalLetters, timeTicks: snap.timeTicks, bonus: 0 };
      detail = `${lc.name} · LETTERS ${lc.letters}/${lc.totalLetters} · TIME ${fmtSeconds(lc.timeTicks)} · +${lc.bonus}`;
    } else if (phase === 'gameover') {
      detail = `SCORE ${snap.score} · BEST ${snap.best}`;
    } else if (phase === 'victory') {
      detail = `SCORE ${snap.score} · TIME ${fmtSeconds(snap.totalTimeTicks)} · BEST ${snap.best}`;
    }
    els.overlayDetail.textContent = detail;
  }

  // pause button
  els.btnPause.textContent = snap.phase === 'paused' ? '▶' : '❚❚';
  els.btnPause.setAttribute('aria-label', snap.phase === 'paused' ? '继续' : '暂停');
  els.btnPause.dataset.state = snap.phase === 'paused' ? 'resume' : 'pause';

  // sound button
  els.btnSound.setAttribute('aria-pressed', soundOn ? 'true' : 'false');
  els.btnSound.dataset.sound = soundOn ? 'on' : 'off';
  els.btnSound.title = soundOn ? '音效：开' : '音效：关';

  // toast
  const showToast = snap.toast.ticks > 0 && !!snap.toast.text;
  els.toast.hidden = !showToast;
  if (showToast) els.toast.textContent = snap.toast.text;
  els.toast.dataset.ticks = String(snap.toast.ticks || 0);
}

function persistBest(best) {
  if (best > storedBest) {
    storedBest = best;
    storageSet(config.storage.bestKey, String(best));
  }
}

function draw(snap) {
  if (!ctx) return;
  drawScene(ctx, snap, config, levelsData, tokens);
}

function sync() {
  const snap = engine.snapshot();
  snap.soundOn = soundOn;
  lastSnap = snap;
  draw(snap);
  updateUI(snap);
  playSfxForEvents(snap);
  persistBest(snap.best);
  return snap;
}

// ── actions (also the window.__EAVES__ surface) ────────────────────────────
function toggleSound() {
  soundOn = !soundOn;
  storageSet(config.storage.soundKey, soundOn ? '1' : '0');
  sync();
  return soundOn;
}

function press(action) {
  const a = String(action || '').toLowerCase();
  if (a === 'sound') { toggleSound(); return true; }
  const ok = engine.press(a);
  sync();
  return ok;
}

function release(action) {
  const ok = engine.release(action);
  if (ok) sync();
  return ok;
}

function stepTicks(n) {
  if (!TEST_MODE) return 0;
  const done = engine.stepTicks(n);
  if (done) sync();
  return done;
}

function startGame() {
  engine.startGame();
  return clone(sync());
}

function restart() {
  engine.restart();
  return clone(sync());
}

function loadScenario(sc) {
  engine.loadScenario(sc || {});
  return clone(sync());
}

function setPaused(on) {
  const ok = engine.setPaused(!!on);
  sync();
  return ok;
}

// ── events ─────────────────────────────────────────────────────────────────
function bindHold(el, action, engineAction) {
  if (!el) return;
  el.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    press(engineAction || action);
  });
  const up = (e) => {
    e.preventDefault();
    const ok = engine.release(engineAction || action);
    if (ok) sync();
  };
  el.addEventListener('pointerup', up);
  el.addEventListener('pointercancel', up);
  el.addEventListener('pointerleave', up);
}

function bindEvents() {
  const keyAction = (e) => {
    switch (e.key) {
      case 'ArrowLeft': case 'a': case 'A': return 'left';
      case 'ArrowRight': case 'd': case 'D': return 'right';
      case ' ': case 'Spacebar': case 'ArrowUp': case 'w': case 'W': return 'jump';
      case 'Enter': return 'start';
      case 'p': case 'P': case 'Escape': return 'pause';
      case 'r': case 'R': return 'restart';
      case 'm': case 'M': return 'sound';
      default: return null;
    }
  };
  const buttonActivation = (e) => {
    const target = e.target;
    const onButton = target && typeof target.closest === 'function' && target.closest('button');
    return !!onButton && (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar');
  };
  window.addEventListener('keydown', (e) => {
    // Enter/Space on a focused <button> must use the browser's native click.
    if (buttonActivation(e)) return;
    const action = keyAction(e);
    if (!action) return;
    const scrolling = ['ArrowLeft', 'ArrowRight', 'ArrowUp', ' '].includes(e.key);
    if (scrolling) e.preventDefault();
    if (e.repeat) return;
    if (action === 'sound') { toggleSound(); return; }
    engine.press(action);
    sync();
  });
  window.addEventListener('keyup', (e) => {
    if (buttonActivation(e)) return;
    const action = keyAction(e);
    if (!action) return;
    if (action === 'left' || action === 'right' || action === 'jump') {
      const ok = engine.release(action);
      if (ok) sync();
    }
  });
  window.addEventListener('blur', () => {
    let changed = false;
    for (const a of ['left', 'right', 'jump']) changed = engine.release(a) || changed;
    if (changed) sync();
  });

  const bindButton = (el, handler) => {
    el.addEventListener('click', (e) => {
      handler(e);
      // Pointer clicks must not leave focus on a persistent HUD button: Space
      // is the jump key and must reach the engine after mouse/touch use.
      if (e.detail > 0) el.blur();
    });
  };
  bindButton(els.btnStart, () => press('start'));
  bindButton(els.btnPause, () => press('pause'));
  bindButton(els.btnRestart, () => press('restart'));
  bindButton(els.btnSound, () => toggleSound());

  bindHold(els.touchLeft, 'left');
  bindHold(els.touchRight, 'right');
  bindHold(els.touchJump, 'jump');
}

// ── real-time loop (disabled under ?test=1) ────────────────────────────────
function startLoop() {
  let last = performance.now();
  let acc = 0;
  const stepMs = 1000 / config.tickHz;
  const frame = (now) => {
    const dt = Math.min(120, Math.max(0, now - last));
    last = now;
    acc += dt;
    let stepped = 0;
    while (acc >= stepMs && stepped < 4) {
      acc -= stepMs;
      if (!engine.tickOnce()) { acc = 0; break; }
      stepped += 1;
    }
    if (stepped > 0) sync();
    rafId = requestAnimationFrame(frame);
  };
  rafId = requestAnimationFrame(frame);
}

// ── boot ───────────────────────────────────────────────────────────────────
async function boot() {
  const [c, l, t] = await Promise.all([
    fetch('data/config.json').then((r) => r.json()),
    fetch('data/levels.json').then((r) => r.json()),
    fetch('design/tokens.json').then((r) => r.json()),
  ]);
  config = c;
  levelsData = l;
  tokens = t;
  applyRuleNotes();
  applyTokens(tokens);
  applyMotionPreference();

  const stored = Number(storageGet(config.storage.bestKey));
  storedBest = Number.isFinite(stored) && stored > 0 ? Math.floor(stored) : 0;
  soundOn = storageGet(config.storage.soundKey) !== '0';

  engine = new EavesEngine(config, levelsData);
  engine.best = storedBest;

  els.app = $('app');
  els.hud = $('hud');
  els.hudScore = $('hud-score');
  els.hudBest = $('hud-best');
  els.hudLevel = $('hud-level');
  els.hudTime = $('hud-time');
  els.hudLetters = $('hud-letters');
  els.hudHearts = $('hud-hearts');
  els.progressMeter = $('progress-meter');
  els.progressFill = els.progressMeter.querySelector('.progress-fill');
  els.stage = $('stage');
  els.stageTitle = $('stage-title');
  els.board = $('board');
  els.levelList = $('level-list');
  els.letterTracker = $('letter-tracker');
  els.overlay = $('overlay');
  els.overlayKicker = $('overlay-kicker');
  els.overlayTitle = $('overlay-title');
  els.overlayDetail = $('overlay-detail');
  els.btnStart = $('btn-start');
  els.btnPause = $('btn-pause');
  els.btnRestart = $('btn-restart');
  els.btnSound = $('btn-sound');
  els.toast = $('toast');
  els.touchLeft = $('touch-left');
  els.touchRight = $('touch-right');
  els.touchJump = $('touch-jump');

  ctx = els.board.getContext('2d');
  buildLevelChrome(engine.snapshot());
  bindEvents();
  sync();

  window.__EAVES__ = {
    version: '1.0',
    snapshot: () => clone(lastSnap),
    stepTicks,
    press,
    release,
    startGame,
    restart,
    loadScenario,
    setPaused,
  };
  window.__EAVES_READY__ = true;
  if (!TEST_MODE) startLoop();
}

boot().catch((err) => {
  // Load failure: surface a readable state instead of a blank board.
  console.error(err);
  const d = $('overlay-detail');
  if (d) d.textContent = 'LOAD ERROR · 请通过本地 HTTP 服务打开（python -m http.server）';
});

export { engine, sync, rafId };
