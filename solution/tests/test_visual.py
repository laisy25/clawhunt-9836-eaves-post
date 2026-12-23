"""Visual contract: canvas palette samples, state changes, determinism, reference
assets, contrast, reduced motion / ARIA, desktop + mobile layout."""
from __future__ import annotations

import colorsys
import hashlib
import io
import json
import re
from pathlib import Path

from PIL import Image, ImageChops

import eaves_helpers as h


def _screenshots_close(a: bytes, b: bytes, max_changed: int = 150, max_delta: int = 10):
    if hashlib.sha256(a).hexdigest() == hashlib.sha256(b).hexdigest():
        return True, 0, 0
    ia = Image.open(io.BytesIO(a)).convert("RGB")
    ib = Image.open(io.BytesIO(b)).convert("RGB")
    if ia.size != ib.size:
        return False, -1, 255
    diff = ImageChops.difference(ia, ib)
    changed = 0
    maxd = 0
    px = diff.load()
    for y in range(ia.height):
        for x in range(ia.width):
            p = px[x, y]
            if p != (0, 0, 0):
                changed += 1
                maxd = max(maxd, max(p))
    return changed <= max_changed and maxd <= max_delta, changed, maxd


# ── E1: semantic palette samples ──────────────────────────────────────────
def test_palette_roof1(open_page):
    page = open_page()
    h.load(page, {"level": 0})
    s = h.snap(page)
    player = s["player"]
    goal = s["goal"]
    assert h.sample(page, 10, 8) == "dark", "night sky"
    assert h.sample(page, 20, 223) == "amber", "terracotta roof top band"
    assert h.sample(page, 138, 189) == "paper", "letter L1 envelope"
    assert h.sample(page, player["x"] + 7, player["y"] + 11) == "teal", "courier raincoat"
    assert h.sample(page, goal["x"] + 11, goal["y"] + 15) == "coral", "postbox body"
    assert h.sample(page, 295, 178) != "gold", "unlit checkpoint lamp"
    # active checkpoint + remaining palette on roof 1
    h.load(page, {"level": 0, "checkpoints": ["cp1"]})
    assert h.sample(page, 295, 178) == "gold", "lit checkpoint lamp"
    assert h.sample(page, 287, 161) == "paper", "letter L2 envelope"
    assert h.sample(page, 409, 101) == "paper", "letter L3 envelope"
    assert h.sample(page, 410, 127) == "rose", "one-way awning top band"


def test_palette_roofs_2_and_3(open_page):
    page = open_page()
    h.load(page, {"level": 1, "timeTicks": 0})
    s = h.snap(page)
    assert s["player"]["x"] == 24
    assert h.sample(page, 172, 228) == "amber", "roof 2 p2 top band"
    assert h.sample(page, 201, 222) == "lime", "spring pad"
    assert h.sample(page, 345, 135) == "danger", "crumbling tile top band"
    assert h.sample(page, 408.5, 129) == "violet", "crow body"
    assert h.sample(page, 127, 187) == "paper", "letter L1 on roof 2"
    assert h.sample(page, 31, 218) == "teal", "courier on roof 2"
    assert h.sample(page, 465, 123) == "coral", "postbox on roof 2"
    assert h.sample(page, 399, 120) != "gold", "unlit checkpoint on roof 2"
    h.load(page, {"level": 1, "checkpoints": ["cp1"]})
    assert h.sample(page, 399, 120) == "gold", "lit checkpoint on roof 2"

    h.load(page, {"level": 2, "timeTicks": 0})
    assert h.sample(page, 155, 219) == "teal", "moving platform top band"
    assert h.sample(page, 277, 197) == "lime", "spring pad on roof 3"
    assert h.sample(page, 416, 121) == "danger", "crumbling tile on roof 3"
    assert h.sample(page, 252, 203) == "amber", "roof 3 p2 top band"
    assert h.sample(page, 345, 87) == "paper", "letter L2 on roof 3"
    assert h.sample(page, 459, 109) == "coral", "postbox on roof 3"


