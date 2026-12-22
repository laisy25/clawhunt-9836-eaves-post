"""Input plans + oracle scenarios for the EAVES POST verifier.

Plans are lists of [ticks, held_keys] segments (R=right, L=left, J=jump); the
keys are held for the whole segment (press on the first tick, release on the
first tick where they are no longer requested). The full plan clears all three
roofs with three letters each and no damage, then lets the intermission run out
so victory fires exactly 1086 ticks after `startGame()`.
"""
from __future__ import annotations

L1_PLAN = [[37, "R"], [26, "RJ"], [44, "R"], [26, "RJ"], [19, "R"], [26, "RJ"], [8, "R"], [26, "RJ"], [19, "R"]]
L2_PLAN = [[34, "R"], [26, "RJ"], [82, "R"], [26, "RJ"], [12, "R"], [26, "RJ"], [4, "R"]]
L3_PLAN = [[100, ""], [34, "R"], [26, "RJ"], [104, ""], [26, "RJ"], [46, "R"], [26, "RJ"], [3, "R"], [10, "RJ"]]
WAIT90 = [[90, ""]]
FULL_PLAN = L1_PLAN + WAIT90 + L2_PLAN + WAIT90 + L3_PLAN + WAIT90

FULL_TICKS = 1086
FULL_SCORE = 3300
FULL_TIME = 816
EXPECTED_CLEARS = [("tile-lane", 231), ("awning-row", 210), ("clock-roof", 375)]


def _ticks(n, keys=""):
    return ["ticks", n, keys]


ORACLE_CASES = [
    {
        "name": "fall-respawn-checkpoint",
        "setup": {"level": 0, "checkpoints": ["cp1"], "player": {"x": 130, "y": 210}},
        "actions": [_ticks(40)],
    },
    {
        "name": "letter-and-checkpoint-ledger",
        "setup": {"level": 0, "letters": ["L1"], "player": {"x": 292, "y": 140}},
        "actions": [_ticks(1)],
    },
    {
        "name": "crow-hurt-respawn",
        "setup": {"level": 1, "timeTicks": 0, "player": {"x": 398, "y": 114}},
        "actions": [_ticks(1)],
    },
    {
        "name": "crow-last-heart-gameover",
        "setup": {"level": 1, "timeTicks": 0, "hearts": 1, "score": 1500, "player": {"x": 398, "y": 114}},
        "actions": [_ticks(1)],
    },
    {
        "name": "partial-clear-then-auto-next-roof",
        "setup": {"level": 0, "score": 100, "letters": ["L1"], "player": {"x": 435, "y": 142}, "timeTicks": 50},
        "actions": [_ticks(91)],
    },
    {
        "name": "perfect-clear-then-victory",
        "setup": {
            "level": 2, "score": 2500, "letters": ["L1", "L2", "L3"], "checkpoints": ["cp1", "cp2"],
            "player": {"x": 430, "y": 100}, "timeTicks": 360, "totalTimeTicks": 760,
        },
        "actions": [["press", "right"], _ticks(8), ["press", "start"]],
    },
    {
        "name": "perfect-clear-then-intermission-start",
        "setup": {"level": 1, "score": 300, "letters": ["L1", "L2", "L3"], "player": {"x": 442, "y": 114}, "timeTicks": 252},
        "actions": [_ticks(91)],
    },
    {
        "name": "restart-resets-ledger",
        "setup": {"start": True},
        "actions": [["press", "right"], _ticks(20), ["restart"], _ticks(10)],
    },
    {
        "name": "pause-resume-ledger",
        "setup": {"start": True},
        "actions": [_ticks(10), ["press", "pause"], _ticks(5), ["press", "pause"], _ticks(5)],
    },
    {
        "name": "full-three-roof-run",
        "setup": {"start": True},
        "actions": [_ticks(n, keys) for n, keys in FULL_PLAN],
    },
]
