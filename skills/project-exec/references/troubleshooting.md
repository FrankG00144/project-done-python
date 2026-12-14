# Troubleshooting and recovery

Establish the environment and running version, timing, affected parties, expected and observed behavior, reproducibility, and scope of impact. Use existing records and redacted samples. Check recent changes and whether lessons from similar incidents apply. Separate observations, hypotheses, and causes still to rule out.

## Find the first deviation

1. Pick one traceable failure and, where possible, a comparable success. Reconstruct the timeline from entry point to final effect using source, configuration, call logs, database evidence, and UI observations. Check for mixed versions, time semantics, retries, and data ownership. Collect [evidence for each asynchronous stage](verification.md).
2. Mark the last confirmed good point, first confirmed failure, and unknowns between them. List a few plausible explanations. Choose a low-cost check that distinguishes them. If logs are absent, check logging coverage and search scope before concluding that execution never occurred.
3. Explain what each result supports or rules out and what is still missing. Distinguish root cause, temporary mitigation, actual fix, and verified recovery. Temporary relief alone cannot establish the root cause. During diagnosis alone, do not apply fixes or replay tasks. Return to plan approval and implementation permission before making changes.

## Prepare manual checks

Inspect accessible code, fields, and log formats first. Ask the user only for evidence that could affect the diagnosis. Give minimal, ready-to-use steps with purpose, environment, entry point, time window and time zone, business scope, required parameters, expected records, and how to interpret them.

- Provide a parameterized, read-only `SELECT` using verified tables, columns, ownership filters, and indexes. Bound the scope, returned columns, and row count. Explain parameter sources and potential cost. If schema details are missing, request minimal metadata first. Avoid guessed names and unbounded scans. Check the environment and execution permission even for reads.
- Use the actual log location and format for read-only commands or filters. Specify timing, correlation identifiers, expected excerpts, and what to redact. Use explicit placeholders for unknowns. Keep credentials out of commands and avoid requesting entire sensitive logs.
- For jobs, APIs, or UI actions, flag writes and external calls. Give parameters, the required number of executions, stop conditions, and expected observations. Leave execution to the designated operator. Check uncertain status before triggering anything again.

## Respond to execution failures

Stop the failing path. Inspect the error, prerequisites, current diff, lingering processes, and effects already produced. Once the cause is understood, fix the issue within scope or use a safe, equivalent method and verify again. Before retrying, say what changed. Check the actual state first if the outcome is uncertain or repeats could duplicate side effects. Never retry blindly, skip checks and claim success, change unrelated behavior, or switch repositories, credentials, environments, or configuration without permission.

If blocked, describe the cause or unknown, completed and remaining work, impact, viable remedies, and decision needed. Wait for confirmation before expanding scope, materially changing the plan, or attempting an unauthorized risky action. Continue work independent of that decision.
