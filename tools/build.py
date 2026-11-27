"""Builds the Piggy Dipper Cake Pops site (static HTML for GitHub Pages).
Design: "Classic, Current" from the Claude artifact "Piggy Dipper Classic Variations" (Scott's pick).
Text data: content/data.json (from the design file) and content/ingredients-raw.json (copied word for word from the old site).
Run:  python tools/build.py        (from anywhere)
Set LIVE = True only when Scott has said yes to go live (turns on indexing, the CNAME file and the visitor counter).
"""
import json
import re
import struct
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
DATA = json.loads((SITE / "content" / "data.json").read_text(encoding="utf-8"))
ING = json.loads((SITE / "content" / "ingredients-raw.json").read_text(encoding="utf-8"))

LIVE = True                       # flip to True on launch day
DOMAIN = "piggydipper.com"
SITE_URL = f"https://{DOMAIN}/"
PHONE_TEL = "5012760212"
PHONE = "(501) 276-0212"
FORM_ENDPOINT = "https://formspree.io/f/xwlozybj"                # Formspree form address, e.g. https://formspree.io/f/abcdwxyz (public by design). Set before launch.
CF_TOKEN = "2b063ad5b46046fcbb90673992199415"                     # Cloudflare Web Analytics token (public by design). Set on launch.
FACEBOOK = "https://www.facebook.com/1078774705329269"
TIKTOK = "https://www.tiktok.com/@piggydippercakepops"

NAV = [("", "Home"), ("price", "Price"), ("cake-pops", "Cake Pops"), ("bakehouse-specialties", "Bakehouse Specialties"),
       ("order", "Order"), ("contact", "Contact"), ("about", "About"), ("gallery", "Gallery")]
PAGES = ["", "price", "cake-pops", "bakehouse-specialties", "order", "contact", "about", "gallery",
         "ingredient-list", "terms-and-conditions", "privacy"]

# ---------------------------------------------------------------- helpers
_sizes = {}
def img_size(name):
    if name not in _sizes:
        p = SITE / "assets" / "img" / name
        with Image.open(p) as im:
            _sizes[name] = im.size
    return _sizes[name]

from PIL import Image  # noqa: E402


def im(A, name, alt, lazy=True, extra=""):
    w, h = img_size(name)
    lz = ' loading="lazy" decoding="async"' if lazy else ""
    return f'<img src="{A}assets/img/{name}" width="{w}" height="{h}" alt="{escape(alt)}"{lz}{extra}>'


def decor(A, name):  # decorative strip image
    w, h = img_size(name)
    return f'<img src="{A}assets/img/{name}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'


def esc(s):
    return escape(s, quote=False)


def link(A, slug):
    return A + (slug + "/" if slug else "")


SOCIALS = lambda: (
    f'<div class="socials"><a href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="Piggy Dipper on Facebook">f</a>'
    f'<a href="{TIKTOK}" target="_blank" rel="noopener" aria-label="Piggy Dipper on TikTok">TT</a></div>')


def head(A, title, desc, slug):
    url = SITE_URL + (slug + "/" if slug else "")
    robots = "" if LIVE else '<meta name="robots" content="noindex,nofollow">\n'
    beacon = (f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
              f'data-cf-beacon=\'{{"token": "{CF_TOKEN}"}}\'></script>\n') if (LIVE and CF_TOKEN) else ""
    ld = {
        "@context": "https://schema.org", "@type": "Bakery", "name": "Piggy Dipper Cake Pops",
        "url": SITE_URL, "telephone": "+1-501-276-0212", "image": SITE_URL + "assets/img/logo.png",
        "description": "Handmade cake pops, dipped treats, cookies and cinnamon rolls from a home kitchen in Redfield, Arkansas.",
        "address": {"@type": "PostalAddress", "addressLocality": "Redfield", "addressRegion": "AR", "addressCountry": "US"},
        "areaServed": "Central Arkansas", "sameAs": [FACEBOOK, TIKTOK]}
    ldtag = f'<script type="application/ld+json">{json.dumps(ld)}</script>\n' if slug == "" else ""
    return f"""<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Piggy Dipper Cake Pops">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE_URL}assets/img/music-tray.jpg">
<meta name="theme-color" content="#fff6f3">
<link rel="icon" type="image/png" href="{A}assets/img/favicon.png"><link rel="apple-touch-icon" href="{A}assets/img/logo.png">
<link rel="preload" href="{A}assets/fonts/{FONT_MAIN}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A}assets/css/fonts.css">
<link rel="stylesheet" href="{A}assets/css/design.css">
<link rel="stylesheet" href="{A}assets/css/site.css">
{ldtag}{beacon}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


FONT_MAIN = sorted(p.name for p in (SITE / "assets" / "fonts").iterdir())[0]


def header(A, slug):
    links = "".join(
        f'<a href="{link(A, s)}"{" aria-current=\"page\"" if s == slug else ""}>{n}</a>' for s, n in NAV)
    return f"""<header class="site">
  <div class="wrap">
    <a class="brand" href="{A or './'}" aria-label="Piggy Dipper home"><img src="{A}assets/img/logo.png" width="52" height="52" alt="Piggy Dipper Cake Pops logo"><span>piggydipper<span style="color:var(--accent)">.com</span></span></a>
    <button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainNav">Menu</button>
    <nav class="main" id="mainNav" aria-label="Main">{links}</nav>
    <a class="phone" href="tel:{PHONE_TEL}">1 {PHONE}</a>
  </div>
