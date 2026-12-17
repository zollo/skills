#!/usr/bin/env python3
"""Validate the skills library.

Checks, for every skills/<bucket>/<skill>/SKILL.md:
  - frontmatter exists and has `name` and `description`
  - `name` matches the folder name and is kebab-case
  - agents/openai.yaml exists
  - the skill is linked from its bucket README.md
  - promoted skills are linked from the top-level README.md and listed in
    .claude-plugin/plugin.json; non-promoted skills are in neither
  - relative markdown links inside the skill folder resolve
  - no em-dashes in any markdown file

Standard library only. Exit code 1 on any failure.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
NON_PROMOTED = {"in-progress", "deprecated"}
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def main() -> int:
    errors: list[str] = []
    top_readme = (ROOT / "README.md").read_text(encoding="utf-8")
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    plugin_skills = {s.rstrip("/") for s in plugin.get("skills", [])}
    seen_plugin: set[str] = set()

    for skill_md in sorted(SKILLS.glob("*/*/SKILL.md")):
        folder = skill_md.parent
        bucket = folder.parent.name
        rel = folder.relative_to(ROOT).as_posix()
        text = skill_md.read_text(encoding="utf-8")

        fm = parse_frontmatter(text)
        if fm is None:
            errors.append(f"{rel}: SKILL.md has no frontmatter")
            continue
        for key in ("name", "description"):
            if not fm.get(key):
                errors.append(f"{rel}: frontmatter missing `{key}`")
        if fm.get("name") != folder.name:
            errors.append(f"{rel}: frontmatter name {fm.get('name')!r} != folder {folder.name!r}")
        if not KEBAB.match(folder.name):
            errors.append(f"{rel}: folder name is not kebab-case")
        if len(fm.get("description", "")) > 1024:
            errors.append(f"{rel}: description is over 1024 characters")

        if not (folder / "agents" / "openai.yaml").is_file():
            errors.append(f"{rel}: missing agents/openai.yaml")

        bucket_readme = folder.parent / "README.md"
        link = f"./{folder.name}/SKILL.md"
        if not bucket_readme.is_file() or link not in bucket_readme.read_text(encoding="utf-8"):
            errors.append(f"{rel}: not linked from {bucket}/README.md as {link}")

        top_link = f"./{rel}/SKILL.md"
        promoted = bucket not in NON_PROMOTED
        in_plugin = f"./{rel}" in plugin_skills
        if promoted:
            if top_link not in top_readme:
                errors.append(f"{rel}: promoted skill not linked from README.md as {top_link}")
            if not in_plugin:
                errors.append(f"{rel}: promoted skill missing from plugin.json skills")
        else:
            if top_link in top_readme:
                errors.append(f"{rel}: non-promoted skill must not be in README.md")
            if in_plugin:
                errors.append(f"{rel}: non-promoted skill must not be in plugin.json")
        if in_plugin:
            seen_plugin.add(f"./{rel}")

        for md in folder.rglob("*.md"):
            for target in LINK.findall(md.read_text(encoding="utf-8")):
                if "://" in target or target.startswith("mailto:"):
                    continue
                if not (md.parent / target).exists():
                    errors.append(f"{md.relative_to(ROOT)}: broken link {target}")

    for missing in sorted(plugin_skills - seen_plugin):
        errors.append(f"plugin.json lists {missing} but it has no SKILL.md")

    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if "\u2014" in line:
                errors.append(f"{md.relative_to(ROOT)}:{n}: em-dash in prose")

    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) found.")
        return 1
    print("All skills valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
