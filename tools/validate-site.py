#!/usr/bin/env python3
"""Validate TravizPeru static site: links, JSON-LD, sitemap, brand rules."""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
SKIP_HTML = {
    "googlebae6ce3ca80e1160.html",
    "googlee78258099a53c17a.html",
}
REDIRECTS = {
    "luxury-private-tours-peru/index.html",
    "es/viaje-de-lujo-a-peru-a-medida/index.html",
    "blog/peru-altitude-sickness-luxury-trip/index.html",
}
BRAND = [
    (re.compile(r"luxury", re.I), "luxury"),
    (re.compile(r"\blujo\b", re.I), "lujo"),
    (re.compile(r"\bluxe\b", re.I), "luxe"),
    (re.compile(r"豪华"), "豪华"),
    (re.compile(r"ラグジュアリー"), "ラグジュアリー"),
    (re.compile(r"24\s*/\s*7", re.I), "24/7"),
    (re.compile(r"24 hours", re.I), "24 hours"),
    (re.compile(r"24 horas", re.I), "24 horas"),
    (re.compile(r"\b24h\b", re.I), "24h"),
    (re.compile(r"Lima Tours", re.I), "Lima Tours"),
    (re.compile(r"Turismo Inkaiko", re.I), "Turismo Inkaiko"),
]


class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.srcs = []
        self.imgs = []
        self.titles = []
        self.h1s = []
        self.metas = []
        self.canonicals = []
        self.jsonld = []
        self._title = False
        self._h1 = False
        self._json = False
        self._buf = []

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        if ad.get("id"):
            self.ids.append(ad["id"])
        if tag == "a" and "href" in ad:
            self.hrefs.append(ad["href"])
        if tag in ("img", "script", "source", "iframe") and ad.get("src"):
            self.srcs.append(ad["src"])
        if tag == "link" and ad.get("href"):
            self.srcs.append(ad["href"])
            rel = ad.get("rel") or ""
            if "canonical" in rel:
                self.canonicals.append(ad.get("href"))
        if tag == "img":
            self.imgs.append(ad)
        if tag == "meta":
            self.metas.append(ad)
        if tag == "title":
            self._title = True
            self._buf = []
        if tag == "h1":
            self._h1 = True
            self._buf = []
        if tag == "script" and ad.get("type") == "application/ld+json":
            self._json = True
            self._buf = []

    def handle_endtag(self, tag):
        if tag == "title" and self._title:
            self._title = False
            self.titles.append("".join(self._buf).strip())
        if tag == "h1" and self._h1:
            self._h1 = False
            self.h1s.append("".join(self._buf).strip())
        if tag == "script" and self._json:
            self._json = False
            self.jsonld.append("".join(self._buf))

    def handle_data(self, data):
        if self._title or self._h1 or self._json:
            self._buf.append(data)


def page_url(p: Path) -> str:
    rel = p.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "https://travizperu.com/"
    if rel.endswith("/index.html"):
        return "https://travizperu.com/" + rel[:-10]
    return "https://travizperu.com/" + rel


def exists_path(path: str) -> bool:
    if not path or path == "/":
        return (ROOT / "index.html").exists()
    path = unquote(path.split("?")[0])
    candidates = []
    if path.endswith("/"):
        candidates += [ROOT / path.lstrip("/") / "index.html"]
    else:
        candidates += [
            ROOT / path.lstrip("/"),
            ROOT / (path.lstrip("/") + ".html"),
            ROOT / path.lstrip("/") / "index.html",
        ]
    return any(c.exists() for c in candidates)


def resolve(href: str, page: Path):
    if not href or href.startswith(("mailto:", "tel:", "javascript:", "data:")):
        return None
    if href.startswith("#"):
        return ("hash", href[1:], page)
    parsed = urlparse(href)
    if parsed.scheme in ("http", "https"):
        if parsed.netloc.lower() in ("travizperu.com", "www.travizperu.com"):
            return ("internal", parsed.path or "/", parsed.fragment)
        return None
    if href.startswith("//"):
        return None
    path = href.split("#")[0].split("?")[0]
    frag = href.split("#")[1] if "#" in href else ""
    if not path:
        return ("hash", frag, page)
    if path.startswith("/"):
        return ("internal", unquote(path), frag)
    target = (page.parent / path).resolve()
    try:
        rel = "/" + target.relative_to(ROOT).as_posix()
    except ValueError:
        return ("bad", href)
    return ("internal", rel, frag)