</header>
<main id="main" class="page">
"""


def footer(A):
    foot = [("", "Home"), ("price", "Price"), ("cake-pops", "Cake Pops"), ("bakehouse-specialties", "Bakehouse Specialties"),
            ("order", "Order"), ("contact", "Contact"), ("about", "About"), ("ingredient-list", "Ingredient List"),
            ("gallery", "Gallery"), ("terms-and-conditions", "Terms and Conditions"), ("privacy", "Privacy")]
    nav = "".join(f'<a href="{link(A, s)}">{n}</a>' for s, n in foot)
    return f"""</main>
<footer class="site">
  <div class="wrap">
    <img src="{A}assets/img/logo.png" width="96" height="96" alt="Piggy Dipper Cake Pops logo" loading="lazy">
    <nav aria-label="Footer">{nav}</nav>
    <div style="display:grid;gap:.6rem">
      {SOCIALS()}
      <p>piggydipper.com<br>Serving Central Arkansas<br>Redfield, AR<br><a href="tel:{PHONE_TEL}">1{PHONE}</a></p>
    </div>
    <div class="foot-meta"><span>Copyright © <span data-year>2026</span> piggydipper.com - All Rights Reserved.</span></div>
  </div>
</footer>
<div class="lightbox" id="lightbox" hidden role="dialog" aria-modal="true" aria-label="Photo viewer">
  <button class="lb-close" id="lbClose" type="button" aria-label="Close">×</button>
  <button class="lb-prev" id="lbPrev" type="button" aria-label="Previous photo">‹</button>
  <figure><img id="lbImg" alt=""><figcaption id="lbCap"></figcaption></figure>
  <button class="lb-next" id="lbNext" type="button" aria-label="Next photo">›</button>
