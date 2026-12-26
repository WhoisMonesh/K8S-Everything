#!/usr/bin/env python3
"""Verify README/COMPLETE-INDEX counts match disk and guard against stale API typos."""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Patterns that should never reappear in documentation outside explicit deprecation context
FORBIDDEN_PATTERNS = [
    ("ValidationAdmissionWebhook", "Typo — use ValidatingAdmissionWebhook"),
    ("--delete-local-data", "Deprecated kubectl flag — use --delete-emptydir-data"),
    ("kubectl version --short", "Removed kubectl flag — use kubectl version"),
]


def count_assets():
    md_files = [
        p for p in REPO_ROOT.rglob("*.md") if ".git" not in p.parts and ".github" not in p.parts
    ]
    yaml_files = [
        p
        for p in list((REPO_ROOT / "examples").rglob("*.yaml"))
        + list((REPO_ROOT / "15-advanced-patterns").rglob("*.yaml"))
        if ".git" not in p.parts
    ]
    sh_files = [
        p for p in (REPO_ROOT / "15-advanced-patterns").rglob("*.sh") if ".git" not in p.parts
    ]
    return len(md_files), len(yaml_files) + len(sh_files)


def check_totals(total_md, total_assets):
    errors = []
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    index = (REPO_ROOT / "COMPLETE-INDEX.md").read_text(encoding="utf-8")

    m_readme = re.search(r"(\d+)\s+Markdown guides & references,\s+and\s+(\d+)\s+hands-on YAML/script manifests", readme)
    if not m_readme:
        errors.append("README.md: total count banner not found")
    else:
        r_md, r_assets = int(m_readme.group(1)), int(m_readme.group(2))
        if (r_md, r_assets) != (total_md, total_assets):
            errors.append(
                f"README.md reports {r_md} md / {r_assets} YAML+script, disk has {total_md} / {total_assets}"
            )

    m_index = re.search(r"(\d+)\s+Markdown documents \+\s+(\d+)\s+YAML/script examples", index)
    if not m_index:
        errors.append("COMPLETE-INDEX.md: total count banner not found")
    else:
        i_md, i_assets = int(m_index.group(1)), int(m_index.group(2))
        if (i_md, i_assets) != (total_md, total_assets):
            errors.append(
                f"COMPLETE-INDEX.md reports {i_md} md / {i_assets} YAML+script, disk has {total_md} / {total_assets}"
            )

    return errors


def check_forbidden_patterns():
    errors = []
    for path in sorted(REPO_ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), 1):
            for pat, msg in FORBIDDEN_PATTERNS:
                if pat in line and "removed" not in line.lower() and "deprecated" not in line.lower():
                    errors.append(f"{path.relative_to(REPO_ROOT)}:{lineno}: {pat} ({msg})")
    return errors


def main():
    total_md, total_assets = count_assets()
    print(f"Disk counts: {total_md} Markdown files, {total_assets} YAML/script assets")

    errors = check_totals(total_md, total_assets) + check_forbidden_patterns()
    if errors:
        print("ERRORS:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("All counts and hygiene checks passed!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
