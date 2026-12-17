# Tag taxonomy

Azure DevOps stores tags in `System.Tags` as one string, separated by `; `. Every tag below is lowercase `key:value`, so agents can filter with `[System.Tags] CONTAINS 'key:value'` and humans can scan them on the board.

## Required tags

Set all of these on every Artex work item. The title carries none of the source, vulnclass, or finding ID, so `artex`, `type:`, and `artex-finding:` are the only place they appear outside the description.

| Tag | Values | Source field |
| --- | --- | --- |
| `artex` | (fixed) | marks the item as Artex-owned |
| `artex-finding:<id>` | numeric finding ID | `id`; the dedupe key, never changes |
| `artex-task:<id>` | numeric task ID | `task_id` |
| `severity:<level>` | `critical`, `high`, `medium`, `low` | `severity` |
| `verification:<state>` | `verified`, `unverified`, `blocked`, `not-assessed`, `false-positive` | `verification_status` (underscores become hyphens) |
| `poe:<n>` | `l0` to `l4` | `poe_level` |
| `type:<vulnclass>` | Artex vulnclass, kebab-case, for example `type:sqli`, `type:idor`, `type:ssrf` | `vulnclass` |
| `triage:<status>` | `pending`, `in-progress`, `confirmed`, `resolved`, `fixed`, `false-positive`, `ignored`, `duplicate`, `risk-accepted` | `status` |

## Conditional tags

| Tag | When | Values |
| --- | --- | --- |
| `cwe:<n>` | the report or vulnclass names a CWE | `cwe:89` |
| `asset:<host>` | one per affected host, at most five | `asset:api.example.com` |
| `retest:<verdict>` | after any retest; holds the latest verdict only | `reproduced`, `fixed`, `inconclusive` |
| `report:<state>` | `report_state` is not `none` | `submitted`, `accepted`, `rejected`, `duplicate` |

## Rules

- One value per key. When a value changes, remove the old `key:` tag and add the new one in the same update.
- Tags outside this taxonomy belong to humans. Carry them through every sync unchanged.
- The `verification:` tag mirrors Artex's machine-checked state. A ticket is ready for a developer when it carries `verification:verified` or a human has confirmed it (`triage:confirmed`).

## PoE levels

Artex's proof-of-exploitation scale, for the description's metadata block and the `poe:` tag:

| Level | Meaning |
| --- | --- |
| `l0` | no proof declared |
| `l1` | error, timing, or response variation |
| `l2` | structural manipulation (boolean, UNION, parser difference) |
| `l3` | actual data extracted; minimum for `verified` |
| `l4` | critical impact (admin credentials, code execution) |
