"""Shared helpers for the EAVES POST reference test-suite (ClawHunt #9836)."""
from __future__ import annotations

import colorsys
import json
from pathlib import Path

SOLUTION_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ROOT = SOLUTION_ROOT.parent
DATA_DIR = PACKAGE_ROOT / "materials" / "data"
REFERENCE_DIR = PACKAGE_ROOT / "materials" / "reference"

REQUIRED_TESTIDS = [
    "app", "hud", "hud-score", "hud-level", "hud-time", "hud-letters", "hud-hearts",
    "hud-best", "progress-meter", "stage", "stage-title", "board", "rail", "sidebar",
    "level-list", "letter-tracker", "legend", "overlay", "overlay-kicker",
    "overlay-title", "overlay-detail", "btn-start", "btn-pause", "btn-restart",
    "btn-sound", "toast", "touch-controls", "touch-left", "touch-right", "touch-jump",
]

# Visible on 1280x720 while idle (touch controls + toast are hidden).
DESKTOP_VISIBLE = [
    "app", "hud", "hud-score", "hud-level", "hud-time", "hud-letters", "hud-hearts",
    "hud-best", "progress-meter", "stage", "stage-title", "board", "rail", "sidebar",
    "level-list", "letter-tracker", "legend", "overlay", "overlay-kicker",
    "overlay-title", "overlay-detail", "btn-start", "btn-pause", "btn-restart", "btn-sound",
]
TOUCH_IDS = ["touch-controls", "touch-left", "touch-right", "touch-jump"]

SNAPSHOT_KEYS = [
    "version", "tick", "timeTicks", "totalTimeTicks", "phase", "pausedFrom",
    "levelIndex", "levelCount", "levelId", "levelName", "score", "best", "hearts",
    "maxHearts", "letters", "totalLetters", "checkpoints", "checkpoint", "player",
    "input", "goal", "progress", "phaseTimer", "crumbles", "crows", "toast",
    "lastClear", "lastEvent", "events", "soundOn",
]
PLAYER_KEYS = [
    "x", "y", "vx", "vy", "onGround", "ground", "coyoteTicks", "jumpBufferTicks", "invulnTicks",
]

# Full-run input plan (tick segments: [ticks, held keys]) — tuned on the real engine.
# R = right, J = jump, L = left. Every level is cleared with all three letters and
# no damage; 90 idle ticks between roofs let the intermission auto-advance.
L1_PLAN = [[37, "R"], [26, "RJ"], [44, "R"], [26, "RJ"], [19, "R"], [26, "RJ"], [8, "R"], [26, "RJ"], [19, "R"]]
L2_PLAN = [[34, "R"], [26, "RJ"], [82, "R"], [26, "RJ"], [12, "R"], [26, "RJ"], [4, "R"]]
L3_PLAN = [[100, ""], [34, "R"], [26, "RJ"], [104, ""], [26, "RJ"], [46, "R"], [26, "RJ"], [3, "R"], [10, "RJ"]]
WAIT90 = [[90, ""]]
FULL_PLAN = L1_PLAN + WAIT90 + L2_PLAN + WAIT90 + L3_PLAN + WAIT90
FULL_TICKS = 1086
FULL_SCORE = 3300
FULL_TIME = 816

RUN_PLAN_JS = """
(plan) => {
  const E = window.__EAVES__;
  const held = { left: false, right: false, jump: false };
  const apply = (keys) => {
    const want = { left: keys.includes('L'), right: keys.includes('R'), jump: keys.includes('J') };
    for (const k of ['left', 'right', 'jump']) {
      if (want[k] && !held[k]) { E.press(k); held[k] = true; }
      else if (!want[k] && held[k]) { E.release(k); held[k] = false; }
    }
  };
  let ticks = 0;
  let stopped = false;
  for (const [n, keys] of plan) {
    apply(keys);
    for (let i = 0; i < n; i++) {
      const r = E.stepTicks(1);
      if (!r) { stopped = true; break; }
      ticks += 1;
    }
    if (stopped) break;
  }
  for (const k of ['left', 'right', 'jump']) if (held[k]) { E.release(k); held[k] = false; }
  return { ticks, stopped, snap: E.snapshot() };
}
"""

PIXEL_JS = """
([x, y]) => {
  const c = document.querySelector('[data-testid="board"]');
  const g = c.getContext('2d');
  const px = Math.round(x * c.width / 480);
  const py = Math.round(y * c.height / 270);
  const d = g.getImageData(px, py, 1, 1).data;
  return [d[0], d[1], d[2]];
}
"""


def load_config():
    return json.loads((DATA_DIR / "config.json").read_text(encoding="utf-8"))


