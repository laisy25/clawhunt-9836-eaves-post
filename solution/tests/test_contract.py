"""Launch contract, repository shape, testids, data files and hooks."""
from __future__ import annotations

import json
import re

import eaves_helpers as h


def test_four_parts_present_in_one_repository():
    root = h.PACKAGE_ROOT
    required = [
        "task/TASK.md", "task/feedback/round-1.md", "task/feedback/round-2.md", "task/feedback/round-3.md",
        "materials/data/levels.json", "materials/data/config.json", "materials/design/tokens.json",
        "materials/design/VISUAL_SPEC.md", "materials/render_reference.py", "materials/SHA256SUMS",
        "materials/README.md",
        "solution/index.html", "solution/styles.css", "solution/src/engine.js", "solution/src/render.js",
        "solution/src/main.js", "solution/data/levels.json", "solution/data/config.json",
        "solution/design/tokens.json", "solution/README.md",
        "docs/RUBRIC.md", "docs/BLOCKING_CRITERIA.md",
        "verifier/run_verifier.py", "verifier/oracle.py", "verifier/scenarios.py",
        "verifier/mutants/apply_mutants.py",
        "README.md", "SOURCES_AND_LICENSES.md", "DESIGN_NOTES.md", "LICENSE", "LICENSE-DOCS.md", "identify.py",
    ]
    missing = [rel for rel in required if not (root / rel).is_file()]
    assert not missing, f"missing package files: {missing}"
    refs = sorted((root / "materials" / "reference").glob("ref-*.png"))
    assert len(refs) == 6, f"expected 6 reference images, got {[p.name for p in refs]}"
    for path in refs:
        assert path.stat().st_size > 20_000, f"reference image suspiciously small: {path.name}"


def test_launch_idle_and_ready_hook(open_page):
    page = open_page()
    s = h.snap(page)
    assert page.evaluate("() => window.__EAVES_READY__ === true")
    assert s["phase"] == "idle"
    assert s["version"] == "1.0"
    assert s["tick"] == 0 and s["timeTicks"] == 0 and s["totalTimeTicks"] == 0
    assert s["score"] == 0 and s["best"] == 0
    assert s["hearts"] == 3 and s["maxHearts"] == 3
    assert s["levelIndex"] == 0 and s["levelCount"] == 3 and s["levelId"] == "tile-lane"
    assert s["letters"] == [] and s["checkpoints"] == []
    assert s["player"]["x"] == 24 and s["player"]["y"] == 202
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "p1"
    assert page._eaves["errors"] == [], page._eaves["errors"]


def test_required_testids_and_desktop_visibility(open_page):
    page = open_page()
    present = page.evaluate(
        """(ids) => ids.map((t) => ({ t, n: document.querySelectorAll('[data-testid="' + t + '"]').length }))""",
        h.REQUIRED_TESTIDS,
    )
    missing = [row["t"] for row in present if row["n"] == 0]
    dupes = [row["t"] for row in present if row["n"] > 1]
    assert not missing, f"missing testids: {missing}"
    assert not dupes, f"duplicate testids: {dupes}"
    hidden = [t for t in h.DESKTOP_VISIBLE if not h.visible(page, t)]
    assert not hidden, f"desktop elements not visible in idle: {hidden}"
    for t in h.TOUCH_IDS:
        assert not h.visible(page, t), f"touch control visible on desktop: {t}"
    assert not h.visible(page, "toast"), "toast should start hidden"


def test_touch_controls_hidden_on_desktop(open_page):
    page = open_page()
    assert page.evaluate("() => getComputedStyle(document.querySelector('[data-testid=\"touch-controls\"]')).display") == "none"
    a = h.rect(page, "rail")
    b = h.rect(page, "board")
    assert a and b and a["w"] >= 150, f"rail too narrow or missing: {a}"
    assert b["x"] > a["right"], "board should sit right of the briefing rail"


def test_snapshot_contract_and_initial_values(open_page):
    page = open_page()
    s = h.snap(page)
    missing = [k for k in h.SNAPSHOT_KEYS if k not in s]
    extra = [k for k in s if k not in h.SNAPSHOT_KEYS]
    assert not missing, f"snapshot missing fields: {missing}"
    assert not extra, f"snapshot has unexpected fields: {extra}"
    missing_player = [k for k in h.PLAYER_KEYS if k not in s["player"]]
    assert not missing_player, f"player missing fields: {missing_player}"
    assert s["goal"] == {"x": 448, "y": 136, "w": 22, "h": 24}
    assert s["progress"] == 0
    assert s["input"] == {"left": False, "right": False, "jump": False}
    assert s["soundOn"] is True
    assert s["toast"] == {"text": "", "ticks": 0}
    assert s["pausedFrom"] is None and s["phaseTimer"] == 0 and s["lastClear"] is None
    assert s["lastEvent"] == "idle"
    assert [e["type"] for e in s["events"]] == ["idle"]
    assert s["crows"] == [] and s["crumbles"] == []


