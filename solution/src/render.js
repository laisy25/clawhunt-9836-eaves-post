/* EAVES POST — canvas renderer. Pure function of the snapshot + tokens.
 * Logical resolution 480x270, backing store 960x540 (2x). No randomness:
 * every animated detail is derived from snapshot.tick / snapshot.timeTicks.
 * MIT licensed.
 */

const W = 480;
const H = 270;

function rr(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

function circle(ctx, x, y, r) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
}

function rgba(hex, alpha) {
  const h = String(hex).replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return `rgba(${r},${g},${b},${alpha})`;
}

// ── backdrop ────────────────────────────────────────────────────────────────
const STARS = Array.from({ length: 34 }, (_, i) => ({
  x: ((i * 97 + 23) % 470) + 5,
  y: ((i * 41 + 11) % 100) + 8,
  r: 0.6 + (i % 3) * 0.35,
  phase: i * 1.7,
}));

const SKYLINE = Array.from({ length: 12 }, (_, i) => ({
  x: i * 42 - 8,
  w: 34 + ((i * 13) % 18),
  h: 26 + ((i * 29) % 40),
}));

function drawSky(ctx, snap, C) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, C.night);
  g.addColorStop(0.46, '#3B2552');
  g.addColorStop(0.62, '#8A3F4E');
  g.addColorStop(0.71, '#C96A4C');
  g.addColorStop(0.78, '#4A2648');
  g.addColorStop(1, C.ink);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  // stars
  for (const s of STARS) {
    const a = 0.22 + 0.4 * (0.5 + 0.5 * Math.sin(snap.tick * 0.06 + s.phase));
    ctx.fillStyle = rgba(C.paper, a);
    circle(ctx, s.x, s.y, s.r);
    ctx.fill();
  }

  // moon
  const mg = ctx.createRadialGradient(414, 46, 4, 414, 46, 46);
  mg.addColorStop(0, rgba(C.paper, 0.42));
  mg.addColorStop(0.4, rgba(C.gold, 0.16));
  mg.addColorStop(1, rgba(C.gold, 0));
  ctx.fillStyle = mg;
  circle(ctx, 414, 46, 46);
  ctx.fill();
  ctx.fillStyle = C.paper;
  circle(ctx, 414, 46, 17);
  ctx.fill();
  ctx.fillStyle = rgba(C.amber, 0.4);
  circle(ctx, 408, 41, 3);
  ctx.fill();
  circle(ctx, 419, 52, 2.2);
  ctx.fill();
  circle(ctx, 420, 39, 1.6);
  ctx.fill();

  // clock tower for the last roof
  if (snap.levelIndex === 2) {
    ctx.fillStyle = '#221A3C';
    ctx.fillRect(36, 62, 52, 132);
    ctx.beginPath();
    ctx.moveTo(26, 64);
    ctx.lineTo(62, 34);
    ctx.lineTo(98, 64);
    ctx.closePath();
    ctx.fillStyle = '#35264D';
    ctx.fill();
    ctx.strokeStyle = rgba(C.coral, 0.65);
    ctx.lineWidth = 1.2;
    ctx.stroke();
    // clock face
    ctx.fillStyle = C.paper;
    circle(ctx, 62, 86, 13);
    ctx.fill();
    ctx.strokeStyle = C.gold;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 1.6;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(62, 86);
    ctx.lineTo(62, 78);
    ctx.moveTo(62, 86);
    ctx.lineTo(69, 89);
    ctx.stroke();
    ctx.fillStyle = C.amber;
    for (let k = 0; k < 12; k += 1) {
      const a = (k / 12) * Math.PI * 2;
      circle(ctx, 62 + Math.cos(a) * 10.5, 86 + Math.sin(a) * 10.5, 0.7);
      ctx.fill();
    }
  }

  // distant roofs / town
  for (let i = 0; i < SKYLINE.length; i += 1) {
    const b = SKYLINE[i];
    const top = 192 - b.h;
    ctx.fillStyle = '#1D1535';
    rr(ctx, b.x, top, b.w, b.h + 8, 3);
    ctx.fill();
    // roof edge
    ctx.fillStyle = rgba(C.coral, 0.35);
    ctx.fillRect(b.x + 2, top, b.w - 4, 1.5);
    // lit windows
    for (let wy = top + 8; wy < 184; wy += 10) {
      for (let wx = b.x + 6; wx < b.x + b.w - 6; wx += 9) {
        if ((i * 7 + Math.round(wx) * 3 + Math.round(wy) * 5) % 7 < 3) {
          ctx.fillStyle = rgba((i + Math.round(wy)) % 3 === 0 ? C.amber : C.gold, 0.62);
          ctx.fillRect(wx, wy, 3, 4.5);
        }
      }
    }
  }

  // lantern string on the second roof
  if (snap.levelIndex === 1) {
    ctx.strokeStyle = rgba(C.muted, 0.35);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, 32);
    ctx.quadraticCurveTo(240, 74, 480, 32);
    ctx.stroke();
    for (let k = 0; k < 9; k += 1) {
      const u = (k + 0.5) / 9;
      const x = 480 * u;
      const y = 32 + 4 * 42 * u * (1 - u) * 0.5 + 4;
      const sway = Math.sin(snap.tick * 0.05 + k) * 1.4;
      ctx.strokeStyle = rgba(C.muted, 0.4);
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x + sway, y + 5);
      ctx.stroke();
      const col = k % 2 === 0 ? C.gold : C.rose;
      const lg = ctx.createRadialGradient(x + sway, y + 8.5, 0.5, x + sway, y + 8.5, 11);
      lg.addColorStop(0, rgba(col, 0.5));
      lg.addColorStop(1, rgba(col, 0));
      ctx.fillStyle = lg;
      circle(ctx, x + sway, y + 8.5, 11);
      ctx.fill();
      ctx.fillStyle = col;
      circle(ctx, x + sway, y + 8.5, 3.6);
      ctx.fill();
    }
  }

  // rain on the later roofs
  if (snap.levelIndex >= 1) {
    ctx.strokeStyle = rgba(C.muted, 0.2);
    ctx.lineWidth = 1;
    for (let i = 0; i < 26; i += 1) {
      const x = ((i * 43 + snap.timeTicks * 2.6) % 520) - 20;
      const y = ((i * 61 + snap.timeTicks * 7.5) % 290) - 10;
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x - 2.4, y + 8);
      ctx.stroke();
    }
  }

  // foreground fade
  const fg = ctx.createLinearGradient(0, 176, 0, 230);
  fg.addColorStop(0, rgba(C.ink, 0));
  fg.addColorStop(1, rgba(C.ink, 0.86));
  ctx.fillStyle = fg;
  ctx.fillRect(0, 176, W, 94);
}

