---
name: project-exec
description: Analyze requirements, design changes, troubleshoot failures, implement features and fixes, test, review code, or prepare a handoff for a specific software project. Use for engineering requests under the former project-done name as well. Skip this workflow for general questions or requests limited to walkthroughs or record keeping.
---

# Project Exec

Identify the problem and the requested stopping point. Investigation, a proposal, handoff for human review, preparation for testing, and release each have a distinct scope. Scale the work to risk and read only the relevant guides. One person can work from the current conversation, project materials, and source code.

Use the user's preferred language for communication and project records. Otherwise follow the language of the request, including Chinese for Chinese requests. For code comments, follow explicit preferences and project conventions, falling back to the language of the request. Preserve identifiers, commands, paths, and error text exactly, redacting sensitive details.

## Start or resume work

1. Check the latest request, decisions, and permissions against [workspace rules, current versions, and existing changes](references/workspace.md). Reuse evidence that still applies. Recheck what could change the decision. If documentation conflicts with the code, use the [knowledge maintenance guidance](references/delivery.md) to distinguish version differences from factual errors.
2. **Agree on a plan before implementation, even for one line.** [Investigate first](references/planning.md). Explain the current behavior, recommended change, impact, and testable acceptance criteria. Confirm both approval of the specific plan and explicit permission to implement it. One message can grant both. Proceed if the user already supplied the plan and requested execution. Do not infer permission to start from agreement in principle, invocation of this skill, or an existing draft.
3. For analysis, discussion, diagnosis, review, scoping, prompts, or requested file contents alone, deliver in chat by default. Leave source and files untouched. Standing permission to maintain project records covers important conclusions within its scope. **An explicit read-only, no-save, or no-file-change instruction prohibits all writes**, including logs, archives, temporary files, checks that write, and external changes.
4. Carry valid authorization through to the agreed stopping point. For substantive changes to business rules or design, expanded scope, or missing permission, explain the change, impact, and decision needed. Pause only the affected work. Require explicit permission to delete files, modules, or fields, run migrations, upgrade dependencies, change authentication, permissions, or environment configuration, or take destructive or hard-to-reverse actions. Check permission separately for each Git step, database operation, external action, and release.

## Choose the relevant guides

- **Failures.** [Investigate](references/troubleshooting.md) the cause and current state before retrying. Resolve what you can within scope and provide minimal steps to gather any missing evidence.
- **Delegation or parallel work.** Check dependencies, permissions, and [handoffs](references/collaboration.md). Assign one writer per workspace at a time and one owner per shared contract. Creating or contacting a separate conversation requires explicit user authorization.
- **Design, implementation, or review.** Check [existing implementations, framework capabilities, readability, and call costs](references/engineering.md). When authorized, make the smallest sufficient change and complete comments on affected methods and key steps. For queries, transactions, or calls that retrieve important data, read [database guidance](references/database.md). Read [Java](references/languages/java.md) and [frontend](references/languages/frontend.md) guidance as applicable.
- **Tests and integration.** [Verify](references/verification.md) which tests actually ran and what happened at each business step. Prepare instructions, parameters, and expected evidence for operations the user must perform.
- **Review and fixes.** [Review the actual candidate](references/review.md). Self-review may suffice for small, low-risk edits. Use independent review by default for business application development and as a rule for high-risk changes. Self-review first, then seek independent review as needed. Within the approved implementation scope, fix issues proactively, verify again, and repeat the affected reviews. The lead checks the original request, evidence, and opportunities to simplify. Disclose any required independent review that could not be arranged.
- **Handoff or integration.** [Explain the change](references/delivery.md), rationale, human review path, verification coverage, and residual risk. Distinguish implementation, review, integration, release, and observed outcomes. Check for documentation updates and reasons to retain worktrees.

## Records and experience

On handoff or after context compaction, recover the context from available materials. Check significant changes and pending handoffs. If Project Log is available, follow its activation and maintenance rules. If a project spans multiple stages and needs records for continuity, check for existing records first. If none exist, ask once whether to create them, where, and what to maintain. Respect existing approval or refusal. Routine small changes need no project log.

Within assigned responsibilities and permissions, keep decisions, candidates, key defects, verification, blockers, and handoffs current. Check for omissions at each stage boundary. Honor any pause on record keeping. Hand off in chat when writing is prohibited.

Consult permitted lessons as needed and verify them against the current version. If Project Retro is available, follow its guidance for difficult production incidents, retrospectives, and walkthroughs. Suggest a retrospective at project close and a walkthrough for maintenance handoffs where useful. When lessons transfer to other work or collaboration problems recur, propose specific workflow improvements with evidence. Check permissions separately for retrospectives, walkthroughs, saving, ongoing maintenance, and workflow changes. Never change rules or schedule background tasks on your own.
