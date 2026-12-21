#!/usr/bin/env python3
"""Static checks that the original project's CI lacked.

Checks:
  1. bilingual structure parity — en/zh guide, README and examples have the
     same heading *structure* (level sequence). Text is translated, so exact
     wording is not compared; a missing or extra section changes the sequence.
  2. relative Markdown links resolve, except an explicit allowlist of paths
     that are intentionally absent in this Python port (the rulebooks live as
     Python data, and the examples contain fictional record links).
  3. skill frontmatter has a matching name and a description.
  4. both READMEs reference all three skills.

Exits non-zero if any check fails, so it can run in CI.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]

BILINGUAL_PAIRS = [
    (ROOT / "README.md", ROOT / "README.zh-CN.md"),
    (ROOT / "docs/en/guide.md", ROOT / "docs/zh-CN/guide.md"),
    (ROOT / "examples/README.md", ROOT / "examples/README.zh-CN.md"),
]

SKILL_NAMES = ["project-exec", "project-log", "project-retro"]

# These targets are intentionally not standalone files in the Python port:
#  - skills/... : rulebooks are embedded as Python data (use `export` to rebuild)
#  - the cancellation.* records inside examples are fictional illustrative links
LINK_ALLOWLIST_PREFIXES = (
    "skills",
    "../skills",
    "../../skills",
    "requirements/",
    "designs/",
    "tests/",
)

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def _heading_levels(path: Path) -> list[int]:
    return [
        len(m.group(1))
        for line in path.read_text(encoding="utf-8").splitlines()
        if (m := _HEADING_RE.match(line))
    ]


def check_bilingual_parity() -> list[str]:
    failures: list[str] = []
    for en, zh in BILINGUAL_PAIRS:
        if not en.exists() or not zh.exists():
            failures.append(f"missing file in pair: {en.name} / {zh.name}")
            continue
        en_levels, zh_levels = _heading_levels(en), _heading_levels(zh)
        if en_levels != zh_levels:
            failures.append(
                f"heading structure mismatch: {en.relative_to(ROOT)} vs "
                f"{zh.relative_to(ROOT)} (levels {en_levels} vs {zh_levels})"
            )
    return failures


def _is_allowed(target: str) -> bool:
    posix = PurePosixPath(target.replace("\\", "/"))
    return any(posix.as_posix().startswith(p) for p in LINK_ALLOWLIST_PREFIXES)


def check_links() -> list[str]:
    failures: list[str] = []
    md_files = [
        p
        for p in ROOT.rglob("*.md")
        if ".git" not in p.parts and "content" not in p.parts
    ]
    for md in md_files:
        for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            for target in _LINK_RE.findall(line):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                clean = target.split("#")[0]
                if not clean or _is_allowed(clean):
                    continue
                resolved = (md.parent / clean).resolve()
                if not resolved.exists():
                    failures.append(
                        f"broken link: {md.relative_to(ROOT)}:{lineno} -> {target}"
                    )
    return failures


def check_frontmatter() -> list[str]:
    failures: list[str] = []
    content_root = ROOT / "src/project_done/content"
    for name in SKILL_NAMES:
        msg = content_root / f"{name.replace('-', '_')}.py"
        if not msg.exists():
            failures.append(f"missing content module: {msg.name}")
            continue
        text = msg.read_text(encoding="utf-8")
        if "'name': '" + name + "'" not in text and '"name": "' + name + '"' not in text:
            failures.append(f"{msg.name}: frontmatter name {name!r} not found")
        if "description" not in text:
            failures.append(f"{msg.name}: no description field")
    return failures


def check_skill_references() -> list[str]:
    failures: list[str] = []
    for readme in (ROOT / "README.md", ROOT / "README.zh-CN.md"):
        text = readme.read_text(encoding="utf-8")
        for name in SKILL_NAMES:
            if name not in text:
                failures.append(f"{readme.name} does not reference {name}")
    return failures


def main() -> int:
    checks = [
        ("bilingual heading structure", check_bilingual_parity),
        ("relative links", check_links),
        ("frontmatter", check_frontmatter),
        ("skill references", check_skill_references),
    ]
    total_failures = 0
    for label, fn in checks:
        failures = fn()
        if failures:
            print(f"[FAIL] {label}: {len(failures)} issue(s)")
            for f in failures:
                print(f"   - {f}")
            total_failures += len(failures)
        else:
            print(f"[OK]   {label}")
    if total_failures:
        print(f"\n{total_failures} documentation check(s) failed.")
        return 1
    print("\nAll documentation checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