// ── entities ────────────────────────────────────────────────────────────────
function drawPlatform(ctx, p, C) {
  ctx.fillStyle = rgba('#0A0714', 0.38);
  rr(ctx, p.x + 4, p.y + p.h, p.w - 8, 3, 1.5);
  ctx.fill();
  ctx.fillStyle = C.panelAlt;
  rr(ctx, p.x, p.y, p.w, p.h, 4);
  ctx.fill();
  // brick mortar below the top band
  ctx.strokeStyle = rgba(C.line, 0.75);
  ctx.lineWidth = 1;
  ctx.beginPath();
  const firstX = p.x + 14;
  for (let x = firstX; x < p.x + p.w - 5; x += 16) {
    ctx.moveTo(x, p.y + 11);
    ctx.lineTo(x, p.y + p.h - 3);
  }
  for (let y = p.y + 19; y < p.y + p.h - 4; y += 12) {
    ctx.moveTo(p.x + 3, y);
    ctx.lineTo(p.x + p.w - 3, y);
  }
  ctx.stroke();
  // depth fade toward the bottom so tall roofs dissolve into the dark town
  ctx.save();
  rr(ctx, p.x, p.y, p.w, p.h, 4);
  ctx.clip();
  const shade = ctx.createLinearGradient(0, p.y + 8, 0, p.y + p.h);
  shade.addColorStop(0, rgba(C.ink, 0));
  shade.addColorStop(1, rgba(C.ink, 0.72));
  ctx.fillStyle = shade;
  ctx.fillRect(p.x, p.y + 8, p.w, p.h - 8);
  ctx.restore();
  // terracotta top band
  ctx.fillStyle = C.amber;
  rr(ctx, p.x, p.y, p.w, 6.5, 3);
  ctx.fill();
  ctx.fillStyle = rgba(C.amberBright, 0.95);
  rr(ctx, p.x + 2, p.y + 0.8, p.w - 4, 1.8, 1);
  ctx.fill();
  // end caps
  ctx.fillStyle = rgba(C.coral, 0.9);
  circle(ctx, p.x + 4, p.y + 3.2, 1.8);
  ctx.fill();
  circle(ctx, p.x + p.w - 4, p.y + 3.2, 1.8);
  ctx.fill();
}

