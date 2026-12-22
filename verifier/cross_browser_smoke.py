#!/usr/bin/env python3
"""Cross-browser smoke for EAVES POST: Chromium full-length prefix + Firefox smoke.

    python verifier/cross_browser_smoke.py

Runs the same deterministic scenario on Chromium and Firefox: boot -> idle ->
startGame -> clear roof 1 with the tuned plan (clear tick 231, score 1100, all
three letters). Both engines must agree on the final snapshot fields. Writes a
short PASS/FAIL summary to stdout.
"""
from __future__ import annotations

import functools
import http.server
import json
import socket
import socketserver
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE_ROOT = HERE.parent
SOLUTION = PACKAGE_ROOT / "solution"
sys.path.insert(0, str(HERE))

import scenarios as scn  # noqa: E402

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
  for (const [n, keys] of plan) {
    apply(keys);
    for (let i = 0; i < n; i++) { if (!E.stepTicks(1)) return { ticks, stopped: true, snap: E.snapshot() }; ticks += 1; }
  }
  for (const k of ['left', 'right', 'jump']) if (held[k]) E.release(k);
  return { ticks, stopped: false, snap: E.snapshot() };
}
"""


def free_port():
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


def main():
    from playwright.sync_api import sync_playwright

    port = free_port()
    httpd = Server(("127.0.0.1", port), functools.partial(Quiet, directory=str(SOLUTION)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    ok = True
    rows = []
    try:
        with sync_playwright() as pw:
            for name, launcher in (("Chromium", pw.chromium), ("Firefox", pw.firefox)):
                t0 = time.time()
                try:
                    browser = launcher.launch(headless=True)
                    page = browser.new_context(viewport={"width": 1280, "height": 720}).new_page()
                    errors = []
                    page.on("pageerror", lambda err: errors.append(str(err)))
                    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
                    page.goto(base + "/index.html?test=1", wait_until="load")
                    page.wait_for_function("() => window.__EAVES__ && window.__EAVES_READY__", timeout=20000)
                    idle = page.evaluate("() => window.__EAVES__.snapshot()")
                    assert idle["phase"] == "idle" and idle["tick"] == 0, f"idle state wrong: {idle['phase']}"
                    page.evaluate("() => window.__EAVES__.startGame()")
                    r = page.evaluate(RUN_PLAN_JS, scn.L1_PLAN)
                    s = r["snap"]
                    assert r["ticks"] == 231 and r["stopped"] is False, f"plan ticks {r['ticks']}"
                    assert s["phase"] == "levelclear", f"phase {s['phase']}"
                    assert (s["score"], s["best"], s["letters"], s["timeTicks"]) == (1100, 1100, ["L1", "L2", "L3"], 231), (s["score"], s["best"], s["letters"], s["timeTicks"])
                    assert (s["player"]["x"], s["player"]["y"]) == (466, 119.75), (s["player"]["x"], s["player"]["y"])
                    assert not errors, f"console/page errors: {errors[:3]}"
                    # mobile viewport smoke
                    m = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True).new_page()
                    m.goto(base + "/index.html?test=1", wait_until="load")
                    m.wait_for_function("() => window.__EAVES__ && window.__EAVES_READY__", timeout=20000)
                    assert m.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"), "mobile horizontal overflow"
                    assert m.evaluate("() => getComputedStyle(document.querySelector('[data-testid=\"touch-controls\"]')).display") == "flex", "touch controls hidden on mobile"
                    browser.close()
                    rows.append(f"{name}: PASS  (boot + idle + roof-1 clear 231 ticks / 1100 / 3 letters; mobile 390x844 layout; 0 errors; {time.time() - t0:.1f}s)")
                except Exception as exc:  # noqa: BLE001
                    ok = False
                    rows.append(f"{name}: FAIL  ({type(exc).__name__}: {str(exc)[:220]})")
    finally:
        httpd.shutdown()
        httpd.server_close()

    print("EAVES POST cross-browser smoke (ClawHunt #9836)")
    for row in rows:
        print("  " + row)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
