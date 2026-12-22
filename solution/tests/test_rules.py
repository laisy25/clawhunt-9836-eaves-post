"""Deterministic rules: movement, jumping, springs, moving platforms, crumbles,
letters, checkpoints, damage, scoring, clearing, intermission, victory."""
from __future__ import annotations

import eaves_helpers as h


def _event_types(s):
    return [e["type"] for e in s["events"]]


def _new_game(page):
    h.start_game(page)
    return h.snap(page)


def test_start_game_initial_state(open_page):
    page = open_page()
    s = _new_game(page)
    assert s["phase"] == "playing" and s["tick"] == 0 and s["timeTicks"] == 0
    assert s["score"] == 0 and s["best"] == 0 and s["hearts"] == 3
    assert s["levelIndex"] == 0 and s["levelId"] == "tile-lane"
    assert s["letters"] == [] and s["checkpoints"] == []
    assert s["player"]["x"] == 24 and s["player"]["y"] == 202
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "p1"
    assert s["player"]["coyoteTicks"] == 6
    assert s["events"] == [{"tick": 0, "type": "start"}]
    assert s["lastEvent"] == "start" and s["progress"] == 0


def test_run_acceleration_and_max_speed(open_page):
    page = open_page()
    _new_game(page)
    assert h.press(page, "right") is True
    h.step(page, 9)
    s = h.snap(page)
    assert s["player"]["vx"] == 132.0, s["player"]["vx"]
    assert s["player"]["x"] > 34.0
    x0 = s["player"]["x"]
    h.step(page, 10)
    s = h.snap(page)
    assert s["player"]["vx"] == 132.0
    assert abs((s["player"]["x"] - x0) - 22.0) < 0.01, "max run speed is 132 px/s = 2.2 px/tick"


def test_friction_stops_player(open_page):
    page = open_page()
    _new_game(page)
    h.press(page, "right")
    h.step(page, 12)
    assert h.release(page, "right") is True
    h.step(page, 8)
    s = h.snap(page)
    assert s["player"]["vx"] == 0, s["player"]["vx"]
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "p1"


def test_full_jump_apex_and_event(open_page):
    page = open_page()
    h.load(page, {"level": 0})
    assert h.press(page, "jump") is True
    h.step(page, 1)
    s = h.snap(page)
    assert [e["type"] for e in s["events"]] == ["scenario", "jump"]
    jump = s["events"][-1]
    assert jump["tick"] == 1 and jump["vy"] == -280
    assert s["player"]["vy"] == -265 and abs(s["player"]["y"] - (202 - 265 / 60)) < 0.01
    assert s["player"]["onGround"] is False and s["player"]["jumpBufferTicks"] == 0
    min_y = s["player"]["y"]
    for _ in range(44):
        h.step(page, 1)
        min_y = min(min_y, h.snap(page)["player"]["y"])
    s = h.snap(page)
    rise = 202 - min_y
    assert 40.0 <= rise <= 42.0, f"full-jump apex rise {rise:.2f}px outside [40,42]"
    assert s["player"]["onGround"] is True and s["player"]["y"] == 202
    assert s["player"]["ground"] == "p1"
    h.release(page, "jump")


def test_jump_cut_short_hop(open_page):
    page = open_page()
    h.load(page, {"level": 0})
    h.press(page, "jump")
    h.step(page, 1)
    assert h.release(page, "jump") is True
    h.step(page, 1)
    s = h.snap(page)
    assert s["player"]["vy"] == -105, f"released jump must be cut to -120 then gravity: {s['player']['vy']}"
    min_y = s["player"]["y"]
    for _ in range(30):
        h.step(page, 1)
        min_y = min(min_y, h.snap(page)["player"]["y"])
    rise = 202 - min_y
    assert 10.0 <= rise <= 13.0, f"tap-hop rise {rise:.2f}px outside [10,13]"


def test_gravity_and_air_velocity(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 190, "y": 150, "vy": 0}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["player"]["vy"] == 15 and s["player"]["y"] > 150
    h.step(page, 1)
    assert h.snap(page)["player"]["vy"] == 30
    # fall speed is capped at maxFall 520
    h.load(page, {"level": 0, "player": {"x": 140, "y": 60, "vy": 520}})
    h.step(page, 1)
    assert h.snap(page)["player"]["vy"] == 520


