"""HUD / overlay / toast copy, buttons, keyboard, touch, sound and BEST persistence."""
from __future__ import annotations

import eaves_helpers as h

IDLE_DETAIL = "三张屋檐、九封急信、三次心跳。按 Enter 开始投递。"


def _pointer(page, testid, kind):
    page.evaluate(
        """([t, typ]) => {
            const el = document.querySelector('[data-testid="' + t + '"]');
            el.dispatchEvent(new PointerEvent(typ, { bubbles: true, cancelable: true, pointerId: 1, pointerType: 'touch', isPrimary: true }));
        }""",
        [testid, kind],
    )


def test_idle_hud_and_overlay_copy(open_page):
    page = open_page()
    assert h.text(page, "hud-score") == "000000"
    assert h.text(page, "hud-best") == "000000"
    assert h.text(page, "hud-level") == "1/3"
    assert h.text(page, "hud-time") == "0.0s"
    assert h.text(page, "hud-letters") == "0/3"
    assert h.text(page, "hud-hearts") == "♥♥♥"
    assert h.attr(page, "hud-hearts", "data-hearts") == "3"
    assert h.text(page, "stage-title") == "青瓦巷 · TILE LANE"
    assert h.visible(page, "overlay")
    assert h.text(page, "overlay-title") == "READY"
    assert h.text(page, "overlay-kicker") == "EAVES POST // STANDBY"
    assert h.text(page, "overlay-detail") == IDLE_DETAIL
    assert h.text(page, "btn-start") == "开始投递"
    assert h.attr(page, "progress-meter", "data-value") == "0"
    assert h.attr(page, "progress-meter", "aria-valuenow") == "0"
    assert not h.visible(page, "toast")
    assert h.attr(page, "btn-sound", "aria-pressed") == "true"
    assert h.attr(page, "btn-pause", "aria-label") == "暂停"
    rail = page.locator(".rail-note").inner_text()
    panel = page.locator(".panel-note").inner_text()
    assert "+100" in rail and "+300" in rail
    assert "+100" in panel and "+300" in panel


def test_start_button_starts_game_and_hides_overlay(open_page):
    page = open_page()
    page.locator('[data-testid="btn-start"]').click()
    s = h.snap(page)
    assert s["phase"] == "playing" and s["tick"] == 0
    assert not h.visible(page, "overlay")
    assert h.text(page, "hud-level") == "1/3"
    h.step(page, 60)
    page.wait_for_timeout(30)
    assert h.text(page, "hud-time") == "1.0s"
    assert h.text(page, "hud-score") == "000000"


def test_hud_after_letter_collect(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 143, "y": 186}})
    h.step(page, 1)
    assert h.text(page, "hud-score") == "000100"
    assert h.text(page, "hud-best") == "000100"
    assert h.text(page, "hud-letters") == "1/3"
    assert h.attr(page, "letter-tracker", "data-count") == "1"
    assert h.attr(page, "letter-tracker", "data-total") == "3"
    assert h.attr(page, "letter-tracker", "data-level") == "tile-lane"
    stamps = page.evaluate("() => Array.from(document.querySelectorAll('[data-testid=\"letter-tracker\"] .stamp')).map((e) => [e.dataset.letter, e.classList.contains('is-stamped')])")
    assert stamps == [["L1", True], ["L2", False], ["L3", False]], stamps
    assert h.visible(page, "toast")
    assert h.text(page, "toast") == "LETTER 1/3"
    assert h.attr(page, "progress-meter", "data-value") == "28"
    assert h.visible(page, "overlay") is False


