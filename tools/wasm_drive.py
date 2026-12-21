#!/usr/bin/env python3
"""Drive the browser build of the game from a script: the way an agent looks at it, presses keys and reads its state.

  wasm_drive.py [--iso GAME.iso] [--wait running|SECONDS] [--keys KeyZ,Enter,...] [--eval JS] [--shot FILE.png] [--logs]
  wasm_drive.py --cdp http://127.0.0.1:9222 ...        drive the Chrome that `make wasm-browser` opened (agent on the host)
  wasm_drive.py selftest

Needs `pip install playwright` and `playwright install chromium` (both in the Docker image) and a built page
(`make wasm-web`). It starts `tools/wasm_build.py serve` itself when nothing listens on port 8000, picks the first *.iso
of the repository folder when --iso is not given, and prints what it did, one line each, ending with the page status.
No GPU is needed: Chromium renders with SwiftShader (slow, so the game runs at a fraction of its speed; use --wait running).
Nothing from the disc leaves the machine: the ISO is handed to the page's file picker, as a person would.
"""
import argparse
import glob
import os
import socket
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8000/index.html"
GL = ["--autoplay-policy=no-user-gesture-required", "--enable-unsafe-swiftshader", "--use-gl=angle",
      "--use-angle=swiftshader", "--ignore-gpu-blocklist"]


def find_iso(arg=None):
    if arg:
        return arg
    if os.environ.get("TAGFORCE_ISO"):
        return os.environ["TAGFORCE_ISO"]
    found = sorted(glob.glob(os.path.join(ROOT, "*.iso")) + glob.glob(os.path.join(ROOT, "*.ISO")))
    if not found:
        sys.exit("no disc image: put your ISO in the repository folder (it is gitignored), or pass --iso")
    return found[0]


def port_open(port=8000):
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iso")
    ap.add_argument("--url", default=URL)
    ap.add_argument("--cdp", help="attach to a running Chrome (remote debugging) instead of launching one")
    ap.add_argument("--wait", default="running", help="'running' (the page status) or a number of seconds; default running")
    ap.add_argument("--timeout", type=int, default=180, help="seconds to wait for 'running'")
    ap.add_argument("--settle", type=float, default=10, help="seconds to let the game draw after the status says running (it starts black)")
    ap.add_argument("--keys", default="", help="comma separated key codes pressed in order, e.g. KeyZ,Enter")
    ap.add_argument("--key-delay", type=float, default=0.4)
    ap.add_argument("--eval", dest="js", help="JavaScript evaluated in the page, e.g. 'Module._web_frames()'")
    ap.add_argument("--shot", help="screenshot file (PNG)")
    ap.add_argument("--logs", action="store_true", help="print the page's console errors and page errors")
    ap.add_argument("--visible", action="store_true", help="open a window instead of running headless")
    a = ap.parse_args(argv)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright is missing: pip install playwright && playwright install chromium (the Docker image has both)")
    iso = find_iso(a.iso)
    server = None
    if not a.cdp and not port_open():
        if not os.path.exists(os.path.join(ROOT, "build/web/index.html")):
            sys.exit("build/web is missing: build the page first (python3 tools/wasm_link.py && make wasm-web)")
        server = subprocess.Popen([sys.executable, os.path.join(ROOT, "tools/wasm_build.py"), "serve"], cwd=ROOT,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            if port_open():
                break
            time.sleep(0.1)
        print("started the page server on port 8000")
    errs = []
    try:
        with sync_playwright() as p:
            if a.cdp:
                browser = p.chromium.connect_over_cdp(a.cdp)
                page = browser.contexts[0].new_page() if browser.contexts else browser.new_page()
            else:
                args = list(GL) + (["--no-sandbox"] if os.path.exists("/.dockerenv") or os.path.exists("/run/.containerenv") or os.environ.get("TAGFORCE_NO_SANDBOX") else [])
                browser = p.chromium.launch(headless=not a.visible, args=args)
                page = browser.new_page(viewport={"width": 1100, "height": 700})
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
            page.on("console", lambda m: m.type == "error" and errs.append("console: " + m.text[:300]))
            page.goto(a.url)
            page.set_input_files("#iso", iso)
            print("disc handed to the page:", os.path.basename(iso))
            if a.wait == "running":
                page.wait_for_function("document.getElementById('status').dataset.state === 'running'", timeout=a.timeout * 1000)
            else:
                time.sleep(float(a.wait))
            time.sleep(a.settle)
            print("status:", page.inner_text("#status"))
            for k in [k for k in a.keys.split(",") if k]:
                page.keyboard.press(k)
                time.sleep(a.key_delay)
                print("pressed", k)
            if a.js:
                print("eval:", page.evaluate(a.js))
            if a.shot:
                page.screenshot(path=a.shot)
                print("screenshot:", a.shot)
            if a.logs:
                print("\n".join(errs) or "no console errors")
            if a.cdp:
                page.close()
            else:
                browser.close()
    finally:
        if server:
            server.terminate()


def selftest():
    global ROOT
    import tempfile
    old = ROOT
    assert find_iso("x.iso") == "x.iso"
    try:
        os.environ.pop("TAGFORCE_ISO", None)
        with tempfile.TemporaryDirectory() as d:
            ROOT = d
            try:
                find_iso()
                raise AssertionError("expected a stop without a disc")
            except SystemExit as e:
                assert "no disc image" in str(e)
            open(os.path.join(d, "b.iso"), "w").close(); open(os.path.join(d, "a.iso"), "w").close()
            assert find_iso().endswith("a.iso")
    finally:
        ROOT = old
    print("selftest ok")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else main(sys.argv[1:])