def test_coyote_time_window(open_page):
    page = open_page()

    def walk_off():
        h.load(page, {"level": 0})
        for _ in range(120):
            h.press(page, "right")
            h.step(page, 1)
            s = h.snap(page)
            if not s["player"]["onGround"] and s["player"]["x"] > 100:
                return s
        raise AssertionError("never walked off the first roof")

    s = walk_off()
    assert s["player"]["x"] >= 118, s["player"]["x"]
    assert s["player"]["coyoteTicks"] == 6, "coyote budget starts full on the leaving tick"
    h.step(page, 5)
    s = h.snap(page)
    assert s["player"]["coyoteTicks"] == 1
    assert h.press(page, "jump") is True
    h.step(page, 1)
    s = h.snap(page)
    assert _event_types(s).count("jump") == 1, "jump must work on the 6th tick after leaving"
    assert s["player"]["vy"] == -265

    # 7 ticks after leaving the ledge the coyote budget is exhausted.
    s = walk_off()
    h.step(page, 6)
    s = h.snap(page)
    assert s["player"]["coyoteTicks"] == 0
    h.press(page, "jump")
    h.step(page, 1)
    s = h.snap(page)
    assert _event_types(s).count("jump") == 0, "no jump once the coyote budget is gone"
    assert s["player"]["onGround"] is False
    h.release(page, "right")
    h.release(page, "jump")


def test_jump_buffer_window(open_page):
    page = open_page()
    sc = {"level": 0, "player": {"x": 190, "y": 150, "vy": 300}}
    # press 5 ticks before touching down (landing tick = 9) -> jump on the landing tick
    h.load(page, sc)
    h.step(page, 3)
    assert h.press(page, "jump") is True
    h.step(page, 6)
    s = h.snap(page)
    jumps = [e for e in s["events"] if e["type"] == "jump"]
    assert len(jumps) == 1 and jumps[0]["tick"] == 9, f"expected buffered jump at tick 9: {jumps}"
    assert s["player"]["onGround"] is False and s["player"]["vy"] == -280 and s["player"]["y"] == 202
    assert s["player"]["jumpBufferTicks"] == 0

    # press 6 ticks before touching down -> buffer expired, no jump
    h.load(page, sc)
    h.step(page, 2)
    h.press(page, "jump")
    h.step(page, 7)
    s = h.snap(page)
    assert _event_types(s).count("jump") == 0, "buffer must expire after 5 ticks"
    assert s["player"]["onGround"] is True and s["player"]["y"] == 202
    assert s["player"]["jumpBufferTicks"] == 0
    h.release(page, "jump")


def test_no_double_jump_in_air(open_page):
    page = open_page()
    h.load(page, {"level": 0})
    h.press(page, "jump")
    h.step(page, 3)
    h.release(page, "jump")
    h.press(page, "jump")
    h.step(page, 2)
    s = h.snap(page)
    assert _event_types(s).count("jump") == 1, "pressing jump in mid-air must not double jump"
    h.release(page, "jump")
    for _ in range(45):
        h.step(page, 1)
        s = h.snap(page)
        if s["player"]["onGround"]:
            break
    assert s["player"]["onGround"] is True
    assert _event_types(s).count("jump") == 1, "the stale buffer must not fire after a long fall"


def test_one_way_pass_through_and_land(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 380, "y": 142}})
    h.press(page, "right")
    h.press(page, "jump")
    h.step(page, 20)
    s = h.snap(page)
    assert 372 <= s["player"]["x"] <= 448, f"player should be over the awning: x={s['player']['x']}"
    assert s["player"]["onGround"] is False
    assert s["player"]["y"] < 120, f"should have passed through the one-way awning from below: y={s['player']['y']}"
    h.step(page, 10)
    s = h.snap(page)
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "w1"
    assert s["player"]["y"] == 106, f"standing on awning y=124 -> player y=106, got {s['player']['y']}"
    h.release(page, "right")
    h.release(page, "jump")