def test_toast_lifecycle_90_ticks(open_page):
    page = open_page()
    h.load(page, {"level": 0, "letters": ["L1", "L2"], "player": {"x": 414, "y": 98}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["letters"] == ["L1", "L2", "L3"]
    assert s["toast"] == {"text": "LETTER 3/3", "ticks": 90}
    assert h.text(page, "toast") == "LETTER 3/3"
    assert h.visible(page, "toast")
    h.step(page, 89)
    s = h.snap(page)
    assert s["toast"] == {"text": "LETTER 3/3", "ticks": 1}, s["toast"]
    assert h.visible(page, "toast") and h.text(page, "toast") == "LETTER 3/3"
    h.step(page, 1)
    s = h.snap(page)
    assert s["toast"] == {"text": "", "ticks": 0}
    assert not h.visible(page, "toast")
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "w1", "player stays safe on the awning"
    assert s["hearts"] == 3


def test_pause_overlay_and_button_state(open_page):
    page = open_page()
    h.start_game(page)
    h.step(page, 5)
    page.locator('[data-testid="btn-pause"]').click()
    s = h.snap(page)
    assert s["phase"] == "paused" and s["tick"] == 5
    assert h.visible(page, "overlay")
    assert h.text(page, "overlay-title") == "PAUSED"
    assert h.text(page, "overlay-kicker") == "EAVES POST // HOLD"
    assert h.text(page, "overlay-detail") == "投递暂停 · 按 P 或 Enter 继续"
    assert h.text(page, "btn-start") == "继续投递"
    assert h.text(page, "btn-pause") == "▶"
    assert h.attr(page, "btn-pause", "aria-label") == "继续"
    assert h.step(page, 10) == 0
    page.locator('[data-testid="btn-start"]').click()
    s = h.snap(page)
    assert s["phase"] == "playing" and not h.visible(page, "overlay")
    assert h.text(page, "btn-pause") == "❚❚"
    assert h.attr(page, "btn-pause", "aria-label") == "暂停"


def test_levelclear_overlay_copy(open_page):
    page = open_page()
    h.load(page, {"level": 1, "score": 800, "letters": ["L1", "L2", "L3"], "player": {"x": 442, "y": 114}, "timeTicks": 252})
    h.step(page, 1)
    s = h.snap(page)
    assert s["phase"] == "levelclear"
    assert h.visible(page, "overlay")
    assert h.text(page, "overlay-title") == "LEVEL CLEAR"
    assert h.text(page, "overlay-kicker") == "EAVES POST // ROOF CLEAR"
    assert h.text(page, "overlay-detail") == "雨棚街 · LETTERS 3/3 · TIME 4.2s · +800"
    assert h.text(page, "btn-start") == "下一站"
    assert h.visible(page, "toast") and h.text(page, "toast") == "PERFECT DELIVERY"
    assert h.attr(page, "progress-meter", "data-value") == "100"
    assert h.text(page, "hud-score") == "001600"
    assert h.text(page, "hud-letters") == "3/3"
    rows = page.evaluate("() => Array.from(document.querySelectorAll('[data-testid=\"level-list\"] .level-row')).map((e) => [e.dataset.state, e.classList.contains('is-current'), e.classList.contains('is-done')])")
    assert rows == [["done", False, True], ["current", True, False], ["todo", False, False]], rows
    # skip straight ahead
    page.locator('[data-testid="btn-start"]').click()
    s = h.snap(page)
    assert s["phase"] == "playing" and s["levelId"] == "clock-roof" and s["levelIndex"] == 2
    assert not h.visible(page, "overlay")


def test_gameover_overlay_copy(open_page):
    page = open_page()
    h.load(page, {"level": 0, "hearts": 1, "score": 1200, "player": {"x": 130, "y": 210}})
    h.step(page, 27)
    s = h.snap(page)
    assert s["phase"] == "gameover"
    assert h.visible(page, "overlay")
    assert h.text(page, "overlay-title") == "GAME OVER"
    assert h.text(page, "overlay-kicker") == "EAVES POST // LOST"
    assert h.text(page, "overlay-detail") == "SCORE 1200 · BEST 1200"
    assert h.text(page, "btn-start") == "再来一次"
    assert not h.visible(page, "toast")
    assert h.text(page, "hud-hearts") == "♡♡♡"
    assert h.attr(page, "hud-hearts", "data-hearts") == "0"
    assert h.text(page, "hud-score") == "001200"
    assert h.attr(page, "progress-meter", "data-value") == "25"
    page.locator('[data-testid="btn-start"]').click()
    s = h.snap(page)
    assert s["phase"] == "playing" and s["score"] == 0 and s["hearts"] == 3
    assert s["best"] == 1200


def test_victory_overlay_copy(open_page):
    page = open_page()
    r = h.full_run(page)
    s = r["snap"]
    assert s["phase"] == "victory"
    assert h.visible(page, "overlay")
    assert h.text(page, "overlay-title") == "ALL DELIVERED"
    assert h.text(page, "overlay-kicker") == "EAVES POST // COMPLETE"
    assert h.text(page, "overlay-detail") == "SCORE 3300 · TIME 13.6s · BEST 3300"
    assert h.text(page, "btn-start") == "再送一轮"
    assert not h.visible(page, "toast")
    assert h.text(page, "hud-score") == "003300"
    assert h.text(page, "hud-best") == "003300"
    assert h.text(page, "hud-level") == "3/3"
    assert h.text(page, "hud-time") == "6.3s"
    assert h.text(page, "hud-letters") == "3/3"
    assert h.text(page, "hud-hearts") == "♥♥♥"
    assert h.attr(page, "progress-meter", "data-value") == "100"
    rows = page.evaluate("() => Array.from(document.querySelectorAll('[data-testid=\"level-list\"] .level-row')).map((e) => [e.dataset.state, e.classList.contains('is-current'), e.classList.contains('is-done')])")
    assert rows == [["done", False, True], ["done", False, True], ["done", False, True]], rows
    assert h.attr(page, "letter-tracker", "data-count") == "3"


def test_progress_meter_and_stage_title(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 300, "y": 172}})
    assert h.text(page, "stage-title") == "青瓦巷 · TILE LANE"
    assert h.attr(page, "progress-meter", "data-value") == "65"
    h.load(page, {"level": 2, "player": {"x": 330, "y": 100}})
    assert h.text(page, "stage-title") == "钟楼顶 · CLOCK ROOF"
    assert h.attr(page, "progress-meter", "data-value") == "72"
    assert h.text(page, "hud-level") == "3/3"
    # clamped at both ends
    h.load(page, {"level": 0, "player": {"x": 24, "y": 202}})
    assert h.attr(page, "progress-meter", "data-value") == "0"
    h.load(page, {"level": 0, "player": {"x": 466, "y": 142}})
    assert h.attr(page, "progress-meter", "data-value") == "100"