</div>
<script>window.PD_FORM_ENDPOINT = {json.dumps(FORM_ENDPOINT)};</script>
<script src="{A}assets/js/site.js" defer></script>
</body></html>
"""


def page(slug, title, desc, body):
    A = "../" if slug else ""
    return head(A, title, desc, slug) + header(A, slug) + body(A) + footer(A)


def write(slug, html):
    d = SITE / slug if slug else SITE
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(html, encoding="utf-8")


def pigpen(A, ident, extra_class=""):
    return f"""<div class="band section" id="pigpen">
    <div class="wrap pigpen">
      <img src="{A}assets/img/logo.png" width="150" height="150" alt="" aria-hidden="true" loading="lazy">
      <div>
        <h2>Join the Pig Pen!</h2>
        <p style="margin-top:.8rem;max-width:60ch">Stay in the know about new flavors, seasonal treats, giveaways, festivals we'll be attending, and special promotions.</p>
        <form data-form="Pig Pen signup" novalidate>
          <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" class="hp">
          <label class="sr" for="{ident}">Email address</label>
          <input id="{ident}" name="email" type="email" placeholder="Email" autocomplete="email" required>
          <button class="btn" type="submit">Sign up</button>
          <p class="form-status" role="status" aria-live="polite"></p>
        </form>
        <p class="fine" style="margin-top:.6rem">We only use your email for Piggy Dipper news. See our <a href="{A}privacy/">privacy page</a>.</p>
      </div>
    </div>
  </div>"""


# ---------------------------------------------------------------- flavor pop art (ported from the design's script)
SPR = ['#f28b82', '#ffe27a', '#81c995', '#78a9f0', '#c58af9', '#ff9e6d']


def pop_inner(f):
    seed = [len(f["n"]) * 97 + 7]

    def r():
        seed[0] = (seed[0] * 16807) % 2147483647
        return seed[0] / 2147483647

    def in_body():
        while True:
            x = 40 + r() * 120
            y = 28 + r() * 192
            if (x - 100) ** 2 + max(0, abs(y - 124) - 36) ** 2 <= 58 * 58:
                return x, y
    t = ""
    top = f["top"]
    if top == "flakes":
        for i in range(34):
            x, y = in_body()
            t += f'<rect x="{x:.1f}" y="{y:.1f}" width="{5 + r() * 6:.1f}" height="{3 + r() * 3:.1f}" rx="1.5" fill="{SPR[i % 6]}" transform="rotate({r() * 180:.0f} {x:.1f} {y:.1f})"/>'
    if top == "dots":
        for i in range(46):
            x, y = in_body()
            t += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2 + r() * 1.8:.1f}" fill="{SPR[i % 6]}"/>'
    if top == "crumbs":
        for i in range(30):
            x, y = in_body()
            t += f'<path d="M{x:.1f} {y:.1f}l{3 + r() * 4:.1f} {-2 + r() * 4:.1f}l{-1 - r() * 3:.1f} {3 + r() * 3:.1f}z" fill="#2a1d24"/>'
    if top == "sprinkles":
        for i in range(40):
            x, y = in_body()
            t += f'<rect x="{x:.1f}" y="{y:.1f}" width="9" height="3" rx="1.5" fill="{SPR[i % 6]}" transform="rotate({r() * 180:.0f} {x:.1f} {y:.1f})"/>'
    if top == "berries":
        for i in range(14):
            x, y = in_body()
            t += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.2 + r() * 1.5:.1f}" fill="#4b5bb3"/>'
    dz = (f'<path d="M34 70 L166 52 M34 96 L166 78 M34 122 L166 104 M34 148 L166 130 M38 174 L162 156" stroke="{f["dz"]}" '
          f'stroke-width="5" stroke-linecap="round" fill="none" opacity=".95"/>')
    return (f'<rect x="30" y="18" width="140" height="212" rx="70" fill="{f["coat"]}" stroke="rgba(0,0,0,.08)"/>'
            f'{dz if top in ("none", "berries") else ""}{t}<ellipse cx="68" cy="70" rx="13" ry="34" fill="#fff" opacity=".35"/>')


# ---------------------------------------------------------------- pages
def strip(A, names):
    one = "".join(decor(A, n + ".jpg") for n in names)
    two = one.replace("<img ", '<img aria-hidden="true" ')
    return f'<div class="strip" role="group" aria-label="Photo strip"><div class="strip-track">{one}{two}</div></div>'


def home(A):
    return f"""  <div class="h1-hero">
    <div class="wrap">
      <div>
        <h2>Welcome to All</h2>
        <h1>Piggy Dippers</h1>
        <div class="dict">
          <strong>Pig·gy Dip·per</strong> <span class="pos">noun</span> (PIG-ee DIP-er)
          <ol><li>One who engages in Piggy Dip'N</li><li>A delicious handcrafted cake pop or dipped confection</li></ol>
        </div>
        <a class="btn" href="{link(A, 'price')}">Time to go Piggy Dip'N!</a>
      </div>
      <div class="badge-wrap">
        <svg class="ring" viewBox="0 0 300 300" aria-hidden="true"><defs><path id="ringPath" d="M150,150 m-138,0 a138,138 0 1,1 276,0 a138,138 0 1,1 -276,0"/></defs><text><textPath href="#ringPath">HANDMADE CAKE POPS • DIPPED TREATS • SERVING CENTRAL ARKANSAS •</textPath></text></svg>
        <img src="{A}assets/img/logo.png" width="{img_size('logo.png')[0]}" height="{img_size('logo.png')[1]}" alt="Piggy Dipper Cake Pops logo" fetchpriority="high">
      </div>
    </div>
  </div>
  <div class="band section h1-invite">
    <div class="wrap two-col">
      <div class="photo rv">{im(A, 'music-tray.jpg', 'Rows of chocolate and vanilla cake pops decorated with music notes')}</div>
      <div class="rv">
        <p class="eyebrow">We invite you to</p>
        <h2>Try Piggy Dipper Cake Pops</h2>
        <p>Craving something sweet? Handmade cake pops and dipped treats are waiting for you.</p>
        <a class="btn" href="{link(A, 'order')}">How to order</a>
      </div>
    </div>
  </div>
  <div class="section">
    <div class="wrap grid h1-feats">
      <div class="card feat rv"><div class="ico"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg></div><h3>Locally owned and operated</h3><p>Our desserts are made right here in Central Arkansas.</p></div>
      <div class="card feat rv"><div class="ico"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-8-4.9-8-10.6A4.4 4.4 0 0 1 12 7a4.4 4.4 0 0 1 8 2.9c0 5.7-8 10.6-8 10.6z"/></svg></div><h3>Made with Care</h3><p>As an owner-operator, I prepare and bake every dessert as if I were serving it to my own family.</p></div>
      <div class="card feat rv"><div class="ico"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="2.5" width="10" height="13" rx="5"/><path d="M12 15.5V22M9.5 7.5l5 3M9.5 11l5-3"/></svg></div><h3>Unique Flavors</h3><p>From Fruity Pebbles to Cosmic Brownies and everything in between, our flavors rotate regularly based on our latest creations and customer favorites. There's always a new reason to go Piggy Dip'N!</p></div>
    </div>
  </div>
  {strip(A, ['cookie-mm', 'music-row', 'cinnamon-top', 'cookie-chip', 'daisy-pop', 'cookie-split', 'swiss-roll', 'cinnamon-pans', 'cookie-bite', 'gift-box', 'cereal-pops', 'cookie-dough'])}
  {pigpen(A, 'pp1')}