def test_spring_bounce_height(open_page):
    page = open_page()
    h.load(page, {"level": 1, "player": {"x": 200, "y": 207}})
    h.step(page, 1)
    s = h.snap(page)
    assert [e["type"] for e in s["events"]] == ["scenario", "spring"]
    spring = s["events"][-1]
    assert spring["id"] == "s1" and spring["vy"] == -430 and spring["tick"] == 1
    assert s["player"]["vy"] == -430 and s["player"]["y"] == 207 and s["player"]["onGround"] is False
    h.step(page, 1)
    s = h.snap(page)
    assert s["player"]["vy"] == -415, "spring bounce must not be treated as a cuttable jump"
    assert s["player"]["y"] < 201
    min_y = 207
    for _ in range(38):
        h.step(page, 1)
        min_y = min(min_y, h.snap(page)["player"]["y"])
    rise = 207 - min_y
    assert 97.5 <= rise <= 101.0, f"spring rise {rise:.2f}px outside [97.5,101]"
    assert _event_types(h.snap(page)).count("spring") == 1, "spring fires exactly once per landing"


def test_spring_triggered_by_running_over_pad(open_page):
    page = open_page()
    h.load(page, {"level": 1, "player": {"x": 160, "y": 207}})
    h.press(page, "right")
    h.step(page, 14)
    s = h.snap(page)
    assert _event_types(s).count("spring") == 1, "running across the pad must bounce"
    assert s["events"][-1]["tick"] == 14 and s["events"][-1]["id"] == "s1"
    assert s["player"]["onGround"] is False and s["player"]["vy"] == -430
    h.step(page, 36)
    s = h.snap(page)
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "p3", "bounce lands on the upper roof"
    assert s["player"]["y"] == 114
    assert s["player"]["x"] > 250
    h.release(page, "right")


def test_moving_platform_carries_standing_player(open_page):
    page = open_page()
    h.load(page, {"level": 2, "player": {"x": 150, "y": 198}, "timeTicks": 0})
    s = h.snap(page)
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "m1"
    h.step(page, 90)
    s = h.snap(page)
    assert s["player"]["ground"] == "m1" and s["player"]["y"] == 198
    assert abs(s["player"]["x"] - 202.0) < 0.02, f"m1 reaches x=186 at tick 90; player offset 16 -> 202, got {s['player']['x']}"
    h.step(page, 20)
    s = h.snap(page)
    assert abs(s["player"]["x"] - 190.4444) < 0.05, f"carry back: {s['player']['x']}"
    h.step(page, 70)
    s = h.snap(page)
    assert s["tick"] == 180
    assert abs(s["player"]["x"] - 150.0) < 0.05, "at tick 180 the platform is back at its start; player offset 16 -> 150"
    assert s["player"]["ground"] == "m1"


def test_jump_off_moving_platform(open_page):
    page = open_page()
    h.load(page, {"level": 2, "player": {"x": 150, "y": 198}, "timeTicks": 0})
    h.step(page, 50)
    s = h.snap(page)
    assert s["player"]["ground"] == "m1"
    assert h.press(page, "jump") is True
    h.step(page, 1)
    s = h.snap(page)
    jumps = [e for e in s["events"] if e["type"] == "jump"]
    assert len(jumps) == 1 and jumps[0]["tick"] == 51
    assert s["player"]["onGround"] is False and s["player"]["ground"] is None
    assert s["player"]["y"] < 198 and s["player"]["vy"] == -265
    h.release(page, "jump")


def test_crumble_breaks_after_break_ticks(open_page):
    page = open_page()
    h.load(page, {"level": 1, "player": {"x": 335, "y": 114}})
    s = h.snap(page)
    assert s["player"]["ground"] == "c1" and s["crumbles"][0]["state"] == "intact"
    h.step(page, 23)
    s = h.snap(page)
    c = s["crumbles"][0]
    assert c["state"] == "cracking" and c["timer"] == 23 and c["respawnTimer"] == 0
    assert s["player"]["onGround"] is True and s["player"]["y"] == 114
    assert _event_types(s).count("crumble") == 0
    h.step(page, 1)
    s = h.snap(page)
    c = s["crumbles"][0]
    assert c["state"] == "broken" and c["timer"] == 0 and c["respawnTimer"] == 180
    crumble = [e for e in s["events"] if e["type"] == "crumble"]
    assert len(crumble) == 1 and crumble[0]["tick"] == 24 and crumble[0]["id"] == "c1"
    assert s["player"]["onGround"] is False and s["player"]["ground"] is None
    h.step(page, 1)
    s = h.snap(page)
    assert s["player"]["y"] > 114 and s["crumbles"][0]["respawnTimer"] == 179


