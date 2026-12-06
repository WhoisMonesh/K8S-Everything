#!/usr/bin/env python3
"""Validate all internal markdown links and section anchors in the K8S-Everything repository."""

import os
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOTAL_LINKS = 0
BROKEN_LINKS = []
HEADINGS_CACHE = {}


def slugify_heading(heading):
    """Convert a Markdown heading into a GitHub-style anchor slug."""
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    return slug.replace(" ", "-")


def get_headings(filepath):
    """Return the set of valid anchor slugs for a Markdown file."""
    resolved = filepath.resolve()
    if resolved in HEADINGS_CACHE:
        return HEADINGS_CACHE[resolved]

    content = resolved.read_text(encoding="utf-8", errors="ignore")
    no_code = re.sub(r"```[\s\S]*?```", "", content)
    slugs = set()
    counts = {}

    for line in no_code.splitlines():
        match = re.match(r"^#{1,6}\s+(.+)$", line)
        if not match:
            continue
        base = slugify_heading(match.group(1))
        if base in counts:
            counts[base] += 1
            slugs.add(f"{base}-{counts[base]}")
        else:
            counts[base] = 0
            slugs.add(base)

    HEADINGS_CACHE[resolved] = slugs
    return slugs


def resolve_link(source_file, link_target):
    """Check if a link target resolves to an existing file or directory."""
    if not link_target:
        return source_file.resolve()

    source_dir = source_file.parent

    if link_target.startswith("/"):
        resolved = (REPO_ROOT / link_target[1:]).resolve()
    else:
        resolved = (source_dir / link_target).resolve()

    if resolved.exists():
        if resolved.is_dir():
            readme = resolved / "README.md"
            return readme if readme.exists() else resolved
        return resolved

    if not resolved.suffix:
        md_path = resolved.with_suffix(".md")
        if md_path.exists():
            return md_path

    return None


def remove_code_blocks(content):
    """Remove fenced and inline code from content to avoid false positives."""
    content = re.sub(r"```[\s\S]*?```", "", content)
    content = re.sub(r"`[^`]+`", "", content)
    return content


def validate_links_in_file(filepath):
    """Validate all markdown links and anchors in a file."""
    global TOTAL_LINKS

    content = filepath.read_text(encoding="utf-8")
    cleaned_content = remove_code_blocks(content)
    link_pattern = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")

    for text, url in link_pattern.findall(cleaned_content):
        if url.startswith(("http://", "https://", "mailto:")) or "img.shields.io" in url:
            continue

        TOTAL_LINKS += 1

        if "#" in url:
            clean_url, anchor = url.split("#", 1)
        else:
            clean_url, anchor = url, ""

        resolved = resolve_link(filepath, clean_url)
        if resolved is None:
            BROKEN_LINKS.append((str(filepath.relative_to(REPO_ROOT)), text, url, "missing target"))
            continue

        if anchor and resolved.is_file() and resolved.suffix == ".md":
            if anchor.lower() not in get_headings(resolved):
                BROKEN_LINKS.append((str(filepath.relative_to(REPO_ROOT)), text, url, "missing anchor"))


def main():
    """Walk through all markdown files and validate links and anchors."""
    print("Validating internal links and anchors in K8S-Everything repository...")
    print(f"Repository root: {REPO_ROOT}")
    print()

    for root, _, files in os.walk(REPO_ROOT):
        if ".git" in Path(root).parts:
            continue
        for file in sorted(files):
            if file.endswith(".md"):
                validate_links_in_file(Path(root) / file)

    print(f"Total internal links validated: {TOTAL_LINKS}")
    print(f"Broken links found: {len(BROKEN_LINKS)}")
    print()

    if BROKEN_LINKS:
        print("BROKEN LINKS:")
        print("-" * 80)
        for source, text, url, reason in BROKEN_LINKS:
            print(f"  Source: {source}")
            print(f"  Text:   {text}")
            print(f"  URL:    {url} ({reason})")
            print()
    else:
        print("All internal links and anchors are valid!")

    print("Validation complete.")
    return 1 if BROKEN_LINKS else 0


if __name__ == "__main__":
    raise SystemExit(main())
