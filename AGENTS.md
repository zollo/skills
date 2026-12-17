# Working in this repository

This repo is a library of agent skills. Each skill teaches one workflow.

## Buckets

Skills live in bucket folders under `skills/`, one per domain:

- `security/`: security tooling and vulnerability workflows
- `in-progress/`: beta, public on purpose, not shipped in the plugin
- `deprecated/`: retired, kept for reference

Add a new domain bucket when a skill fits none of the existing ones. A new bucket needs its own `README.md` and a section in the top-level `README.md`.

**Promoted** buckets are every bucket except `in-progress/` and `deprecated/`.

## Adding or changing a skill

1. Create `skills/<bucket>/<skill-name>/SKILL.md`. The folder name and the frontmatter `name` must match, in kebab-case.
2. Frontmatter carries `name` and `description`. The description is the trigger: lead with what the skill does, then the distinct situations that should fire it. Add `disable-model-invocation: true` only for skills a human must type to start.
3. Keep `SKILL.md` to the steps every run needs. Move reference that only some branches need into sibling files and point to them by relative link from the step that needs them.
4. Add `agents/openai.yaml` with `interface.display_name`, `interface.short_description`, and `policy.allow_implicit_invocation` (false for user-invoked skills).
5. List the skill, linked to its `SKILL.md`, in the bucket `README.md` and, for promoted buckets, in the top-level `README.md` and in `.claude-plugin/plugin.json` under `skills`.
6. Run `python3 scripts/validate_skills.py`. CI runs the same check.

## Writing style

- Write for an agent reader: imperative steps, each ending on a checkable completion criterion.
- One source of truth per rule. Link to it instead of restating it.
- State the behaviour you want, not the one you are avoiding.
- No em-dashes in prose. Rewrite the sentence with a comma, colon, period, or parentheses.
- Scripts in this repo are Python 3 with the standard library only.