def test_crumble_restores_after_respawn_ticks(open_page):
    page = open_page()
    h.load(page, {"level": 1, "player": {"x": 335, "y": 114}})
    h.step(page, 24)
    assert h.snap(page)["crumbles"][0]["state"] == "broken"
    h.step(page, 179)
    s = h.snap(page)
    assert s["crumbles"][0]["state"] == "broken" and s["crumbles"][0]["respawnTimer"] == 1
    assert s["player"]["ground"] == "p5" and s["player"]["y"] == 222, "the lower alley roof catches the fall"
    h.step(page, 1)
    s = h.snap(page)
    c = s["crumbles"][0]
    assert c["state"] == "intact" and c["timer"] == 0 and c["respawnTimer"] == 0
    restored = [e for e in s["events"] if e["type"] == "crumble_restore"]
    assert len(restored) == 1 and restored[0]["tick"] == 204 and restored[0]["id"] == "c1"
    assert _event_types(s).count("crumble") == 1, "does not re-break while nobody stands on it"
    assert s["hearts"] == 3


def test_crumble_resets_on_respawn(open_page):
    page = open_page()
    h.load(page, {"level": 1, "checkpoints": ["cp1"], "player": {"x": 335, "y": 114}})
    h.step(page, 24)
    assert h.snap(page)["crumbles"][0]["state"] == "broken"
    h.press(page, "left")
    s = None
    for _ in range(150):
        h.step(page, 1)
        s = h.snap(page)
        if s["lastEvent"] == "respawn":
            break
    assert s is not None and s["lastEvent"] == "respawn", "walking off the lower roof should eventually respawn the player"
    assert s["hearts"] == 2
    assert s["player"]["x"] == 392 and s["player"]["y"] == 114, "respawn at cp1 (392,114)"
    assert s["crumbles"][0]["state"] == "intact" and s["crumbles"][0]["respawnTimer"] == 0
    hurt = [e for e in s["events"] if e["type"] == "hurt"]
    assert len(hurt) == 1 and hurt[0]["reason"] == "fall" and hurt[0]["hearts"] == 2
    respawn = [e for e in s["events"] if e["type"] == "respawn"]
    assert len(respawn) == 1 and respawn[0]["checkpoint"] == "cp1"
    assert s["toast"] == {"text": "FELL · -1 HEART", "ticks": 90}
    assert s["player"]["invulnTicks"] == 45
    h.release(page, "left")


def test_letter_collect_score_best_toast(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 143, "y": 186}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["letters"] == ["L1"] and s["score"] == 100 and s["best"] == 100
    letters = [e for e in s["events"] if e["type"] == "letter"]
    assert len(letters) == 1
    ev = letters[0]
    assert ev == {"tick": 1, "type": "letter", "id": "L1", "count": 1, "total": 3, "score": 100, "best": 100}
    assert s["toast"] == {"text": "LETTER 1/3", "ticks": 90}
    assert s["lastEvent"] == "letter"