"""


def price(A):
    treats = "".join(
        f'<div class="card treat rv"><div class="dot" style="background:{c}"></div><h3>{esc(t[0])}</h3><p>{esc(t[1])}</p></div>'
        for t, c in zip(DATA["TREATS"], ['#ef9a93', '#2a1d24', '#f5b8c8', '#81c995', '#c24c56', '#c58af9']))
    return f"""  <div class="wrap page-hero">
    <h1>Pig·gy Dip'N</h1>
    <div class="dict dict-hero" style="margin-top:1rem"><span class="pos">verb</span> (PIG-EEEEEE DIP-in)
      <ol><li>To strategically locate, acquire, and consume irresistible sweets and snacks while remaining undetected.</li><li>To leave no crumbs, no witnesses, and no regrets.</li></ol></div>
  </div>
  <div class="wrap grid price-cards">
    <div class="card price-card rv">
      <h2>$4 per item</h2>
      <ul><li><span>One Cake Pop</span><span>$4.00</span></li><li><span>One Cookie</span><span>$4.00</span></li><li><span>One Cinnamon Roll</span><span>$4.00</span></li></ul>
      <p class="fine">*plus sales tax</p>
    </div>
    <div class="card price-card hot rv">
      <h2>or 4 items for $15</h2>
      <p style="margin-top:1.2rem;font-size:1.1rem">Mix and match: Cake pops, Cookies, or Cinnamon Rolls</p>
      <p class="fine">*plus sales tax</p>
      <a class="btn" href="{link(A, 'order')}">Order now</a>
    </div>
  </div>
  <div class="wrap grid tiles section">
    <a class="tile rv" href="{link(A, 'cake-pops')}">{im(A, 'music-close.jpg', '')}<span>Cake Pops</span></a>
    <a class="tile rv" href="{link(A, 'bakehouse-specialties')}">{im(A, 'cookies.jpg', '')}<span>cookies</span></a>
    <a class="tile rv" href="{link(A, 'bakehouse-specialties')}">{im(A, 'cinnamon-roll.jpg', '')}<span>cinnamon rolls</span></a>
  </div>
  <div class="band section">
    <div class="wrap two-col">
      <div class="rv"><h2 style="font-size:clamp(2rem,4.5vw,3rem)">Yes! We take orders for parties, corporate events, and special occasions.</h2><p style="margin-top:1rem;font-size:1.1rem">Pricing available upon request.</p><a class="btn" href="{link(A, 'order')}" style="margin-top:1.4rem">Visit Order Page</a></div>
      <div class="photo rv" style="aspect-ratio:4/3">{im(A, 'gift-box.jpg', 'Two boxes of decorated cake pops', extra=' style="object-position:center 30%"')}</div>
    </div>
  </div>
  <div class="wrap section">
    <h2 style="font-size:clamp(2rem,5vw,3.2rem)">Dipped Treats</h2>
    <p style="margin-top:.6rem;max-width:60ch;color:var(--muted)">Add a little variety to your custom order and try some of our other Piggy Dippers. Custom order prices available upon request.</p>
    <div class="grid treats" style="margin-top:2rem">{treats}</div>
    <div class="notice rv" style="margin-top:2.6rem">
      <h3>Allergen Notice</h3>
      <p>Piggy Dipper treats are handcrafted in a home kitchen. While we take care in preparation, our products may contain or come into contact with common allergens such as milk, eggs, wheat, soy, peanuts, tree nuts, and others not listed.</p>
      <div><a class="btn ghost" href="{link(A, 'ingredient-list')}">Ingredient List</a></div>
    </div>
  </div>
"""


def cake_pops(A):
    cards = "".join(
        f'<div class="card flavor rv"><svg viewBox="0 0 200 380" aria-hidden="true"><rect x="88" y="196" width="24" height="176" rx="8" fill="var(--stick)"/>{pop_inner(f)}</svg><h3>{esc(f["n"])}</h3><p>{esc(f["d"])}</p></div>'
        for f in DATA["FLAVORS"])
    return f"""  <div class="wrap page-hero">
    <h1>Cake Pop Flavors</h1>
    <p class="lead">Piggy Dipper flavors rotate throughout the year, featuring a mix of classics, seasonal specialties, and new creations.</p>
  </div>
  <div class="wrap grid flavors" style="padding-bottom:4rem">{cards}</div>
  {strip(A, ['music-mix', 'cookie-chip', 'white-pops', 'cinnamon-icing', 'music-grid', 'cookie-mm', 'crispy-tray', 'wrapped-pops', 'music-close'])}
"""


def bakehouse(A):
    return f"""  <div class="wrap page-hero">
    <h1>More than just Cake Pops!</h1>
    <a class="btn" href="{link(A, 'order')}" style="margin-top:1.4rem">order</a>
  </div>
  <div class="band bake">
    <div class="wrap two-col">
      <div class="photo rv">{im(A, 'cinnamon-roll.jpg', 'A homemade cinnamon roll with cream cheese icing on a green plate')}</div>
      <div class="rv">
        <h2>Cinnamon Rolls</h2>
        <p><strong>Have you ever had an actual homemade cinnamon roll? If not ... now is your chance!</strong></p>
        <p>Home-baked from scratch in small batches, our cinnamon rolls are made slowly and carefully for a soft, tender center and rich homemade flavor. Each roll bakes over a sweet caramelized bottom and is finished with a thick, smooth, cream cheese flavored icing. Sweet, gooey, buttery, with just the right amount of crisp.</p>
        <blockquote class="jana">"Every bite is like having a bite of my favorite part... the moist center."<cite>Jana</cite></blockquote>
      </div>
    </div>
  </div>
  <div class="bake">
    <div class="wrap two-col">
      <div class="rv">
        <h2>Made From Scratch Cookies</h2>
        <p>Homemade cookie dough scooped into thick mounds and then baked to perfection.</p>
        <p>Choose from our customer favorites or taste test one of our newest creations!</p>
        <a class="btn" href="{link(A, 'order')}" style="margin-top:1.6rem">order</a>
      </div>
      <div class="photo rv" style="order:-1">{im(A, 'cookies.jpg', 'Thick homemade cookies with candy pieces and chocolate chips on green plates')}</div>
    </div>
  </div>