def test_level_list_and_letter_tracker(open_page):
    page = open_page()
    rows = page.evaluate("() => Array.from(document.querySelectorAll('[data-testid=\"level-list\"] .level-row')).map((e) => ({ lv: e.dataset.level, state: e.dataset.state, cur: e.classList.contains('is-current'), done: e.classList.contains('is-done'), txt: e.textContent.replace(/\\s+/g, ' ').trim() }))")
    assert [r["lv"] for r in rows] == ["tile-lane", "awning-row", "clock-roof"]
    assert rows[0]["cur"] and rows[0]["state"] == "current" and not rows[0]["done"]
    assert rows[1]["state"] == "todo" and rows[2]["state"] == "todo"
    for r in rows:
        assert "青瓦巷" not in r["txt"] or r["lv"] == "tile-lane"
        assert "TILE LANE" in rows[0]["txt"] and "AWNING ROW" in rows[1]["txt"] and "CLOCK ROOF" in rows[2]["txt"]
    # move to roof 2 with a collected letter
    h.load(page, {"level": 1, "letters": ["L2"]})
    rows = page.evaluate("() => Array.from(document.querySelectorAll('[data-testid=\"level-list\"] .level-row')).map((e) => [e.dataset.state, e.classList.contains('is-current')])")
    assert rows == [["done", False], ["current", True], ["todo", False]], rows
    assert h.attr(page, "letter-tracker", "data-level") == "awning-row"
    stamps = page.evaluate("() => Array.from(document.querySelectorAll('[data-testid=\"letter-tracker\"] .stamp')).map((e) => [e.dataset.letter, e.classList.contains('is-stamped')])")
    assert stamps == [["L1", False], ["L2", True], ["L3", False]], stamps


