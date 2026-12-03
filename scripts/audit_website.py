from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from collections import Counter
import sys

ROOT = Path("website").resolve()

EXPECTED = [
    "index.html",
    "practice.html",
    "crystal.html",
    "events.html",
    "rules.html",
    "leaderboards.html",
    "profile.html",
]

errors = 0

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.lang = None
        self.title = False
        self.description = False
        self.viewport = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)

        if tag == "html":
            self.lang = a.get("lang")

        if tag == "title":
            self.title = True

        if tag == "meta":
            name = a.get("name", "").lower()
            if name == "description" and a.get("content", "").strip():
                self.description = True
            if name == "viewport" and a.get("content", "").strip():
                self.viewport = True

        if "id" in a:
            self.ids.append(a["id"])

        for attr in ("href", "src"):
            value = a.get(attr)
            if value:
                self.links.append(value.strip())

def report(message):
    global errors
    errors += 1
    print("[FAIL]", message)

pages = {}

for name in EXPECTED:
    file = ROOT / name
    if not file.is_file():
        report(f"Missing required page: website/{name}")
        continue

    parser = PageParser()
    try:
        parser.feed(file.read_text(encoding="utf-8"))
    except Exception as exc:
        report(f"Cannot parse {name}: {exc}")
        continue

    pages[file.resolve()] = parser

    if parser.lang != "en":
        report(f"{name}: missing or incorrect html lang")
    if not parser.title:
        report(f"{name}: missing title")
    if not parser.description:
        report(f"{name}: missing meta description")
    if not parser.viewport:
        report(f"{name}: missing viewport metadata")

    for ident, count in Counter(parser.ids).items():
        if count > 1:
            report(f"{name}: duplicate id '{ident}'")

for file, parser in pages.items():
    for value in parser.links:
        if not value or value.startswith(("data:", "mailto:", "tel:", "javascript:")):
            continue

        parsed = urlsplit(value)

        if parsed.scheme or parsed.netloc:
            continue

        target = (file.parent / unquote(parsed.path)).resolve() if parsed.path else file

        if not target.is_relative_to(ROOT):
            report(f"{file.name}: local link escapes website: {value}")
            continue

        if target.is_dir():
            target = target / "index.html"

        if not target.exists():
            report(f"{file.name}: missing local target: {value}")
            continue

        if parsed.fragment and target.suffix.lower() == ".html":
            target_parser = pages.get(target)

            if target_parser is None:
                target_parser = PageParser()
                try:
                    target_parser.feed(target.read_text(encoding="utf-8"))
                except Exception:
                    report(f"{file.name}: cannot parse fragment target: {value}")
                    continue

            if unquote(parsed.fragment) not in target_parser.ids:
                report(f"{file.name}: missing fragment target: {value}")

if errors:
    print(f"\nWebsite audit failed: {errors} issue(s).")
    sys.exit(1)

print(f"Website audit passed: {len(pages)} required pages checked, no issues found.")