# ── E2: state changes are rendered ────────────────────────────────────────
def test_state_changes_are_rendered(open_page):
    page = open_page()
    # letters disappear once collected
    h.load(page, {"level": 0})
    assert h.sample(page, 138, 189) == "paper"
    h.load(page, {"level": 0, "letters": ["L1", "L2", "L3"]})
    assert h.sample(page, 138, 189) != "paper"
    assert h.sample(page, 287, 161) != "paper"
    assert h.sample(page, 409, 101) != "paper"

    # checkpoint lamp lights up
    h.load(page, {"level": 0})
    assert h.sample(page, 295, 178) != "gold"
    h.load(page, {"level": 0, "checkpoints": ["cp1"]})
    assert h.sample(page, 295, 178) == "gold"

    # crumbling tile: cracking keeps the danger band, broken drops it
    h.load(page, {"level": 1, "player": {"x": 335, "y": 114}})
    h.step(page, 10)
    assert h.snap(page)["crumbles"][0]["state"] == "cracking"
    assert h.sample(page, 355, 135) == "danger"
    h.step(page, 14)
    s = h.snap(page)
    assert s["crumbles"][0]["state"] == "broken"
    assert h.sample(page, 355, 135) != "danger", "broken tile must stop drawing the danger band"

    # moving platform follows its tick position
    h.load(page, {"level": 2, "timeTicks": 0})
    assert h.sample(page, 155, 219) == "teal"
    h.load(page, {"level": 2, "timeTicks": 90})
    assert h.sample(page, 207, 219) == "teal", "m1 sits at x=186..228 on tick 90"
    assert h.sample(page, 155, 219) != "teal", "old m1 position must be clean"

    # player is drawn at snapshot.player and nowhere else
    h.load(page, {"level": 0, "player": {"x": 200, "y": 170}})
    assert h.sample(page, 207, 181) == "teal"
    assert h.sample(page, 31, 213) != "teal", "spawn ghost must not remain"


# ── E3: deterministic render + reference images ───────────────────────────
def test_render_determinism_two_pages(open_page):
    sc = {"level": 1, "score": 200, "letters": ["L1", "L2"], "timeTicks": 86, "player": {"x": 206, "y": 176, "vx": 132, "vy": -210}}
    shots = []
    for _ in range(2):
        page = open_page()
        h.load(page, sc)
        page.wait_for_timeout(520)
        shots.append(page.screenshot())
    ok, changed, maxd = _screenshots_close(shots[0], shots[1])
    assert ok, f"two fresh pages rendered differently: {changed} px changed, max delta {maxd}"


