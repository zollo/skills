#!/usr/bin/env python3
"""Symlink every promoted skill into local harness skill folders.

Targets ~/.claude/skills and ~/.agents/skills. Each entry is a symlink back
into this repo, so `git pull` keeps installed skills current. Re-run after
adding, removing or renaming a skill. Standard library only.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NON_PROMOTED = {"in-progress", "deprecated"}
TARGETS = [Path.home() / ".claude" / "skills", Path.home() / ".agents" / "skills"]


def main() -> None:
    skills = [
        p.parent
        for p in sorted((ROOT / "skills").glob("*/*/SKILL.md"))
        if p.parent.parent.name not in NON_PROMOTED
    ]
    wanted = {s.name for s in skills}
    for target in TARGETS:
        target.mkdir(parents=True, exist_ok=True)
        # Prune links into this checkout for skills that were removed, renamed
        # or moved to a non-promoted bucket. Links elsewhere are left alone.
        for link in target.iterdir():
            if not link.is_symlink() or link.name in wanted:
                continue
            dest = Path(os.readlink(link))
            if not dest.is_absolute():
                dest = link.parent / dest
            if ROOT / "skills" in dest.resolve(strict=False).parents:
                link.unlink()
                print(f"pruned {link}")
        for skill in skills:
            link = target / skill.name
            if link.is_symlink():
                link.unlink()
            elif link.exists():
                print(f"skip {link}: exists and is not a symlink")
                continue
            link.symlink_to(skill, target_is_directory=True)
            print(f"linked {link} -> {skill}")


if __name__ == "__main__":
    main()
