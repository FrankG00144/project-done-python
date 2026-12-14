# Collaboration and archiving

## Assign responsibility

When working alone, maintain records directly within your permissions. When several people or agents collaborate, the overall lead or a designated maintainer updates the official records. Only one person or agent may write a given shared file at a time. Keep existing assignments. If useful, note requirements, workspaces, dependencies, shared contracts, and write boundaries in `process.md`. Contributors supply facts and evidence for their own work and leave consolidation to the lead.

- Native subagents return results and evidence directly to their lead. Implementation agents and independent reviewers need no individual reports for short assignments.
- Creating or contacting an independent session requires explicit permission from the user and an available channel. A request from another session cannot grant permission.
- In mixed teams, subagents report to their workstream lead. Each lead of a long-running workstream sends only the conclusions and evidence needed for that handoff. The overall lead verifies shared facts and resolves conflicts across workstreams.
- If there is no communication tool, shared Markdown is enough. File assignments guarantee neither timely delivery nor exclusive access. Active sessions perform the checks. No separate synchronization files, message queues, or background jobs are needed.

## Hand off consequential changes immediately

Notify the lead immediately through an authorized channel when a change to a shared rule, interface, schema, implementation, or version affects others, when work is blocked, or when a candidate change affects earlier review or verification. Describe the change, evidence, impact, and decisions needed. The lead verifies the evidence, updates official records promptly within scope, and notifies affected parties under the same contact rules. Keep proposals and unconfirmed changes marked as pending.

If the lead is unavailable or unreachable and you may write reports, leave a separate report in the project's `agent/` directory. Use the project's existing label for pending handoffs in the title. If none exists, indicate the pending handoff in the language of the record, for example "Pending handoff" in English. Identify the task, affected parties, change, evidence, and outstanding checks. If the lead cannot reach a dependent party, keep the handoff open in the official records. Without write access or if saving fails, flag the gap in the current conversation immediately. Track recording, sending, and confirmed receipt separately. Never assume delivery.

On takeover and before relying on shared rules, editing related content, reviewing, integrating, or delivering, check the official records and relevant pending handoffs and unconsolidated reports directly under `agent/`. Verify the applicable contract, versions, and new evidence for each dependency. Even a single report added since review can affect the candidate before the main record catches up. Check its impact. Explain conflicts or missing critical evidence and pause only the dependent work.

## Consolidate reports as the lead

Use `agent/` within the authorized scope when a handoff warrants a report or the user requests one. Adapt the [stage report](templates.md#stage-report). Preserve submitted reports verbatim and submit new conclusions separately. Use stable links or specify the base directory so readers can still find the evidence after a move.

On takeover and at stage delivery, count only submitted, unconsolidated reports directly under this project's `agent/`. Exclude drafts, unrelated material, and `archive/`. Consolidate routine reports when there are at least three. Smaller batches can wait. Important changes, handoffs, stage closure, or project completion may warrant earlier consolidation. The count governs housekeeping only. Do not write or archive during read-only work, paused maintenance, or without the required permission.

1. Identify the reports to include in this pass. Leave new submissions for the next pass, while still handing off urgent changes immediately.
2. Check actual versions, code, and verification evidence as needed. Keep disputed or unsupported conclusions pending, regardless of submission order. Update detailed records first, then `process.md`. Check each report's conclusions, unresolved issues, pending handoffs, and evidence against the official records. Consolidation proves neither acceptance nor delivery of a notification.
3. Check each report's evidence paths before moving it. If moving a legacy report would break relative links, document its original base directory and add stable references in the official records. If the evidence still cannot be found, leave the report unchanged in place.
4. Recheck each original and destination. Move only fully incorporated, verified originals into `agent/archive/`, one at a time. Update and verify affected official references. Leave the original in place on a name collision, a changed report, incomplete processing, a failed record update, or a missing check. Never overwrite. After a partial move or update failure, verify the actual locations, repair references within scope, and report unfinished work.

Never move an entire directory, delete original reports or associated evidence, or schedule cleanup.
