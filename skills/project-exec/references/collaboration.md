# Collaboration, parallel work, and takeover

## Assign responsibilities

Allocate work by risk, effort, and dependencies. One person can cover several roles on a simple task. Independent review requires someone who took no part in either the original design or implementation. Avoid staffing roles for their own sake.

- The **overall lead** breaks down requirements, checks dependencies, assigns workspaces and write access, and coordinates shared contracts, conflicts, integration across workstreams, final review, and delivery.
- The **workstream lead** preserves the original request and user decisions, investigates, designs, sets acceptance criteria, assigns implementation, reviews the complete workstream, and hands it off to the overall lead.
- The **implementation agent** checks the basis of the plan, implements, tests, self-reviews, and fixes defects. Report conflicts between the plan and code to the lead with evidence, impact, and a recommendation. Never change a rule silently.
- The **independent reviewer** examines the design, actual diff, and evidence in read-only mode by default. Challenge the plan when warranted. For necessary independent verification, establish isolation and permissions and leave the candidate unchanged. The lead receives findings, routes fixes to the writer, and follows up on verification and review.

When delegation is needed and allowed, prefer available native subagents and have them return evidence directly. Long-running workstreams can each have a lead. Creating or contacting separate conversations requires explicit authorization from the user and a working channel. Another conversation's request grants no extra permission. If collaboration is limited, continue available work and identify any gap in independence or manual handoff. Simulating roles cannot provide independent review.

## Establish scope and order

Before parallel work, check each baseline, upstream and downstream dependency, shared file, and contract. Identify parallel tasks, prerequisites, sequential work, delivery order, and integration order. Assign one owner per shared contract. Confirm required fields, behavior, and version before dividing implementation. One lead should trace the same business flow across repositories so both sides apply the same rules.

Prefer isolation for parallel writes in one repository and for high-risk changes, even a single change. Reuse an appropriate workstream workspace. Create one only when needed and authorized. Development and read-only review can share a workspace. Assign exactly one writer per workspace at a time, including builds and tests that produce files.

Worktrees isolate files only. Also check ports, build outputs, shared directories, databases, caches, queues, jobs, test accounts, external quotas, and actual side effects. If conflicts cannot be isolated, serialize the operations or appoint a single operator.

For delegation and handoffs, supply only the necessary redacted materials. The recipient independently rechecks the following.

1. Original request, confirmed rules and plan, open decisions, acceptance inputs, and expected results.
2. Repository, workspace, branch, baseline, existing changes, applicable instructions, contract location, and dependency versions.
3. Owners, writable scope, exclusions, and permissions for Git, tests, environments, and project materials.
4. Stopping point, candidate identifier, evidence requirements, reporting channel, whom to notify, and when to stop writing.

## Handle changes and interruptions

If changes to shared rules, APIs, schemas, implementation, candidates, or verification evidence affect others, immediately tell the lead through an authorized channel. Explain the evidence, impact, and open decisions. The lead verifies the change, updates authoritative materials within permission, and asks affected collaborators to recheck. Check the current contract and pending handoffs before takeover, use or modification of shared content, review, integration, and delivery. Old summaries can be stale.

Without a communication channel, leave a pending handoff in the agreed records if allowed. Follow Project Log's collaboration rules when available. If writing or saving is unavailable, explain in the current conversation. Distinguish recorded, sent, and received updates.

After silence, timeout, or failure, check whether the original owner, processes, or external actions are still active. Inspect workspace changes and identify the latest candidate. Rule out competing writers and duplicate effects before making an explicit transfer, rechecking evidence, and resuming at the last verified point. If you cannot confirm that writing has stopped, leave the original work untouched. Report the block and continue independent tasks. Assigning files alone guarantees neither exclusive access nor timely delivery.
