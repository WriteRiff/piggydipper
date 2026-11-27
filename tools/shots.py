"""Headless screenshots (light/dark x desktop/phone) of chosen pages. Usage: python tools/shots.py <base url> <outdir> [slug ...]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

base, out = sys.argv[1].rstrip("/"), Path(sys.argv[2])
slugs = ["" if s == "home" else s for s in sys.argv[3:]] or [""]
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ("light", "dark"):
        for name, vp in (("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})):
            ctx = b.new_context(viewport=vp, color_scheme=scheme, device_scale_factor=1, reduced_motion="reduce")
            pg = ctx.new_page()
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            for s in slugs:
                pg.goto(f"{base}/{s + '/' if s else ''}", wait_until="networkidle")
                h = pg.evaluate("document.documentElement.scrollHeight")
                for y in range(0, h, 600):   # scroll through so lazy images load
                    pg.evaluate(f"window.scrollTo(0,{y})")
                    pg.wait_for_timeout(60)
                pg.evaluate("window.scrollTo(0,0)")
                pg.wait_for_timeout(400)
                fn = out / f"{s or 'home'}-{scheme}-{name}.png"
                pg.screenshot(path=str(fn), full_page=True)
                # horizontal overflow check
                ow = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                print(fn.name, "overflow-x:", ow, "errors:", errs[:3])
            ctx.close()
    b.close()
