#!/usr/bin/env python3
"""Render every design-system card (components/*/preview.html) to PNG.

Claude Design injects the files listed in manifest.json (tokens.css,
lasertoast.css) into each preview. This harness does the same, renders each
card at 960px and 390px, and reports horizontal overflow, broken images and
console errors so a card can be checked without the Claude Design app.

    python3 design/scripts/render-cards.py [--out DIR] [Name ...]

Needs Python Playwright with Chromium installed.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tempfile
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent


def page_for(card: Path) -> str:
    manifest = json.loads((ROOT / "manifest.json").read_text())
    css = "\n".join((ROOT / f).read_text() for f in manifest["files"] if f.endswith(".css"))
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<base href='{card.parent.as_uri()}/'><style>{css}</style></head><body>"
        f"{card.read_text()}</body></html>"
    )


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path(tempfile.gettempdir()) / "lt-cards")
    ap.add_argument("names", nargs="*")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cards = sorted((ROOT / "components").glob("*/preview.html"))
    if args.names:
        cards = [c for c in cards if c.parent.name in args.names]
    bad = 0
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for card in cards:
            html = args.out / f"{card.parent.name}.html"
            html.write_text(page_for(card))
            for width in (960, 390):
                page = await browser.new_page(viewport={"width": width, "height": 800})
                errors: list[str] = []
                page.on("console", lambda m: m.type == "error" and errors.append(m.text))
                page.on("pageerror", lambda e: errors.append(str(e)))
                await page.goto(html.as_uri(), wait_until="networkidle")
                await page.wait_for_timeout(400)
                over = await page.evaluate("document.documentElement.scrollWidth - innerWidth")
                broken = await page.evaluate(
                    "[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src'))"
                )
                height = await page.evaluate("document.documentElement.scrollHeight")
                png = args.out / f"{card.parent.name}-{width}.png"
                await page.screenshot(path=str(png), full_page=True)
                problems = []
                if over > 0:
                    problems.append(f"overflows by {over}px")
                if broken:
                    problems.append(f"broken images {broken}")
                if errors:
                    problems.append(f"errors {errors}")
                bad += bool(problems)
                print(f"{'FAIL' if problems else 'ok  '} {card.parent.name:<14} {width:>4}px h={height:<5} {png}  {'; '.join(problems)}")
                await page.close()
        await browser.close()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
