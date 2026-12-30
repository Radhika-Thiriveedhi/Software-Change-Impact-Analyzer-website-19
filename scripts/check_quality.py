"""Static code quality, duplication, and hygiene scanner for ImpactScope."""

from __future__ import annotations

import collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {".git", "__pycache__", ".pytest_cache", "extracted_projects", "generated_reports", "uploads", "sample_projects", "instance"}


def _iter_files(suffix: str):
    for p in sorted(ROOT.rglob(f"*{suffix}")):
        if any(part in EXCLUDE_DIRS for part in p.parts):
            continue
        if p.is_file():
            yield p


def _count_block_dupes(suffix: str, min_lines: int = 5) -> int:
    seen: dict[tuple[str, ...], list[str]] = collections.defaultdict(list)
    for p in _iter_files(suffix):
        lines = [ln.strip() for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines()]
        clean = [ln for ln in lines if ln and not ln.startswith("#")]
        for idx in range(len(clean) - min_lines + 1):
            blk = tuple(clean[idx : idx + min_lines])
            if sum(len(x) for x in blk) >= 100:
                seen[blk].append(str(p.relative_to(ROOT)))
    return sum(1 for locs in seen.values() if len(locs) > 1)


def run_quality_audit() -> dict[str, int]:
    """Scan Python, HTML, and JS sources cleanly for duplication or unsafe patterns."""
    hygiene_issues = 0
    for py_file in _iter_files(".py"):
        if "scripts" in py_file.parts or "tests" in py_file.parts:
            continue
        txt = py_file.read_text(encoding="utf-8", errors="ignore")
        for line in txt.splitlines():
            s = line.strip()
            if s.startswith("#") or s.startswith('"""') or s.startswith("'''"):
                continue
            if "eval(" in s or "exec(" in s or "shell=True" in s:
                hygiene_issues += 1

    for js_file in _iter_files(".js"):
        txt = js_file.read_text(encoding="utf-8", errors="ignore")
        if ".innerHTML" in txt or "eval(" in txt:
            hygiene_issues += 1

    return {
        "hygiene_issues": hygiene_issues,
        "code_dupes": _count_block_dupes(".py", 5),
        "html_dupes": _count_block_dupes(".html", 5),
    }


if __name__ == "__main__":
    res = run_quality_audit()
    print(f"hygiene_issues={res['hygiene_issues']} code_dupes={res['code_dupes']} html_dupes={res['html_dupes']}")
    if any(res.values()):
        raise SystemExit(1)
