"""The website: same menu on every page, no dead local links, and forms that can send."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [*ROOT.glob("*.html"), *ROOT.glob("blog/*.html")]


def test_every_page_has_the_shared_menu_and_footer():
    spec = importlib.util.spec_from_file_location("chrome", ROOT / "scripts/sync_site_chrome.py")
    chrome = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chrome)
    stale = [p.name for p in chrome.pages() if chrome.render(p) != p.read_text()]
    assert not stale, f"run scripts/sync_site_chrome.py: {stale}"


def test_security_policy_lets_forms_send():
    """It once blocked the form service, so every waitlist signup failed."""
    headers = (ROOT / "_headers").read_text()
    checked = 0
    for page in PAGES:
        text = page.read_text()
        for host in re.findall(r'<form[^>]*action="(https://[^/"]+)', text):
            meta = re.search(r'http-equiv="Content-Security-Policy" content="([^"]*)"', text)
            for policy in [headers] + ([meta[1]] if meta else []):
                for rule in ("connect-src", "form-action"):
                    assert host in re.search(rule + r"([^;]*);", policy)[1], (page.name, rule)
            checked += 1
    assert checked


def test_local_links_resolve():
    broken = []
    for page in PAGES:
        for href in re.findall(r'href="([^"]+)"', page.read_text()):
            if re.match(r"(https?:|mailto:|/|data:)", href):
                continue
            path, _, anchor = href.partition("#")
            target = (page.parent / path.split("?")[0]) if path else page
            target = target / "index.html" if target.is_dir() else target
            if not target.exists() or (anchor and f'id="{anchor}"' not in target.read_text()):
                broken.append(f"{page.name}: {href}")
    assert not broken, broken


def test_script_built_blocks_use_the_fade_in_class():
    """The Confluence Engine was invisible: it added a class the fade-in ignores."""
    assert ".js-anim .reveal.in " in (ROOT / "assets/css/style.css").read_text()
    for script in (ROOT / "assets/js").glob("*.js"):
        text = script.read_text()
        if re.search(r"el\('\w+', '[^']*\breveal\b", text):
            assert "classList.add('in'" in text, script.name


def test_home_hero_cannot_grow_past_the_screen():
    """On iPhones the ticker and chart stretched the hero, cutting off its text and buttons."""
    hero = re.search(r"\.scene--hero \{(.*?)\}", (ROOT / "assets/css/cinematic.css").read_text(), re.S)[1]
    assert "grid-template-columns: minmax(0, 1fr)" in hero
    style = (ROOT / "assets/css/style.css").read_text()
    assert not re.search(r"\.hero__inner \{[^}]*grid-template-columns: [\d.]*fr", style)