"""


def formbits(prefix):
    return f'<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" class="hp">'


def order(A):
    return f"""  <div class="wrap page-hero">
    <h1>Ready to start Piggy Dip'N?</h1>
    <p class="lead">Call or Text me to place an order today, or fill out the form below.</p>
    <a class="big-phone" href="tel:{PHONE_TEL}">{PHONE}</a>
  </div>
  <div class="wrap grid info-cards">
    <div class="card rv"><h3>Flavor Availability</h3><p>Custom orders may be available with advance notice and are subject to availability.</p></div>
    <div class="card rv"><h3>Delivery/Pickup Options</h3><p>Freshness matters to us. That's why all Piggy Dipper treats are available for local pickup in Redfield, Arkansas, and select local delivery arrangements. We do not ship our products at this time. Contact to discuss pickup and delivery options.</p></div>
    <div class="card rv"><h3>Forms of payment we accept</h3><div class="pay"><span>Cash</span><span>Major credit/debit cards</span><span>Apple Pay</span><span>Google Pay</span><span>Venmo</span><span>Cash App</span></div><p class="fine" style="margin-top:.8rem">*All sales are final</p></div>
  </div>
  <div class="wrap section">
    <h2 style="font-size:clamp(1.8rem,4vw,2.6rem);margin-bottom:1.6rem">Jana will contact you with pricing after order form is sent</h2>
    <div class="order-grid">
      <div class="card">
        <h3 style="font-size:1.5rem;margin-bottom:1.2rem">Order Request</h3>
        <form class="stand-in" data-form="Order request" novalidate>
          {formbits('o')}
          <div class="field"><label for="o-name">Name*</label><input id="o-name" name="name" autocomplete="name" required></div>
          <div class="field"><label for="o-email">Email*</label><input id="o-email" name="email" type="email" autocomplete="email" required></div>
          <div class="field"><label for="o-phone">Phone*</label><input id="o-phone" name="phone" type="tel" autocomplete="tel" required></div>
          <fieldset class="field"><legend>What items would you like to order?</legend>
            <div class="checks"><label><input type="checkbox" name="items" value="Cake Pops"> Cake Pops</label><label><input type="checkbox" name="items" value="Cookies"> Cookies</label><label><input type="checkbox" name="items" value="Cinnamon Rolls"> Cinnamon Rolls</label><label><input type="checkbox" name="items" value="Dipped Treats"> Dipped Treats</label></div></fieldset>
          <div class="field"><label for="o-custom">Is this a custom order? If so, describe the theme and colors you are interested in.</label><textarea id="o-custom" name="custom_order"></textarea></div>
          <div class="field"><label for="o-qty">Type here the quantity of items you are interested in.</label><input id="o-qty" name="quantity"></div>
          <div class="field"><label for="o-flav">Type here the flavors you would like to order.</label><input id="o-flav" name="flavors"></div>
          <div class="field"><label for="o-date">When will you need your order by?</label><input id="o-date" name="needed_by" type="date"></div>
          <p class="fine">Have color themes or pictures to share? Text them to {PHONE} after you send this form.</p>
          <div><button class="btn" type="submit">Request Order</button></div>
          <p class="form-status" role="status" aria-live="polite"></p>
        </form>
      </div>
      <div class="side-info">
        <div class="card"><p>Redfield, AR, USA</p><p><a href="tel:{PHONE_TEL}">1{PHONE}</a></p></div>
        <div class="notice"><h3>Food Allergy Notice</h3><p>Piggy Dipper products are made in a home kitchen using shared equipment and ingredients. While we take pride in maintaining a clean and organized workspace, we do not offer allergen-free products and cannot guarantee that any item is free from cross-contact with common allergens.</p><p>Our products may contain or come into contact with milk, eggs, wheat, soy, peanuts, tree nuts, and other allergens.</p><p>For this reason, we do not recommend our products for individuals with food allergies. If you have a food allergy or dietary concern, please contact us before placing an order.</p><p>For a list of our ingredients click here:</p><div><a class="btn ghost" href="{link(A, 'ingredient-list')}">Ingredient List</a></div></div>
      </div>
    </div>
  </div>
"""


def contact(A):
    return f"""  <div class="wrap page-hero"><h1>Contact Us</h1></div>
  <div class="wrap order-grid" style="padding-bottom:4rem">
    <div class="card">
      <h2 style="font-size:1.8rem;margin-bottom:1.2rem">Drop us a line!</h2>
      <form class="stand-in" data-form="Message from piggydipper.com" novalidate>
        {formbits('c')}
        <div class="field"><label for="c-name">Name</label><input id="c-name" name="name" autocomplete="name"></div>
        <div class="field"><label for="c-email">Email*</label><input id="c-email" name="email" type="email" autocomplete="email" required></div>
        <div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="message"></textarea></div>
        <div><button class="btn" type="submit">Send</button></div>
        <p class="form-status" role="status" aria-live="polite"></p>
      </form>
    </div>
    <div class="side-info">
      <div class="card"><h3 style="font-size:1.4rem;margin-bottom:.6rem">Better yet, see us in person!</h3><p style="font-weight:400">We love our customers and would love to see you at one of the many events or farmers markets we attend. Join the newsletter to stay informed about where we will be.</p><p style="margin-top:.8rem"><a class="btn ghost" href="{A}#pigpen">Join the Pig Pen</a></p></div>
      <div class="card"><p>Redfield, AR, USA</p><p><a href="tel:{PHONE_TEL}">1{PHONE}</a></p></div>
      <div class="card"><h3 style="font-size:1.3rem;margin-bottom:.8rem">Ready to place an order?</h3><a class="btn" href="{link(A, 'order')}">Visit Order Page</a></div>
      <div class="card"><h3 style="font-size:1.3rem;margin-bottom:.8rem">Connect With Us</h3>{SOCIALS()}</div>
    </div>
  </div>
