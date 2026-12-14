# Project record examples

Adapt these examples to the existing layout and stable names. Placeholders cannot establish permission or a passing result. Resolve relative links from the containing file and check them again after a move.

## Project overview

```markdown
# {Project or release}

## Resume here · {Date of last substantive update}

- **Goal and scope** {Current stage and exclusions}
- **Decided** {Key decisions still in force and links to supporting evidence}
- **Open or blocked** {Impact, missing decisions, implementation permission, or prerequisites for verification}
- **Progress and verification** {Candidate, actual implementation, verified behavior, and gaps}
- **Next step** {Who can proceed, what to do, and which contracts and pending handoffs to check first}

## Records and ownership

{When and how maintenance was authorized, exact scope, one-time or ongoing, and maintainer}
{Repositories or systems, absolute workspace paths, branches and baselines, existing changes, and when checked}
{Relevant assignments, dependencies, and report locations}

| Task | Current status and next step | Evidence |
| --- | --- | --- |
| {Existing task name} | {Separate implementation, review, and verification} | {Working links} |
```

## Requirements

In `requirements/<requirement>.md`, cover the following as needed.

- **Goal and scope** {Problem, confirmed rules, evidence of confirmation, and open questions}
- **Acceptance** {Preconditions, inputs, expected results, and verification method}
- **Significant changes** {Date, earlier decision, reason for change, current decision, and scope}

## Design and implementation

In `designs/<requirement>.md`, put the plan alongside the actual results so gaps are visible.

- **Plan** {Approval status, tradeoffs, call flow, shared contracts, and compatibility impact}
- **Implementation** {Workspace, baseline, candidate commit, relevant uncommitted changes and untracked files, code paths, and key symbols}
- **Review** {Date and time, reviewer role, candidate reviewed, findings, resolutions, and items to recheck}

## Tests and retests

In `tests/<requirement>.md`, separate candidates and environments. Keep planned cases distinct from actual runs.

- **Case** {Normal scenario or failure counterexample, input, expectation, and verification method}
- **Run** {Actual time and time zone, version and local changes, environment, commands or actions performed, coverage, observations, and links to redacted evidence}
- **Retest** {Original trigger, observed results for the counterexample and related normal scenarios after the fix, and remaining gaps}

If nothing ran, record only cases and gaps. Keep test source code in the project and link to the test entry point here. Create a matching directory only when needed for authorized, redacted samples.

## Standalone issue

Use `<progress-root>/issues/<date>-<issue>.md` for a new layout. Keep legacy paths and names. Cover the symptom, scope, evidence, explanations ruled out, confirmed or suspected causes, actions, verification, and next step. If the issue grows, expand the record as needed and link back to the original.

## Stage report

Use `agent/<requirement>-<assignment-or-session>-<stage>.md`. Mark drafts as unsubmitted. For significant changes, submit a separate report immediately if useful so dependent parties can find it. Use the project's existing label for pending handoffs in the title. If none exists, indicate the pending handoff in the language of the record, for example "Pending handoff" in English.

```markdown
# {Requirement} · {Author and stage}
{Project, assignment, date, and submission status}
- **Completed** {Actual results, workspace, baseline, candidate differences, paths, and key symbols}
- **Verified** {Method, environment, results, evidence location, and gaps}
- **Changes and impact** {Related contracts, confirmed changes and evidence, pending proposals, affected parties, and actual notification status}
- **Next step** {Blockers, outstanding work, and specific records the lead should update}
```
