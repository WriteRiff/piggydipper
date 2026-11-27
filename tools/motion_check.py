"""Animation smoothness check: frame timing while animations run, plus a scan that every keyframe only moves transform/opacity,
and that reduced-motion really stops them. Usage: python tools/motion_check.py <base url>"""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

base = sys.argv[1].rstrip("/")
site = Path(__file__).resolve().parent.parent
css = (site / "assets/css/design.css").read_text() + (site / "assets/css/site.css").read_text()
bad = []
for m in re.finditer(r"@keyframes\s+([\w-]+)\s*\{(.*?)\}\s*(?=@|\.|\Z|/\*|\n[a-z\[#:])", css, re.S):
    props = set(re.findall(r"([a-z-]+)\s*:", m.group(2)))
    off = props - {"transform", "opacity", "filter"}
    print("keyframes", m.group(1), sorted(props), "OK" if not off else "CHECK " + str(sorted(off)))
JS = """() => new Promise(res => { const d=[]; let last=performance.now(); const end=last+4000;
  (function f(t){ d.push(t-last); last=t; if(t<end) requestAnimationFrame(f); else res(d); })(last); })"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, vp in (("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})):
        ctx = b.new_context(viewport=vp)
        pg = ctx.new_page()
        for slug in ("", "cake-pops/", "price/"):
            pg.goto(f"{base}/{slug}", wait_until="networkidle")
            pg.wait_for_timeout(1500)
            pg.mouse.wheel(0, 300)
            d = pg.evaluate(JS)[2:]
            d.sort()
            n = len(d); avg = sum(d)/n
            print(f"{name:7} /{slug:11} frames={n} avg={avg:.1f}ms p95={d[int(n*.95)]:.1f}ms max={d[-1]:.1f}ms dropped(>25ms)={sum(1 for x in d if x>25)}")
        ctx.close()
    ctx = b.new_context(reduced_motion="reduce"); pg = ctx.new_page(); pg.goto(f"{base}/", wait_until="networkidle")
    run = pg.evaluate("document.getAnimations().filter(a=>a.playState==='running'&&a.effect&&a.effect.getTiming().iterations===Infinity).length")
    print("reduced-motion: infinite animations still running =", run)
    b.close()
