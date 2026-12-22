#!/usr/bin/env python3
"""Clean-environment smoke for EAVES POST (ClawHunt #9836).

    python scripts/clean_run.py

Simulates "copy the deliverable to an empty directory, serve it with a plain
static server, open it in headless Chromium": nothing from the repo root is
imported. Asserts the idle screen, starts a run and replays the tuned
1086-tick full plan, expecting `victory` with 3300 points / 816 ticks / 3
hearts / 9 letters and no console errors or external requests.
"""
from __future__ import annotations

import functools
import http.server
import json
import shutil
import socket
import socketserver
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOLUTION = ROOT / "solution"

# Tuned full-run input plan ([ticks, held keys], R=right J=jump); same plan as verifier/scenarios.py.
L1 = [[37, "R"], [26, "RJ"], [44, "R"], [26, "RJ"], [19, "R"], [26, "RJ"], [8, "R"], [26, "RJ"], [19, "R"]]
L2 = [[34, "R"], [26, "RJ"], [82, "R"], [26, "RJ"], [12, "R"], [26, "RJ"], [4, "R"]]
L3 = [[100, ""], [34, "R"], [26, "RJ"], [104, ""], [26, "RJ"], [46, "R"], [26, "RJ"], [3, "R"], [10, "RJ"]]
WAIT = [[90, ""]]
FULL_PLAN = L1 + WAIT + L2 + WAIT + L3 + WAIT

RUN_JS = """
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
  for (const [n, keys] of plan) {
    apply(keys);
    for (let i = 0; i < n; i++) { if (!E.stepTicks(1)) return { ticks, stopped: true, snap: E.snapshot() }; ticks += 1; }
  }
  for (const k of ['left', 'right', 'jump']) if (held[k]) E.release(k);
  return { ticks, stopped: false, snap: E.snapshot() };
}
"""


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> int:
    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory(prefix="eaves-clean-") as tmp:
        work = Path(tmp) / "submission"
        shutil.copytree(SOLUTION, work)
        # drop test-only trees so the "submission" is just index.html + src + data + design + README
        for extra in ("tests", "pytest.ini", "requirements.txt"):
            target = work / extra
            if target.is_dir():
                shutil.rmtree(target)
            elif target.is_file():
                target.unlink()
        port = free_port()
        httpd = Server(("127.0.0.1", port), functools.partial(Quiet, directory=str(work)))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{port}"
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True)
                page = browser.new_context(viewport={"width": 1280, "height": 720}).new_page()
                errors, requests = [], []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
                page.on("request", lambda req: requests.append(req.url))
                page.goto(base + "/index.html?test=1", wait_until="load")
                page.wait_for_function("() => window.__EAVES__ && window.__EAVES_READY__", timeout=15000)
                idle = page.evaluate("() => window.__EAVES__.snapshot()")
                assert idle["phase"] == "idle" and idle["tick"] == 0, f"idle state wrong: {idle['phase']}"
                assert page.evaluate("() => document.querySelector('[data-testid=\"overlay-title\"]').textContent") == "READY"
                page.evaluate("() => window.__EAVES__.startGame()")
                r = page.evaluate(RUN_JS, FULL_PLAN)
                s = r["snap"]
                assert r["ticks"] == 1086 and r["stopped"] is False, f"plan ticks {r['ticks']}"
                assert s["phase"] == "victory", f"phase {s['phase']}"
                assert (s["score"], s["best"], s["totalTimeTicks"], s["hearts"]) == (3300, 3300, 816, 3), (s["score"], s["best"], s["totalTimeTicks"], s["hearts"])
                assert s["letters"] == ["L1", "L2", "L3"], s["letters"]
                external = [u for u in requests if not u.startswith(base)]
                assert not external, f"external requests: {external[:3]}"
                assert not errors, f"console/page errors: {errors[:3]}"
                browser.close()
        finally:
            httpd.shutdown()
            httpd.server_close()
        print("CLEAN RUN PASS")
        print("  copied solution/ to a temp dir (tests/ removed), served with a plain static server,")
        print("  opened in headless Chromium: idle READY -> startGame -> 1086-tick full plan -> victory")
        print("  result: score 3300 / best 3300 / totalTime 816 / hearts 3 / letters L1,L2,L3;")
        print(f"  requests: {len(requests)} (all same-origin); console errors: 0")
        return 0


if __name__ == "__main__":
    sys.exit(main())