"""


def about(A):
    return f"""  <div class="wrap page-hero"><h1>Welcome to piggydipper.com</h1></div>
  <div class="about-sec band">
    <div class="wrap two-col">
      <div class="photo rv tall">{im(A, 'jana.jpg', "Jana in her Piggy Dipper apron, making cake pops in her kitchen", extra=' style="object-position:center 65%"')}</div>
      <div class="rv">
        <h2>Meet Jana</h2>
        <p><strong>Hi, I'm Jana, owner and operator of Piggy Dipper Cake Pops.</strong></p>
        <p>I haven't always been a baker. In fact, the very first cake pop I ever made was just this year. But I've always been fascinated by the art of baking and the creativity that goes into transforming simple ingredients into something both beautiful and delicious.</p>
        <p>Like many people, I wear a lot of hats. I'm a wife, a mother of two, and a nurse. Through all of life's busy moments, I've always appreciated how food and desserts bring people together and help create lasting memories.</p>
        <p>What started as curiosity quickly grew into a passion. I love experimenting with flavors, colors, and designs, and finding new ways to create treats that are just as fun to look at as they are to eat.</p>
        <p>At Piggy Dipper, every treat is made with care, attention to detail, and a commitment to quality. Whether it's a classic cake pop, a chocolate-dipped Oreo, a marshmallow, a pretzel stick, or one of our seasonal creations, my goal is simple: make something delicious that brings a smile to your face and a little extra sweetness to your day.</p>
      </div>
    </div>
  </div>
  <div class="about-sec">
    <div class="wrap two-col flip">
      <div class="photo rv wide">{im(A, 'about-kitchen.jpg', 'The Piggy Dipper home kitchen with its concrete countertops')}</div>
      <div class="rv">
        <h2>Inside the Piggy Dipper Kitchen</h2>
        <p>Every Piggy Dipper treat is handcrafted in our home kitchen in Redfield, Arkansas.</p>
        <p>Our kitchen is more than just a place where treats are made—it's a space my husband and I built together. We completely remodeled it ourselves, from designing the layout to assembling and hanging the cabinets. We even poured and finished the concrete countertops by hand. Countless hours of planning, hard work, and attention to detail went into creating the kitchen that now serves as the heart of Piggy Dipper.</p>
        <p>We take great pride in maintaining a clean, organized, and professional workspace. From ingredient preparation to packaging, every step is handled with care and attention to quality. We believe great treats start with a great environment, and we're proud of the kitchen where every Piggy Dipper creation comes to life.</p>
        <p>When you purchase from Piggy Dipper, you're supporting a local family-owned business built on hard work, creativity, and a passion for sharing something sweet with others.</p>
      </div>
    </div>
  </div>
  <div class="about-sec band">
    <div class="wrap two-col">
      <div class="photo rv wide">{im(A, 'family.jpg', 'Jana and her family')}</div>
      <div class="rv">
        <h2>The Story Behind Piggy Dipper</h2>
        <p><strong>Piggy Dipper started with a family joke.</strong></p>
        <p>Years ago, Jana's brother would jokingly call out "Piggyyyyy Dippp'N!" whenever someone wandered into the kitchen looking for a snack. Over time, the phrase became a running joke among family and friends whenever someone was caught enjoying a sweet treat.</p>
        <p>When it came time to choose a name for the business, nothing felt more fitting.</p>
        <p>Today, Piggy Dipper Cake Pops specializes in handcrafted cake pops and other chocolate-dipped treats, including Oreos, pretzel sticks, marshmallows, Rice Krispie treats, seasonal specialties, and our signature sampler, <strong>Poppy's Treat Trough</strong>.</p>
        <p>The name may have started as a joke, but the mission is serious: creating delicious treats worth "Piggy Dip'N" for.</p>
        <p>From birthdays and celebrations to everyday cravings, we're proud to make handcrafted sweets that bring people together, one dip at a time.</p>
      </div>
    </div>
  </div>
  <div class="wrap section" style="text-align:center"><h2 style="font-size:2.2rem;margin-bottom:1rem">Connect With Us</h2><div class="socials" style="justify-content:center">{SOCIALS().replace('<div class="socials">', '').replace('</div>', '')}</div></div>
"""


def gallery(A):
    cats = [("all", "All"), ("bake", "Cookies & cinnamon rolls"), ("pops", "Cake pops & dipped treats"), ("kitchen", "In the kitchen")]
    filt = "".join(f'<button type="button" data-c="{k}" aria-pressed="{"true" if k == "all" else "false"}">{esc(l)}</button>' for k, l in cats)
    tiles = "".join(
        f'<button type="button" data-cat="{c}" data-full="{A}assets/img/{n}.jpg" data-cap="{escape(cap)}">{im(A, n + ".jpg", cap)}<span>{esc(cap)}</span></button>'
        for n, cap, c in DATA["PHOTOS"])
    return f"""  <div class="wrap page-hero">
    <h1>Piggy Dipper Gallery</h1>
    <p class="lead">Take a peek at some of our favorite Piggy Dipper creations! From colorful cake pops to chocolate-dipped treats, our gallery showcases the creativity, fun, and deliciousness that goes into every batch. Because our flavors and designs rotate regularly, you never know what sweet surprise we'll dream up next!</p>
    <a class="btn ghost" href="{link(A, 'about')}" style="margin-top:1.4rem">About Us</a>
  </div>
  <div class="wrap" style="padding-bottom:4rem">
    <div class="filters" id="galFilters" role="group" aria-label="Filter photos">{filt}</div>
    <div class="masonry" id="gallery">{tiles}</div>
  </div>
