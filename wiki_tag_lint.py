"""Validate and normalize YAML tags across the wiki.

Run without arguments to lint. Use ``--fix`` to apply the canonical alias map,
remove duplicates, and update the page's ``updated`` date.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
from pathlib import Path
import re


WIKI_ROOT = Path(__file__).resolve().parent / "wiki"
TAG_LINE = re.compile(r"^tags:\s*\[(.*?)\]\s*$", re.MULTILINE)
UPDATED_LINE = re.compile(r"^updated:\s*\d{4}-\d{2}-\d{2}\s*$", re.MULTILINE)
VALID_TAG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Preferred spellings: left is retired, right is used. Edit these for your subject.
DEPRECATED_TAGS = {
    "data-centre": "data-centres",
    "defense": "defence",
    "organisation": "organization",
    "primary-document": "primary-source",
    "semiconductor": "semiconductors",
    "supply-chains": "supply-chain",
    "tariff": "tariffs",
}


def parse_tags(raw: str) -> list[str] | None:
    match = TAG_LINE.search(raw)
    if not match:
        return None
    return [part.strip().strip('"\'') for part in match.group(1).split(",") if part.strip()]


def normalize(tags: list[str]) -> list[str]:
    result: list[str] = []
    for tag in tags:
        canonical = DEPRECATED_TAGS.get(tag, tag)
        if canonical not in result:
            result.append(canonical)
    return result


def scan() -> tuple[list[Path], Counter[str], list[str]]:
    pages: list[Path] = []
    counts: Counter[str] = Counter()
    errors: list[str] = []
    for page in sorted(WIKI_ROOT.rglob("*.md")):
        raw = page.read_text(encoding="utf-8-sig")
        tags = parse_tags(raw)
        if tags is None:
            continue  # index.md and log.md are current infrastructure exceptions
        pages.append(page)
        counts.update(tags)
        relative = page.relative_to(WIKI_ROOT.parent)
        for tag in tags:
            if tag in DEPRECATED_TAGS and DEPRECATED_TAGS[tag] != tag:
                errors.append(f"{relative}: deprecated tag '{tag}' -> '{DEPRECATED_TAGS[tag]}'")
            if not VALID_TAG.fullmatch(tag):
                errors.append(f"{relative}: invalid tag format '{tag}'")
        duplicates = [tag for tag, count in Counter(tags).items() if count > 1]
        if duplicates:
            errors.append(f"{relative}: duplicate tags {duplicates}")
    return pages, counts, errors


def fix_pages(as_of: str) -> int:
    changed = 0
    for page in sorted(WIKI_ROOT.rglob("*.md")):
        raw = page.read_text(encoding="utf-8-sig")
        tags = parse_tags(raw)
        if tags is None:
            continue
        canonical = normalize(tags)
        if canonical == tags:
            continue
        new_line = "tags: [" + ", ".join(canonical) + "]"
        raw = TAG_LINE.sub(new_line, raw, count=1)
        if UPDATED_LINE.search(raw):
            raw = UPDATED_LINE.sub(f"updated: {as_of}", raw, count=1)
        page.write_text(raw, encoding="utf-8", newline="\n")
        changed += 1
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="apply canonical aliases and remove duplicates")
    parser.add_argument("--date", default=date.today().isoformat(), help="updated date used with --fix")
    args = parser.parse_args()

    before_pages, before_counts, before_errors = scan()
    if args.fix:
        changed = fix_pages(args.date)
        pages, counts, errors = scan()
        print(
            f"fixed_pages={changed} pages={len(pages)} "
            f"assignments={sum(before_counts.values())}->{sum(counts.values())} "
            f"distinct_tags={len(before_counts)}->{len(counts)}"
        )
    else:
        pages, counts, errors = before_pages, before_counts, before_errors
        print(f"pages={len(pages)} assignments={sum(counts.values())} distinct_tags={len(counts)}")

    if errors:
        for error in errors:
            print(error)
        return 1
    print("tag vocabulary: clean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