def load_levels():
    return json.loads((DATA_DIR / "levels.json").read_text(encoding="utf-8"))


def load_tokens():
    return json.loads((PACKAGE_ROOT / "materials" / "design" / "tokens.json").read_text(encoding="utf-8"))


# ── browser helpers ────────────────────────────────────────────────────────
def snap(page):
    return page.evaluate("() => window.__EAVES__.snapshot()")


def load(page, scenario):
    return page.evaluate("(sc) => window.__EAVES__.loadScenario(sc)", scenario)


def step(page, n=1):
    return page.evaluate("(n) => window.__EAVES__.stepTicks(n)", n)


def press(page, action):
    return page.evaluate("(a) => window.__EAVES__.press(a)", action)


def release(page, action):
    return page.evaluate("(a) => window.__EAVES__.release(a)", action)


def start_game(page):
    return page.evaluate("() => window.__EAVES__.startGame()")


def restart(page):
    return page.evaluate("() => window.__EAVES__.restart()")


def set_paused(page, on):
    return page.evaluate("(v) => window.__EAVES__.setPaused(v)", on)


def run_plan(page, plan):
    return page.evaluate(RUN_PLAN_JS, plan)


def full_run(page):
    start_game(page)
    return run_plan(page, FULL_PLAN)


def text(page, testid):
    return page.evaluate(
        "(t) => { const el = document.querySelector('[data-testid=\"' + t + '\"]'); return el ? el.textContent : null; }",
        testid,
    )


def digits(page, testid):
    raw = text(page, testid) or ""
    keep = "".join(ch for ch in raw if ch.isdigit())
    return int(keep) if keep else None


def attr(page, testid, name):
    return page.evaluate(
        "([t, n]) => { const el = document.querySelector('[data-testid=\"' + t + '\"]'); return el ? el.getAttribute(n) : null; }",
        [testid, name],
    )


def has_class(page, testid, cls):
    return page.evaluate(
        "([t, c]) => { const el = document.querySelector('[data-testid=\"' + t + '\"]'); return !!el && el.classList.contains(c); }",
        [testid, cls],
    )


def visible(page, testid):
    return page.evaluate(
        """(t) => {
            const el = document.querySelector('[data-testid="' + t + '"]');
            if (!el) return false;
            const cs = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0;
        }""",
        testid,
    )


def rect(page, testid):
    return page.evaluate(
        """(t) => {
            const el = document.querySelector('[data-testid="' + t + '"]');
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return { x: r.x, y: r.y, w: r.width, h: r.height, right: r.right, bottom: r.bottom };
        }""",
        testid,
    )


def box_visible(page, testid):
    r = rect(page, testid)
    return bool(r and r["w"] > 0 and r["h"] > 0)


def canvas_pixel(page, x, y):
    rgb = page.evaluate(PIXEL_JS, [x, y])
    return tuple(rgb)


def classify(rgb):
    """HSV bucket for the EAVES POST palette (tokens.json)."""
    r, g, b = (v / 255.0 for v in rgb)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h *= 360.0
    if v < 0.30:
        return "dark"
    if 25 <= h <= 37 and s >= 0.45 and v >= 0.60:
        return "amber"
    if 38 <= h <= 48 and s >= 0.45 and v >= 0.65:
        return "gold"
    if 5 <= h <= 20 and s >= 0.45 and v >= 0.60:
        return "coral"
    if 330 <= h <= 349 and s >= 0.45 and v >= 0.65:
        return "rose"
    if (h >= 350 or h <= 3) and s >= 0.50 and v >= 0.65:
        return "danger"
    if 160 <= h <= 190 and s >= 0.35 and v >= 0.50:
        return "teal"
    if 65 <= h <= 105 and s >= 0.40 and v >= 0.70:
        return "lime"
    if 245 <= h <= 275 and s >= 0.25 and v >= 0.70:
        return "violet"
    if s <= 0.24 and v >= 0.88:
        return "paper"
    return "other"


def sample(page, x, y):
    return classify(canvas_pixel(page, x, y))


# ── static helpers ─────────────────────────────────────────────────────────
def rel_luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(fg, bg):
    la, lb = rel_luminance(fg), rel_luminance(bg)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def parse_css_color(value):
    """Parse 'rgb(a, b, c)' / 'rgba(...)' / '#rrggbb' into '#rrggbb'."""
    v = (value or "").strip()
    if v.startswith("#"):
        return v.lower()
    if v.startswith("rgb"):
        nums = v[v.find("(") + 1:v.find(")")].split(",")
        r, g, b = (int(float(n.strip())) for n in nums[:3])
        return f"#{r:02x}{g:02x}{b:02x}"
    return ""
