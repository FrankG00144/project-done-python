# Verification, integration, and test support

## Start with acceptance scenarios

Check the actual candidate, runtime, entry point, project commands, and any writes or external calls they cause. Reuse existing checks and tests first. Run applicable static checks, compilation, and necessary tests according to risk. Judge tests by the business scenarios they cover and the target errors they can detect. Test counts alone say little about quality. Cover actual rules, critical data operations, fixed defects, and existing features at risk. Avoid piling up tests for accessors, simple field mappings, implementation details, or unrequested strict protocols. Avoid adding frameworks solely for tests without clear value. Stop expanding coverage when evidence is sufficient.

For a reproducible bug, prefer running the same case with the same data conditions before and after the fix where feasible. Confirm the original failure comes from the target behavior and rule out environment failures. Verify the case passes after the fix. If rejecting every request, returning empty results, or skipping processing would also pass, add a positive control that must succeed and produce a real result. If you cannot run the old version or observe the final effect, explain what is missing. Never overwrite current work to manufacture a baseline.

## Report each level separately

| Level | Evidence to check |
| --- | --- |
| Static checks, source compilation, test compilation | Report the target and result of each. Compilation alone cannot prove that tests ran. |
| Actual tests | Check entry point, selection filters, and reports. Distinguish targeted passes, failures, skips, zero tests, and tests never run. Command success and self-assessment alone cannot establish coverage. |
| Mocks, simulations, or replay | State which dependencies were replaced, where the inputs came from, and which real outcomes remain unproven. |
| Live integration | Report database, RPC, message queue, browser, and end-to-end coverage separately. Verify deployed versions, request and data ownership, and actual state after failure, rollback, retry, and recovery. |
| Performance and reliability | Use evidence at the relevant data scale and load, including call counts, duration, errors, and recovery. Estimates, a single demonstration, and offline runs cannot establish production behavior. |

For asynchronous work, select observation points along the actual path. Correlate them by environment, version, time window, business key, batch, and request or task identifier. Trace acceptance, dispatch, consumption, terminal task state, callback matching, parsing, persisted content, query response, UI display, and final business outcome as applicable. Prove each stage separately. Exclude stale data, other batches, and duplicate callbacks. Mark missing links as unknown even when adjacent steps succeeded. For model calls, also verify the request version, response, parsing, and whether the result was used.

After integrating multiple workstreams or repositories, run necessary regression checks for interacting rules, shared code, and compatibility. State the actual integrated version. Branch results alone cannot verify integration.

## Prepare user-operated checks

When the user performs tests, confirms UI behavior, triggers jobs, or submits work for formal testing, prepare a minimal checklist for the remaining risks. For each scenario specify environment and version, prerequisite data, actual entry point, ready-to-use parameters or explicit placeholders, sequence, impact, expected results, redacted fields to return, and stop conditions. For live evidence, prepare [read-only checks](troubleshooting.md). Check the returned evidence for correlation and expected results, then complete the analysis the evidence supports.

Tie each run to a timestamp and time zone, version, uncommitted and untracked changes, environment, command or action, actual outcome, and gaps. Where project records exist and updates are authorized, preserve key cases, failing examples, verification commands, and results in the existing test materials. When needed and permitted, retain redacted samples, scripts, or candidate patches and link them from the entry point. If evidence exists only in a temporary location, confirm that a stable copy is accessible before handoff or cleanup. Without permission to save it, preserve the original and report the risk.
