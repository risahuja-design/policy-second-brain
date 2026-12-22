"""Structure checker for the wiki. Read-only: it never changes a file.

    python wiki_check.py               run every check
    python wiki_check.py --unchecked   list source pages not marked "full" or "claims",
                                       most-linked first

It tests structure (links, sources, catalogue), not whether a claim is true.
Exit code is 1 if a live page has a broken link, bad source slug, missing
frontmatter or missing catalogue entry.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
WIKI = ROOT / "wiki"
ARCHIVES = ("log", "log-archive", "overview-threads-archive")
NAV = ("index", "overview") + ARCHIVES
CHECK_VALUES = {"full", "claims", "partial", "numbers", "no"}
FILE_NAME = r"[^/\\`\"\n|]{3,}?\.(?:pdf|docx|pptx|xlsx|webp|png|md)(?![a-z])"
SIZE_LIMITS = {"index": 40_000, "overview": 30_000}
SUBINDEX_LIMIT = 100_000


def is_archive(key: str) -> bool:
    return key.startswith(ARCHIVES)


def is_nav(key: str) -> bool:
    return key.startswith("indexes/") or key.startswith(NAV)


def norm(heading: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[#|^:%\[\]*`~]", " ", heading)).strip().lower()


def frontmatter(text: str) -> str | None:
    match = re.match(r"\ufeff?---\n(.*?)\n---", text, re.S)
    return match.group(1) if match else None


def field(block: str, name: str) -> str | None:
    match = re.search(rf"^{name}:[ \t]*(.*?)[ \t]*$", block, re.M)
    return match.group(1).strip("\"'") if match else None


def source_list(block: str) -> list[str]:
    match = re.search(r"^sources:\s*\[(.*?)\]", block, re.M | re.S)
    if match:
        return [s.strip().strip("\"'") for s in match.group(1).split(",") if s.strip()]
    match = re.search(r"^sources:[ \t]*\n((?:[ \t]+-.*\n?)+)", block, re.M)
    return [s.strip() for s in re.findall(r"-\s*\"?([^\"\n]+)", match.group(1))] if match else []


def squash(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def missing_originals(pages: dict[str, str]) -> list[str]:
    """Source pages that name a file, none of which can be found."""
    held = {
        squash(name)
        for _, _, names in os.walk(ROOT / "raw")
        for name in names
    }
    lost = []
    for key, text in pages.items():
        if not key.startswith("sources/"):
            continue
        names = {squash(n) for n in re.findall(FILE_NAME, text)}
        if not names or names & held:
            continue
        flat = squash(text)
        if any(h in flat for h in held if len(h) > 12):
            continue
        paths = re.findall(r"[A-Z]:[\\/][^`\n\"|*]+?\.(?:pdf|docx|pptx|xlsx|webp|png|md)", text)
        if not any(os.path.exists(path) for path in paths):
            lost.append(key)
    return lost


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--unchecked", action="store_true", help="list source pages not yet fully checked")
    args = parser.parse_args()

    pages = {
        p.relative_to(WIKI).as_posix()[:-3]: p.read_text(encoding="utf-8").replace("\r\n", "\n")
        for p in WIKI.rglob("*.md")
    }
    lower = {k.lower(): k for k in pages}
    by_name: dict[str, list[str]] = defaultdict(list)
    for key in pages:
        by_name[key.split("/")[-1].lower()].append(key)
    headings = {k: {norm(h) for h in re.findall(r"^#{1,6}\s+(.*?)\s*$", t, re.M)} for k, t in pages.items()}

    def resolve(target: str) -> str | None:
        target = target.strip().rstrip("\\")
        if target.lower() in lower:
            return lower[target.lower()]
        if "/" not in target and by_name.get(target.lower()):
            return by_name[target.lower()][0]
        return None

    inbound: dict[str, set[str]] = defaultdict(set)
    catalogued: set[str] = set()
    errors: list[str] = []
    notes: list[str] = []
    links = 0
    for key, text in pages.items():
        body = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)
        for raw in re.findall(r"\[\[([^\]\n]+)\]\]", body):
            links += 1
            target, _, anchor = raw.split("|")[0].rstrip("\\").partition("#")
            found = key if not target.strip() else resolve(target)
            bucket = notes if is_archive(key) else errors
            if not found:
                bucket.append(f"broken link: {key} -> {target}")
                continue
            if found != key and not is_nav(key):
                inbound[found].add(key)
            if key.startswith("indexes/"):
                catalogued.add(found)
            if anchor and not anchor.startswith("^") and norm(anchor.split("#")[-1]) not in headings[found]:
                bucket.append(f"heading not found: {key} -> {raw}")

    content = [k for k in pages if "/" in k and not k.startswith("indexes/")]
    status: Counter[str] = Counter()
    unchecked: list[tuple[int, str, str]] = []
    for key in content:
        block = frontmatter(pages[key])
        if block is None:
            errors.append(f"no frontmatter: {key}")
            continue
        for name in ("title", "type", "tags", "sources", "created", "updated"):
            if not re.search(rf"^{name}:", block, re.M):
                errors.append(f"frontmatter field '{name}' missing: {key}")
        slugs = source_list(block)
        errors += [f"source slug has no page: {key} -> {s}" for s in slugs if f"sources/{s}" not in pages]
        if key not in catalogued:
            errors.append(f"not in any sub-index: {key}")
        if key.startswith("sources/"):
            if not slugs or slugs[0] != key.split("/")[-1]:
                errors.append(f"source page does not list itself first: {key}")
            value = field(block, "checked")
            if value is not None and value not in CHECK_VALUES:
                errors.append(f"checked: '{value}' is not a valid value: {key}")
            if value in ("full", "claims", "partial", "numbers") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", field(block, "checked_on") or ""):
                errors.append(f"checked without a checked_on date: {key}")
            status[value or "not recorded"] += 1
            if value not in ("full", "claims"):
                unchecked.append((len(inbound[key]), key, value or "not recorded"))

    if args.unchecked:
        print(f"Source pages not yet fully checked: {len(unchecked)} (inbound links, status, page)")
        for count, key, value in sorted(unchecked, key=lambda row: (-row[0], row[1])):
            print(f"{count:4}  {value:13} {key}")
        return 0

    notes += [f"no other page links here: {k}" for k in content if not inbound[k]]
    for key, text in pages.items():
        limit = SIZE_LIMITS.get(key) or (SUBINDEX_LIMIT if key.startswith("indexes/") else None)
        size = len(text.encode("utf-8"))
        if limit and size > limit:
            notes.append(f"over size limit: {key} ({size:,} bytes, limit {limit:,})")

    notes += [f"original file not found: {k}" for k in missing_originals(pages)]

    print(f"pages={len(pages)} links={links}")
    print("source pages by check status: " + ", ".join(f"{k}={v}" for k, v in status.most_common()))
    print(f"\nERRORS: {len(errors)}")
    print("\n".join(errors) or "none")
    print(f"\nNOTES: {len(notes)}")
    print("\n".join(notes) or "none")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
