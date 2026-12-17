#!/usr/bin/env python3
"""Check local HTML links and basic accessibility requirements."""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import html5lib

ROOT = Path(__file__).resolve().parents[1]
IGNORED_SCHEMES = ("http:", "https:", "mailto:", "tel:", "data:", "javascript:")


class SiteAudit(HTMLParser):
    def __init__(self, path: Path) -> None:
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids: set[str] = set()
        self.links: list[tuple[str, str]] = []
        self.resources: list[tuple[str, str]] = []
        self.issues: list[str] = []
        self.headings: list[int] = []
        self.nav_count = 0
        self.interactive: list[dict[str, object]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        line, _ = self.getpos()

        if "style" in values:
            self.issues.append(f"line {line}: move inline styles into a stylesheet class")
        if tag == "style":
            self.issues.append(f"line {line}: move embedded styles into an external stylesheet")

        for name, value in attrs:
            if name in {"href", "src"} and value:
                self.resources.append((value, f"line {line}"))
            if name == "id" and value:
                if value in self.ids:
                    self.issues.append(f"line {line}: duplicate id {value!r}")
                self.ids.add(value)
        names = [name for name, _ in attrs]
        duplicates = {name for name in names if names.count(name) > 1}
        for name in sorted(duplicates):
            self.issues.append(f"line {line}: duplicate attribute {name!r}")

        if tag == "a":
            href = values.get("href")
            if href:
                self.links.append((href, f"line {line}"))

        if tag == "img" and "alt" not in values:
            self.issues.append(f"line {line}: image is missing alt text")

        if tag in {"a", "button"}:
            accessible_name = values.get("aria-label") or values.get("title") or ""
            self.interactive.append(
                {"tag": tag, "line": line, "name": accessible_name}
            )
        elif tag == "img" and values.get("alt"):
            for item in self.interactive:
                item["name"] = f"{item['name']} {values['alt']}".strip()

        if tag == "nav":
            self.nav_count += 1
            if not values.get("aria-label") and not values.get("aria-labelledby"):
                self.issues.append(f"line {line}: navigation landmark needs an accessible label")

        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if text:
            for item in self.interactive:
                item["name"] = f"{item['name']} {text}".strip()

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.interactive) - 1, -1, -1):
            item = self.interactive[index]
            if item["tag"] == tag:
                if not str(item["name"]).strip():
                    self.issues.append(
                        f"line {item['line']}: {tag} has no accessible name"
                    )
                del self.interactive[index:]
                return

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)


def audit_file(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8-sig")
    html5_parser = html5lib.HTMLParser(strict=False)
    html5_parser.parse(source)
    errors = [
        f"{path.relative_to(ROOT)}: HTML parse error at line {position[0]}: {code}"
        for position, code, _ in html5_parser.errors
    ]
    parser = SiteAudit(path)
    parser.feed(source)
    parser.close()
    errors.extend(f"{path.relative_to(ROOT)}: {issue}" for issue in parser.issues)

    if not parser.headings or 1 not in parser.headings:
        errors.append(f"{path.relative_to(ROOT)}: page needs a level-one heading")
    if parser.headings.count(1) > 1:
        errors.append(f"{path.relative_to(ROOT)}: page has multiple level-one headings")

    for href, location in parser.resources:
        if href.startswith(IGNORED_SCHEMES):
            continue
        target_text, _, fragment = href.partition("#")
        target = (path.parent / target_text).resolve() if target_text else path.resolve()
        if not target.is_file() and (target_text or href.startswith("#")):
            errors.append(f"{path.relative_to(ROOT)}: {location}: broken link {href!r}")
            continue
        if fragment:
            target_source = target.read_text(encoding="utf-8-sig")
            if not re.search(
                rf"\bid\s*=\s*([\"']){re.escape(fragment)}\1", target_source
            ):
                errors.append(
                    f"{path.relative_to(ROOT)}: {location}: missing target #{fragment}"
                )

    return errors


def main() -> int:
    html_files = sorted(
        path
        for path in ROOT.rglob("*.html")
        if ".git" not in path.parts
    )
    errors = [error for path in html_files for error in audit_file(path)]
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} issue(s) across {len(html_files)} HTML pages.")
        return 1
    print(f"Checked {len(html_files)} HTML pages: links and basic accessibility passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
