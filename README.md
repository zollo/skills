# Skills

Small, composable agent skills that each teach an agent one workflow end to end. They work with Claude Code, Codex, Copilot, and any agent that reads `SKILL.md` files.

Every skill is a folder with a `SKILL.md` (the steps) and, when needed, sibling reference files the skill points to. Read one, change it, make it yours.

## Installation

<details>
<summary><strong>Claude Code</strong> (plugin, updates itself)</summary>

```bash
claude plugin marketplace add zollo/skills
claude plugin install zollo-skills@zollo
```

</details>

<details>
<summary><strong>Any agent</strong> (editable copies)</summary>

```bash
npx skills@latest add zollo/skills
```

</details>

<details>
<summary><strong>Local symlinks</strong> (for working on the skills themselves)</summary>

```bash
python3 scripts/link_skills.py
```

Links every promoted skill into `~/.claude/skills` and `~/.agents/skills`, so a `git pull` keeps them current.

</details>

## Skills

### Security

Turning security tool output into tracked, verifiable work. See [skills/security](./skills/security/README.md).

#### Model-invoked

- **[artex-finding-to-ado](./skills/security/artex-finding-to-ado/SKILL.md)**: Push Artex pentest findings into Azure DevOps work items with full fidelity, keep them in sync, and record retest results (closing the item when a retest proves the fix).

## Repository layout

```
skills/
  <bucket>/                 # one folder per domain (security, engineering, ...)
    README.md               # lists every skill in the bucket
    <skill-name>/
      SKILL.md              # frontmatter + steps; the only file always loaded
      *.md                  # disclosed reference, loaded only when SKILL.md points to it
      agents/openai.yaml    # Codex display name and invocation policy
  in-progress/              # beta skills, not shipped in the plugin
  deprecated/               # retired skills
scripts/
  validate_skills.py        # checks frontmatter, README entries and plugin manifest
  link_skills.py            # symlinks skills into local harness folders
```

Conventions for adding a skill live in [AGENTS.md](./AGENTS.md).
