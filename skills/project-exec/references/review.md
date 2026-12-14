# Code review and fixes

For review-only requests, deliver findings and evidence without changing the code. For development, proceed within the confirmed goal and permissions. One person may inspect the diff and verify small, low-risk edits. Use independent review by default for business application development. High-risk changes should receive independent review as a rule. Arrange human review when necessary.

## Identify the candidate

Compare the original request, confirmed rules and plan, project guidance, acceptance criteria, actual diff, related callers and dependencies, and runtime evidence. For each repository, record the base and candidate commits, relevant staged and unstaged changes, and untracked files affecting behavior. For uncommitted work, identify the candidate by the baseline and a reproducible diff, with file digests as needed. Outside Git, use verifiable before and after versions. Check for pending handoffs that could change the findings.

For multiple repositories, follow the same scenario across contracts, callers, server implementation, data sources, asynchronous results, and presentation. Identify version combinations and gaps at each step. A passing review of one repository cannot establish the entire flow.

## Follow each review through to resolution

1. **Developer self-review.** Inspect all relevant changes and verification results. Fix clear issues first, then provide a reproducible candidate and open questions.
2. **Independent review.** Choose a reviewer involved in neither the original design nor implementation. Supply the original materials and necessary context so the reviewer can assess both the plan and the implementation independently. If genuine independent review is unavailable, explain why, what coverage is missing, and how to obtain it. Never count self-review, switching roles, or another pass by the original designer as independent approval.
3. **Fixes and verification.** The lead checks findings and returns them to the writer. Proactively fix confirmed defects within scope, including demonstrated readability and maintenance issues. Assign each changed candidate a fresh identifier, verify it, and repeat affected reviews. If independent review took place, return the new candidate to the independent reviewer. Prior conclusions do not automatically apply. Obtain confirmation first for substantive design changes, scope expansion, or changed business rules.
4. **Lead review.** The workstream lead checks the original request, approved plan, complete diff, and evidence. The overall lead checks cross-workstream impact, shared contracts, integration order, and residual risks. Consider whether a simpler, better-performing, or cheaper-to-maintain approach would meet the same requirements. Explain tradeoffs. Further changes require updated verification and review. Provide a [human review guide](delivery.md).

## Examine the implementation

- From the actual entry points, check business semantics, data scope, normal and failure paths, edge cases, null dereferences, backward compatibility, omissions, and unrelated changes. Verify that tests ran and could detect the target problem.
- Inspect permissions, threading, caches, transactions, rollback, asynchronous isolation, exception propagation, and external effects. Trace data sources, SQL parameters, query counts, remote and model calls, and resource costs.
- Check project conventions and use of established implementations, frameworks, and shared capabilities. Look for unused imports and variables, dead code, and duplicate logic. Verify complete and accurate comments on methods and key steps. Assess how hard the main flow is to follow. Look for unnecessary state, fragmentation, empty classes, wrappers, and repeated null checks, conversions, or validation.
- Scrutinize locks, complex concurrency controls, extra remote calls, and risks inferred from synthetic data. Check the actual execution path, existing framework and upstream guarantees, business relevance, and simpler remedies first.

## Resolve findings and disagreements

Rank findings by actual impact. Give repository, location, trigger, evidence, impact, and recommended fix or check. Separate confirmed defects, technically reproducible risks whose business relevance remains open, risks needing more evidence, and optional suggestions. If no issues were found, say so and describe the review scope. Avoid manufacturing findings or inflating minor display issues.

Resolve disagreements against user decisions, code, reproducible counterexamples, and measurements. Explain why each disputed finding is accepted or rejected. Preserve unresolved differences and identify the missing evidence or business decision. Resolve and reverify every blocker for the current stage before passing it. Never lower standards, change acceptance criteria, or use majority votes to bypass blockers. Stop repeating reviews when neither evidence nor candidate has changed. Keep preferences and optional suggestions from expanding scope.
