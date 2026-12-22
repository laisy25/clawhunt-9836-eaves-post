/* EAVES POST — deterministic platformer rules engine (pure, no DOM).
 * ClawHunt #9836 reference solution. MIT licensed.
 *
 * Every rule lives here; render.js/main.js only draw and wire input. The
 * engine is a pure state machine: fixed 60 Hz ticks, 2 physics substeps,
 * no randomness, no wall-clock time. `snapshot()` is the single source of
 * truth for the HUD, the canvas and the verifier.
 */

const EPS = 1e-6;

function clamp(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

function overlap(ax, ay, aw, ah, bx, by, bw, bh) {
  return ax < bx + bw - EPS && ax + aw > bx + EPS && ay < by + bh - EPS && ay + ah > by + EPS;
}

function triWave(ticks, period) {
  const u = ((ticks % period) + period) % period / period;
  return u < 0.5 ? u * 2 : 2 - u * 2;
}

export class EavesEngine {
  constructor(config, levels) {
    this.config = config;
    this.levels = levels.levels;
    this.board = levels.board;
    this.P = config.physics;
    this.R = config.rules;
    this.best = 0;
    this.resetAll();
    this.phase = 'idle';
    this.loadLevel(0);
    this.events = [];
    this.lastEvent = null;
    this.pushEvent({ type: 'idle', level: this.level.id });
  }

  // ───────────────────────────── setup helpers ─────────────────────────────
  resetAll() {
    this.tick = 0;
    this.timeTicks = 0;
    this.totalTimeTicks = 0;
    this.score = 0;
    this.hearts = this.R.startingHearts;
    this.phase = 'idle';
    this.pausedFrom = null;
    this.phaseTimer = 0;
    this.events = [];
    this.lastEvent = null;
    this.lastClear = null;
    this.events = [];
    this.toast = { text: '', ticks: 0 };
    this.input = { left: false, right: false, jump: false };
    this.jumpBufferFresh = false;
    this.player = {
      x: 0, y: 0, vx: 0, vy: 0, onGround: false, ground: null,
      coyoteTicks: 0, jumpBufferTicks: 0, invulnTicks: 0, jumpCutActive: false,
    };
    this.crumble = {};
    this.loadedLevel = -1;
  }

  loadLevel(index) {
    const i = clamp(index | 0, 0, this.levels.length - 1);
    this.levelIndex = i;
    this.level = this.levels[i];
    this.loadedLevel = i;
    this.timeTicks = 0;
    this.phaseTimer = 0;
    this.letters = [];
    this.checkpoints = [];
    this.crumble = {};
    for (const c of this.level.crumbles) {
      this.crumble[c.id] = { state: 'intact', timer: 0, respawnTimer: 0 };
    }
    this.toast = { text: '', ticks: 0 };
    this.input = { left: false, right: false, jump: false };
    this.jumpBufferFresh = false;
    const pl = this.player;
    pl.x = this.level.spawn.x;
    pl.y = this.level.spawn.y;
    pl.vx = 0;
    pl.vy = 0;
    pl.onGround = false;
    pl.ground = null;
    pl.coyoteTicks = 0;
    pl.jumpBufferTicks = 0;
    pl.invulnTicks = 0;
    pl.jumpCutActive = false;
    this.settleGround();
  }

  /** If the player is already resting exactly on a collider, report it as grounded.
   *  Used after spawn / loadScenario so a jump pressed on tick 1 is honoured. */
  settleGround() {
    const pl = this.player;
    const bottom = pl.y + this.P.playerH;
    const supported = [
      ...this.level.platforms.map((p) => ({ ...p, kind: 'solid' })),
      ...this.level.moving.map((m) => ({ ...this.movingBox(m, this.timeTicks), kind: 'solid' })),
      ...this.level.crumbles.map((c) => ({ ...c, kind: 'solid' })),
      ...this.level.oneWays.map((o) => ({ ...o, kind: 'oneway' })),
    ];
    for (const s of supported) {
      const xHit = pl.x < s.x + s.w - EPS && pl.x + this.P.playerW > s.x + EPS;
      if (xHit && Math.abs(bottom - s.y) <= 0.01) {
        pl.onGround = true;
        pl.ground = s.id;
        pl.coyoteTicks = this.P.coyoteTicks;
        return;
      }
    }
    pl.onGround = false;
    pl.ground = null;
  }

  // ───────────────────────────── dynamic geometry ─────────────────────────────
  movingBox(m, ticks) {
    const t = triWave(ticks, m.periodTicks);
    return { id: m.id, x: m.x + m.dx * t, y: m.y + m.dy * t, w: m.w, h: m.h };
  }

  crowBox(c, ticks) {
    // ping-pong A <-> B; speed is in px/s (converted to px/tick), phase fixed at A on tick 0
    const dx = c.bx - c.ax;
    const dy = c.by - c.ay;
    const dist = Math.hypot(dx, dy) || 1;
    const leg = dist / (c.speed / this.config.tickHz);
    const u = ((ticks % (leg * 2)) + leg * 2) % (leg * 2);
    const k = u <= leg ? u / leg : 2 - u / leg;
    return { id: c.id, x: c.ax + dx * k, y: c.ay + dy * k, w: c.w, h: c.h };
  }

  solids() {
    const out = [];
    for (const p of this.level.platforms) out.push({ id: p.id, x: p.x, y: p.y, w: p.w, h: p.h, kind: 'platform' });
    for (const m of this.level.moving) {
      const b = this.movingBox(m, this.timeTicks);
      out.push({ ...b, kind: 'moving' });
    }
    for (const c of this.level.crumbles) {
      if (this.crumble[c.id].state !== 'broken') out.push({ id: c.id, x: c.x, y: c.y, w: c.w, h: c.h, kind: 'crumble' });
    }
    return out;
  }

  oneWayBoxes() {
    // Springs are trigger pads, not colliders: the player lands on the ground
    // underneath and the pad bounce is applied in tickOnce.
    const out = [];
    for (const o of this.level.oneWays) out.push({ id: o.id, x: o.x, y: o.y, w: o.w, h: o.h, kind: 'oneway' });
    return out;
  }

  lastCheckpoint() {
    const active = new Set(this.checkpoints);
    let found = null;
    for (const cp of this.level.checkpoints) if (active.has(cp.id)) found = cp;
    return found;
  }

  respawnPoint() {
    const cp = this.lastCheckpoint();
    if (cp) return { x: cp.x, y: cp.y, checkpoint: cp.id };
    return { x: this.level.spawn.x, y: this.level.spawn.y, checkpoint: null };
  }

  pushEvent(ev) {
    const e = { tick: this.tick, ...ev };
    this.events.push(e);
    if (this.events.length > 4000) this.events.splice(0, this.events.length - 4000);
    this.lastEvent = e.type;
    return e;
  }

  // ───────────────────────────── lifecycle ─────────────────────────────
  startGame() {
    this.resetAll();
    this.phase = 'playing';
    this.loadLevel(0);
    this.pushEvent({ type: 'start' });
    return this.snapshot();
  }

  restart() {
    this.resetAll();
    this.phase = 'playing';
    this.loadLevel(0);
    this.pushEvent({ type: 'restart' });
    return this.snapshot();
  }

  setPaused(on) {
    if (on && this.phase === 'playing') {
      this.phase = 'paused';
      this.pausedFrom = 'playing';
      this.clearInputs();
      this.pushEvent({ type: 'pause', from: 'playing' });
      return true;
    }
    if (!on && this.phase === 'paused') {
      this.phase = 'playing';
      this.pausedFrom = null;
      this.pushEvent({ type: 'resume', phase: 'playing' });
      return true;
    }
    return false;
  }

  clearInputs() {
    this.input.left = false;
    this.input.right = false;
    this.input.jump = false;
    this.player.jumpBufferTicks = 0;
    this.jumpBufferFresh = false;
  }

  /** Start a jump (shared by the on-ground check and the landing buffer). */
  doJump() {
    const pl = this.player;
    const P = this.P;
    pl.vy = -P.jumpVel;
    pl.onGround = false;
    pl.ground = null;
    pl.coyoteTicks = 0;
    pl.jumpBufferTicks = 0;
    pl.jumpCutActive = true;
    this.jumpBufferFresh = false;
    this.pushEvent({ type: 'jump', x: pl.x, y: pl.y, vy: -P.jumpVel });
  }

  skipIntermission() {
    if (this.phase !== 'levelclear') return false;
    this.phaseTimer = 0;
    this.advanceLevel();
    return true;
  }

  advanceLevel() {
    if (this.levelIndex + 1 < this.levels.length) {
      this.loadLevel(this.levelIndex + 1);
      this.phase = 'playing';
      this.pushEvent({ type: 'level_start', level: this.level.id, index: this.levelIndex });
    } else {
      this.phase = 'victory';
      this.pausedFrom = null;
      this.phaseTimer = 0;
      this.toast = { text: '', ticks: 0 };
      this.clearInputs();
      this.pushEvent({ type: 'victory', score: this.score, best: this.best, timeTicks: this.totalTimeTicks });
    }
  }

  // ───────────────────────────── input contract ─────────────────────────────
  press(action) {
    const a = String(action || '').toLowerCase();
    const playing = this.phase === 'playing';
    if (a === 'left' || a === 'right') {
      if (!playing) return false;
      this.input[a] = true;
      return true;
    }
    if (a === 'jump') {
      if (this.phase === 'idle' || this.phase === 'gameover' || this.phase === 'victory') {
        this.startGame();
        return true;
      }
      if (this.phase === 'paused') return this.setPaused(false);
      if (this.phase === 'levelclear') return this.skipIntermission();
      // playing
      if (!this.input.jump) {
        this.input.jump = true;
        this.player.jumpBufferTicks = this.P.jumpBufferTicks;
        this.jumpBufferFresh = true;
      }
      return true;
    }
    if (a === 'start') {
      if (this.phase === 'idle' || this.phase === 'gameover' || this.phase === 'victory') {
        this.startGame();
        return true;
      }
      if (this.phase === 'paused') return this.setPaused(false);
      if (this.phase === 'levelclear') return this.skipIntermission();
      return false;
    }
    if (a === 'pause') {
      if (this.phase === 'playing') return this.setPaused(true);
      if (this.phase === 'paused') return this.setPaused(false);
      return false;
    }
    if (a === 'restart') {
      this.restart();
      return true;
    }
    return false;
  }

  release(action) {
    const a = String(action || '').toLowerCase();
    if (a === 'left' || a === 'right' || a === 'jump') {
      const was = this.input[a];
      this.input[a] = false;
      return was;
    }
    return false;
  }

  // ───────────────────────────── scenario loading ─────────────────────────────
  loadScenario(sc = {}) {
    const s = sc || {};
    let idx = this.levelIndex;
    if (typeof s.level === 'number') idx = s.level | 0;
    else if (typeof s.level === 'string') {
      const found = this.levels.findIndex((l) => l.id === s.level);
      if (found >= 0) idx = found;
    }
    this.resetAll();
    this.loadLevel(idx);
    this.phase = s.phase === 'paused' ? 'paused' : 'playing';
    this.pausedFrom = this.phase === 'paused' ? 'playing' : null;
    this.tick = Number.isFinite(s.tick) ? Math.max(0, s.tick | 0) : 0;
    this.timeTicks = Number.isFinite(s.timeTicks) ? Math.max(0, s.timeTicks | 0) : 0;
    this.totalTimeTicks = Number.isFinite(s.totalTimeTicks) ? Math.max(0, s.totalTimeTicks | 0) : this.timeTicks;
    this.score = Math.max(0, Number(s.score) || 0);
    this.hearts = Number.isFinite(s.hearts) ? clamp(s.hearts | 0, 0, this.R.startingHearts) : this.R.startingHearts;
    const letterIds = new Set(this.level.letters.map((l) => l.id));
    this.letters = (Array.isArray(s.letters) ? s.letters : []).filter((id, i, arr) => letterIds.has(id) && arr.indexOf(id) === i);
    this.letters.sort((a, b) => this.level.letters.findIndex((l) => l.id === a) - this.level.letters.findIndex((l) => l.id === b));
    const cpIds = new Set(this.level.checkpoints.map((c) => c.id));
    this.checkpoints = (Array.isArray(s.checkpoints) ? s.checkpoints : []).filter((id, i, arr) => cpIds.has(id) && arr.indexOf(id) === i);
    this.checkpoints.sort((a, b) => this.level.checkpoints.findIndex((c) => c.id === a) - this.level.checkpoints.findIndex((c) => c.id === b));
    const p = s.player || {};
    const pl = this.player;
    pl.x = Number.isFinite(p.x) ? p.x : this.level.spawn.x;
    pl.y = Number.isFinite(p.y) ? p.y : this.level.spawn.y;
    pl.vx = Number.isFinite(p.vx) ? p.vx : 0;
    pl.vy = Number.isFinite(p.vy) ? p.vy : 0;
    pl.onGround = false;
    pl.ground = null;
    pl.coyoteTicks = 0;
    pl.jumpBufferTicks = 0;
    pl.jumpCutActive = false;
    this.jumpBufferFresh = false;
    pl.invulnTicks = Number.isFinite(s.invulnTicks) ? Math.max(0, s.invulnTicks | 0) : 0;
    if (this.phase === 'playing') this.settleGround();
    if (this.score > this.best) this.best = this.score;
    this.events = [];
    this.lastEvent = null;
    this.pushEvent({ type: 'scenario', level: this.level.id });
    return this.snapshot();
  }

  // ───────────────────────────── tick ─────────────────────────────
  tickOnce() {
    if (this.phase !== 'playing' && this.phase !== 'levelclear') return 0;
    this.tick += 1;

    if (this.phase === 'levelclear') {
      this.decayToast();
      this.phaseTimer = Math.max(0, this.phaseTimer - 1);
      if (this.phaseTimer === 0) this.advanceLevel();
      return 1;
    }

    // ── playing ──
    const P = this.P;
    const pl = this.player;
    const level = this.level;
    const dt = 1 / this.config.tickHz;
    this.timeTicks += 1;
    this.totalTimeTicks += 1;
    this.decayToast();

    // 1) carry: standing on a moving platform
    const moving = {};
    for (const m of level.moving) moving[m.id] = m;
    if (pl.ground && moving[pl.ground]) {
      const cur = this.movingBox(moving[pl.ground], this.timeTicks);
      const prev = this.movingBox(moving[pl.ground], this.timeTicks - 1);
      pl.x += cur.x - prev.x;
      pl.y += cur.y - prev.y;
    }

    // 2) jump (buffered + coyote)
    if (pl.jumpBufferTicks > 0 && (pl.onGround || pl.coyoteTicks > 0)) {
      this.doJump();
    }

    // 3) horizontal acceleration
    const dir = (this.input.right ? 1 : 0) - (this.input.left ? 1 : 0);
    const accel = pl.onGround
      ? (dir !== 0 ? P.runAccel : P.friction)
      : (dir !== 0 ? P.airAccel : P.airFriction);
    if (dir !== 0) {
      const target = dir * P.maxRun;
      if (pl.vx < target) pl.vx = Math.min(target, pl.vx + accel * dt);
      else if (pl.vx > target) pl.vx = Math.max(target, pl.vx - accel * dt);
    } else if (pl.vx > 0) {
      pl.vx = Math.max(0, pl.vx - accel * dt);
    } else if (pl.vx < 0) {
      pl.vx = Math.min(0, pl.vx + accel * dt);
    }

    // 4) gravity + variable jump cut
    if (pl.jumpCutActive && !this.input.jump && pl.vy < -P.jumpCutVel) {
      pl.vy = -P.jumpCutVel;
    }
    pl.vy += P.gravity * dt;
    if (pl.vy > P.maxFall) pl.vy = P.maxFall;
    if (pl.vy >= 0) pl.jumpCutActive = false;

    // 5) integrate with collision
    const groundedAtStart = pl.onGround;
    pl.onGround = false;
    pl.ground = null;
    const sub = Math.max(1, P.substeps | 0);
    for (let s = 0; s < sub; s += 1) this.stepSub(dt / sub);

    // 5b) jump buffer: pressed within the last 5 ticks before touching down
    //     → hop on the very tick the player lands.
    if (pl.jumpBufferTicks > 0 && pl.onGround) this.doJump();

    // 6) timers (coyote: full budget on the tick the player walks off; then 1/tick)
    if (pl.onGround || groundedAtStart) pl.coyoteTicks = P.coyoteTicks;
    else if (pl.coyoteTicks > 0) pl.coyoteTicks -= 1;
    if (pl.jumpBufferTicks > 0 && !this.jumpBufferFresh) pl.jumpBufferTicks -= 1;
    this.jumpBufferFresh = false;

    // 7) springs: standing on a pad bounces
    if (pl.onGround) {
      for (const sp of level.springs) {
        if (overlap(pl.x, pl.y, P.playerW, P.playerH, sp.x, sp.y, sp.w, sp.h)) {
          pl.vy = -P.springVel;
          pl.onGround = false;
          pl.ground = null;
          pl.coyoteTicks = 0;
          pl.jumpBufferTicks = 0;
          pl.jumpCutActive = false;
          this.pushEvent({ type: 'spring', id: sp.id, x: sp.x, y: sp.y, vy: -P.springVel });
          break;
        }
      }
    }

    // 8) crumbling tiles
    for (const c of level.crumbles) {
      const st = this.crumble[c.id];
      if (st.state === 'broken') {
        st.respawnTimer -= 1;
        if (st.respawnTimer <= 0) {
          st.state = 'intact';
          st.timer = 0;
          st.respawnTimer = 0;
          this.pushEvent({ type: 'crumble_restore', id: c.id });
        }
      } else if (pl.onGround && pl.ground === c.id) {
        st.timer += 1;
        st.state = 'cracking';
        if (st.timer >= this.R.crumble.breakTicks) {
          st.state = 'broken';
          st.timer = 0;
          st.respawnTimer = this.R.crumble.respawnTicks;
          this.pushEvent({ type: 'crumble', id: c.id });
          if (pl.ground === c.id) {
            pl.onGround = false;
            pl.ground = null;
            pl.coyoteTicks = 0;
          }
        }
      } else if (st.timer > 0 || st.state === 'cracking') {
        st.state = 'intact';
        st.timer = 0;
      }
    }

    // 9) letters
    for (const l of level.letters) {
      if (this.letters.includes(l.id)) continue;
      if (overlap(pl.x, pl.y, P.playerW, P.playerH, l.x - 8, l.y - 7, 16, 14)) {
        this.letters.push(l.id);
        this.letters.sort((a, b) => level.letters.findIndex((q) => q.id === a) - level.letters.findIndex((q) => q.id === b));
        this.score += this.R.letterScore;
        if (this.score > this.best) this.best = this.score;
        this.toast = { text: `LETTER ${this.letters.length}/${level.letters.length}`, ticks: this.R.toastTicks };
        this.pushEvent({
          type: 'letter', id: l.id, count: this.letters.length, total: level.letters.length,
          score: this.score, best: this.best,
        });
      }
    }

    // 10) checkpoints
    for (const cp of level.checkpoints) {
      if (this.checkpoints.includes(cp.id)) continue;
      if (overlap(pl.x, pl.y, P.playerW, P.playerH, cp.x - 10, cp.y - 8, 34, 30)) {
        this.checkpoints.push(cp.id);
        this.checkpoints.sort((a, b) => level.checkpoints.findIndex((q) => q.id === a) - level.checkpoints.findIndex((q) => q.id === b));
        this.toast = { text: 'CHECKPOINT SET', ticks: this.R.toastTicks };
        this.pushEvent({ type: 'checkpoint', id: cp.id, checkpoints: [...this.checkpoints] });
      }
    }

    // 11) goal
    const g = level.goal;
    if (overlap(pl.x, pl.y, P.playerW, P.playerH, g.x, g.y, g.w, g.h)) {
      this.clearLevel();
      return 1;
    }

    // 12) crows
    if (pl.invulnTicks <= 0) {
      for (const c of level.crows) {
        const b = this.crowBox(c, this.timeTicks);
        if (overlap(pl.x, pl.y, P.playerW, P.playerH, b.x, b.y, b.w, b.h)) {
          this.hurt('crow');
          return 1;
        }
      }
    }

    // 13) fall out of the roof
    if (pl.y > P.deathY) {
      this.hurt('fall');
      return 1;
    }

    // 14) invulnerability budget (set to invulnTicks on respawn; immune while > 0)
    if (pl.invulnTicks > 0) pl.invulnTicks -= 1;

    return 1;
  }

  decayToast() {
    if (this.toast.ticks > 0) {
      this.toast.ticks -= 1;
      if (this.toast.ticks === 0) this.toast.text = '';
    }
  }

  stepSub(dt) {
    const P = this.P;
    const pl = this.player;
    pl.onGround = false;
    pl.ground = null;
    const solids = this.solids();
    const oneways = this.oneWayBoxes();

    // ── X axis ──
    pl.x += pl.vx * dt;
    for (const s of solids) {
      if (overlap(pl.x, pl.y, P.playerW, P.playerH, s.x, s.y, s.w, s.h)) {
        if (pl.vx > 0) pl.x = s.x - P.playerW;
        else if (pl.vx < 0) pl.x = s.x + s.w;
        pl.vx = 0;
      }
    }
    const minX = 0;
    const maxX = this.board.w - P.playerW;
    if (pl.x < minX) { pl.x = minX; if (pl.vx < 0) pl.vx = 0; }
    if (pl.x > maxX) { pl.x = maxX; if (pl.vx > 0) pl.vx = 0; }

    // ── Y axis ──
    const prevBottom = pl.y + P.playerH;
    pl.y += pl.vy * dt;
    const newBottom = pl.y + P.playerH;
    let landed = false;

    for (const s of solids) {
      if (!overlap(pl.x, pl.y, P.playerW, P.playerH, s.x, s.y, s.w, s.h)) continue;
      if (pl.vy >= 0 && prevBottom <= s.y + 0.01) {
        pl.y = s.y - P.playerH;
        pl.vy = 0;
        pl.onGround = true;
        pl.ground = s.id;
        landed = true;
      } else if (pl.vy < 0) {
        pl.y = s.y + s.h;
        pl.vy = 0;
      } else if (!landed) {
        // pushed into a solid sideways/while carried: snap on top
        pl.y = s.y - P.playerH;
        pl.vy = 0;
        pl.onGround = true;
        pl.ground = s.id;
        landed = true;
      }
    }

    if (!landed && pl.vy >= 0) {
      for (const s of oneways) {
        const wasAbove = prevBottom <= s.y + 0.01;
        const nowBelow = newBottom >= s.y - 0.01;
        if (wasAbove && nowBelow && overlap(pl.x, pl.y, P.playerW, P.playerH, s.x, s.y, s.w, s.h)) {
          pl.y = s.y - P.playerH;
          pl.vy = 0;
          if (s.kind === 'oneway') {
            pl.onGround = true;
            pl.ground = s.id;
          }
          landed = true;
          break;
        }
      }
    }

    // resting-contact probe: a body whose feet sit exactly on a surface is
    // grounded even in substeps where no penetration occurs (e.g. the tick
    // right after landing, or while walking off an edge).
    if (!pl.onGround && pl.vy >= 0) {
      const bottom = pl.y + P.playerH;
      const xHit = (s) => pl.x < s.x + s.w - EPS && pl.x + P.playerW > s.x + EPS;
      for (const s of solids) {
        if (xHit(s) && Math.abs(bottom - s.y) <= 0.01) {
          pl.onGround = true;
          pl.ground = s.id;
          pl.vy = 0;
          break;
        }
      }
      if (!pl.onGround) {
        for (const s of oneways) {
          if (xHit(s) && Math.abs(bottom - s.y) <= 0.01) {
            pl.onGround = true;
            pl.ground = s.id;
            pl.vy = 0;
            break;
          }
        }
      }
    }
  }

  hurt(reason) {
    const P = this.P;
    const pl = this.player;
    this.hearts = Math.max(0, this.hearts - 1);
    this.pushEvent({ type: 'hurt', reason, hearts: this.hearts, x: pl.x, y: pl.y });
    if (this.hearts <= 0) {
      this.phase = 'gameover';
      this.pausedFrom = null;
      this.toast = { text: '', ticks: 0 };
      this.clearInputs();
      pl.vx = 0;
      pl.vy = 0;
      this.pushEvent({ type: 'game_over', reason, score: this.score, best: this.best });
      return 'gameover';
    }
    const pos = this.respawnPoint();
    pl.x = pos.x;
    pl.y = pos.y;
    pl.vx = 0;
    pl.vy = 0;
    pl.onGround = false;
    pl.ground = null;
    pl.coyoteTicks = 0;
    pl.jumpBufferTicks = 0;
    pl.jumpCutActive = false;
    pl.invulnTicks = this.R.invulnTicks;
    this.clearInputs();
    for (const c of this.level.crumbles) {
      this.crumble[c.id] = { state: 'intact', timer: 0, respawnTimer: 0 };
    }
    this.settleGround();
    this.toast = {
      text: reason === 'fall' ? 'FELL · -1 HEART' : 'CROW! · -1 HEART',
      ticks: this.R.toastTicks,
    };
    this.pushEvent({ type: 'respawn', reason, x: pos.x, y: pos.y, checkpoint: pos.checkpoint });
    return 'respawn';
  }

  clearLevel() {
    const R = this.R;
    const pl = this.player;
    const level = this.level;
    const allLetters = this.letters.length === level.letters.length;
    const perfectBonus = allLetters ? R.perfectBonus : 0;
    const bonus = R.clearBonus + perfectBonus;
    if (this.score > this.best) this.best = this.score;
    this.score += bonus;
    if (this.score > this.best) this.best = this.score;
    this.phase = 'levelclear';
    this.pausedFrom = null;
    this.phaseTimer = R.intermissionTicks;
    this.clearInputs();
    pl.vx = 0;
    pl.vy = 0;
    this.lastClear = {
      level: level.id, name: level.name, letters: this.letters.length,
      totalLetters: level.letters.length, allLetters,
      timeTicks: this.timeTicks, bonus,
    };
    this.toast = { text: allLetters ? 'PERFECT DELIVERY' : 'ROOF CLEARED', ticks: R.toastTicks };
    this.pushEvent({
      type: 'clear', level: level.id, letters: this.letters.length, totalLetters: level.letters.length,
      allLetters, timeTicks: this.timeTicks, clearBonus: R.clearBonus, perfectBonus,
      bonus, score: this.score, best: this.best,
    });
  }

  progress() {
    if (this.phase === 'levelclear' || this.phase === 'victory') return 100;
    const spawn = this.level.spawn;
    const goal = this.level.goal;
    const span = Math.max(1, goal.x - spawn.x);
    return Math.round(clamp((this.player.x - spawn.x) / span, 0, 1) * 100);
  }

  stepTicks(n) {
    let done = 0;
    const want = Math.max(0, Math.min(10000, Number(n) || 0));
    while (done < want) {
      const r = this.tickOnce();
      if (!r) break;
      done += 1;
    }
    return done;
  }

  // ───────────────────────────── snapshot ─────────────────────────────
  snapshot() {
    const pl = this.player;
    const level = this.level;
    const crows = level.crows.map((c) => this.crowBox(c, this.timeTicks));
    return {
      version: '1.0',
      tick: this.tick,
      timeTicks: this.timeTicks,
      totalTimeTicks: this.totalTimeTicks,
      phase: this.phase,
      pausedFrom: this.pausedFrom,
      levelIndex: this.levelIndex,
      levelCount: this.levels.length,
      levelId: level.id,
      levelName: level.name,
      score: this.score,
      best: this.best,
      hearts: this.hearts,
      maxHearts: this.R.startingHearts,
      letters: [...this.letters],
      totalLetters: level.letters.length,
      checkpoints: [...this.checkpoints],
      checkpoint: this.lastCheckpoint() ? this.lastCheckpoint().id : null,
      player: {
        x: pl.x, y: pl.y, vx: pl.vx, vy: pl.vy,
        onGround: pl.onGround, ground: pl.ground,
        coyoteTicks: pl.coyoteTicks, jumpBufferTicks: pl.jumpBufferTicks,
        invulnTicks: pl.invulnTicks,
      },
      input: { left: this.input.left, right: this.input.right, jump: this.input.jump },
      goal: { x: level.goal.x, y: level.goal.y, w: level.goal.w, h: level.goal.h },
      progress: this.progress(),
      phaseTimer: this.phaseTimer,
      crumbles: level.crumbles.map((c) => {
        const st = this.crumble[c.id];
        return { id: c.id, state: st.state, timer: st.timer, respawnTimer: st.respawnTimer };
      }),
      crows,
      toast: { text: this.toast.text, ticks: this.toast.ticks },
      lastClear: this.lastClear ? { ...this.lastClear } : null,
      lastEvent: this.lastEvent,
      events: this.events.map((e) => ({ ...e })),
    };
  }
}

export default EavesEngine;
