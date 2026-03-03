#!/usr/bin/env python3
"""Generate a PR context pack from a local git repository.

Usage:
  python3 tools/pr_context_pack.py --repo /path/to/repo --out /path/to/output.md
"""

from __future__ import annotations

import argparse
import os
import shlex
import subprocess
from datetime import datetime
from pathlib import Path


def run(cmd: str, cwd: Path) -> str:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        shell=True,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        stderr = proc.stderr.strip() or "unknown error"
        raise RuntimeError(f"Command failed: {cmd}\n{stderr}")
    return proc.stdout.strip()


def optional_run(cmd: str, cwd: Path) -> str:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        shell=True,
        capture_output=True,
        text=True,
    )
    return (proc.stdout or "").strip()


def has_commits(cwd: Path) -> bool:
    proc = subprocess.run(
        "git rev-parse --verify HEAD",
        cwd=str(cwd),
        shell=True,
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0


def md_block(text: str) -> str:
    return f"```\n{text}\n```" if text else "```\n(nic)\n```"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate PR context markdown pack")
    parser.add_argument("--repo", default=".", help="Path to git repo")
    parser.add_argument(
        "--out",
        default="PR_CONTEXT_PACK.md",
        help="Output markdown path (absolute or relative to --repo)",
    )
    parser.add_argument(
        "--base",
        default="origin/main",
        help="Base ref for comparison (default: origin/main)",
    )
    parser.add_argument(
        "--max-diff-files",
        type=int,
        default=15,
        help="How many per-file numstat rows to include",
    )
    args = parser.parse_args()

    repo = Path(args.repo).expanduser().resolve()
    if not (repo / ".git").exists():
        raise SystemExit(f"Not a git repo: {repo}")

    out_path = Path(args.out).expanduser()
    if not out_path.is_absolute():
        out_path = (repo / out_path).resolve()

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    branch = optional_run("git symbolic-ref --short -q HEAD", repo) or "(detached)"
    status_short = optional_run("git status --short", repo)

    untracked_files = optional_run("git ls-files --others --exclude-standard", repo)

    if not has_commits(repo):
        head = "(no commits yet)"
        compare_ref = ""
        compare_label = "Working tree only (repository has no commits yet)"
        commits = "(none yet)"
        diffstat = optional_run("git diff --stat", repo)
        changed_files = optional_run("git diff --name-only", repo)
        numstat = optional_run("git diff --numstat", repo)
    else:
        head = run("git rev-parse --short HEAD", repo)
        merge_base = optional_run(f"git merge-base {shlex.quote(args.base)} HEAD", repo)
        if not merge_base:
            compare_ref = "HEAD~10"
            compare_label = f"{compare_ref}..HEAD (fallback, base '{args.base}' not found)"
        else:
            compare_ref = merge_base
            compare_label = f"{compare_ref[:8]}..HEAD (base: {args.base})"

        commits = optional_run(
            f"git log --oneline --no-merges {shlex.quote(compare_ref)}..HEAD", repo
        )
        diffstat = optional_run(
            f"git diff --stat {shlex.quote(compare_ref)}..HEAD", repo
        )
        changed_files = optional_run(
            f"git diff --name-only {shlex.quote(compare_ref)}..HEAD", repo
        )
        numstat = optional_run(
            f"git diff --numstat {shlex.quote(compare_ref)}..HEAD", repo
        )

    # Risk scan: TODO/FIXME/HACK markers in changed files only.
    risk_hits = []
    file_list = [line.strip() for line in changed_files.splitlines() if line.strip()]
    file_list += [line.strip() for line in untracked_files.splitlines() if line.strip()]
    file_list = sorted(set(file_list))
    for rel in file_list:
        abs_file = repo / rel
        if not abs_file.exists() or abs_file.is_dir():
            continue
        scan = optional_run(
            f"grep -nE 'TODO|FIXME|HACK|XXX' {shlex.quote(rel)} || true", repo
        )
        if scan:
            risk_hits.append(f"### {rel}\n" + md_block(scan))

    numstat_lines = [l for l in numstat.splitlines() if l.strip()][: args.max_diff_files]
    checklist = [
        "- [ ] Lokálně projet hlavní flow podle změněných souborů",
        "- [ ] Přidat/aktualizovat testy pro core logiku",
        "- [ ] Zkontrolovat backwards compatibility / migrace",
        "- [ ] Doplnit PR popis: proč, co, jak ověřit",
        "- [ ] Ověřit, že v diffu nejsou debug printy ani tajné údaje",
    ]

    lines = [
        "# PR Context Pack",
        "",
        f"- Generated: {now}",
        f"- Repo: `{repo}`",
        f"- Branch: `{branch}`",
        f"- HEAD: `{head}`",
        f"- Compare: `{compare_label}`",
        "",
        "## Working tree (uncommitted)",
        md_block(status_short),
        "",
        "## Commits to include",
        md_block(commits),
        "",
        "## Diffstat summary",
        md_block(diffstat),
        "",
        "## Top changed files (numstat)",
        md_block("\n".join(numstat_lines)),
        "",
        "## Changed files list",
        md_block(changed_files),
        "",
        "## Untracked files",
        md_block(untracked_files),
        "",
        "## Risk markers in changed + untracked files",
    ]

    if risk_hits:
        lines.extend(risk_hits)
    else:
        lines.append("Žádné TODO/FIXME/HACK/XXX markery v měněných souborech.")

    lines.extend([
        "",
        "## PR checklist",
        *checklist,
        "",
        "## Suggested PR template",
        "### Why",
        "-",
        "",
        "### What changed",
        "-",
        "",
        "### How to test",
        "1.",
        "",
        "### Risks / follow-ups",
        "-",
    ])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(str(out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
