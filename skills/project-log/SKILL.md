---
name: project-log
description: Start, resume, or update a shared project record. Use for requests like "continue where we left off" or "record this decision", recovery after context compaction, and significant changes or handoffs across stages, repositories, or sessions. Reuse Project Progress (project-progress) and Project Process records. By default, skip new records for ordinary questions and one-off fixes.
---

# Project Log

Help the next person see which decisions still apply, where work stopped, and what evidence or permission is missing. Use Markdown for facts, responsibilities, and supporting evidence. This skill works on its own without personal configuration or external services. Handle scheduling and retrospectives separately.

Use the user's language for replies and records unless instructed otherwise. Default to Chinese for Chinese-speaking users. Follow the project's conventions for code comments.

## Find the record and check permission

Group work by release or initiative that can be delivered, accepted, and handed off independently. Share one record set across repositories, worktrees, and sessions for the same task. Keep project defects with their project.

Start with the location the user specified, project guidance, or a confirmed directory. Otherwise, inspect only the names of the immediate subdirectories of the configured progress root, then check plausible matches. A shared repository alone cannot establish that two tasks belong together. Keep existing directories, names, numbering, and links, including legacy layouts in any language. Check for duplicates before creating a record. Ask which project the work belongs to only if the evidence remains ambiguous.

If a task spans multiple stages from the start or grows to require continuity, offer to create and maintain a record if none exists. Skip this for minor work. Before the first write, confirm the project, location, and maintenance scope together. If no location is set, propose a private one for the user to confirm in the same request. Do not ask again about matters already delegated. Record when and how the user actually granted permission, its scope, and who maintains what. A one-time update covers only that update. A location grants no permission.

When sessions or maintainers change, verify that ongoing permission and assignments still apply. An existing record or an instruction scoped to "this chat" cannot authorize a new session. Without write permission, read only and ask when a write becomes necessary.

- With ongoing maintenance permission, you may still record significant conclusions during requirements discussions, analysis without code changes, or planning alone. Records, plans, and permission to log confer no authority to implement, perform Git or database operations, act externally, or release.
- Explicit instructions such as "read only", "do not save anything", or "do not change any files" prohibit all writes and archiving. When the user skips logging for this task or pauses maintenance, leave records and archives untouched. Other work retains its existing permissions. Honor stricter applicable rules. If they prohibit writes during analysis, stay read-only unless you can verify an applicable exception.

## Resume work

After a handoff, model change, or context compaction, read the top of `process.md` or the standalone issue first. Follow links only to relevant sections. Compare the latest request with saved decisions and evidence. Recheck the relevant workspaces, candidate versions, and assignments. Link across projects only as needed, after checking version, scope, and applicability. Flag missing records or broken links as evidence gaps.

For collaboration or outstanding reports, read [Collaboration and archiving](references/collaboration.md). **Hand off changes affecting others immediately, even if fewer than three reports are pending.** On takeover and before relying on shared rules, editing related content, reviewing, integrating, or delivering, check the official records and relevant unconsolidated reports for current contracts and significant changes. At takeover and stage delivery, the lead checks routine reports and consolidates them once three have accumulated. Important milestones can warrant earlier consolidation.

## Keep the record current

Within scope, update records when a group of requirements is settled, when the scope or design is confirmed or revised, or when the implementation is ready for handoff. Also record critical defects, significant review or verification results, blockers, and handoffs promptly. Check for omissions at each stage boundary and before ending a turn with substantial progress. Context compaction can happen without a chance to save. Skip status requests with no new facts, repeated exploration, and trivial corrections.

1. Respect the existing layout. Use `requirements/` for requirements and acceptance criteria, `designs/` for designs, implementation, and reviews, and `tests/` for test cases, counterexamples, and observed results. A useful standalone investigation may need only `<progress-root>/issues/<date>-<issue>.md`. Reuse any existing issue directory without renaming it. Adapt the [examples](references/templates.md) as needed. Create no empty scaffolding.
2. Reread the target and evidence before editing. Preserve others' work. Distinguish confirmed rules, suggestions, plans, and actual outcomes. Correct demonstrable record errors within scope and cite the basis. For historical changes, retain the date, earlier decision, reason for the change, and applicable versions. Link superseded plans to the current decision. Preserve conflicting evidence and open questions until resolved. For important defects, capture the trigger, cause, fix, and retest.
3. Update the relevant details first, then refresh `process.md`. Keep the top brief and show the goal, stage, decisions, open issues, implementation and verification limits, blockers, next step, and evidence links. Update standalone issues in place. Check the diff and links after writing.

After creating a record, tell the user its location and the agreed maintenance scope. At stage handoff, summarize the location and key conclusions. Keep routine updates quiet. For blockers, significant conflicts, failed updates, or evidence gaps affecting work, explain the impact, what was actually saved, and what remains.

Tie reviews and test results to a specific version, including relevant uncommitted changes and untracked files. When the candidate changes, mark affected conclusions for rechecking. Record when, where, and how tests ran, the observed results, and gaps. Separate expected from observed behavior and distinguish static checks, source compilation, test compilation, test execution, mocks, and live integration. Require separate evidence for implementation, review, integration, and release. Retain only necessary, authorized, redacted copies or usable references that will last beyond temporary storage. Never save credentials or raw sensitive content.

If the main file gets long, repetitive, or unclear about the next step, you may consolidate duplicates and move details to existing files or `records/` within your maintenance permissions. Update links and preserve the summary, key history, open items, and original evidence. At completion, keep the original directory, final deliverables, actual verification results, and outstanding work. Add follow-ups on the same issue when authorized. For a new independent request, repeat the initial confirmation process, create a separate record when approved, and link back to the original project.
