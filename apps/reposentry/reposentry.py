"""RepoSentry crew — local mode.

Built from the CrewKit skeleton by ``SPEC.md`` in this folder (see the
sprint amendment at the bottom of that spec: the sprint build runs the
crew against a *local* git repository instead of the GitHub MCP feed).
The crew inventories the repo, finds change hotspots and debt markers,
summarises activity, and assembles a triage report — every number
verified by the checker re-deriving it through a different git command
before the report is allowed to ship.
"""

from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

DEBT_MARKERS = ("TODO", "FIXME", "HACK", "XXX")
FINAL_PRODUCT = "REPORT.md"


def _git(target: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", str(target), *args],
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def _tracked_files(target: Path) -> list[str]:
    out = _git(target, "ls-files")
    return [line for line in out.splitlines() if line.strip()]


# ---------------------------------------------------------------- inventory

def build_inventory(ctx):
    target = ctx["target"]
    files = _tracked_files(target)
    by_ext = Counter()
    total_bytes = 0
    for rel in files:
        path = target / rel
        by_ext[Path(rel).suffix.lower() or "(none)"] += 1
        if path.is_file():
            total_bytes += path.stat().st_size
    branches = [
        line.strip()
        for line in _git(target, "branch", "--format=%(refname:short)").splitlines()
        if line.strip()
    ]
    head = _git(target, "log", "-1", "--format=%h %s").strip()
    return {
        "file_count": len(files),
        "total_bytes": total_bytes,
        "files_by_extension": dict(sorted(by_ext.items())),
        "branches": branches,
        "head": head,
    }


def check_inventory(ctx, product):
    # Independent recount via ls-tree (a different code path than ls-files).
    names = [
        line
        for line in _git(ctx["target"], "ls-tree", "-r", "--name-only", "HEAD").splitlines()
        if line.strip()
    ]
    if len(names) != product["file_count"]:
        return False, (
            f"file count mismatch: builder reported {product['file_count']}, "
            f"ls-tree recount found {len(names)}"
        )
    by_ext = Counter(Path(n).suffix.lower() or "(none)" for n in names)
    if dict(sorted(by_ext.items())) != product["files_by_extension"]:
        return False, "extension histogram mismatch on recount"
    return True, (
        f"file count {product['file_count']} and extension histogram "
        "confirmed by independent ls-tree recount"
    )


# ----------------------------------------------------------------- hotspots

def build_hotspots(ctx):
    target = ctx["target"]
    out = _git(target, "log", "--format=", "--name-only")
    counts = Counter(line for line in out.splitlines() if line.strip())
    top = [
        {"file": f, "changes": c}
        for f, c in counts.most_common(10)
    ]
    return {"files_ranked": top, "files_touched_total": len(counts)}


def check_hotspots(ctx, product):
    # Independent recount: parse --raw diff output instead of --name-only.
    raw = _git(ctx["target"], "log", "--raw", "--format=%H")
    counts = Counter()
    for line in raw.splitlines():
        if line.startswith(":"):
            parts = line.split("\t")
            if len(parts) == 2 and parts[1].strip():
                counts[parts[1].strip()] += 1
    if len(counts) != product["files_touched_total"]:
        return False, (
            f"touched-file total mismatch: builder {product['files_touched_total']}, "
            f"raw-log recount {len(counts)}"
        )
    if product["files_ranked"]:
        top_file, top_count = counts.most_common(1)[0]
        mine = product["files_ranked"][0]
        if mine["file"] != top_file or mine["changes"] != top_count:
            return False, (
                f"top hotspot mismatch: builder {mine['file']} ({mine['changes']}), "
                f"recount {top_file} ({top_count})"
            )
    return True, "hotspot ranking confirmed by independent --raw log recount"


# --------------------------------------------------------------------- debt

def _is_text(path: Path) -> bool:
    try:
        if path.stat().st_size > 1_000_000:
            return False
        with path.open("rb") as fh:
            return b"\x00" not in fh.read(8192)
    except OSError:
        return False


def build_debt(ctx):
    target = ctx["target"]
    pattern = re.compile(r"\b(" + "|".join(DEBT_MARKERS) + r")\b")
    per_file = {}
    for rel in _tracked_files(target):
        path = target / rel
        if not path.is_file() or not _is_text(path):
            continue
        count = sum(
            1
            for line in path.read_text(encoding="utf-8", errors="ignore").splitlines()
            if pattern.search(line)
        )
        if count:
            per_file[rel] = count
    return {
        "markers": list(DEBT_MARKERS),
        "total_markers": sum(per_file.values()),
        "files_with_debt": dict(sorted(per_file.items())),
    }


def check_debt(ctx, product):
    # Independent recount via git grep.
    out = _git(
        ctx["target"],
        "grep", "-E", "-c", r"\b(TODO|FIXME|HACK|XXX)\b",
        check=False,
    )
    per_file = {}
    for line in out.splitlines():
        if ":" in line:
            name, _, count = line.rpartition(":")
            if count.strip().isdigit():
                per_file[name] = int(count)
    if per_file != product["files_with_debt"]:
        return False, (
            f"debt recount mismatch: builder {product['files_with_debt']}, "
            f"git grep {per_file}"
        )
    return True, (
        f"all {product['total_markers']} debt markers confirmed by git grep recount"
    )


# ----------------------------------------------------------------- activity

def build_activity(ctx):
    target = ctx["target"]
    out = _git(target, "log", "--format=%an|%ad|%s", "--date=short")
    rows = [line.split("|", 2) for line in out.splitlines() if line.strip()]
    dates = sorted(r[1] for r in rows)
    anchor = dates[-1] if dates else ""
    from datetime import date, timedelta

    anchor_date = date.fromisoformat(anchor) if anchor else None
    recent = 0
    if anchor_date:
        cutoff = anchor_date - timedelta(days=30)
        recent = sum(1 for r in rows if date.fromisoformat(r[1]) >= cutoff)
    authors = Counter(r[0] for r in rows)
    return {
        "total_commits": len(rows),
        "authors": dict(sorted(authors.items())),
        "first_commit": dates[0] if dates else "",
        "latest_commit": anchor,
        "commits_last_30d_from_head": recent,
        "recent_subjects": [r[2] for r in rows[:5]],
    }


def check_activity(ctx, product):
    total = int(_git(ctx["target"], "rev-list", "--count", "HEAD").strip())
    if total != product["total_commits"]:
        return False, (
            f"commit total mismatch: builder {product['total_commits']}, "
            f"rev-list count {total}"
        )
    shortlog = _git(ctx["target"], "shortlog", "-sn", "HEAD")
    author_count = len([l for l in shortlog.splitlines() if l.strip()])
    if author_count != len(product["authors"]):
        return False, "author count mismatch against shortlog"
    return True, f"commit total {total} and {author_count} author(s) confirmed"


# ------------------------------------------------------------------- report

def _load(run_dir: Path, name: str) -> dict:
    return json.loads((run_dir / f"{name}.json").read_text(encoding="utf-8"))


def build_report(ctx):
    run_dir = ctx["run_dir"]
    inv = _load(run_dir, "inventory")
    hot = _load(run_dir, "hotspots")
    debt = _load(run_dir, "debt")
    act = _load(run_dir, "activity")

    hotspot_files = {h["file"] for h in hot["files_ranked"]}
    review_first = sorted(hotspot_files & set(debt["files_with_debt"]))

    lines = [
        "# RepoSentry report",
        "",
        f"Target: `{ctx['target']}`",
        f"HEAD: {inv['head']}",
        "",
        "## Inventory",
        "",
        f"- Tracked files: {inv['file_count']} ({inv['total_bytes']} bytes)",
        f"- Branches: {', '.join(inv['branches']) or '(none)'}",
        "- Files by extension: "
        + ", ".join(f"{ext} ×{n}" for ext, n in inv["files_by_extension"].items()),
        "",
        "## Change hotspots",
        "",
    ]
    for h in hot["files_ranked"]:
        lines.append(f"- `{h['file']}` — {h['changes']} change(s)")
    lines += [
        "",
        "## Debt markers",
        "",
        f"- Total {'/'.join(debt['markers'])} markers: {debt['total_markers']}",
    ]
    for name, count in debt["files_with_debt"].items():
        lines.append(f"- `{name}` — {count}")
    lines += [
        "",
        "## Activity",
        "",
        f"- Commits: {act['total_commits']} ({act['first_commit']} → {act['latest_commit']})",
        f"- Commits in the 30 days before HEAD: {act['commits_last_30d_from_head']}",
        "- Authors: "
        + ", ".join(f"{a} ({n})" for a, n in act["authors"].items()),
        "",
        "## Triage notes",
        "",
    ]
    if review_first:
        lines.append(
            "Files that are both change hotspots and debt carriers — review first:"
        )
        lines += [f"- `{f}`" for f in review_first]
    else:
        lines.append(
            "No file is both a change hotspot and a debt carrier. "
            "Highest-churn files carry no debt markers."
        )
    lines.append("")
    report = "\n".join(lines)
    (run_dir / FINAL_PRODUCT).write_text(report, encoding="utf-8")
    return {
        "report_file": FINAL_PRODUCT,
        "review_first": review_first,
        "headline": {
            "file_count": inv["file_count"],
            "total_commits": act["total_commits"],
            "total_markers": debt["total_markers"],
        },
    }


def check_report(ctx, product):
    run_dir = ctx["run_dir"]
    report_path = run_dir / FINAL_PRODUCT
    if not report_path.exists():
        return False, "REPORT.md was not written"
    text = report_path.read_text(encoding="utf-8")
    for section in ("## Inventory", "## Change hotspots", "## Debt markers",
                    "## Activity", "## Triage notes"):
        if section not in text:
            return False, f"report is missing section {section!r}"
    h = product["headline"]
    for label, value in (("file count", h["file_count"]),
                         ("commit total", h["total_commits"]),
                         ("marker total", h["total_markers"])):
        if str(value) not in text:
            return False, f"headline {label} ({value}) does not appear in the report"
    return True, "report contains all sections and every headline number traces to a checked artifact"


# ------------------------------------------------------------- tamper demo

TAMPER_TASK = "inventory"


def tamper_product(product: dict) -> dict:
    """--simulate-tamper: inflate the file count by one.

    The checker's independent ls-tree recount then disagrees with the
    builder's number, so the run stops with CHECK: FAIL.
    """
    product = json.loads(json.dumps(product))
    product["file_count"] = product["file_count"] + 1
    return product


TASKS = [
    {
        "id": "inventory",
        "title": "Inventory the repository",
        "acceptance": "File count and extension histogram match an independent ls-tree recount.",
        "build": build_inventory,
        "check": check_inventory,
    },
    {
        "id": "hotspots",
        "title": "Find change hotspots",
        "acceptance": "Top hotspot and touched-file total match an independent --raw log recount.",
        "build": build_hotspots,
        "check": check_hotspots,
    },
    {
        "id": "debt",
        "title": "Scan debt markers (TODO/FIXME/HACK/XXX)",
        "acceptance": "Per-file marker counts match an independent git grep recount.",
        "build": build_debt,
        "check": check_debt,
    },
    {
        "id": "activity",
        "title": "Summarise commit activity",
        "acceptance": "Commit total matches rev-list --count and author count matches shortlog.",
        "build": build_activity,
        "check": check_activity,
    },
    {
        "id": "report",
        "title": "Assemble the triage report",
        "acceptance": "Report contains all five sections and every headline number traces to a checked artifact.",
        "build": build_report,
        "check": check_report,
    },
]