"""


def ingredients(A):
    def acc(lst):
        return "".join(f'<details class="acc"><summary>{esc(h)}</summary><div class="acc-body">{esc(b)}</div></details>' for h, b in lst)
    pops, treats, store = ING["0"], ING["1"], ING["2"]
    return f"""  <div class="wrap page-hero narrow">
    <h1>Allergen Notice</h1>
    <p class="lead">Allergen Notice: Piggy Dipper treats are handcrafted in a home kitchen. While we take care in preparation, our products may contain or come into contact with common allergens such as milk, eggs, wheat, soy, peanuts, tree nuts, and other allergens not listed.</p>
    <label class="sr" for="ingSearch">Search ingredients</label>
    <input class="search" id="ingSearch" type="search" placeholder="Search ingredients (for example: peanuts, Oreos)">
  </div>
  <div class="wrap narrow" style="padding-bottom:4rem" id="ingWrap">
    <div class="acc-group"><h2>Cake Pops</h2><p>Ingredients may vary by flavor. See below for detailed ingredient information for our cake pops.</p><div>{acc(pops)}</div></div>
    <div class="acc-group"><h2>Dipped Treats</h2><p>Ingredients may vary by flavor. See below for detailed ingredient information for our dipped treats.</p><div>{acc(treats)}</div></div>
    <div class="acc-group"><h2>Store Bought Ingredient Information</h2><p>The following ingredient lists are provided by the manufacturers of products used in certain Piggy Dipper items. Ingredient statements and allergen information may change without notice. Please refer to the manufacturer's packaging for the most current information.</p>
      <div>{acc(store)}</div>
    </div>
  </div>
"""


def terms(A):
    acc = "".join(f'<details class="acc"{" open" if i == 0 else ""}><summary>{h}</summary><div class="acc-body">{b}</div></details>' for i, (h, b) in enumerate(DATA["TERMS"]))
    return f"""  <div class="wrap page-hero narrow">
    <h1>Terms and Conditions</h1>
    <p class="lead"><strong>Effective Date:</strong> June 26, 2026</p>
    <p style="margin-top:1rem">Welcome to <strong>Piggy Dipper Cake Pops</strong>. By accessing our website, placing an order, or purchasing our products, you agree to the following Terms and Conditions.</p>
  </div>
  <div class="wrap narrow terms" style="padding-bottom:4rem">
    <div>{acc}</div>
    <div class="acc-group">
      <h2>Return and Refund Policy</h2>
      <p class="fine" style="margin-top:.4rem">Effective Date: June 26, 2026</p>
      <div style="margin-top:1rem"><p>Due to the perishable and handcrafted nature of our products, all sales are final. Piggy Dipper Cake Pops does not offer refunds, returns, exchanges, or cancellations once an order has been placed.</p>
      <p>We take great pride in the quality of our products and prepare each order with care. We encourage customers to review their order details carefully before completing their purchase. Personal preferences regarding taste, texture, color, appearance, or decoration do not qualify for refunds, returns, or exchanges.</p>
      <p>Once products have been picked up or delivered, Piggy Dipper Cake Pops is not responsible for damage resulting from improper handling, storage, transportation, or exposure to heat or other environmental conditions.</p>
      <p>By placing an order with Piggy Dipper Cake Pops, customers acknowledge and agree to this refund and return policy.</p></div>
    </div>
  </div>
"""


def privacy(A):
    return f"""  <div class="wrap page-hero narrow">
    <h1>Privacy</h1>
    <p class="lead">Short and plain: what this website does with your information.</p>
  </div>
  <div class="wrap narrow terms" style="padding-bottom:4rem">
    <div class="card">
      <h2 style="font-size:1.5rem;margin-bottom:.6rem">What you send us</h2>
      <p>When you send the order request, the contact form, or sign up for the Pig Pen newsletter, what you type (your name, email, phone number if you add it, and your message or order details) goes to Jana by email through Formspree, a form service. Formspree also keeps a copy and uses your IP address to block spam. We use it only to reply to you, fill your order and, if you joined the Pig Pen, send you Piggy Dipper news. We never sell or share it. To be taken off the Pig Pen list or to have your information deleted, call or text {PHONE} or use the contact form.</p>
      <h2 style="font-size:1.5rem;margin:1.6rem 0 .6rem">Counting visitors</h2>
      <p>We count visits with Cloudflare Web Analytics. It doesn't use cookies, doesn't track you across websites and doesn't keep personal profiles; it only shows us totals, like how many people visited and which pages they read.</p>
      <h2 style="font-size:1.5rem;margin:1.6rem 0 .6rem">Cookies, ads and the rest</h2>
      <p>This website sets no cookies and shows no ads. Its fonts and pictures are served from the site itself. The site is hosted on GitHub Pages, which, like any web host, sees your IP address when your browser asks for a page.</p>
      <h2 style="font-size:1.5rem;margin:1.6rem 0 .6rem">Payments</h2>
      <p>You don't pay on this website. Payment happens in person at pickup or delivery.</p>
      <h2 style="font-size:1.5rem;margin:1.6rem 0 .6rem">Questions</h2>
      <p>Call or text {PHONE}, or use the <a href="{link(A, 'contact')}">contact page</a>.</p>
      <p class="fine" style="margin-top:1rem">Last updated November 2026.</p>
    </div>
  </div>