def test_reference_images_and_hashes():
    ref_dir = h.PACKAGE_ROOT / "materials" / "reference"
    names = ["ref-01-idle.png", "ref-02-playing.png", "ref-03-spring.png", "ref-04-levelclear.png", "ref-05-victory.png", "ref-06-mobile.png"]
    sums = {}
    for line in (h.PACKAGE_ROOT / "materials" / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, rel = line.split(None, 1)
        sums[rel.strip()] = digest
    for name in names:
        p = ref_dir / name
        assert p.is_file(), f"missing reference image {name}"
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        rel = f"materials/reference/{name}"
        assert sums.get(rel) == digest, f"SHA256SUMS mismatch for {rel}"
        with Image.open(p) as im:
            if "mobile" in name:
                assert im.size == (780, 1688), f"{name}: {im.size}"
            else:
                assert im.size == (1280, 720), f"{name}: {im.size}"
    for rel in ["materials/data/levels.json", "materials/data/config.json", "materials/design/tokens.json", "materials/design/VISUAL_SPEC.md", "materials/render_reference.py"]:
        p = h.PACKAGE_ROOT / rel
        assert p.is_file(), rel
        assert sums.get(rel) == hashlib.sha256(p.read_bytes()).hexdigest(), f"SHA256SUMS mismatch for {rel}"


# ── E4: contrast, reduced motion, ARIA ────────────────────────────────────
def test_contrast_tokens_and_computed(open_page):
    tokens = h.load_tokens()["color"]
    panel = tokens["panel"]
    for key in ["text", "muted", "amber", "amberBright", "coral", "rose", "teal", "lime", "violet", "paper", "danger", "gold"]:
        ratio = h.contrast(tokens[key], panel)
        assert ratio >= 4.5, f"token {key} ({tokens[key]}) on panel: {ratio:.2f} < 4.5"
    assert h.contrast(tokens["text"], tokens["ink"]) >= 7.0
    assert h.contrast(tokens["muted"], tokens["ink"]) >= 4.5
    page = open_page()
    got = page.evaluate(
        """() => {
            const cs = (sel) => getComputedStyle(document.querySelector(sel));
            return {
                body: cs('body').color,
                bodyBg: cs('body').backgroundColor,
                score: cs('[data-testid="hud-score"]').color,
                hud: cs('[data-testid="hud"]').backgroundColor,
                detail: cs('[data-testid="overlay-detail"]').color,
                card: cs('.overlay-card').backgroundColor,
            };
        }"""
    )
    ink = h.parse_css_color(got["bodyBg"]) or tokens["ink"]
    assert h.parse_css_color(got["body"]) == tokens["text"].lower()
    assert h.contrast(h.parse_css_color(got["body"]), ink) >= 7.0
    score_c = h.parse_css_color(got["score"])
    hud_bg = h.parse_css_color(got["hud"]) or panel
    assert h.contrast(score_c, hud_bg) >= 4.5, f"hud-score contrast: {score_c} on {hud_bg}"
    assert h.contrast(h.parse_css_color(got["detail"]), panel) >= 4.5


def test_reduced_motion_aria_and_focus(open_page):
    page = open_page()
    assert page.evaluate("() => document.documentElement.dataset.motion") == "full"
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("() => document.documentElement.dataset.motion === 'reduced'", timeout=3000)
    assert page.evaluate("() => document.documentElement.dataset.motion") == "reduced"
    assert page.evaluate("() => getComputedStyle(document.querySelector('.scanlines')).display") == "none"
    assert page.evaluate("() => getComputedStyle(document.querySelector('.overlay-card')).animationName") == "none"
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_function("() => document.documentElement.dataset.motion === 'full'", timeout=3000)
    assert page.evaluate("() => document.documentElement.dataset.motion") == "full"
    # ARIA labels on icon buttons, board, meter and touch controls
    for tid in ["btn-pause", "btn-restart", "btn-sound", "board", "progress-meter", "touch-left", "touch-right", "touch-jump"]:
        label = h.attr(page, tid, "aria-label")
        assert label, f"{tid} is missing aria-label"
    assert h.attr(page, "progress-meter", "role") == "meter"
    assert page.evaluate("() => getComputedStyle(document.querySelector('.scanlines')).display") != "none"
    # keyboard focus lands on the start button and Enter activates it
    page.locator('[data-testid="btn-start"]').focus()
    assert page.evaluate("() => document.activeElement && document.activeElement.dataset.testid") == "btn-start"
    page.keyboard.press("Enter")
    s = h.snap(page)
    assert s["phase"] == "playing", "focused start button must be usable with the keyboard"
    # icon buttons are focusable and labelled
    page.locator('[data-testid="btn-pause"]').focus()
    assert page.evaluate("() => document.activeElement && document.activeElement.dataset.testid") == "btn-pause"
    page.keyboard.press("Space")
    s = h.snap(page)
    assert s["phase"] == "paused", "Space on the focused pause button must activate it"
    assert page.evaluate("() => document.activeElement && document.activeElement.dataset.testid") == "btn-pause"


# ── D4: responsive layout ─────────────────────────────────────────────────
def test_desktop_layout(open_page):
    page = open_page()
    m = page.evaluate(
        """() => ({
            sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
            iw: window.innerWidth, ih: window.innerHeight,
            touch: getComputedStyle(document.querySelector('[data-testid="touch-controls"]')).display,
        })"""
    )
    assert m["sw"] <= m["iw"], f"horizontal overflow on desktop: {m}"
    assert m["sh"] <= m["ih"], f"vertical overflow on desktop: {m}"
    assert m["touch"] == "none"
    hud = h.rect(page, "hud")
    title = h.rect(page, "stage-title")
    board = h.rect(page, "board")
    rail = h.rect(page, "rail")
    sidebar = h.rect(page, "sidebar")
    assert rail and sidebar and board and hud and title
    assert rail["w"] >= 150 and rail["h"] >= 300
    assert board["x"] > rail["right"] - 1, "board should be right of the rail"
    assert sidebar["x"] >= board["right"] - 1, "sidebar should be right of the stage"
    assert hud["y"] < board["y"] and title["y"] < board["y"], "HUD + stage title sit above the board"
    assert board["x"] >= 0 and board["right"] <= m["iw"] and board["bottom"] <= m["ih"], f"board leaves viewport: {board}"
    assert abs((board["w"] / board["h"]) - (16 / 9)) < 0.02, f"board aspect {board['w']}/{board['h']} should be 16:9"
    assert board["w"] >= 600, f"desktop board too small: {board['w']}px"


def test_mobile_layout(open_page):
    page = open_page(viewport=(390, 844), mobile=True)
    m = page.evaluate(
        """() => ({
            sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
            iw: window.innerWidth, ih: window.innerHeight,
            rail: getComputedStyle(document.querySelector('[data-testid="rail"]')).display,
            touch: getComputedStyle(document.querySelector('[data-testid="touch-controls"]')).display,
        })"""
    )
    assert m["iw"] == 390
    assert m["sw"] <= m["iw"], f"horizontal overflow on mobile: scrollWidth={m['sw']}"
    assert m["rail"] == "none", "the briefing rail collapses on mobile"
    assert m["touch"] == "flex"
    board = h.rect(page, "board")
    touch = h.rect(page, "touch-controls")
    sidebar = h.rect(page, "sidebar")
    legend = h.rect(page, "legend")
    hud = h.rect(page, "hud")
    assert board["w"] >= 300, f"mobile board too narrow: {board['w']}"
    assert abs((board["w"] / board["h"]) - (16 / 9)) < 0.03, f"mobile board aspect {board['w']}/{board['h']}"
    assert board["x"] >= 0 and board["right"] <= 390
    assert touch["y"] >= board["bottom"] - 1, "touch controls sit below the board"
    assert touch["bottom"] <= 844, f"touch controls must be reachable in the first screen: bottom={touch['bottom']}"
    assert touch["x"] >= 0 and touch["right"] <= 390
    assert sidebar["y"] > touch["y"] - 1 and legend["h"] > 0, "sidebar + legend are stacked below"
    assert hud["bottom"] <= 844 and board["bottom"] < 844
    # every visible element stays inside the viewport horizontally
    bad = page.evaluate(
        """() => Array.from(document.querySelectorAll('.app *')).filter((el) => {
            const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
            if (cs.display === 'none' || cs.visibility === 'hidden' || r.width === 0) return false;
            return r.left < -1 || r.right > window.innerWidth + 1;
        }).slice(0, 8).map((el) => (el.dataset.testid || el.className || el.tagName) + ':' + Math.round(el.getBoundingClientRect().right))"""
    )
    assert not bad, f"elements overflow the 390px viewport horizontally: {bad}"
    # playing state keeps the controls reachable
    page.locator('[data-testid="btn-start"]').click()
    h.step(page, 3)
    assert not h.visible(page, "overlay")
    assert h.visible(page, "touch-jump")
    assert h.rect(page, "touch-controls")["bottom"] <= 844