function drawOneWay(ctx, o, C) {
  ctx.strokeStyle = rgba(C.lineBright, 0.75);
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.moveTo(o.x + 3, o.y + 6);
  ctx.lineTo(o.x + 3, o.y + 15);
  ctx.moveTo(o.x + o.w - 3, o.y + 6);
  ctx.lineTo(o.x + o.w - 3, o.y + 15);
  ctx.stroke();
  ctx.fillStyle = C.surface;
  rr(ctx, o.x, o.y + 2, o.w, o.h + 1, 2.5);
  ctx.fill();
  ctx.fillStyle = rgba(C.rose, 0.4);
  for (let x = o.x + 8; x < o.x + o.w - 4; x += 12) {
    ctx.fillRect(x, o.y + 5.6, 3.2, o.h - 1);
  }
  ctx.fillStyle = C.rose;
  rr(ctx, o.x, o.y, o.w, 5, 2.5);
  ctx.fill();
  ctx.fillStyle = rgba(C.paper, 0.85);
  rr(ctx, o.x + 2, o.y + 0.8, o.w - 4, 1.4, 0.7);
  ctx.fill();
}

function drawMoving(ctx, m, C) {
  ctx.strokeStyle = rgba(C.lineBright, 0.6);
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.moveTo(m.x + 6, 0);
  ctx.lineTo(m.x + 6, m.y);
  ctx.moveTo(m.x + m.w - 6, 0);
  ctx.lineTo(m.x + m.w - 6, m.y);
  ctx.stroke();
  ctx.fillStyle = rgba('#0A0714', 0.35);
  rr(ctx, m.x + 3, m.y + m.h, m.w - 6, 2.5, 1);
  ctx.fill();
  ctx.fillStyle = C.panelAlt;
  rr(ctx, m.x, m.y, m.w, m.h, 3);
  ctx.fill();
  ctx.fillStyle = C.teal;
  rr(ctx, m.x, m.y, m.w, 4.6, 2.3);
  ctx.fill();
  ctx.fillStyle = rgba(C.paper, 0.8);
  rr(ctx, m.x + 2, m.y + 0.8, m.w - 4, 1.2, 0.6);
  ctx.fill();
  ctx.fillStyle = C.gold;
  circle(ctx, m.x + 6, m.y + m.h - 2.4, 1.5);
  ctx.fill();
  circle(ctx, m.x + m.w - 6, m.y + m.h - 2.4, 1.5);
  ctx.fill();
}

function drawCrumble(ctx, c, st, C, breakTicks) {
  if (st && st.state === 'broken') {
    ctx.save();
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = rgba(C.line, 0.8);
    ctx.lineWidth = 1;
    rr(ctx, c.x + 0.5, c.y + 0.5, c.w - 1, c.h - 1, 3);
    ctx.stroke();
    ctx.fillStyle = rgba(C.surface, 0.22);
    ctx.fill();
    ctx.restore();
    return;
  }
  ctx.fillStyle = C.surface;
  rr(ctx, c.x, c.y, c.w, c.h, 3);
  ctx.fill();
  ctx.fillStyle = C.danger;
  rr(ctx, c.x, c.y, c.w, 5, 2.5);
  ctx.fill();
  ctx.fillStyle = rgba(C.paper, 0.7);
  rr(ctx, c.x + 2, c.y + 0.7, c.w - 4, 1.2, 0.6);
  ctx.fill();
  const heat = st ? Math.min(1, st.timer / Math.max(1, breakTicks)) : 0;
  ctx.strokeStyle = rgba(heat > 0 ? C.amberBright : C.danger, 0.9);
  ctx.lineWidth = 1 + heat * 0.9;
  ctx.beginPath();
  ctx.moveTo(c.x + c.w * 0.3, c.y + 2);
  ctx.lineTo(c.x + c.w * 0.4, c.y + 9);
  ctx.lineTo(c.x + c.w * 0.32, c.y + 15);
  ctx.lineTo(c.x + c.w * 0.43, c.y + c.h - 2);
  ctx.moveTo(c.x + c.w * 0.66, c.y + 5);
  ctx.lineTo(c.x + c.w * 0.58, c.y + 10);
  ctx.lineTo(c.x + c.w * 0.69, c.y + 15);
  ctx.stroke();
}

