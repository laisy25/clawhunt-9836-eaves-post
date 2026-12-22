"""Pytest fixtures: static HTTP server for the solution + headless Chromium pages."""
from __future__ import annotations

import functools
import http.server
import socket
import socketserver
import threading
import time

import pytest
from playwright.sync_api import sync_playwright

from eaves_helpers import SOLUTION_ROOT


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class _ReuseServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 64


@pytest.fixture(scope="session")
def static_server():
    port = _free_port()
    handler = functools.partial(_QuietHandler, directory=str(SOLUTION_ROOT))
    httpd = _ReuseServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{port}"
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture
def open_page(browser, static_server):
    contexts = []

    def _open(test=True, viewport=(1280, 720), mobile=False, query=""):
        suffix = "?test=1" if test else "?"
        ctx = browser.new_context(
            viewport={"width": viewport[0], "height": viewport[1]},
            device_scale_factor=1,
            has_touch=mobile,
            is_mobile=mobile,
        )
        page = ctx.new_page()
        errors = []
        requests = []
        page.on("pageerror", lambda err: errors.append("pageerror: " + str(err)))
        page.on(
            "console",
            lambda msg: errors.append("console." + msg.type + ": " + msg.text) if msg.type == "error" else None,
        )
        page.on("request", lambda req: requests.append(req.url))
        last_err = None
        for attempt in range(4):
            try:
                page.goto(f"{static_server}/index.html{suffix}{query}", wait_until="load")
                page.wait_for_function("() => window.__EAVES__ && window.__EAVES_READY__", timeout=15000)
                break
            except Exception as exc:  # noqa: BLE001 - transient Chromium socket errors under load
                last_err = exc
                time.sleep(0.4 * (attempt + 1))
        else:
            raise last_err
        page._eaves = {"errors": errors, "requests": requests, "base": static_server}
        contexts.append(ctx)
        return page

    yield _open
    for ctx in contexts:
        try:
            ctx.close()
        except Exception:
            pass