def test_letters_are_unique_and_counted(open_page):
    page = open_page()
    h.load(page, {"level": 0, "letters": ["L1"], "player": {"x": 292, "y": 140}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["letters"] == ["L1", "L2"], s["letters"]
    assert s["score"] == 100
    assert s["toast"]["text"] == "LETTER 2/3" and s["toast"]["ticks"] == 90
    h.step(page, 6)
    s = h.snap(page)
    assert s["letters"] == ["L1", "L2"], "re-touching the same letter must not score twice"
    assert [e for e in s["events"] if e["type"] == "letter"][-1]["count"] == 2
    assert _event_types(s).count("letter") == 1
    # third letter above the awning
    h.load(page, {"level": 0, "letters": ["L1", "L2"], "player": {"x": 414, "y": 98}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["letters"] == ["L1", "L2", "L3"]
    assert s["toast"]["text"] == "LETTER 3/3"
    assert [e for e in s["events"] if e["type"] == "letter"][-1]["count"] == 3
    assert s["score"] == 100, "scenario score 0 + one collected letter = 100"


def test_checkpoint_activation(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 288, "y": 172}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["checkpoints"] == ["cp1"] and s["checkpoint"] == "cp1"
    cps = [e for e in s["events"] if e["type"] == "checkpoint"]
    assert len(cps) == 1 and cps[0]["id"] == "cp1" and cps[0]["tick"] == 1
    assert s["toast"] == {"text": "CHECKPOINT SET", "ticks": 90}
    h.step(page, 3)
    assert _event_types(h.snap(page)).count("checkpoint") == 1, "checkpoint fires once"
    # just outside the activation box: no trigger
    h.load(page, {"level": 0, "player": {"x": 320, "y": 172}})
    h.step(page, 1)
    assert h.snap(page)["checkpoints"] == []


def test_fall_respawn_at_checkpoint(open_page):
    page = open_page()
    h.load(page, {"level": 0, "checkpoints": ["cp1"], "player": {"x": 130, "y": 210}})
    h.step(page, 26)
    assert h.snap(page)["lastEvent"] != "hurt", "deathY is 300; 26 ticks is not enough yet"
    h.step(page, 1)
    s = h.snap(page)
    assert s["hearts"] == 2 and s["phase"] == "playing"
    hurt = [e for e in s["events"] if e["type"] == "hurt"]
    respawn = [e for e in s["events"] if e["type"] == "respawn"]
    assert len(hurt) == 1 and hurt[0]["tick"] == 27 and hurt[0]["reason"] == "fall" and hurt[0]["hearts"] == 2
    assert len(respawn) == 1 and respawn[0]["tick"] == 27 and respawn[0]["x"] == 288 and respawn[0]["y"] == 172
    assert respawn[0]["checkpoint"] == "cp1"
    assert s["player"]["x"] == 288 and s["player"]["y"] == 172
    assert s["player"]["vx"] == 0 and s["player"]["vy"] == 0
    assert s["player"]["invulnTicks"] == 45
    assert s["checkpoints"] == ["cp1"]
    assert s["toast"] == {"text": "FELL · -1 HEART", "ticks": 90}
    assert s["lastEvent"] == "respawn"


def test_fall_without_checkpoint_respawns_at_spawn(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 130, "y": 210}})
    h.step(page, 27)
    s = h.snap(page)
    respawn = [e for e in s["events"] if e["type"] == "respawn"]
    assert len(respawn) == 1 and respawn[0]["x"] == 24 and respawn[0]["y"] == 202
    assert respawn[0]["checkpoint"] is None
    assert s["player"]["x"] == 24 and s["player"]["y"] == 202
    assert s["player"]["onGround"] is True and s["player"]["ground"] == "p1"
    assert s["hearts"] == 2


def test_crow_hit_respawns_at_checkpoint(open_page):
    page = open_page()
    h.load(page, {"level": 1, "timeTicks": 0, "player": {"x": 398, "y": 114}})
    h.step(page, 1)
    s = h.snap(page)
    types = _event_types(s)
    assert types == ["scenario", "checkpoint", "hurt", "respawn"], types
    hurt = s["events"][2]
    respawn = s["events"][3]
    assert hurt["reason"] == "crow" and hurt["hearts"] == 2 and hurt["tick"] == 1
    assert respawn["checkpoint"] == "cp1" and respawn["x"] == 392 and respawn["y"] == 114
    assert s["checkpoints"] == ["cp1"] and s["checkpoint"] == "cp1"
    assert s["hearts"] == 2
    assert s["player"]["x"] == 392 and s["player"]["y"] == 114
    assert s["player"]["invulnTicks"] == 45
    assert s["toast"] == {"text": "CROW! · -1 HEART", "ticks": 90}
    assert s["crows"][0]["id"] == "crow1" and s["crows"][0]["y"] == 124
    assert abs(s["crows"][0]["x"] - 398.6333) < 0.01, "crow starts at A=(398,124) and moves 38/60 px per tick"


def test_invulnerability_window(open_page):
    page = open_page()
    h.load(page, {"level": 1, "timeTicks": 0, "player": {"x": 398, "y": 114}, "invulnTicks": 10})
    h.step(page, 10)
    s = h.snap(page)
    assert _event_types(s).count("hurt") == 0, "10 invulnerable ticks are honoured"
    assert s["hearts"] == 3 and s["player"]["invulnTicks"] == 0
    h.step(page, 1)
    s = h.snap(page)
    hurt = [e for e in s["events"] if e["type"] == "hurt"]
    assert len(hurt) == 1 and hurt[0]["tick"] == 11 and hurt[0]["reason"] == "crow"
    assert s["hearts"] == 2 and s["player"]["invulnTicks"] == 45


def test_gameover_on_last_heart_by_crow(open_page):
    page = open_page()
    h.load(page, {"level": 1, "timeTicks": 0, "hearts": 1, "score": 1500, "player": {"x": 398, "y": 114}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["phase"] == "gameover" and s["hearts"] == 0
    assert s["score"] == 1500 and s["best"] == 1500
    hurt = [e for e in s["events"] if e["type"] == "hurt"][0]
    over = [e for e in s["events"] if e["type"] == "game_over"][0]
    assert hurt == {"tick": 1, "type": "hurt", "reason": "crow", "hearts": 0, "x": 398.0, "y": 114.0}
    assert over == {"tick": 1, "type": "game_over", "reason": "crow", "score": 1500, "best": 1500}
    assert s["toast"] == {"text": "", "ticks": 0} and s["lastEvent"] == "game_over"
    assert h.step(page, 5) == 0 and h.snap(page)["tick"] == 1
    assert h.press(page, "left") is False
    assert h.press(page, "jump") is True, "jump/start restarts from gameover"
    s = h.snap(page)
    assert s["phase"] == "playing" and s["score"] == 0 and s["best"] == 1500 and s["levelIndex"] == 0


def test_gameover_on_last_heart_by_fall(open_page):
    page = open_page()
    h.load(page, {"level": 0, "hearts": 1, "score": 1200, "player": {"x": 130, "y": 210}})
    h.step(page, 27)
    s = h.snap(page)
    assert s["phase"] == "gameover" and s["hearts"] == 0
    assert s["player"]["y"] > 300
    over = [e for e in s["events"] if e["type"] == "game_over"]
    assert len(over) == 1 and over[0] == {"tick": 27, "type": "game_over", "reason": "fall", "score": 1200, "best": 1200}
    assert s["lastEvent"] == "game_over" and s["best"] == 1200


def test_clear_bonus_without_all_letters(open_page):
    page = open_page()
    h.load(page, {"level": 0, "score": 100, "letters": ["L1"], "player": {"x": 435, "y": 142}, "timeTicks": 50})
    h.step(page, 1)
    s = h.snap(page)
    assert s["phase"] == "levelclear" and s["score"] == 600 and s["best"] == 600
    clear = [e for e in s["events"] if e["type"] == "clear"]
    assert len(clear) == 1
    assert clear[0] == {
        "tick": 1, "type": "clear", "level": "tile-lane", "letters": 1, "totalLetters": 3,
        "allLetters": False, "timeTicks": 51, "clearBonus": 500, "perfectBonus": 0,
        "bonus": 500, "score": 600, "best": 600,
    }
    assert s["lastClear"] == {
        "level": "tile-lane", "name": "青瓦巷", "letters": 1, "totalLetters": 3,
        "allLetters": False, "timeTicks": 51, "bonus": 500,
    }
    assert s["phaseTimer"] == 90 and s["progress"] == 100
    assert s["toast"] == {"text": "ROOF CLEARED", "ticks": 90}
    assert s["player"]["vx"] == 0 and s["player"]["vy"] == 0


def test_clear_perfect_bonus_with_all_letters(open_page):
    page = open_page()
    h.load(page, {"level": 1, "score": 300, "letters": ["L1", "L2", "L3"], "player": {"x": 442, "y": 114}, "timeTicks": 252})
    h.step(page, 1)
    s = h.snap(page)
    assert s["phase"] == "levelclear"
    clear = [e for e in s["events"] if e["type"] == "clear"][0]
    assert clear["allLetters"] is True and clear["clearBonus"] == 500 and clear["perfectBonus"] == 300
    assert clear["bonus"] == 800 and clear["score"] == 1100 and clear["best"] == 1100
    assert clear["timeTicks"] == 253 and clear["level"] == "awning-row"
    assert s["score"] == 1100 and s["best"] == 1100
    assert s["toast"] == {"text": "PERFECT DELIVERY", "ticks": 90}
    assert s["lastClear"]["letters"] == 3 and s["lastClear"]["totalLetters"] == 3


def test_intermission_auto_advances_after_90_ticks(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 435, "y": 142}})
    h.step(page, 1)
    assert h.snap(page)["phase"] == "levelclear" and h.snap(page)["phaseTimer"] == 90
    h.step(page, 89)
    s = h.snap(page)
    assert s["tick"] == 90 and s["phase"] == "levelclear" and s["phaseTimer"] == 1
    assert s["levelId"] == "tile-lane" and s["timeTicks"] == 1, "level time freezes during intermission"
    h.step(page, 1)
    s = h.snap(page)
    assert s["tick"] == 91 and s["phase"] == "playing"
    assert s["levelIndex"] == 1 and s["levelId"] == "awning-row"
    assert s["timeTicks"] == 0 and s["totalTimeTicks"] == 1
    assert s["player"]["x"] == 24 and s["player"]["y"] == 207
    assert s["letters"] == [] and s["checkpoints"] == [] and s["hearts"] == 3
    assert s["score"] == 500 and s["phaseTimer"] == 0
    assert s["toast"] == {"text": "", "ticks": 0}
    starts = [e for e in s["events"] if e["type"] == "level_start"]
    assert starts == [{"tick": 91, "type": "level_start", "level": "awning-row", "index": 1}]


def test_intermission_can_be_skipped(open_page):
    page = open_page()
    h.load(page, {"level": 0, "player": {"x": 435, "y": 142}})
    h.step(page, 1)
    assert h.press(page, "start") is True
    s = h.snap(page)
    assert s["phase"] == "playing" and s["levelIndex"] == 1
    assert s["tick"] == 1, "skipping does not consume a tick"
    assert s["timeTicks"] == 0 and s["totalTimeTicks"] == 1
    starts = [e for e in s["events"] if e["type"] == "level_start"]
    assert starts[-1]["tick"] == 1 and starts[-1]["level"] == "awning-row"

    # jump also skips the intermission (and does not jump)
    h.load(page, {"level": 0, "player": {"x": 435, "y": 142}})
    h.step(page, 1)
    assert h.press(page, "jump") is True
    s = h.snap(page)
    assert s["phase"] == "playing" and s["levelIndex"] == 1
    assert _event_types(s).count("jump") == 0


def test_victory_after_final_roof(open_page):
    page = open_page()
    h.load(page, {
        "level": 2, "score": 2500, "letters": ["L1", "L2", "L3"], "checkpoints": ["cp1", "cp2"],
        "player": {"x": 430, "y": 100}, "timeTicks": 360, "totalTimeTicks": 760,
    })
    h.press(page, "right")
    h.step(page, 6)
    s = h.snap(page)
    assert s["phase"] == "levelclear" and s["score"] == 3300 and s["best"] == 3300
    assert s["timeTicks"] == 366 and s["totalTimeTicks"] == 766
    h.release(page, "right")
    h.step(page, 89)
    s = h.snap(page)
    assert s["phase"] == "levelclear" and s["phaseTimer"] == 1
    h.step(page, 1)
    s = h.snap(page)
    assert s["phase"] == "victory" and s["lastEvent"] == "victory"
    assert s["score"] == 3300 and s["best"] == 3300
    assert s["totalTimeTicks"] == 766 and s["progress"] == 100 and s["toast"] == {"text": "", "ticks": 0}
    victory = [e for e in s["events"] if e["type"] == "victory"]
    assert victory == [{"tick": 96, "type": "victory", "score": 3300, "best": 3300, "timeTicks": 766}]
    assert h.step(page, 10) == 0
    assert h.press(page, "start") is True
    s = h.snap(page)
    assert s["phase"] == "playing" and s["score"] == 0 and s["best"] == 3300 and s["levelIndex"] == 0


def test_full_run_clears_all_roofs(open_page):
    page = open_page()
    r = h.full_run(page)
    s = r["snap"]
    assert r["ticks"] == h.FULL_TICKS, f"full run took {r['ticks']} ticks, expected {h.FULL_TICKS}"
    assert r["stopped"] is False
    assert s["phase"] == "victory" and s["tick"] == h.FULL_TICKS
    assert s["score"] == h.FULL_SCORE and s["best"] == h.FULL_SCORE
    assert s["hearts"] == 3 and s["totalTimeTicks"] == h.FULL_TIME
    assert s["letters"] == ["L1", "L2", "L3"] and s["levelIndex"] == 2
    types = _event_types(s)
    assert types.count("letter") == 9
    assert types.count("checkpoint") == 4, "cp1, cp1, cp1+cp2"
    assert types.count("spring") == 2
    assert types.count("clear") == 3
    assert types.count("level_start") == 2
    assert types.count("victory") == 1
    assert types.count("jump") == 10, "4 jumps on roof 1 + 3 on roof 2 + 3 on roof 3"
    assert types.count("hurt") == 0 and types.count("game_over") == 0
    clears = [e for e in s["events"] if e["type"] == "clear"]
    assert [(c["level"], c["bonus"], c["timeTicks"]) for c in clears] == [
        ("tile-lane", 800, 231), ("awning-row", 800, 210), ("clock-roof", 800, 375),
    ]
    assert [c["score"] for c in clears] == [1100, 2200, 3300]
    victory = [e for e in s["events"] if e["type"] == "victory"][0]
    assert victory["tick"] == 1086 and victory["timeTicks"] == 816 and victory["score"] == 3300


def test_pause_freezes_simulation(open_page):
    page = open_page()
    _new_game(page)
    h.press(page, "right")
    h.step(page, 10)
    s0 = h.snap(page)
    assert h.set_paused(page, True) is True
    s1 = h.snap(page)
    assert s1["phase"] == "paused" and s1["pausedFrom"] == "playing"
    assert s1["input"] == {"left": False, "right": False, "jump": False}
    assert (s1["tick"], s1["timeTicks"], s1["player"]["x"], s1["player"]["y"]) == (
        s0["tick"], s0["timeTicks"], s0["player"]["x"], s0["player"]["y"])
    assert h.step(page, 5) == 0
    s2 = h.snap(page)
    assert (s2["tick"], s2["timeTicks"], s2["player"]["x"]) == (10, 10, s0["player"]["x"])
    assert h.press(page, "right") is False, "movement input is rejected while paused"
    assert h.set_paused(page, False) is True
    s3 = h.snap(page)
    assert s3["phase"] == "playing" and s3["pausedFrom"] is None
    assert h.step(page, 3) == 3
    s4 = h.snap(page)
    assert s4["tick"] == 13 and s4["timeTicks"] == 13
    pause = [e for e in s4["events"] if e["type"] == "pause"]
    resume = [e for e in s4["events"] if e["type"] == "resume"]
    assert pause == [{"tick": 10, "type": "pause", "from": "playing"}]
    assert resume == [{"tick": 10, "type": "resume", "phase": "playing"}]


def test_pause_guards(open_page):
    page = open_page()
    assert h.set_paused(page, True) is False
    assert h.set_paused(page, False) is False
    _new_game(page)
    assert h.set_paused(page, False) is False, "cannot resume while already playing"
    assert h.set_paused(page, True) is True
    assert h.set_paused(page, True) is False, "cannot pause twice"
    assert h.press(page, "start") is True, "start resumes a paused game"
    s = h.snap(page)
    assert s["phase"] == "playing"
    assert h.set_paused(page, True) is True
    assert h.press(page, "jump") is True, "jump also resumes a paused game"
    s = h.snap(page)
    assert s["phase"] == "playing" and _event_types(s).count("jump") == 0


def test_restart_resets_run_but_keeps_best(open_page):
    page = open_page()
    h.load(page, {"level": 2, "score": 500, "hearts": 2, "checkpoints": ["cp1"], "player": {"x": 300, "y": 100}})
    h.step(page, 5)
    s = h.snap(page)
    assert s["best"] == 500 and s["levelIndex"] == 2
    assert h.press(page, "restart") is True
    s = h.snap(page)
    assert s["phase"] == "playing" and s["tick"] == 0 and s["timeTicks"] == 0 and s["totalTimeTicks"] == 0
    assert s["levelIndex"] == 0 and s["levelId"] == "tile-lane"
    assert s["score"] == 0 and s["best"] == 500
    assert s["hearts"] == 3 and s["letters"] == [] and s["checkpoints"] == []
    assert s["player"]["x"] == 24 and s["player"]["y"] == 202
    assert s["events"] == [{"tick": 0, "type": "restart"}]
    assert s["toast"] == {"text": "", "ticks": 0} and s["lastClear"] is None


def test_best_tracks_score_monotonically(open_page):
    page = open_page()
    _new_game(page)
    h.load(page, {"level": 0, "score": 500})
    assert h.snap(page)["best"] == 500
    h.load(page, {"level": 0, "score": 200})
    assert h.snap(page)["best"] == 500, "a lower score never lowers best"
    h.load(page, {"level": 0, "score": 500, "player": {"x": 143, "y": 186}})
    h.step(page, 1)
    s = h.snap(page)
    assert s["score"] == 600 and s["best"] == 600
    letter = [e for e in s["events"] if e["type"] == "letter"][0]
    assert letter["score"] == 600 and letter["best"] == 600
    # best does not reset on startGame / restart
    h.start_game(page)
    assert h.snap(page)["best"] == 600 and h.snap(page)["score"] == 0
