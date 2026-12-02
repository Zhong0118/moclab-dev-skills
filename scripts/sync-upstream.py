#!/usr/bin/env python3
"""Sync curated upstream skills listed in upstream.json into skills/."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "upstream.json"
SKILLS_DIR = ROOT / "skills"
NOTICES_PATH = ROOT / "THIRD_PARTY_NOTICES.md"
LOCAL_ONLY_SKILLS = {"moclab-dev"}


def run(cmd: list[str], cwd: Path | None = None) -> str:
    res = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"Command failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr.strip()}"
        )
    return res.stdout.strip()


def resolve_remote_head(repo: str, branch: str) -> str:
    url = f"https://github.com/{repo}.git"
    out = run(["git", "ls-remote", url, f"refs/heads/{branch}"])
    if not out:
        raise RuntimeError(f"Could not resolve refs/heads/{branch} for {repo}")
    return out.split()[0]


def fetch_commit_log(repo: str, old_sha: str, new_sha: str) -> list[str]:
    if not old_sha or old_sha == new_sha:
        return []
    api_url = f"https://api.github.com/repos/{repo}/compare/{old_sha}...{new_sha}"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "moclab-dev-skills-sync"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        req = urllib.request.Request(api_url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        commits = data.get("commits", [])
        lines = []
        for c in commits[:20]:
            sha = c.get("sha", "")[:7]
            msg = (c.get("commit", {}).get("message") or "").splitlines()[0]
            lines.append(f"- `{sha}` {msg}")
        if len(commits) > 20:
            lines.append(f"- ... and {len(commits) - 20} more commits")
        return lines
    except Exception:
        return []


def checkout_repo(repo: str, commit: str, dest: Path) -> None:
    url = f"https://github.com/{repo}.git"
    run(["git", "init", "-q", str(dest)])
    run(["git", "remote", "add", "origin", url], cwd=dest)
    run(["git", "fetch", "-q", "--depth", "1", "origin", commit], cwd=dest)
    run(["git", "checkout", "-q", "FETCH_HEAD"], cwd=dest)


def copy_skill_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns(".DS_Store", "__pycache__", "*.pyc", ".git"),
    )


def render_notices(manifest: dict[str, Any], licenses: dict[str, str]) -> str:
    parts = [
        "# Third-Party Notices",
        "",
        "This repository vendors curated skills from the following MIT-licensed upstream projects.",
        "Original copyright and license terms remain with their respective authors.",
        "",
    ]
    for up in manifest["upstreams"]:
        repo = up["repo"]
        commit = up["commit"]
        skill_list = ", ".join(f"`{s['name']}`" for s in up["skills"])
        parts.extend(
            [
                f"## {repo}",
                "",
                f"- **Repository**: https://github.com/{repo}",
                f"- **Author**: {up['author']}",
                f"- **License**: {up['license']}",
                f"- **Synced commit**: [`{commit[:12]}`](https://github.com/{repo}/tree/{commit})",
                f"- **Included skills**: {skill_list}",
                "",
            ]
        )
        lic_text = licenses.get(up["id"], "").strip()
        if lic_text:
            parts.extend(["```text", lic_text, "```", ""])
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync curated upstream skills.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="Check whether any upstream branch has commits newer than upstream.json.",
    )
    mode.add_argument(
        "--latest",
        action="store_true",
        help="Fetch the latest commit on each upstream branch and sync into skills/.",
    )
    mode.add_argument(
        "--pin",
        action="store_true",
        help="Sync using the exact commits currently pinned in upstream.json (default).",
    )
    parser.add_argument(
        "--summary-out",
        type=Path,
        help="Optional path to write a Markdown sync summary (useful for PR body).",
    )
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if args.check:
        has_updates = False
        for up in manifest["upstreams"]:
            latest = resolve_remote_head(up["repo"], up["branch"])
            cur = up["commit"]
            status = "UP-TO-DATE" if latest == cur else "UPDATE-AVAILABLE"
            if latest != cur:
                has_updates = True
            print(f"{up['repo']} ({up['branch']}): {status} current={cur[:12]} latest={latest[:12]}")
        return 10 if has_updates else 0

    summary_lines = ["## Upstream Skill Sync Summary", ""]
    licenses: dict[str, str] = {}
    any_commit_changed = False

    with tempfile.TemporaryDirectory(prefix="moclab-sync-") as tmp:
        tmp_root = Path(tmp)
        for up in manifest["upstreams"]:
            repo = up["repo"]
            old_sha = up["commit"]
            target_sha = resolve_remote_head(repo, up["branch"]) if args.latest else old_sha
            commit_changed = target_sha != old_sha
            if commit_changed:
                any_commit_changed = True

            checkout_dir = tmp_root / up["id"]
            print(f"Syncing {repo} @ {target_sha[:12]} ...")
            checkout_repo(repo, target_sha, checkout_dir)

            lic_file = checkout_dir / "LICENSE"
            if lic_file.is_file():
                licenses[up["id"]] = lic_file.read_text(encoding="utf-8", errors="ignore")

            for item in up["skills"]:
                name = item["name"]
                if name in LOCAL_ONLY_SKILLS:
                    raise RuntimeError(f"Refusing to overwrite local-only skill: {name}")
                src = checkout_dir / item["source_path"]
                if not (src / "SKILL.md").is_file():
                    raise RuntimeError(f"Missing SKILL.md in {repo}:{item['source_path']}")
                copy_skill_dir(src, SKILLS_DIR / name)
                print(f"  + skills/{name}")

            up["commit"] = target_sha
            up["synced_at"] = now_iso

            if commit_changed:
                summary_lines.append(
                    f"### `{repo}`: `{old_sha[:7]}` -> `{target_sha[:7]}`"
                )
                commits = fetch_commit_log(repo, old_sha, target_sha)
                if commits:
                    summary_lines.extend(commits)
                else:
                    summary_lines.append(
                        f"- Compare: https://github.com/{repo}/compare/{old_sha}...{target_sha}"
                    )
                summary_lines.append("")
            else:
                summary_lines.append(f"- `{repo}`: unchanged at `{target_sha[:7]}`")

    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    NOTICES_PATH.write_text(render_notices(manifest, licenses), encoding="utf-8")

    if args.summary_out:
        args.summary_out.write_text("\n".join(summary_lines).strip() + "\n", encoding="utf-8")

    print(f"Done. Upstream commits updated: {'yes' if any_commit_changed else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