def test_buttons_pause_restart_start(open_page):
    page = open_page()
    page.locator('[data-testid="btn-start"]').click()
    # A pointer click must not leave Space captured by the start button.
    page.keyboard.press("Space")
    h.step(page, 1)
    s = h.snap(page)
    assert [e["type"] for e in s["events"]].count("jump") == 1
    h.step(page, 19)
    assert h.snap(page)["tick"] == 20
    page.locator('[data-testid="btn-pause"]').click()
    assert h.snap(page)["phase"] == "paused"
    page.locator('[data-testid="btn-pause"]').click()
    assert h.snap(page)["phase"] == "playing"
    page.locator('[data-testid="btn-restart"]').click()
    s = h.snap(page)
    assert s["phase"] == "playing" and s["tick"] == 0 and s["levelIndex"] == 0
    assert s["events"][0]["type"] == "restart"
    assert h.visible(page, "overlay") is False
    # Focused buttons keep their native Enter/Space activation.
    page.locator('[data-testid="btn-pause"]').focus()
    page.keyboard.press("Enter")
    assert h.snap(page)["phase"] == "paused"
    page.keyboard.press("Space")
    assert h.snap(page)["phase"] == "playing"
    page.locator('[data-testid="btn-sound"]').focus()
    sound_before = h.snap(page)["soundOn"]
    page.keyboard.press("Space")
    assert h.snap(page)["soundOn"] is not sound_before
    page.locator('[data-testid="btn-restart"]').focus()
    h.load(page, {"score": 100, "letters": ["L1"]})
    page.keyboard.press("Space")
    s = h.snap(page)
    assert s["phase"] == "playing" and s["score"] == 0 and s["events"][0]["type"] == "restart"
    # Pointer-clicks on HUD buttons must blur them, so Space stays a jump key.
    page.locator('[data-testid="btn-restart"]').click()
    page.keyboard.press("Space")
    h.step(page, 1)
    assert [e["type"] for e in h.snap(page)["events"]].count("jump") == 1
    h.load(page, {"level": 0})
    page.locator('[data-testid="btn-sound"]').click()
    page.keyboard.press("Space")
    h.step(page, 1)
    assert [e["type"] for e in h.snap(page)["events"]].count("jump") == 1
    h.load(page, {"level": 0})
    page.locator('[data-testid="btn-pause"]').click()
    assert h.snap(page)["phase"] == "paused"
    page.locator('[data-testid="btn-pause"]').click()
    assert h.snap(page)["phase"] == "playing"
    page.keyboard.press("Space")
    h.step(page, 1)
    assert [e["type"] for e in h.snap(page)["events"]].count("jump") == 1


def test_keyboard_controls(open_page):
    page = open_page()
    page.keyboard.press("Enter")
    s = h.snap(page)
    assert s["phase"] == "playing" and s["events"][0]["type"] == "start"
    # ArrowRight holds right; releasing stops acceleration
    page.keyboard.down("ArrowRight")
    h.step(page, 10)
    s = h.snap(page)
    assert s["input"]["right"] is True and s["player"]["vx"] == 132.0
    page.keyboard.up("ArrowRight")
    h.step(page, 8)
    s = h.snap(page)
    assert s["input"]["right"] is False and s["player"]["vx"] == 0
    # A = left
    page.keyboard.down("a")
    h.step(page, 8)
    s = h.snap(page)
    assert s["input"]["left"] is True and s["player"]["vx"] < 0
    page.keyboard.up("a")
    h.step(page, 10)
    # Space = jump
    page.keyboard.down("Space")
    h.step(page, 1)
    s = h.snap(page)
    assert s["input"]["jump"] is True
    assert [e["type"] for e in s["events"]].count("jump") == 1
    page.keyboard.up("Space")
    h.step(page, 1)
    assert h.snap(page)["input"]["jump"] is False
    # D = right, then P pauses, P resumes, R restarts
    page.keyboard.down("d")
    h.step(page, 6)
    assert h.snap(page)["input"]["right"] is True
    page.keyboard.up("d")
    page.keyboard.press("p")
    assert h.snap(page)["phase"] == "paused"
    page.keyboard.press("p")
    assert h.snap(page)["phase"] == "playing"
    page.keyboard.press("Escape")
    assert h.snap(page)["phase"] == "paused"
    page.keyboard.press("Enter")
    assert h.snap(page)["phase"] == "playing"
    page.keyboard.press("r")
    s = h.snap(page)
    assert s["phase"] == "playing" and s["tick"] == 0 and s["events"][0]["type"] == "restart"


