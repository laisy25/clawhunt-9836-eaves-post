#!/usr/bin/env python3
"""Mutation check for the EAVES POST verifier (ClawHunt #9836).

Each mutant injects one semantic defect into a throw-away copy of the reference
solution and runs only the check that is supposed to catch it. A mutant counts
as captured when that check fails. The script exits 1 if any mutant survives.

    python verifier/mutants/apply_mutants.py --out evidence/mutants.json --txt evidence/mutants.txt
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFIER = HERE.parent
PACKAGE_ROOT = VERIFIER.parent
SOLUTION = PACKAGE_ROOT / "solution"

MUTANTS = [
    {
        "id": "M01", "check": "B6", "file": "src/engine.js",
        "old": "this.score += this.R.letterScore;",
        "new": "this.score += this.R.letterScore + 1;",
        "desc": "letter score off by one (+101 instead of +100)",
    },
    {
        "id": "M02", "check": "B1", "file": "src/engine.js",
        "old": "this.player.jumpBufferTicks = this.P.jumpBufferTicks;",
        "new": "this.player.jumpBufferTicks = 0;",
        "desc": "jump press never fills the buffer (jump edge broken)",
    },
    {
        "id": "M03", "check": "B3", "file": "src/engine.js",
        "old": "pl.vy = -P.springVel;",
        "new": "pl.vy = -P.springVel * 0.85;",
        "desc": "spring bounce only 85% of springVel",
    },
    {
        "id": "M04", "check": "B4", "file": "src/engine.js",
        "old": "if (pl.ground && moving[pl.ground]) {",
        "new": "if (false && pl.ground && moving[pl.ground]) {",
        "desc": "moving platform no longer carries the player",
    },
    {
        "id": "M05", "check": "B5", "file": "src/engine.js",
        "old": "if (st.timer >= this.R.crumble.breakTicks) {",
        "new": "if (st.timer >= this.R.crumble.breakTicks + 1) {",
        "desc": "crumble tile breaks one tick late",
    },
    {
        "id": "M06", "check": "B5", "file": "src/engine.js",
        "old": "for (const c of this.level.crumbles) {\n      this.crumble[c.id] = { state: 'intact', timer: 0, respawnTimer: 0 };\n    }\n    this.settleGround();",
        "new": "this.settleGround();",
        "desc": "hurt/respawn no longer resets broken crumble tiles",
    },
    {
        "id": "M07", "check": "B7", "file": "src/engine.js",
        "old": "if (pl.invulnTicks <= 0) {",
        "new": "if (true) {",
        "desc": "invulnerability budget ignored for crow hits",
    },
    {
        "id": "M08", "check": "B8", "file": "src/engine.js",
        "old": "const perfectBonus = allLetters ? R.perfectBonus : 0;",
        "new": "const perfectBonus = 0;",
        "desc": "perfect-delivery bonus never awarded",
    },
    {
        "id": "M09", "check": "C1", "file": "src/engine.js",
        "old": "const target = dir * P.maxRun;",
        "new": "const target = dir * 132;",
        "desc": "maxRun hardcoded to 132 instead of reading config (C1 alt = 150)",
    },
    {
        "id": "M10", "check": "C2", "file": "src/render.js",
        "old": "const k = u < 0.5 ? u * 2 : 2 - u * 2;",
        "new": "const k = 0;",
        "desc": "moving platform always drawn at its base position (ignores layout/tick)",
    },
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(PACKAGE_ROOT / "evidence" / "mutants.json"))
    ap.add_argument("--txt", default=str(PACKAGE_ROOT / "evidence" / "mutants.txt"))
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    only = {x.strip().upper() for x in args.only.split(",") if x.strip()}

    results = []
    tmp_root = Path(tempfile.mkdtemp(prefix="eaves-mutants-"))
    try:
        for spec in MUTANTS:
            if only and spec["id"] not in only:
                continue
            t0 = time.time()
            work = tmp_root / spec["id"]
            shutil.copytree(SOLUTION, work)
            target = work / spec["file"]
            src = target.read_text(encoding="utf-8")
            if spec["old"] not in src:
                results.append({**spec, "captured": False, "detail": "mutation anchor not found in file", "seconds": 0.0})
                continue
            target.write_text(src.replace(spec["old"], spec["new"], 1), encoding="utf-8")
            out_json = tmp_root / f"{spec['id']}.json"
            cmd = [sys.executable, str(VERIFIER / "run_verifier.py"), "--submission", str(work), "--only", spec["check"], "--out", str(out_json)]
            if spec["check"] not in ("C1", "C2"):
                cmd.append("--no-custom")
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=300)
            detail = ""
            captured = False
            if out_json.is_file():
                verdict = json.loads(out_json.read_text(encoding="utf-8"))
                checks = verdict.get("checks", [])
                if checks:
                    captured = not checks[0]["pass"]
                    detail = checks[0].get("detail", "")[:300]
            if not captured:
                detail = detail or (proc.stdout[-300:] + proc.stderr[-200:])
            results.append({
                "id": spec["id"], "check": spec["check"], "file": spec["file"], "desc": spec["desc"],
                "captured": captured, "detail": detail, "seconds": round(time.time() - t0, 2),
            })
            print(f"  {spec['id']} -> {spec['check']}: {'CAPTURED' if captured else 'SURVIVED'} ({results[-1]['seconds']}s)  {spec['desc']}")
            if not captured:
                print(f"      detail: {detail[:200]}")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    total = len(results)
    captured_n = sum(1 for r in results if r["captured"])
    payload = {"task": 9836, "total": total, "captured": captured_n, "mutants": results}
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"EAVES POST mutation check — {captured_n}/{total} captured", ""]
    for r in results:
        lines.append(f"{r['id']}  {r['check']:<3}  {'CAPTURED' if r['captured'] else 'SURVIVED'}  {r['desc']}")
        lines.append(f"      detail: {r['detail'][:180]}")
    lines.append("")
    lines.append("A mutant is captured when only its expected check fails (exit code != 0).")
    txtp = Path(args.txt)
    txtp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{captured_n}/{total} mutants captured -> {outp}")
    return 0 if captured_n == total else 1


if __name__ == "__main__":
    sys.exit(main())
