---
name: artex-finding-to-ado
description: Push Artex pentest findings into Azure DevOps work items with full fidelity using the Azure DevOps MCP tools. Use when filing, syncing, or updating Artex findings as ADO tickets, or when recording an Artex retest result on an existing ticket (comment, and close it when the retest shows the vulnerability is fixed).
---

Turn each Artex finding into one Azure DevOps work item that another AI agent can pick up and act on with no other context. The ticket is the **handoff**: everything needed to understand, reproduce, fix, and verify the vulnerability lives in it.

Tools come from two MCP servers. Artex (`artex-mcp-server`): `artex_list_findings`, `artex_get_task_report`, `artex_start_finding_retest`. Azure DevOps (`@azure-devops/mcp`): `wit_work_item`, `wit_work_item_write`, `wit_work_item_comment_write`, `wit_work_item_link_write`, `wit_query`. Clients may show these with a server prefix. When a step names a tool you lack, ask the user for the data it would return.

## 1. Resolve the target

Find the ADO settings, in this order: an `artex-ado` section in the project's `AGENTS.md` / `CLAUDE.md`, then the user's message, then ask once. You need:

- `project` and `areaPath` (optionally `iterationPath`)
- `workItemType` (default `Bug`)
- `closedState` and `closedReason` for a fixed finding, and the `activeState` to reopen to

Call `wit_work_item` with action `get_type` for the work item type. From it, confirm which of `System.Description`, `Microsoft.VSTS.TCM.ReproSteps`, `Microsoft.VSTS.Common.Severity`, and `Microsoft.VSTS.Common.Priority` exist, and read the valid states and reasons. Done when every setting above has a value that `get_type` confirms. Offer to save them as an `artex-ado` section in `AGENTS.md` if they came from the user.

## 2. Load the finding in full

Call `artex_list_findings` (filtered by `task_id` when given) and pick the finding(s) the user named. Call `artex_get_task_report` for the finding's task to get the detailed report, reproduction, bound traffic, and evidence quotes. Done when you hold, for each finding: `id`, `task_id`, `name`, `vulnclass`, `severity`, `status`, `report_state`, `verification_status`, `verification_note`, `poe_level`, `asset_ids` and their hosts, `summary`, `evidence`, `report`, `counterevidence`, `confidence_rationale`, `traffic_refs`, `evidence_version`, `created_at`, and any retests. Record a field Artex left empty as `not provided`; leave it visibly empty rather than filling it from inference.

## 3. Sanitize

Evidence is captured target data. Before it leaves Artex:

- Redact secrets (passwords, tokens, session cookies, API keys, private keys, PII) to a short prefix plus `[REDACTED]`, for example `eyJhbGci...[REDACTED]`. Keep enough to prove the value existed.
- Keep evidence verbatim otherwise, inside fenced code blocks, under the untrusted-data banner from [TICKET-FORMAT.md](./TICKET-FORMAT.md).

Done when a scan of the composed description finds no unredacted credential.

## 4. Find the existing ticket

Run `wit_query` action `wiql`:

```sql
SELECT [System.Id], [System.State], [System.Rev] FROM WorkItems
WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'artex-finding:<id>'
```

No result: go to step 5. One result: go to step 6. More than one: stop and tell the user which IDs collide.

## 5. Create the work item

Compose the title, description, fields, and tags exactly as [TICKET-FORMAT.md](./TICKET-FORMAT.md) and [TAGS.md](./TAGS.md) define. Call `wit_work_item_write` action `create` with `fields` for `System.Title`, `System.Description` (format `Markdown`), `System.Tags`, `System.AreaPath`, and each mapped field `get_type` confirmed. For a `Bug`, also set `Microsoft.VSTS.TCM.ReproSteps` to the Reproduction section, also with format `Markdown` (each field takes its own `format`; a field without one is stored as HTML). Done when `wit_work_item` action `get` on the new ID shows every field and tag you set.

## 6. Sync an existing work item

Read it with `wit_work_item` action `get` and note `System.Rev`. Rebuild every field step 5 sets from the current finding, with the same mapping: title, description, tags, Severity, Priority, and ReproSteps where `get_type` confirmed them. Call `wit_work_item_write` action `update` with a `test` op on `/rev` first, then `replace` ops for the changed fields. For each Markdown field you replace (`System.Description`, `Microsoft.VSTS.TCM.ReproSteps`), add an op `{"op": "add", "path": "/multilineFieldsFormat/<field>", "value": "Markdown"}` so it stays Markdown. Preserve tags outside the Artex taxonomy and any human-written content below the `<!-- artex:end -->` marker. When a field value changed (severity, verification, PoE, status), add a comment listing old and new values. Done when the item matches the finding and the update was accepted at the tested revision.

## 7. Record a retest

When the user reports a retest, or the finding carries a retest newer than the ticket's last retest comment, follow [RETEST.md](./RETEST.md). It posts the result comment, updates the `retest:` tags, and closes the item only on a `fixed` verdict.

## 8. Report back

Reply with one line per finding: Artex ID, ADO work item ID and URL, and what happened (created, synced, retest recorded, closed, reopened, skipped and why).