def test_tokens_injected_as_css_vars(open_page):
    page = open_page()
    tokens = h.load_tokens()
    got = page.evaluate(
        """(keys) => {
            const cs = getComputedStyle(document.documentElement);
            const out = {};
            for (const k of keys) out[k] = cs.getPropertyValue('--c-' + k).trim();
            out.font = cs.getPropertyValue('--font-ui').trim();
            return out;
        }""",
        list(tokens["color"].keys()),
    )
    for k, v in tokens["color"].items():
        assert got[k].lower() == v.lower(), f"--c-{k} = {got[k]!r}, expected {v!r}"
    assert "Segoe UI" in got["font"] or "system-ui" in got["font"], got["font"]


def test_data_files_match_materials():
    for name in ("levels.json", "config.json"):
        a = (h.PACKAGE_ROOT / "materials" / "data" / name).read_text(encoding="utf-8")
        b = (h.SOLUTION_ROOT / "data" / name).read_text(encoding="utf-8")
        assert json.loads(a) == json.loads(b), f"solution/data/{name} drifted from materials/data/{name}"
    a = (h.PACKAGE_ROOT / "materials" / "design" / "tokens.json").read_text(encoding="utf-8")
    b = (h.SOLUTION_ROOT / "design" / "tokens.json").read_text(encoding="utf-8")
    assert json.loads(a) == json.loads(b), "solution/design/tokens.json drifted from materials"


def test_clean_start_no_external_requests_or_errors(open_page):
    page = open_page()
    h.step(page, 1)
    errors = page._eaves["errors"]
    reqs = page._eaves["requests"]
    assert errors == [], f"console/page errors on clean start: {errors}"
    base = page._eaves["base"]
    external = [u for u in reqs if not u.startswith(base)]
    assert not external, f"external requests on clean start: {external}"
    assert all(u.endswith(("index.html?test=1", ".css", ".js", ".json")) for u in reqs), reqs


def test_no_build_step_or_third_party_runtime():
    root = h.SOLUTION_ROOT
    assert not (root / "package.json").exists(), "solution must not need npm/build"
    assert not (root / "node_modules").exists()
    assert not list(root.rglob("*.mp3")) and not list(root.rglob("*.wav")) and not list(root.rglob("*.ogg"))
    assert not list(root.rglob("*.woff*")) and not list(root.rglob("*.ttf"))
    html = (root / "index.html").read_text(encoding="utf-8")
    assert 'src="src/main.js"' in html and 'href="styles.css"' in html
    assert "http://" not in html and "https://" not in html
    for path in [root / "styles.css", *sorted((root / "src").glob("*.js"))]:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"https?://", text), f"external URL in {path.name}"
        assert "Math.random" not in text, f"non-deterministic Math.random in {path.name}"
        assert "eval(" not in text and "new Function" not in text
    engine = (root / "src" / "engine.js").read_text(encoding="utf-8")
    assert "fetch(" not in engine and "window." not in engine and "document." not in engine, "engine must stay pure"


def test_hooks_version_and_invalid_actions(open_page):
    page = open_page()
    assert page.evaluate("() => window.__EAVES__.version") == "1.0"
    hooks = page.evaluate("() => Object.keys(window.__EAVES__).sort()")
    assert hooks == ["loadScenario", "press", "release", "restart", "setPaused", "snapshot", "startGame", "stepTicks", "version"], hooks
    assert h.press(page, "nope") is False
    assert h.release(page, "nope") is False
    assert h.release(page, "left") is False
    assert h.set_paused(page, True) is False, "cannot pause from idle"
    assert h.set_paused(page, False) is False
    assert h.press(page, "pause") is False, "pause action is ignored from idle"
    assert h.press(page, "left") is False and h.press(page, "right") is False
    assert h.snap(page)["phase"] == "idle"


def test_test_mode_manual_stepping(open_page):
    page = open_page()
    page.wait_for_timeout(300)
    s = h.snap(page)
    assert s["phase"] == "idle" and s["tick"] == 0, "?test=1 must not auto-advance"
    assert h.step(page, 3) == 0, "idle does not tick"
    h.start_game(page)
    page.wait_for_timeout(250)
    assert h.snap(page)["tick"] == 0, "?test=1 must not auto-advance after startGame either"
    assert h.step(page, 5) == 5
    assert h.step(page, 0) == 0
    s = h.snap(page)
    assert s["tick"] == 5 and s["timeTicks"] == 5


def test_realtime_mode_advances_without_test_flag(open_page):
    page = open_page(test=False)
    h.start_game(page)
    page.wait_for_function("() => window.__EAVES__.snapshot().tick >= 5", timeout=6000)
    s = h.snap(page)
    assert s["phase"] == "playing" and s["timeTicks"] >= 5 and s["player"]["onGround"] is True
    assert h.step(page, 3) == 0, "stepTicks must be inert outside ?test=1"
    assert h.snap(page)["tick"] >= 5