"""


def redirect_page(target_slug, title):
    t = SITE_URL + (target_slug + "/" if target_slug else "")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{t}">
<meta http-equiv="refresh" content="0; url={t}"><script>location.replace({json.dumps(t)})</script></head>
<body><p>This page has moved to <a href="{t}">{t}</a>.</p></body></html>
"""


def not_found():
    # Served at any depth, so it uses site-root paths.
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found | Piggy Dipper Cake Pops</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="/assets/css/fonts.css"><link rel="stylesheet" href="/assets/css/design.css"><link rel="stylesheet" href="/assets/css/site.css"></head>
<body><main class="page"><div class="wrap page-hero narrow" style="text-align:center;padding-block:6rem">
<img src="/assets/img/logo.png" width="140" height="140" alt="Piggy Dipper Cake Pops logo" style="margin:0 auto 1.4rem">
<h1>Oops, that treat is gone!</h1><p class="lead" style="margin-inline:auto">We couldn't find that page. Try one of these:</p>
<p style="margin-top:1.6rem;display:flex;gap:.8rem;justify-content:center;flex-wrap:wrap"><a class="btn" href="/">Home</a><a class="btn ghost" href="/price/">Price</a><a class="btn ghost" href="/order/">Order</a><a class="btn ghost" href="/contact/">Contact</a></p>
</div></main></body></html>
"""


def main():
    meta = {
        "": ("Piggy Dipper Cake Pops | Handmade Cake Pops in Central Arkansas", "Handmade cake pops, dipped treats, cookies and cinnamon rolls from a home kitchen in Redfield, Arkansas. Serving Central Arkansas.", home),
        "price": ("Price | Piggy Dipper Cake Pops", "$4 per item or 4 items for $15: cake pops, cookies and cinnamon rolls, plus dipped treats and party orders.", price),
        "cake-pops": ("Cake Pop Flavors | Piggy Dipper Cake Pops", "Piggy Dipper cake pop flavors rotate through the year: classics, seasonal specialties and new creations.", cake_pops),
        "bakehouse-specialties": ("Bakehouse Specialties | Piggy Dipper Cake Pops", "Made from scratch cookies and homemade cinnamon rolls from Piggy Dipper in Redfield, Arkansas.", bakehouse),
        "order": ("Order | Piggy Dipper Cake Pops", "Call or text (501) 276-0212 or send an order request. Local pickup in Redfield, Arkansas and select local delivery.", order),
        "contact": ("Contact | Piggy Dipper Cake Pops", "Contact Piggy Dipper Cake Pops in Redfield, Arkansas: send a message, call or text (501) 276-0212.", contact),
        "about": ("About | Piggy Dipper Cake Pops", "Meet Jana, the home baker behind Piggy Dipper Cake Pops, and hear the family joke that named the business.", about),
        "gallery": ("Gallery | Piggy Dipper Cake Pops", "Photos of Piggy Dipper cake pops, dipped treats, cookies and cinnamon rolls.", gallery),
        "ingredient-list": ("Ingredient List | Piggy Dipper Cake Pops", "Allergen notice and ingredient lists for Piggy Dipper cake pops and dipped treats.", ingredients),
        "terms-and-conditions": ("Terms and Conditions | Piggy Dipper Cake Pops", "Terms and conditions and refund policy for Piggy Dipper Cake Pops.", terms),
        "privacy": ("Privacy | Piggy Dipper Cake Pops", "What the Piggy Dipper Cake Pops website does with your information.", privacy),
    }
    for slug, (t, d, fn) in meta.items():
        write(slug, page(slug, t, d, fn))
    # old addresses that no longer have a page of their own
    write("giveaway", redirect_page("", "Piggy Dipper Cake Pops"))
    write("art", redirect_page("", "Piggy Dipper Cake Pops"))
    write("ols", redirect_page("order", "Piggy Dipper Cake Pops"))
    (SITE / "ols" / "products").mkdir(parents=True, exist_ok=True)
    (SITE / "ols" / "products" / "index.html").write_text(redirect_page("order", "Piggy Dipper Cake Pops"), encoding="utf-8")
    (SITE / "404.html").write_text(not_found(), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    # sitemap + robots
    urls = "".join(f"  <url><loc>{SITE_URL}{s + '/' if s else ''}</loc></url>\n" for s in PAGES)
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (SITE / "robots.txt").write_text(("User-agent: *\nAllow: /\n\n" if LIVE else "User-agent: *\nDisallow: /\n\n") + f"Sitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    cname = SITE / "CNAME"
    if LIVE:
        cname.write_text(DOMAIN + "\n", encoding="utf-8")
    elif cname.exists():
        cname.unlink()
    print("built", len(meta), "pages; LIVE =", LIVE)


if __name__ == "__main__":
    main()
