#!/usr/bin/env python3
"""Check a course-redesign page built from the CoE template (BUILD-GUIDE.md, section 1.6).

Usage: python tools/check_page.py index.html

Errors (must fix): tabs without panels, broken # links, duplicate ids, copy buttons that point
nowhere, anything loaded from the internet, images without alt text, leftover lorem ipsum or
TEMPLATE text, local files that are missing.
Warnings: EDIT markers and fill-in boxes still on the page, external links (allowed, but they need
a network connection).
"""
import pathlib
import re
import sys
from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.tags, self.comments, self.text = [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a, self.getpos()[0]))
        if "id" in a:
            self.ids.append((a["id"], self.getpos()[0]))

    handle_startendtag = handle_starttag

    def handle_comment(self, data):
        self.comments.append((data, self.getpos()[0]))

    def handle_data(self, data):
        self.text.append(data)


def main(path):
    p = pathlib.Path(path)
    src = p.read_text(encoding="utf-8")
    page = Page()
    page.feed(src)
    base = p.parent
    errors, warnings = [], []
    ids = [i for i, _ in page.ids]

    for i, ln in page.ids:
        if ids.count(i) > 1:
            errors.append(f"line {ln}: duplicate id '{i}'")

    panels = {a.get("id") for t, a, _ in page.tags if t == "section" and "panel" in a.get("class", "")}
    in_nav = False
    for t, a, ln in page.tags:
        if t == "nav" and a.get("id") == "tabs":
            in_nav = True
        if in_nav and t == "a":
            target = a.get("href", "")[1:]
            if target not in panels:
                errors.append(f"line {ln}: tab '{a.get('href')}' has no panel")
        if in_nav and t == "main":
            in_nav = False

    for t, a, ln in page.tags:
        href, srcattr = a.get("href"), a.get("src")
        if href and href.startswith("#") and len(href) > 1 and href[1:] not in ids:
            errors.append(f"line {ln}: link to missing id '{href}'")
        if t == "button" and "data-copy" in a and a["data-copy"] not in ids:
            errors.append(f"line {ln}: copy button points to missing id '{a['data-copy']}'")
        if t == "img" and not a.get("alt"):
            errors.append(f"line {ln}: image without alt text")
        loads = srcattr if t in ("img", "script", "iframe", "video", "audio", "source") else None
        if t == "link" and "stylesheet" in a.get("rel", ""):
            loads = href
        if loads and re.match(r"(https?:)?//", loads):
            errors.append(f"line {ln}: loads from the internet: {loads}")
        for ref in (loads, href if t == "a" else None):
            if not ref or ref.startswith(("#", "mailto:")) or re.match(r"(https?:)?//", ref):
                continue
            local = (base / ref.split("#")[0]).resolve()
            if not local.exists():
                errors.append(f"line {ln}: missing local file {ref}")
            elif re.match(r"[A-Za-z]:\\|/", ref):
                errors.append(f"line {ln}: absolute path {ref}")
        if t == "a" and href and re.match(r"https?://", href):
            warnings.append(f"line {ln}: external link {href}")

    if re.search(r"@import\s+url\(\s*['\"]?(https?:)?//", src):
        errors.append("CSS @import loads from the internet")
    text = " ".join(page.text)
    if re.search(r"lorem ipsum|dolor sit amet", text, re.I):
        errors.append("leftover lorem ipsum")
    if re.search(r"\bTEMPLATE\b", text) or any("tpl-note" in a.get("class", "") for _, a, _ in page.tags):
        errors.append("TEMPLATE line still on the page")
    for c, ln in page.comments:
        if re.search(r"\bEDIT\b", c) and "marked EDIT" not in c:
            warnings.append(f"line {ln}: EDIT marker: {c.strip()[:70]}")
    for t, a, ln in page.tags:
        if "fillin" in a.get("class", "").split():
            warnings.append(f"line {ln}: fill-in box still on the page")

    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("warning", w)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "index.html"))
