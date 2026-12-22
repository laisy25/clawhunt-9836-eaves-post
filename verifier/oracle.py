#!/usr/bin/env python3
"""Independent rule-ledger oracle for the EAVES POST reference contract.

The oracle never imports or reads reference-solution code. It takes the data
files (config + levels) plus one initial snapshot, the event log produced
after that snapshot and the final snapshot, then re-derives every rule-level
state transition from the documented tick order:

  * letters (+letterScore, unique), checkpoints, best = max(best, score)
  * hurt → hearts-1; respawn at the latest active checkpoint (or spawn)
  * game over only on the last heart; clear bonus (+perfect bonus when all
    three letters are held); intermission; level_start; victory timing
  * pause/resume alternation and the start/restart reset

Physics/collision is *not* re-simulated (that is covered by the invariant run
in the verifier); the oracle checks that every event and every final ledger
field agrees with the data-driven rules.
"""
from __future__ import annotations


class Oracle:
    def __init__(self, config: dict, levels: dict):
        self.config = config
        self.P = config["physics"]
        self.R = config["rules"]
        self.levels = levels["levels"]
        self.spawn = {lv["id"]: lv["spawn"] for lv in self.levels}

    def replay(self, initial: dict, events: list, final: dict, label: str = "") -> dict:
        errs: list[str] = []

        def err(msg: str) -> None:
            errs.append(f"[{label}] {msg}")

        def eq(got, want, what: str) -> None:
            if got != want:
                err(f"{what}: got {got!r}, expected {want!r}")

        R = self.R
        levels = self.levels
        st = {
            "level": initial["levelIndex"],
            "score": initial["score"],
            "best": initial["best"],
            "hearts": initial["hearts"],
            "letters": list(initial["letters"]),
            "checkpoints": list(initial["checkpoints"]),
            "phase": initial["phase"],
            "lastClear": initial["lastClear"],
            "pending": None,
            "cleared": 0,
            "base_total": initial["totalTimeTicks"] - initial["timeTicks"],
            "last_tick": initial["tick"],
            "last_clear_level": None,
        }
        checked = 0

        def level() -> dict:
            return levels[st["level"]]

        def sorted_ids(ids, pool):
            order = [o["id"] for o in pool]
            return sorted(ids, key=lambda i: order.index(i))

        def last_checkpoint():
            active = set(st["checkpoints"])
            found = None
            for cp in level()["checkpoints"]:
                if cp["id"] in active:
                    found = cp
            return found

        for idx, ev in enumerate(events):
            etype = ev.get("type")
            tick = ev.get("tick")
            if not isinstance(tick, int):
                err(f"event #{idx} {etype!r} has no integer tick: {ev!r}")
                continue
            if etype in ("start", "restart"):
                if tick != 0:
                    err(f"{etype} at tick {tick}, expected 0")
                st.update({
                    "level": 0, "score": 0, "hearts": R["startingHearts"], "letters": [],
                    "checkpoints": [], "phase": "playing", "lastClear": None, "pending": None,
                    "cleared": 0, "base_total": 0, "last_tick": 0, "last_clear_level": None,
                })
                checked += 1
                continue
            if tick < st["last_tick"]:
                err(f"event #{idx} {etype} tick went backwards: {tick} < {st['last_tick']}")
            st["last_tick"] = tick

            if etype in ("scenario", "idle", "jump", "spring", "crumble", "crumble_restore"):
                if etype == "jump":
                    eq(ev.get("vy"), -self.P["jumpVel"], "jump.vy")
                    if not (isinstance(ev.get("x"), (int, float)) and isinstance(ev.get("y"), (int, float))):
                        err(f"jump event lacks x/y: {ev!r}")
                elif etype == "spring":
                    ids = [s["id"] for s in level()["springs"]]
                    if ev.get("id") not in ids:
                        err(f"spring event for unknown pad {ev.get('id')!r}")
                    eq(ev.get("vy"), -self.P["springVel"], "spring.vy")
                    sp = next((s for s in level()["springs"] if s["id"] == ev.get("id")), None)
                    if sp and (ev.get("x"), ev.get("y")) != (sp["x"], sp["y"]):
                        err(f"spring event x/y {ev.get('x')},{ev.get('y')} != data {sp['x']},{sp['y']}")
                elif etype in ("crumble", "crumble_restore"):
                    ids = [c["id"] for c in level()["crumbles"]]
                    if ev.get("id") not in ids:
                        err(f"{etype} event for unknown tile {ev.get('id')!r}")
                checked += 1
                continue

            if st["phase"] == "gameover":
                err(f"event {etype!r} after game_over — game over must be terminal")
                continue
            if st["phase"] == "victory":
                err(f"event {etype!r} after victory — victory must be terminal")
                continue

            if etype == "letter":
                lv = level()
                ids = [l["id"] for l in lv["letters"]]
                lid = ev.get("id")
                if lid not in ids:
                    err(f"letter event for unknown id {lid!r}")
                    continue
                if lid in st["letters"]:
                    err(f"letter {lid} collected twice")
                    continue
                st["letters"] = sorted_ids(st["letters"] + [lid], lv["letters"])
                new_score = st["score"] + R["letterScore"]
                new_best = max(st["best"], new_score)
                st["score"], st["best"] = new_score, new_best
                eq(ev.get("count"), len(st["letters"]), "letter.count")
                eq(ev.get("total"), len(ids), "letter.total")
                eq(ev.get("score"), new_score, "letter.score")
                eq(ev.get("best"), new_best, "letter.best")

            elif etype == "checkpoint":
                lv = level()
                ids = [c["id"] for c in lv["checkpoints"]]
                cid = ev.get("id")
                if cid not in ids:
                    err(f"checkpoint event for unknown id {cid!r}")
                    continue
                if cid in st["checkpoints"]:
                    err(f"checkpoint {cid} activated twice")
                    continue
                st["checkpoints"] = sorted_ids(st["checkpoints"] + [cid], lv["checkpoints"])
                eq(ev.get("checkpoints"), st["checkpoints"], "checkpoint.checkpoints")

            elif etype == "hurt":
                if st["phase"] != "playing":
                    err(f"hurt while phase={st['phase']}")
                eq(ev.get("reason") in ("fall", "crow"), True, "hurt.reason is fall|crow")
                eq(ev.get("hearts"), st["hearts"] - 1, "hurt.hearts")
                st["hearts"] = ev.get("hearts")
                st["pending"] = {"tick": tick, "reason": ev.get("reason")}

            elif etype == "respawn":
                pend = st["pending"]
                if pend is None:
                    err("respawn without a preceding hurt")
                    continue
                eq(ev.get("tick"), pend["tick"], "respawn.tick == hurt.tick")
                eq(ev.get("reason"), pend["reason"], "respawn.reason")
                cp = last_checkpoint()
                want = {"x": cp["x"], "y": cp["y"], "checkpoint": cp["id"]} if cp else {
                    "x": level()["spawn"]["x"], "y": level()["spawn"]["y"], "checkpoint": None,
                }
                for k, v in want.items():
                    eq(ev.get(k), v, f"respawn.{k}")
                st["pending"] = None
                st["phase"] = "playing"

            elif etype == "game_over":
                pend = st["pending"]
                if pend is None:
                    err("game_over without a preceding hurt")
                else:
                    eq(ev.get("tick"), pend["tick"], "game_over.tick == hurt.tick")
                    eq(ev.get("reason"), pend["reason"], "game_over.reason")
                eq(ev.get("hearts", st["hearts"]), 0, "game_over.hearts")
                eq(st["hearts"], 0, "hearts before game_over")
                eq(ev.get("score"), st["score"], "game_over.score")
                eq(ev.get("best"), max(st["best"], st["score"]), "game_over.best")
                st["best"] = max(st["best"], st["score"])
                st["phase"] = "gameover"
                st["pending"] = None

            elif etype == "clear":
                lv = level()
                all_letters = len(st["letters"]) == len(lv["letters"])
                perfect = R["perfectBonus"] if all_letters else 0
                bonus = R["clearBonus"] + perfect
                new_score = st["score"] + bonus
                new_best = max(st["best"], new_score)
                eq(ev.get("level"), lv["id"], "clear.level")
                eq(ev.get("letters"), len(st["letters"]), "clear.letters")
                eq(ev.get("totalLetters"), len(lv["letters"]), "clear.totalLetters")
                eq(ev.get("allLetters"), all_letters, "clear.allLetters")
                eq(ev.get("clearBonus"), R["clearBonus"], "clear.clearBonus")
                eq(ev.get("perfectBonus"), perfect, "clear.perfectBonus")
                eq(ev.get("bonus"), bonus, "clear.bonus")
                eq(ev.get("score"), new_score, "clear.score")
                eq(ev.get("best"), new_best, "clear.best")
                st["score"], st["best"] = new_score, new_best
                st["lastClear"] = {
                    "level": lv["id"], "name": lv["name"], "letters": len(st["letters"]),
                    "totalLetters": len(lv["letters"]), "allLetters": all_letters,
                    "timeTicks": ev.get("timeTicks"), "bonus": bonus,
                }
                st["base_total"] += ev.get("timeTicks", 0)
                st["cleared"] += 1
                st["last_clear_level"] = lv["id"]
                st["phase"] = "levelclear"
                st["pending"] = None

            elif etype == "level_start":
                nxt = st["level"] + 1
                if nxt >= len(levels):
                    err("level_start beyond the last roof")
                    continue
                eq(ev.get("index"), nxt, "level_start.index")
                eq(ev.get("level"), levels[nxt]["id"], "level_start.level")
                st["level"] = nxt
                st["letters"] = []
                st["checkpoints"] = []
                st["phase"] = "playing"
                st["pending"] = None

            elif etype == "victory":
                if st["last_clear_level"] != levels[-1]["id"]:
                    err("victory without clearing the final roof")
                eq(ev.get("score"), st["score"], "victory.score")
                eq(ev.get("best"), max(st["best"], st["score"]), "victory.best")
                eq(ev.get("timeTicks"), st["base_total"], "victory.timeTicks == sum of roof times")
                st["best"] = max(st["best"], st["score"])
                st["phase"] = "victory"

            elif etype == "pause":
                if st["phase"] != "playing":
                    err(f"pause from phase={st['phase']}")
                eq(ev.get("from"), "playing", "pause.from")
                st["phase"] = "paused"

            elif etype == "resume":
                if st["phase"] != "paused":
                    err(f"resume from phase={st['phase']}")
                eq(ev.get("phase"), "playing", "resume.phase")
                st["phase"] = "playing"

            else:
                err(f"unknown event type {etype!r}")
                continue
            checked += 1

        # ── final state compare ──
        eq(final.get("phase"), st["phase"], "final.phase")
        eq(final.get("score"), st["score"], "final.score")
        eq(final.get("best"), max(st["best"], st["score"]), "final.best")
        eq(final.get("hearts"), st["hearts"], "final.hearts")
        eq(final.get("letters"), st["letters"], "final.letters")
        eq(final.get("checkpoints"), st["checkpoints"], "final.checkpoints")
        eq(final.get("levelIndex"), st["level"], "final.levelIndex")
        eq(final.get("lastClear"), st["lastClear"], "final.lastClear")
        eq(final.get("lastEvent"), events[-1]["type"] if events else initial["lastEvent"], "final.lastEvent")
        if final.get("phase") in ("levelclear", "victory"):
            eq(final.get("progress"), 100, "final.progress at clear/victory")
        if final.get("phase") == "gameover":
            eq(final.get("hearts"), 0, "final.hearts at gameover")
        # time accounting
        if st["phase"] in ("levelclear", "victory"):
            want_total = st["base_total"]
        else:
            want_total = st["base_total"] + final.get("timeTicks", 0)
        eq(final.get("totalTimeTicks"), want_total, "final.totalTimeTicks")
        if final.get("phase") == "playing":
            eq(final.get("pausedFrom"), None, "final.pausedFrom")

        return {
            "ok": not errs,
            "label": label,
            "events_checked": checked,
            "letters": len(st["letters"]),
            "clears": st["cleared"],
            "errors": errs[:24],
            "error_count": len(errs),
        }
