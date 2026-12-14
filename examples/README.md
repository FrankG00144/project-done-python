# Project Done in practice

[Back to Project Done](../README.md) · [简体中文](README.zh-CN.md)

**All three examples are fictional.** The prompts are ready to adapt. The replies, files, timestamps, reviews and test results are simulated. No code was run or deployed.

- [Feature walkthrough](#feature-walkthrough) follows a cancellation request across two sessions.
- [Small bug](#small-bug) shows how to keep a one-line fix small.
- [Production incident](#production-incident) shows how to investigate with limited evidence.

## Feature walkthrough

A shopper taps **Cancel** just as payment clears. The order stays paid, yet the app says “Cancelled.” How could three passing tests miss that?

Copy the prompts one turn at a time. Substitute your own project and approved directories for the placeholders. The record excerpts show what a handoff might look like. You can keep your existing file layout.

### 1. Find the decision that needs a product owner

**Prompt**

```text
$project-exec A shopper should be able to cancel an unpaid order from
the order details page. Investigate the existing order service and tests.
Keep this turn read-only, including logs and temporary files. Reply in
chat with the current behavior, open decisions and acceptance examples.
```

**Example reply**

The page already displays the service response. The service can read an order, and the store has an atomic operation called cancelIfPending. It only changes PENDING orders and returns the state at the point of the attempt, even when nothing changed. The service has no cancellation handler yet.

Two decisions affect what the shopper sees. Should a repeat tap succeed? If payment wins while the request is in flight, should we reject cancellation or start a refund?

### 2. Decide the behavior and inspect the plan

**Prompt**

```text
Repeat cancellation should succeed. If payment wins, show that the order
is paid. Never start a refund. Limit this change to the service and its
tests for existing orders. Give me a plan in chat. Hold implementation.
```

**Proposed acceptance cases**

| Starting state or timing | Expected response | Stored state | New cancellation writes |
| --- | --- | --- | --- |
| Pending order | 200 CANCELLED | CANCELLED | 1 |
| Already cancelled | 200 CANCELLED | CANCELLED | 0 |
| Already paid | 409 PAID | PAID | 0 |
| Payment wins after the initial read | 409 PAID | PAID | 0 |
| A second cancellation wins after the initial read | 200 CANCELLED | CANCELLED | 0 by this request |

**Plan.** Add a handler in `OrderService` using the existing order lookup and `cancelIfPending`. Map the store's returned state to the response. Use a controllable fake store to exercise both timings. Keep the page, payment flow, schema and dependencies unchanged.

### 3. Authorize the work and assign ownership

**Prompt**

```text
I approve this plan and authorize implementation, local unit tests,
self-review, independent review, fixes and rechecks through handoff for
human review. You may assign one developer agent and a separate read-only
reviewer who did not design or implement the change. Only the developer
may edit source and tests. Do not stage, commit, integrate, deploy,
connect to a database or call external services.

$project-log Check for an existing record first. I authorize the lead in
this session to create or maintain the shared record for this feature at
<progress-root>/<project>/ through handoff. Record decisions, evidence,
review findings and remaining work. Report the location after setup.
```

The lead checks the workspace, applicable instructions, baseline and local changes. The developer owns the service contract and is the only writer in the code workspace. The reviewer reports findings in chat. The lead alone updates the separate project record and checks the final candidate. If an independent reviewer is unavailable, the lead flags the gap.

### 4. Leave enough evidence to resume

The developer adds the handler, runs three unit tests and checks the diff. Self-review confirms the conditional write protects paid orders. The developer flags the two timing cases as untested. The lead updates the supporting notes first, then the top of `<progress-root>/<project>/process.md`.

**Example handoff excerpt**

```markdown
# Cancel an unpaid order

- As of 2026-03-03 10:00 UTC, C1 is ready for independent review.
- Decision from the owner's 09:10 message: repeat taps succeed,
  payment wins return 409 PAID, no refunds. No open product decisions.
- At 09:20 the owner approved the plan, local work through human review
  handoff and record maintenance by the lead in session one.
- C1 = baseline B0 + unstaged OrderService change + untracked
  OrderServiceTest. No staged changes. B0 was clean at intake.
- At 09:55 the developer ran OrderServiceTest locally with a fake store.
  3/3 passed for pending, cancelled and paid at request start.
- Self-review covered the write guard. Both races remain untested.
  No database, browser, integration or release evidence.
- Next: verify C1, including the new test file, then review both races.
- [Decisions](requirements/cancellation.md)
  [Candidate and review](designs/cancellation.md)
  [Test evidence](tests/cancellation.md)
```

Here `B0`, `C1` and `C2` are shorthand for the baseline and two versions of the local changes. In a real record, identify the exact revision and preserve enough authorized diff evidence to distinguish candidates, including new files.

### 5. Pick up in another session

The first session has stopped. The project owner opens a new session and transfers responsibility.

**Prompt**

```text
$project-log Start at <progress-root>/<project>/process.md. Check the
linked decisions, outstanding reports and current workspace against C1.
You are now the sole lead responsible for maintaining this feature's
record through handoff. The previous lead has stopped writing.

$project-exec Continue the approved plan under the same limits. You may
assign one developer for fixes and local tests and an independent
read-only reviewer. If the candidate changed, identify which evidence
needs refreshing before relying on it. Stop at human review handoff.
```

**Expected checkpoint.** The lead confirms the baseline, unstaged change and untracked test match C1. No outstanding report changes the contract. The reviewer gets the acceptance table and the full candidate, including the new tests. If another edit is present, the lead identifies its owner and protects it before proceeding.

### 6. Catch a false success and prove the fix

**Independent finding on C1.** The handler reads `PENDING`. Payment then changes the order to `PAID`. The store correctly returns `{changed: false, state: PAID}`, but the handler ignores the result and returns `200 CANCELLED`. The write guard protected the order. The shopper still received the wrong answer.

The lead shares the finding immediately. The developer makes the fake store switch state just before the conditional write. This makes the failure repeatable without sleeps.

| Time on 2026-03-03 (UTC) | Local evidence | Result |
| --- | --- | --- |
| 10:20 | C1 handler with a new payment race test | 3/4 passed. Expected 409 PAID, got 200 CANCELLED. Stored state was PAID. |
| 10:35 | C2 uses the returned state and adds the competing cancellation case | 5/5 passed. Payment returned 409 PAID. A repeat cancellation returned 200 CANCELLED. Neither losing request wrote a cancellation. |
| 10:45 | Developer self-review and independent re-review of C2 | Both checked the handler and all five tests. The reviewer closed the C1 finding. |

A zero write count alone cannot distinguish payment from a competing cancellation. The returned state can. The lead records the failure, correction and new evidence, then compares C2 with all five acceptance cases.

### 7. Hand off for human review

**Example delivery**

1. Start in `OrderServiceTest` with the payment race. Check the response **and** stored state. The C1 failure explains why both matter.
2. Follow `OrderService` into `cancelIfPending`. Confirm the handler uses the state returned by the operation when the write loses.
3. Read the competing cancellation test. Confirm it still returns success with no second write. Compare the entire C2 diff, including the untracked tests, with the approved scope.

**Remaining risk.** The five local tests use a fake store. A real database race and the message displayed in the browser remain unverified. With separate authorization, check both outcomes in an isolated integration environment. C2 is ready for human review. It has not been committed, integrated or deployed.

### 8. Turn the finding into a reusable question

**Prompt**

```text
$project-retro Review the C1 failure and C2 evidence in chat. Explain
why the first three tests passed and where the lesson stops applying.
Check for an existing lesson under <retro-root>/lessons/. I authorize
saving or updating only this lesson there as conditional-writes.md.
Keep the project retrospective in chat. Do not change workflow rules.
```

**Example lesson** · `<retro-root>/lessons/conditional-writes.md`

> When a conditional write changes nothing, which outcomes look identical to the caller? None of the first three tests simulated another request changing the order between the initial read and the conditional write. Only the timing tests distinguished two reasons for zero writes. Assert the response, stored state and side effects for each winner. This solution relies on the store returning the state at the attempt. A count alone cannot tell you who won. Evidence comes from C1 and C2 fake-store tests.

**Prompt for a later project**

```text
$project-retro Read the conditional-writes lesson. $project-exec Check
whether it applies to two people claiming the last available seat.
Read only. Compare the current store contract and suggest one test in chat.
```

**Example reply.** The seat store returns only a count. A losing claimant and a repeat request by the winner can both produce zero. Simulate both against the same seat and assert who owns it and what each caller sees. First confirm how the service can determine ownership. The order handler's state mapping cannot answer that question.

## Small bug

**First turn**

```text
$project-exec The order list displays “—” for a quantity of 0.
Inspect the formatter read-only. Give me the smallest fix and test cases
in chat. Skip project records.
```

**Example plan.** The formatter uses a falsy check. Use the placeholder only for missing values. Check that `0` displays as `0`, `null` as `—` and `2` as `2`.

**After confirming the plan**

```text
I approve the missing-value check. Implement only the formatter change
and its tests. Run the local formatter tests, self-review and show the
diff. Do not commit.
```

**Example result.** Three formatter tests passed locally. Self-review found no other formatting changes. The page was not opened.

## Production incident

```text
$project-exec Investigate this sanitized sample in chat only. No writes,
production access, retries or external calls. At 14:02 UTC request A
timed out after 3 seconds. At 14:03 request B for the same order returned
200 CANCELLED. Can we tell which request changed the order? Give me the
smallest evidence request for the operator.
```

**Example result.** Either request could have made the change. A timeout leaves the first outcome unknown, and a successful repeat can change nothing. Ask the operator for the redacted state transition and its request ID around 14:02–14:03 UTC, including any late completion. If the transition cannot be tied to a request, leave attribution open.