def test_sound_toggle_persists_and_aria(open_page):
    page = open_page()
    s = h.snap(page)
    assert s["soundOn"] is True
    assert h.attr(page, "btn-sound", "aria-pressed") == "true"
    page.locator('[data-testid="btn-sound"]').click()
    s = h.snap(page)
    assert s["soundOn"] is False
    assert h.attr(page, "btn-sound", "aria-pressed") == "false"
    assert h.attr(page, "btn-sound", "data-sound") == "off"
    assert page.evaluate("() => localStorage.getItem('eavesPost.sound')") == "0"
    page.reload(wait_until="load")
    page.wait_for_function("() => window.__EAVES__ && window.__EAVES_READY__", timeout=15000)
    s = h.snap(page)
    assert s["soundOn"] is False
    assert h.attr(page, "btn-sound", "aria-pressed") == "false"
    page.keyboard.press("m")
    s = h.snap(page)
    assert s["soundOn"] is True
    assert page.evaluate("() => localStorage.getItem('eavesPost.sound')") == "1"
    page.reload(wait_until="load")
    page.wait_for_function("() => window.__EAVES__ && window.__EAVES_READY__", timeout=15000)
    assert h.snap(page)["soundOn"] is True


def test_best_persist_and_low_score_does_not_overwrite(open_page):
    page = open_page()
    r = h.full_run(page)
    assert r["snap"]["best"] == 3300
    assert page.evaluate("() => localStorage.getItem('eavesPost.best')") == "3300"
    page.reload(wait_until="load")
    page.wait_for_function("() => window.__EAVES__ && window.__EAVES_READY__", timeout=15000)
    s = h.snap(page)
    assert s["best"] == 3300 and s["score"] == 0 and s["phase"] == "idle"
    assert h.text(page, "hud-best") == "003300"
    assert h.text(page, "hud-score") == "000000"
    # clear the first roof without letters: +500 < 3300, best must not move backwards
    h.load(page, {"level": 0, "score": 0, "player": {"x": 435, "y": 142}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["phase"] == "levelclear" and s["score"] == 500 and s["best"] == 3300
    assert page.evaluate("() => localStorage.getItem('eavesPost.best')") == "3300"
    assert h.text(page, "hud-best") == "003300"
    page.locator('[data-testid="btn-start"]').click()
    assert h.snap(page)["levelId"] == "awning-row"
    h.restart(page)
    s = h.snap(page)
    assert s["phase"] == "playing" and s["best"] == 3300 and s["score"] == 0
    assert page.evaluate("() => localStorage.getItem('eavesPost.best')") == "3300"


def test_mobile_touch_controls(open_page):
    page = open_page(viewport=(390, 844), mobile=True)
    for t in ("touch-controls", "touch-left", "touch-right", "touch-jump"):
        assert h.visible(page, t), f"{t} must be visible on mobile"
    assert not h.visible(page, "rail")
    # touch jump starts the game from idle
    _pointer(page, "touch-jump", "pointerdown")
    s = h.snap(page)
    assert s["phase"] == "playing" and s["tick"] == 0
    _pointer(page, "touch-jump", "pointerup")
    h.step(page, 2)
    # left
    _pointer(page, "touch-left", "pointerdown")
    h.step(page, 8)
    s = h.snap(page)
    assert s["input"]["left"] is True and s["player"]["vx"] < 0
    _pointer(page, "touch-left", "pointerup")
    h.step(page, 10)
    s = h.snap(page)
    assert s["input"]["left"] is False and s["player"]["vx"] == 0
    # right
    _pointer(page, "touch-right", "pointerdown")
    h.step(page, 8)
    s = h.snap(page)
    assert s["input"]["right"] is True and s["player"]["vx"] > 80, "air control accelerates to the right"
    _pointer(page, "touch-right", "pointerup")
    # jump
    h.step(page, 6)
    before = [e for e in h.snap(page)["events"] if e["type"] == "jump"]
    _pointer(page, "touch-jump", "pointerdown")
    h.step(page, 1)
    s = h.snap(page)
    assert s["player"]["vy"] == -265 or s["player"]["vy"] < 0
    after = [e for e in s["events"] if e["type"] == "jump"]
    assert len(after) == len(before) + 1, "touch jump must fire a jump"
    _pointer(page, "touch-jump", "pointerup")
    h.step(page, 1)
    assert h.snap(page)["input"]["jump"] is False
