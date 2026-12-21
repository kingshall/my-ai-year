#!/usr/bin/env python3
"""
My AI Year v2.2 — Zero-Dependency Interactive H5 + 10x Xiaohongshu 3:4 PNG Renderer.

Themes:
  - netease-aurora   (Default: Romantic twilight indigo + glowing aurora peach & lavender)
  - bilibili-pop     (Tokyo Risograph berry + tangerine + electric iris pop frames)
  - cream-editorial  (Kinfolk warm cream magazine + terracotta & sage paper grain)
  - ink-oriental     (New-Chinese celadon ink wash + cinnabar red seal)
"""

from __future__ import annotations

import argparse
import http.server
import json
import os
import platform
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Optional

VALID_THEMES = ("cream-editorial", "netease-aurora", "bilibili-pop", "ink-oriental")


def find_chromium_binary() -> Optional[str]:
    env_bin = os.environ.get("MY_AI_YEAR_BROWSER") or os.environ.get("AGENT_WRAPPED_BROWSER")
    if env_bin and Path(env_bin).exists():
        return env_bin

    candidates = []
    sys_name = platform.system().lower()
    if sys_name == "windows":
        candidates.extend([
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            str(Path.home() / r"AppData\Local\Google\Chrome\Application\chrome.exe"),
        ])
    elif sys_name == "darwin":
        app_dirs = [Path("/Applications"), Path.home() / "Applications"]
        mac_apps = [
            "Google Chrome.app/Contents/MacOS/Google Chrome",
            "Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "Arc.app/Contents/MacOS/Arc",
            "Brave Browser.app/Contents/MacOS/Brave Browser",
            "Chromium.app/Contents/MacOS/Chromium",
            "Vivaldi.app/Contents/MacOS/Vivaldi",
            "Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
        ]
        for ad in app_dirs:
            for ma in mac_apps:
                candidates.append(str(ad / ma))
        # Playwright / Puppeteer cached Chromium on macOS
        for pw_glob in (
            Path.home() / "Library" / "Caches" / "ms-playwright" / "chromium-*" / "chrome-mac*" / "Chromium.app" / "Contents" / "MacOS" / "Chromium",
            Path.home() / "Library" / "Caches" / "ms-playwright" / "chromium-*" / "chrome-mac*" / "Google Chrome for Testing.app" / "Contents" / "MacOS" / "Google Chrome for Testing",
        ):
            candidates.extend(str(p) for p in Path("/").glob(str(pw_glob).lstrip("/")))
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(name)
            if found:
                candidates.append(found)

    for c in candidates:
        if c and Path(c).exists():
            return c
    for name in ("msedge", "chrome", "google-chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    return None


def start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, format, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def render_png_cards(
    browser_bin: str,
    report_dir: Path,
    report_filename: str,
    cards_dir: Path,
    theme: str,
    mode: str,
    scale: int = 2,
    count: int = 10,
) -> list[Path]:
    cards_dir.mkdir(parents=True, exist_ok=True)
    httpd, port = start_static_server(report_dir)
    created: list[Path] = []
    with tempfile.TemporaryDirectory(prefix="aw_headless_") as tmp_profile:
        try:
            for idx in range(1, count + 1):
                out_png = cards_dir / f"card_{idx:02d}_{theme}_{mode}.png"
                url = f"http://127.0.0.1:{port}/{report_filename}?exportCard={idx}&theme={theme}&mode={mode}"
                cmd = [
                    browser_bin,
                    "--headless=new",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    "--no-first-run",
                    "--no-default-browser-check",
                    f"--user-data-dir={tmp_profile}",
                    f"--force-device-scale-factor={scale}",
                    "--window-size=540,720",
                    "--virtual-time-budget=2500",
                    f"--screenshot={out_png}",
                    url,
                ]
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
                if out_png.exists() and out_png.stat().st_size > 5000:
                    created.append(out_png)
                else:
                    print(f"[WARN] Failed to capture card {idx}: rc={res.returncode} {res.stderr[:240]}", file=sys.stderr)
        finally:
            httpd.shutdown()
            httpd.server_close()
    return created


def main() -> None:
    parser = argparse.ArgumentParser(description="Render My AI Year H5 report and 10 Xiaohongshu 3:4 PNG cards")
    parser.add_argument("--stats", required=True, help="Path to wrapped_stats.json")
    parser.add_argument("--narrative", required=True, help="Path to narrative.json")
    parser.add_argument("--out-dir", default="./output", help="Output directory")
    parser.add_argument("--theme", default="netease-aurora", choices=VALID_THEMES, help="Default visual theme")
    parser.add_argument("--mode", default="public", choices=("public", "private"), help="Default privacy mode")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor (2 -> 1080x1440 Retina)")
    parser.add_argument("--no-png", action="store_true", help="Skip headless browser PNG export")
    parser.add_argument("--template", default="", help="Optional custom HTML template path")
    args = parser.parse_args()

    stats = json.loads(Path(args.stats).read_text(encoding="utf-8"))
    narrative = json.loads(Path(args.narrative).read_text(encoding="utf-8"))

    tpl_path = Path(args.template) if args.template else (Path(__file__).resolve().parent.parent / "templates" / "report_template.html")
    tpl = tpl_path.read_text(encoding="utf-8")

    payload_json = json.dumps({"stats": stats, "narrative": narrative}, ensure_ascii=False).replace("</script>", "<\\/script>")
    title = f"{stats.get('year', 2026)} AI 搭子年度报告"

    html = (
        tpl.replace("__DEFAULT_THEME__", args.theme)
           .replace("__DEFAULT_MODE__", args.mode)
           .replace("__PAGE_TITLE__", title)
           .replace("__WRAPPED_JSON__", payload_json)
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / "report.html"
    report_path.write_text(html, encoding="utf-8")
    print(f"[OK] Interactive H5 report -> {report_path}")

    if args.no_png:
        return

    browser = find_chromium_binary()
    if not browser:
        print("[WARN] No local Chrome/Edge/Arc/Brave/Chromium binary detected; skipping PNG capture.", file=sys.stderr)
        print("[TIP]  You can still open report.html directly in Safari/any browser, or set MY_AI_YEAR_BROWSER=/path/to/chrome.", file=sys.stderr)
        return

    cards_dir = out_dir / "cards"
    created = render_png_cards(
        browser_bin=browser,
        report_dir=out_dir,
        report_filename=report_path.name,
        cards_dir=cards_dir,
        theme=args.theme,
        mode=args.mode,
        scale=args.scale,
        count=10,
    )
    print(f"[OK] Exported {len(created)}/10 Xiaohongshu 3:4 PNG cards -> {cards_dir} (via {Path(browser).name})")


if __name__ == "__main__":
    main()