function drawSpring(ctx, s, C, tick) {
  const pulse = 0.5 + 0.5 * Math.sin(tick * 0.12);
  ctx.fillStyle = rgba(C.lime, 0.16 + 0.1 * pulse);
  rr(ctx, s.x - 3, s.y - 3, s.w + 6, s.h + 6, 6);
  ctx.fill();
  // coil
  ctx.strokeStyle = C.gold;
  ctx.lineWidth = 1.4;
  ctx.beginPath();
  const yTop = s.y + 5;
  const yBot = s.y + s.h;
  const n = 4;
  for (let i = 0; i <= n; i += 1) {
    const x = s.x + 4 + ((s.w - 8) * i) / n;
    const y = i % 2 === 0 ? yBot : yTop;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.stroke();
  // pad
  ctx.fillStyle = C.lime;
  rr(ctx, s.x, s.y, s.w, 5.2, 2.6);
  ctx.fill();
  ctx.fillStyle = rgba(C.paper, 0.9);
  rr(ctx, s.x + 2, s.y + 0.8, s.w - 4, 1.4, 0.7);
  ctx.fill();
  ctx.fillStyle = rgba(C.ink, 0.75);
  const cx = s.x + s.w / 2;
  ctx.beginPath();
  ctx.moveTo(cx, s.y + 1.6);
  ctx.lineTo(cx + 2.2, s.y + 3.8);
  ctx.lineTo(cx - 2.2, s.y + 3.8);
  ctx.closePath();
  ctx.fill();
}

function drawCheckpoint(ctx, cp, active, C, tick) {
  const px = cp.x + 7;
  const feet = cp.y + 18;
  ctx.fillStyle = rgba('#0A0714', 0.4);
  rr(ctx, px - 7, feet - 1.5, 14, 3, 1.5);
  ctx.fill();
  // post
  ctx.fillStyle = C.lineBright;
  rr(ctx, px - 1.4, cp.y + 9, 2.8, feet - cp.y - 8, 1.2);
  ctx.fill();
  ctx.fillStyle = C.panelAlt;
  rr(ctx, px - 4, feet - 4.5, 8, 4.5, 2);
  ctx.fill();
  if (active) {
    const glow = ctx.createRadialGradient(px, cp.y + 6, 1, px, cp.y + 6, 17);
    glow.addColorStop(0, rgba(C.gold, 0.5 + 0.12 * Math.sin(tick * 0.1)));
    glow.addColorStop(1, rgba(C.gold, 0));
    ctx.fillStyle = glow;
    circle(ctx, px, cp.y + 6, 17);
    ctx.fill();
    ctx.fillStyle = C.gold;
    circle(ctx, px, cp.y + 6, 5);
    ctx.fill();
    ctx.fillStyle = rgba(C.paper, 0.9);
    circle(ctx, px - 1.4, cp.y + 4.6, 1.6);
    ctx.fill();
    ctx.fillStyle = C.amberBright;
    rr(ctx, px - 3, cp.y + 0.4, 6, 2, 1);
    ctx.fill();
  } else {
    ctx.fillStyle = C.panelAlt;
    circle(ctx, px, cp.y + 6, 5);
    ctx.fill();
    ctx.strokeStyle = C.lineBright;
    ctx.lineWidth = 1.3;
    ctx.stroke();
    ctx.fillStyle = C.lineBright;
    rr(ctx, px - 3, cp.y + 0.4, 6, 2, 1);
    ctx.fill();
  }
}

function drawLetter(ctx, l, i, C, tick) {
  const bob = Math.sin(tick * 0.12 + i * 1.3) * 1.5;
  const x = l.x;
  const y = l.y + bob;
  const glow = ctx.createRadialGradient(x, y, 1, x, y, 16);
  glow.addColorStop(0, rgba(C.gold, 0.34 + 0.1 * Math.sin(tick * 0.1 + i)));
  glow.addColorStop(1, rgba(C.gold, 0));
  ctx.fillStyle = glow;
  circle(ctx, x, y, 16);
  ctx.fill();
  ctx.fillStyle = C.paper;
  rr(ctx, x - 7, y - 5, 14, 10, 1.6);
  ctx.fill();
  ctx.strokeStyle = C.amber;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(x - 7, y - 5);
  ctx.lineTo(x, y - 0.2);
  ctx.lineTo(x + 7, y - 5);
  ctx.stroke();
  ctx.fillStyle = C.gold;
  circle(ctx, x, y + 1.8, 2.3);
  ctx.fill();
  ctx.fillStyle = rgba(C.ink, 0.65);
  circle(ctx, x, y + 1.8, 0.8);
  ctx.fill();
}

function drawCrow(ctx, c, C, tick) {
  const flap = Math.sin(tick * 0.55 + c.x * 0.05) * 2.6;
  ctx.save();
  // shadow wing behind
  ctx.fillStyle = rgba(C.ink, 0.35);
  ctx.beginPath();
  ctx.moveTo(c.x + 7, c.y + 4);
  ctx.lineTo(c.x + 2, c.y + 0.5 - flap);
  ctx.lineTo(c.x + 11, c.y + 2.5);
  ctx.closePath();
  ctx.fill();
  // body
  ctx.fillStyle = C.violet;
  ctx.beginPath();
  ctx.ellipse(c.x + 7, c.y + 4.4, 6.6, 4.3, 0, 0, Math.PI * 2);
  ctx.fill();
  // head
  ctx.fillStyle = C.violet;
  circle(ctx, c.x + 12.2, c.y + 3.2, 3.2);
  ctx.fill();
  // near wing
  ctx.fillStyle = rgba(C.paper, 0.5);
  ctx.beginPath();
  ctx.moveTo(c.x + 7, c.y + 4.6);
  ctx.lineTo(c.x + 3.4, c.y + 1.4 + flap);
  ctx.lineTo(c.x + 9.4, c.y + 3.6);
  ctx.closePath();
  ctx.fill();
  // beak + eye
  ctx.fillStyle = C.gold;
  ctx.beginPath();
  ctx.moveTo(c.x + 14.6, c.y + 3);
  ctx.lineTo(c.x + 18.4, c.y + 4.2);
  ctx.lineTo(c.x + 14.6, c.y + 5.2);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = C.ink;
  circle(ctx, c.x + 12.8, c.y + 2.4, 0.9);
  ctx.fill();
  ctx.restore();
}

function drawPostbox(ctx, g, C, tick) {
  const glow = ctx.createRadialGradient(g.x + g.w / 2, g.y + g.h / 2, 2, g.x + g.w / 2, g.y + g.h / 2, 34);
  glow.addColorStop(0, rgba(C.coral, 0.3 + 0.08 * Math.sin(tick * 0.09)));
  glow.addColorStop(1, rgba(C.coral, 0));
  ctx.fillStyle = glow;
  circle(ctx, g.x + g.w / 2, g.y + g.h / 2, 34);
  ctx.fill();
  // base shadow
  ctx.fillStyle = rgba('#0A0714', 0.45);
  rr(ctx, g.x + 2, g.y + g.h - 2, g.w - 4, 4, 2);
  ctx.fill();
  // body
  ctx.fillStyle = C.coral;
  rr(ctx, g.x, g.y + 4, g.w, g.h - 4, 4);
  ctx.fill();
  // cap
  ctx.fillStyle = C.rose;
  rr(ctx, g.x - 1.5, g.y + 2, g.w + 3, 5.5, 2.6);
  ctx.fill();
  // slot
  ctx.fillStyle = '#3B1E2F';
  rr(ctx, g.x + 4, g.y + 9, g.w - 8, 3.6, 1.6);
  ctx.fill();
  ctx.strokeStyle = rgba(C.gold, 0.85);
  ctx.lineWidth = 1;
  ctx.stroke();
  // envelope peeking out
  ctx.fillStyle = C.paper;
  rr(ctx, g.x + 8, g.y + 5.8, 8, 5, 1);
  ctx.fill();
  ctx.strokeStyle = C.amber;
  ctx.lineWidth = 0.9;
  ctx.beginPath();
  ctx.moveTo(g.x + 8, g.y + 5.8);
  ctx.lineTo(g.x + 12, g.y + 8.4);
  ctx.lineTo(g.x + 16, g.y + 5.8);
  ctx.stroke();
  // belt + flag
  ctx.fillStyle = rgba(C.ink, 0.28);
  ctx.fillRect(g.x, g.y + g.h - 6, g.w, 2);
  ctx.strokeStyle = C.lineBright;
  ctx.lineWidth = 1.4;
  ctx.beginPath();
  ctx.moveTo(g.x + 3, g.y + 3);
  ctx.lineTo(g.x + 3, g.y - 9);
  ctx.stroke();
  ctx.fillStyle = C.rose;
  ctx.beginPath();
  ctx.moveTo(g.x + 3, g.y - 9);
  ctx.lineTo(g.x + 12, g.y - 6);
  ctx.lineTo(g.x + 3, g.y - 3);
  ctx.closePath();
  ctx.fill();
}

function drawPlayer(ctx, pl, C, tick) {
  const x = pl.x;
  const y = pl.y;
  const facing = pl.vx < -8 ? -1 : 1;
  const moving = Math.abs(pl.vx) > 12 && pl.onGround;
  const legSwing = moving ? Math.sin(pl.x * 0.42) * 2.2 : 0;

  if (pl.onGround) {
    ctx.fillStyle = rgba('#0A0714', 0.5);
    ctx.beginPath();
    ctx.ellipse(x + 7, y + 19.4, 7, 2.2, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.save();
  if (pl.invulnTicks > 0 && Math.floor(tick / 3) % 2 === 0) ctx.globalAlpha = 0.45;

  // scarf tail
  ctx.fillStyle = C.rose;
  ctx.beginPath();
  ctx.moveTo(x + 7 - facing * 2, y + 7.4);
  ctx.lineTo(x + 7 - facing * 10, y + 9 + Math.sin(tick * 0.3) * 1.2);
  ctx.lineTo(x + 7 - facing * 9, y + 11.4);
  ctx.lineTo(x + 7 - facing * 1, y + 9.6);
  ctx.closePath();
  ctx.fill();

  // legs
  ctx.fillStyle = '#2A1B3D';
  rr(ctx, x + 3, y + 15.4, 3.2, 3.2 + legSwing * 0.4, 1.4);
  ctx.fill();
  rr(ctx, x + 7.8, y + 15.4, 3.2, 3.2 - legSwing * 0.4, 1.4);
  ctx.fill();
  // boots
  ctx.fillStyle = C.amber;
  rr(ctx, x + 2.4, y + 17 + Math.max(0, legSwing * 0.25), 4.2, 2, 1);
  ctx.fill();
  rr(ctx, x + 7.6, y + 17 + Math.max(0, -legSwing * 0.25), 4.2, 2, 1);
  ctx.fill();

  // raincoat body
  ctx.fillStyle = C.teal;
  rr(ctx, x + 1, y + 5.8, 12, 11.2, 4.4);
  ctx.fill();
  ctx.fillStyle = rgba(C.paper, 0.35);
  rr(ctx, x + 2.4, y + 7, 2, 7.4, 1);
  ctx.fill();
  // coat buttons
  ctx.fillStyle = C.ink;
  circle(ctx, x + 4.6, y + 9.8, 0.9);
  ctx.fill();
  circle(ctx, x + 4.6, y + 12.4, 0.9);
  ctx.fill();
  // satchel
  ctx.fillStyle = C.amber;
  rr(ctx, x + (facing > 0 ? 9.4 : 1), y + 9.6, 5.2, 5.4, 1.6);
  ctx.fill();
  ctx.strokeStyle = rgba(C.ink, 0.65);
  ctx.lineWidth = 0.9;
  ctx.beginPath();
  ctx.moveTo(x + (facing > 0 ? 9.4 : 1), y + 11.2);
  ctx.lineTo(x + (facing > 0 ? 14.6 : 6.2), y + 11.2);
  ctx.stroke();
  ctx.fillStyle = C.gold;
  circle(ctx, x + (facing > 0 ? 12 : 3.6), y + 13, 1);
  ctx.fill();

  // head
  ctx.fillStyle = C.paper;
  circle(ctx, x + 7, y + 4.3, 4.4);
  ctx.fill();
  ctx.fillStyle = C.ink;
  circle(ctx, x + 5.3 + facing * 0.5, y + 4.2, 0.95);
  ctx.fill();
  circle(ctx, x + 8.5 + facing * 0.5, y + 4.2, 0.95);
  ctx.fill();
  ctx.fillStyle = rgba(C.coral, 0.8);
  circle(ctx, x + 4.2, y + 5.6, 0.9);
  ctx.fill();
  circle(ctx, x + 9.8, y + 5.6, 0.9);
  ctx.fill();
  // cap
  ctx.fillStyle = C.amber;
  ctx.beginPath();
  ctx.arc(x + 7, y + 2.6, 4.8, Math.PI, 0);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = C.amberBright;
  rr(ctx, x + 1.6, y + 2.4, 13, 1.8, 1);
  ctx.fill();
  ctx.fillStyle = C.coral;
  circle(ctx, x + 7, y - 0.4, 1.3);
  ctx.fill();
  ctx.restore();
}

// ── entry ───────────────────────────────────────────────────────────────────
export function drawScene(ctx, snap, config, levels, tokens) {
  const C = tokens.color;
  ctx.save();
  ctx.setTransform(2, 0, 0, 2, 0, 0);
  ctx.clearRect(0, 0, W, H);
  drawSky(ctx, snap, C);

  const level = levels.levels[snap.levelIndex] || levels.levels[0];
  const time = snap.timeTicks;
  const crumbleMap = {};
  for (const c of snap.crumbles || []) crumbleMap[c.id] = c;

  drawPostbox(ctx, level.goal, C, snap.tick);
  for (const cp of level.checkpoints) {
    drawCheckpoint(ctx, cp, snap.checkpoints.includes(cp.id), C, snap.tick);
  }
  for (const p of level.platforms) drawPlatform(ctx, p, C);
  for (const o of level.oneWays) drawOneWay(ctx, o, C);
  for (const m of level.moving) {
    // position from the snapshot-consistent triangle wave
    const u = (((time % m.periodTicks) + m.periodTicks) % m.periodTicks) / m.periodTicks;
    const k = u < 0.5 ? u * 2 : 2 - u * 2;
    drawMoving(ctx, { id: m.id, x: m.x + m.dx * k, y: m.y + m.dy * k, w: m.w, h: m.h }, C);
  }
  for (const c of level.crumbles) drawCrumble(ctx, c, crumbleMap[c.id], C, config.rules.crumble.breakTicks);
  for (const s of level.springs) drawSpring(ctx, s, C, snap.tick);
  level.letters.forEach((l, i) => {
    if (!snap.letters.includes(l.id)) drawLetter(ctx, l, i, C, snap.tick);
  });
  for (const c of snap.crows || []) drawCrow(ctx, c, C, snap.tick);
  drawPlayer(ctx, snap.player, C, snap.tick);

  // subtle top vignette (kept away from sampled points)
  const vg = ctx.createLinearGradient(0, 0, 0, 26);
  vg.addColorStop(0, rgba(C.ink, 0.4));
  vg.addColorStop(1, rgba(C.ink, 0));
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, 26);
  ctx.restore();
}

export { W as BOARD_W, H as BOARD_H };