def main() -> int:
    errors = []
    html_files = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts]

    # sitemap
    try:
        tree = ET.parse(ROOT / "sitemap.xml")
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [el.text for el in tree.findall(".//sm:loc", ns)]
        if len(locs) != len(set(locs)):
            errors.append("sitemap has duplicate loc values")
        for loc in locs:
            if not loc.startswith("https://travizperu.com"):
                errors.append(f"sitemap non-canonical loc: {loc}")
            path = urlparse(loc).path
            if not exists_path(path):
                errors.append(f"sitemap URL missing locally: {loc}")
    except Exception as e:
        errors.append(f"sitemap.xml parse error: {e}")

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if "Sitemap: https://travizperu.com/sitemap.xml" not in robots:
        errors.append("robots.txt missing sitemap URL")
    if "Disallow: /" in robots and "Allow: /" not in robots:
        errors.append("robots.txt disallows crawling")

    titles = defaultdict(list)
    for p in html_files:
        rel = p.relative_to(ROOT).as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")
        parser = Parser()
        try:
            parser.feed(text)
        except Exception as e:
            errors.append(f"{rel}: HTML parse error {e}")
            continue

        if rel not in REDIRECTS:
            for cre, name in BRAND:
                if cre.search(text):
                    errors.append(f"{rel}: brand rule hit ({name})")

        ids = Counter(parser.ids)
        for i, n in ids.items():
            if n > 1:
                errors.append(f"{rel}: duplicate id #{i}")

        for img in parser.imgs:
            alt = img.get("alt")
            if alt is None or alt.strip() == "":
                errors.append(f"{rel}: image missing alt ({img.get('src')})")

        for i, block in enumerate(parser.jsonld):
            try:
                json.loads(block)
            except Exception as e:
                errors.append(f"{rel}: JSON-LD #{i} parse error: {e}")

        if rel not in SKIP_HTML and rel not in REDIRECTS and rel != "pt/index.html":
            if not parser.titles:
                errors.append(f"{rel}: missing title")
            else:
                titles[parser.titles[0]].append(rel)
            if rel != "404.html" and len(parser.h1s) != 1:
                errors.append(f"{rel}: expected 1 h1, found {len(parser.h1s)}")
            desc = [m.get("content") for m in parser.metas if m.get("name") == "description"]
            if rel != "404.html" and (not desc or not desc[0]):
                errors.append(f"{rel}: missing meta description")
            if rel not in ("404.html",) and not parser.canonicals:
                errors.append(f"{rel}: missing canonical")
            elif parser.canonicals and rel not in ("404.html",):
                expected = page_url(p)
                if parser.canonicals[0] != expected:
                    errors.append(f"{rel}: canonical {parser.canonicals[0]} != {expected}")

        ids_on_page = set(parser.ids)
        for href in parser.hrefs:
            r = resolve(href, p)
            if not r:
                continue
            if r[0] == "hash":
                if r[1] and r[1] not in ids_on_page:
                    errors.append(f"{rel}: missing hash #{r[1]}")
            elif r[0] == "internal":
                path, frag = r[1], r[2]
                if not exists_path(path):
                    errors.append(f"{rel}: broken link {href}")
                elif frag:
                    # resolve target file
                    if path in ("", "/"):
                        tf = ROOT / "index.html"
                    elif path.endswith("/"):
                        tf = ROOT / path.strip("/") / "index.html"
                    else:
                        cand = ROOT / path.lstrip("/")
                        tf = cand if cand.is_file() else ROOT / path.lstrip("/") / "index.html"
                    if tf.exists():
                        ttext = tf.read_text(encoding="utf-8", errors="replace")
                        if f'id="{frag}"' not in ttext and f"id='{frag}'" not in ttext:
                            errors.append(f"{rel}: missing #{frag} on {tf.relative_to(ROOT)}")
            elif r[0] == "bad":
                errors.append(f"{rel}: unresolvable {href}")

        for src in parser.srcs:
            if src.startswith(("http://", "https://", "data:", "//", "mailto:")):
                if src.startswith("https://travizperu.com"):
                    path = urlparse(src).path
                    if path and not exists_path(path) and not (ROOT / path.lstrip("/")).exists():
                        errors.append(f"{rel}: missing asset {src}")
                continue
            path = src.split("?")[0]
            r = resolve(path, p)
            if r and r[0] == "internal":
                pth = r[1]
                if not (ROOT / pth.lstrip("/")).exists() and not exists_path(pth):
                    errors.append(f"{rel}: missing asset {src}")

    for title, files in titles.items():
        public = [f for f in files if "thanks" not in f and "gracias" not in f]
        if len(files) > 1:
            errors.append(f"duplicate title '{title}' -> {files}")

    # required files
    for req in ("favicon.ico", "favicon.svg", "apple-touch-icon.png", "llms.txt", "robots.txt"):
        if not (ROOT / req).exists():
            errors.append(f"missing {req}")

    if errors:
        print(f"FAIL {len(errors)} issue(s)")
        for e in errors:
            print(" -", e)
        return 1
    print(f"OK {len(html_files)} HTML files, sitemap, JSON-LD, links, brand rules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
