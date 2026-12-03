from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from collections import Counter
import re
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
    "network.html",
]

errors = 0


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []
        self.headings = []
        self.landmarks = []
        self.lang = None
        self.title = False
        self.description = False
        self.viewport = False
        self.main_count = 0
        self.active_names = []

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

        if tag == "img":
            self.images.append(a)
            if "alt" in a and a.get("alt", "").strip():
                for item in self.active_names:
                    item["text"].append(a["alt"].strip())

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(int(tag[1]))

        if tag in ("header", "nav", "main", "footer", "aside"):
            self.landmarks.append((tag, a))

        if tag == "main":
            self.main_count += 1

        if tag in ("a", "button", "summary"):
            item = {
                "tag": tag,
                "label": a.get("aria-label", "").strip(),
                "text": [],
                "href": a.get("href", ""),
                "target": a.get("target", ""),
                "rel": a.get("rel", "").lower().split(),
            }
            self.active_names.append(item)
            self.links.append(item)

    def handle_data(self, data):
        for item in self.active_names:
            item["text"].append(data.strip())

    def handle_endtag(self, tag):
        for index in range(len(self.active_names) - 1, -1, -1):
            if self.active_names[index]["tag"] == tag:
                self.active_names.pop(index)
                break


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
        parser.close()
    except Exception as exc:
        report(f"Cannot parse {name}: {exc}")
        continue

    pages[file.resolve()] = parser

    # Existing document checks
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

    # Image accessibility: empty alt is valid for decorative images.
    for image in parser.images:
        if "alt" not in image:
            report(f"{name}: image missing alt attribute: {image.get('src', '(unknown image)')}")

    # Accessible names for links, buttons and disclosure summaries.
    for item in parser.links:
        if not isinstance(item, dict):
            continue

        accessible_name = item["label"] or " ".join(item["text"]).strip()

        if not accessible_name:
            report(
                f"{name}: {item['tag']} has no accessible name"
                + (f": {item['href']}" if item["href"] else "")
            )

        if item["tag"] == "a" and item["target"].lower() == "_blank":
            if not {"noopener", "noreferrer"}.issubset(set(item["rel"])):
                report(f"{name}: external new-tab link missing noopener/noreferrer: {item['href']}")

    # Landmark checks
    if parser.main_count != 1:
        report(f"{name}: expected exactly one main landmark, found {parser.main_count}")

    for tag, attrs in parser.landmarks:
        if tag == "nav" and not (
            attrs.get("aria-label", "").strip()
            or attrs.get("aria-labelledby", "").strip()
        ):
            report(f"{name}: navigation landmark needs an accessible name")

    # Heading checks
    h1_count = parser.headings.count(1)

    if h1_count != 1:
        report(f"{name}: expected exactly one h1, found {h1_count}")

    previous = 0
    for level in parser.headings:
        if previous and level > previous + 1:
            report(f"{name}: heading level skipped from h{previous} to h{level}")
        previous = level


# Existing local-link, asset and fragment checks
for file, parser in pages.items():
    for value in parser.links:
        if not isinstance(value, str):
            continue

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
                    target_parser.close()
                except Exception:
                    report(f"{file.name}: cannot parse fragment target: {value}")
                    continue

            if unquote(parsed.fragment) not in target_parser.ids:
                report(f"{file.name}: missing fragment target: {value}")


# CSS accessibility checks
css_file = ROOT / "assets/css/style.css"

if not css_file.is_file():
    report("Missing website/assets/css/style.css")
else:
    css = css_file.read_text(encoding="utf-8")

    if not re.search(r":focus-visible\s*\{\s*outline\s*:", css):
        report("CSS: missing a general visible :focus-visible outline rule")

    if "prefers-reduced-motion" not in css:
        report("CSS: missing prefers-reduced-motion support")


if errors:
    print(f"\nWebsite accessibility audit failed: {errors} issue(s).")
    sys.exit(1)

print(
    f"Website audit passed: {len(pages)} required pages checked. "
    "Structure, links and static accessibility checks passed."
)
