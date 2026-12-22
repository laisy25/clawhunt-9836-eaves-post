#!/usr/bin/env python3
"""Render the EAVES POST reference screenshots from the reference solution.

    python materials/render_reference.py                 # -> materials/reference/*.png
    python materials/render_reference.py --out /tmp/ref  # -> custom directory
    python materials/render_reference.py --check         # re-render to a temp dir and diff

Every scene is driven in deterministic test mode (`?test=1`): the canvas is a
pure function of the logical tick, CSS animation/transition is frozen by the
scenario, and the same fixed `loadScenario` state is used each run. Re-running
on the same Chromium build therefore yields byte-identical PNGs (or a handful
of ±1/±2 antialiasing pixels around rounded corners, compared with a tolerance).
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import json
import socket
import socketserver
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOLUTION = HERE.parent / "solution"
DEFAULT_OUT = HERE / "reference"
QUERY = "?test=1"

DESKTOP = {"viewport": {"width": 1280, "height": 720}, "device_scale_factor": 1}
MOBILE = {
    "viewport": {"width": 390, "height": 844},
    "device_scale_factor": 2,
    "has_touch": True,
    "is_mobile": True,
}

PLAYING_L1 = {
    "level": 0, "score": 300, "letters": ["L1", "L2"], "checkpoints": ["cp1"],
    "timeTicks": 118, "player": {"x": 300, "y": 172},
}
SPRING_L2 = {
    "level": 1, "score": 100, "letters": ["L1"], "timeTicks": 86,
    "player": {"x": 206, "y": 176, "vx": 132, "vy": -210},
}
CLEAR_L2 = {
    "level": 1, "score": 800, "letters": ["L1", "L2", "L3"], "checkpoints": ["cp1"],
    "timeTicks": 252, "player": {"x": 442, "y": 114},
}
VICTORY_L3 = {
    "level": 2, "score": 2500, "letters": ["L1", "L2", "L3"], "checkpoints": ["cp1", "cp2"],
    "timeTicks": 360, "totalTimeTicks": 760, "player": {"x": 430, "y": 100},
}

SCENES = [
    {"name": "ref-01-idle", "context": DESKTOP, "steps": []},
    {
        "name": "ref-02-playing",
        "context": DESKTOP,
        "steps": ["window.__EAVES__.loadScenario(" + json.dumps(PLAYING_L1) + ")"],
    },
    {
        "name": "ref-03-spring",
        "context": DESKTOP,
        "steps": ["window.__EAVES__.loadScenario(" + json.dumps(SPRING_L2) + ")"],
    },
    {
        "name": "ref-04-levelclear",
        "context": DESKTOP,
        "steps": [
            "window.__EAVES__.loadScenario(" + json.dumps(CLEAR_L2) + ")",
            "window.__EAVES__.stepTicks(1)",
        ],
    },
    {
        "name": "ref-05-victory",
        "context": DESKTOP,
        "steps": [
            "window.__EAVES__.loadScenario(" + json.dumps(VICTORY_L3) + ")",
            "window.__EAVES__.press('right')",
            "window.__EAVES__.stepTicks(8)",
            "window.__EAVES__.press('start')",
        ],
    },
    {
        "name": "ref-06-mobile",
        "context": MOBILE,
        "steps": ["window.__EAVES__.loadScenario(" + json.dumps(SPRING_L2) + ")"],
    },
]

STATE_KEYS = ("phase", "score", "best", "levelId", "timeTicks", "letters", "hearts")


def _free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class _Reuse(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 64


def _serve(directory: Path):
    port = _free_port()
    handler = functools.partial(_Quiet, directory=str(directory))
    httpd = _Reuse(("127.0.0.1", port), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{port}"


def render_all(out_dir: Path | None = None, base_url: str | None = None, log=print):
    """Render every reference scene; returns [{name, path, sha256, bytes, state}]."""
    from playwright.sync_api import sync_playwright

    out_dir = Path(out_dir or DEFAULT_OUT)
    out_dir.mkdir(parents=True, exist_ok=True)
    own_server = None
    if base_url is None:
        own_server, base_url = _serve(SOLUTION)
    results = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            for scene in SCENES:
                ctx = browser.new_context(**scene["context"])
                page = ctx.new_page()
                page.goto(base_url + "/index.html" + QUERY, wait_until="load")
                page.wait_for_function(
                    "() => window.__EAVES__ && window.__EAVES_READY__", timeout=15000
                )
                page.wait_for_timeout(160)
                for js in scene["steps"]:
                    page.evaluate("() => { " + js + "; }")
                page.wait_for_timeout(520)
                state = page.evaluate("() => window.__EAVES__.snapshot()")
                raw = page.screenshot()
                path = out_dir / f"{scene['name']}.png"
                path.write_bytes(raw)
                digest = hashlib.sha256(raw).hexdigest()
                results.append({
                    "name": scene["name"], "path": str(path), "sha256": digest,
                    "bytes": len(raw), "state": {k: state[k] for k in STATE_KEYS},
                })
                log(f"  {scene['name']}.png  {len(raw):>7} bytes  sha256={digest[:16]}…  {json.dumps(results[-1]['state'], ensure_ascii=False)}")
                ctx.close()
            browser.close()
    finally:
        if own_server is not None:
            own_server.shutdown()
            own_server.server_close()
    return results


def images_close(a: Path, b: Path, max_changed: int = 150, max_delta: int = 10):
    """Compare two PNGs: identical bytes, or ≤max_changed pixels with channel delta ≤max_delta.

    Chromium's rounded-corner / antialiasing rasterisation can jitter by ±1 on a
    handful of edge pixels between runs; everything else is deterministic.
    Returns (ok, changed_pixels, max_channel_delta).
    """
    from PIL import Image, ImageChops

    if hashlib.sha256(a.read_bytes()).hexdigest() == hashlib.sha256(b.read_bytes()).hexdigest():
        return True, 0, 0
    ia = Image.open(a).convert("RGB")
    ib = Image.open(b).convert("RGB")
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
                m = max(p)
                if m > maxd:
                    maxd = m
    return (changed <= max_changed and maxd <= max_delta), changed, maxd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--check", action="store_true", help="render to a temp dir and compare against materials/reference")
    args = ap.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory(prefix="eaves-ref-") as tmp:
            results = render_all(Path(tmp))
            expected = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in sorted(DEFAULT_OUT.glob("ref-*.png"))}
            ok = True
            for r in results:
                name = f"{r['name']}.png"
                rendered = Path(r["path"])
                expected_path = DEFAULT_OUT / name
                if expected.get(name) == r["sha256"]:
                    print(f"  OK   {name}  sha256={r['sha256'][:16]}…  (byte-identical)")
                    continue
                close, changed, maxd = images_close(rendered, expected_path)
                ok = ok and close
                note = f"tolerance: {changed} px, max delta {maxd}" if close else f"DIFF: {changed} px, max delta {maxd}"
                print(f"  {'OK  ' if close else 'DIFF'} {name}  sha256={r['sha256'][:16]}…  expected {(expected.get(name) or '-')[:16]}…  ({note})")
            if len(expected) != len(results):
                ok = False
                print(f"  scene count mismatch: expected {len(expected)} vs rendered {len(results)}")
            print("RESULT:", "reproducible (byte-identical or within antialiasing tolerance)" if ok else "MISMATCH")
            return 0 if ok else 1
    results = render_all(Path(args.out))
    print(f"rendered {len(results)} reference images -> {Path(args.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
