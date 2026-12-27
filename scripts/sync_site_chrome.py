"""Give every website page the same menu and footer. Edit them here, then run this script.

    python scripts/sync_site_chrome.py          # rewrite the pages
    python scripts/sync_site_chrome.py --check  # exit 1 if a page is out of step
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STANDALONE = {"404.html", "be-report.html", "trade-story.html"}  # own layout, no site stylesheet

MENU = [("live-signals.html", "Track Record"), ("index.html#how", "How it works"),
        ("methodology.html", "Methodology"), ("lab.html", "The Lab"), ("blog/", "Blog"),
        ("index.html#faq", "FAQ")]
FOOTER = {
    "Product": [("live-signals.html", "Track record"), ("index.html#how", "How it works"),
                ("methodology.html", "Methodology"), ("lab.html", "The Lab"),
                ("index.html#pricing", "Pricing"), ("compare.html", "Compare")],
    "Learn": [("start-here.html", "Start here"), ("blog/", "Blog"), ("glossary.html", "Glossary"),
              ("trade-story.html", "How a trade is read")],
    "Company": [("about.html", "About"), ("contact.html", "Contact"),
                ("index.html#waitlist", "Join the waitlist")],
}
BRAND = """<a href="{home}" class="brand" aria-label="Kudbee Quant home">
        <span class="brand__mark" aria-hidden="true">
          <svg viewBox="0 0 32 32" width="28" height="28">
            <defs><linearGradient id="{grad}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2A65A"/><stop offset="1" stop-color="#E8842C"/></linearGradient></defs>
            <polygon points="16,2 28,9 28,23 16,30 4,23 4,9" fill="url(#{grad})"/>
            <polygon points="16,8 23,12 23,20 16,24 9,20 9,12" fill="#141109"/>
            <polygon points="16,11 20,13.5 20,18.5 16,21 12,18.5 12,13.5" fill="url(#{grad})"/>
          </svg>
        </span>
        <span class="brand__name">Kudbee<span class="brand__accent">Quant</span></span>
      </a>"""


def pages() -> list[Path]:
    return [p for p in sorted([*ROOT.glob("*.html"), *ROOT.glob("blog/*.html")])
            if p.name not in STANDALONE]


def chrome(page: Path) -> tuple[str, str]:
    in_blog, is_home = page.parent.name == "blog", page == ROOT / "index.html"

    def link(target: str, text: str, cls: str = "", current: bool = False) -> str:
        href = target
        if is_home and target.startswith("index.html#"):
            href = target.removeprefix("index.html")
        elif in_blog:
            href = "./" if target == "blog/" else f"../{target}"
        here = target == page.name or (target == "blog/" and in_blog)
        return (f'<a href="{href}"' + (f' class="{cls}"' if cls else "")
                + (' aria-current="page"' if current and here else "") + f">{text}</a>")

    home = "#hero" if is_home else "../index.html" if in_blog else "index.html"
    menu = "\n        ".join(link(t, x, current=True) for t, x in MENU)
    header = f"""<header class="nav{'' if is_home else ' scrolled'}" id="nav">
    <div class="container nav__inner">
      {BRAND.format(home=home, grad="hexgrad")}
      <nav class="nav__links" aria-label="Primary">
        {menu}
      </nav>
      {link("index.html#waitlist", "Join the waitlist", "btn btn--primary btn--sm nav__cta")}
      <button class="nav__toggle" aria-label="Toggle menu" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </header>"""
    cols = "\n".join(
        f'      <nav class="footer__col" aria-label="{name}">\n        <h4>{name}</h4>\n        '
        + "\n        ".join(link(t, x) for t, x in links) + "\n      </nav>"
        for name, links in FOOTER.items())
    footer = f"""<footer class="footer">
    <div class="container footer__inner">
      <div class="footer__brand">
      {BRAND.format(home=home, grad="hexgrad2")}
        <p>Honest quant research for crypto. Paper trading, published with its losses.</p>
      </div>
{cols}
    </div>
    <div class="container footer__bottom">
      <p>© <span id="year">2026</span> Kudbee Quant. All rights reserved.</p>
      <p class="footer__risk">Trading involves substantial risk of loss and is not suitable for every investor. Kudbee Quant provides research and analytics tools only and does not provide financial advice. Past performance and backtested results are not indicative of future results.</p>
    </div>
  </footer>"""
    return header, footer


def render(page: Path) -> str:
    text = page.read_text()
    header, footer = chrome(page)
    text, n = re.subn(r'<header class="nav\b.*?</header>', lambda _: header, text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"{page}: no site header found")
    text, n = re.subn(r"<footer\b.*?</footer>", lambda _: footer, text, count=1, flags=re.S)
    if not n:
        text = text.replace("</main>", f"</main>\n\n  {footer}", 1)
    return text


def main() -> int:
    stale = [p for p in pages() if render(p) != p.read_text()]
    if "--check" in sys.argv:
        print("\n".join(f"out of step: {p.relative_to(ROOT)}" for p in stale) or "all pages match")
        return bool(stale)
    for p in stale:
        p.write_text(render(p))
    print(f"updated {len(stale)} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
