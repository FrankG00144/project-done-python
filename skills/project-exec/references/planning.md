# Requirements and design

## Investigate before asking

What happens to the user? What outcome do they expect? Why does the current behavior fall short? What is the smallest change that covers all relevant entry points?

- Extract scenarios and constraints from the user's words, requirements, prototypes, past decisions, and relevant experience. Separate confirmed rules, conventions, proposals, and facts to verify. Check current code, configuration, and available evidence. Names, old findings, and similar symptoms alone prove nothing. Never invent business rules, production data, defaults, permissions, API behavior, or integration and deployment results.
- If comparable implementations exist, examine at least the closest established one. Explain its responsibility, when it applies, and key differences. If none fits, say where you looked. Do not treat existing defects or incidental patterns as conventions. Cite the repository, relative path, and stable symbol for important decisions.
- Trace the real entry point to the decision that determines the outcome. Check login, permissions, data ownership, contracts, reads and writes, transactions, configuration, caches, scheduled jobs, external dependencies, and the running version as needed. For multiple entry points, important constraints, core writes, or asynchronous effects, follow each path to the actual write, state change, or external call. Identify where safeguards apply, which paths share or bypass them, and where they are unnecessary.
- If a remote service determines semantics, data, performance, or failure behavior, trace the server and relevant downstream dependencies. Estimate query, network, and model calls across the batch. Consider empty inputs and results, failures, and recovery. If source or runtime evidence is missing, state the impact, what is known, and how to verify the rest.

## Scale the plan to risk

Assess business impact, scope of writes, consequences of failure, and ease of recovery. Reassess after investigation. Even a small diff can change a core rule.

| Risk | Plan and acceptance |
| --- | --- |
| Low, such as a wording change in one view | One sentence can cover the entry point, scope, and visible outcome. Once approved and authorized, perform necessary checks and self-review. Usually skip delegation, a separate worktree, and project records. |
| Medium, such as an API field or new query | Check callers and data sources. List compatibility, failure, boundary, performance, and regression scenarios. Arrange review based on impact. |
| High, such as core writes or cross-service transactions | Trace all relevant paths before implementation. Define failure boundaries, recovery, independent review, and requirements for real performance, reliability, and integration checks. |

## Present the plan for a decision

Explain the recommended behavior and call flow, where and how much to change, what to reuse, why, and at what cost. Challenge assumptions that conflict with the evidence. Explain the impact and suggest a better option. Compare genuine alternatives against the same constraints. Avoid complexity introduced just to offer choices. If the current behavior meets the goal, finish with the necessary verification.

Specify the initial state, inputs, action, observable business result, and verification method. Cover normal, failure, boundary, compatibility, performance, and reliability cases according to risk. For duplicate submission prevention, verify both that repeat requests have no duplicate effect and that the first valid request succeeds.

Resolve technical facts you can check yourself. Group unresolved business rules that affect implementation, key technical tradeoffs, and missing permissions into one request with recommendations and reasons. Confirm the plan, allowed changes, workspace and baseline, Git permissions, and verification scope. Proceed once both the plan and implementation are approved. With plan approval alone, wait for permission to implement. When the user changes a rule, update the active contract and related guidance within scope and share the change as authorized. Retire superseded requirements.
