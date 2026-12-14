# Project walkthrough

Help readers find the entry point in their IDE, trace one business operation to its outcome, and know where to start when changing a rule or diagnosing an error. This walkthrough works without Project Log, the rest of Project Done, or personal configuration.

## Establish the version

Use the request and context to identify the target repository, actual workspace, and relevant source code. Inspect them without making changes. Open with a brief description of scope and version. For Git, identify the branch or detached HEAD, commit, staged and unstaged changes, and any untracked source that affects behavior. Check each repository separately. For a historical version, read its files directly and describe current differences separately. Leave the branch and workspace unchanged.

Use records and earlier documentation as clues to goals and decisions. Check which version they describe, where they differ from the target implementation, and why that matters. Compare versions only with reliable evidence for both. If the earlier version is unavailable, stick to behavior you can establish. If the source is missing, explain what the available material supports and what you need to continue. Never guess filenames, calls, or missing downstream behavior. Separate what static code shows, which version actually ran, and where it was deployed.

## Choose a route the reader can follow

- For a **feature**, start with one concrete action and expected result. Trace the rules that determine the outcome and the upstream and downstream components affected.
- For a **release**, start with the problems it addresses. Connect related changes through a scenario that shows their combined impact. Explain what changed and which compatibility constraints remain.
- For a reader **taking over a project**, explain who uses the system, what the core modules do, how they interact, and which external systems they rely on. Trace a representative operation across the main modules. Show where to start reading about other core scenarios and identify areas still uncovered.

Match the depth to the reader's knowledge. Explain the goal and architecture in business terms, then follow the calls into the source. At each step, give a repository-relative path and a stable symbol the reader can find in the IDE, such as a method, component, or job name. Name the repository when crossing boundaries. Explain which question this step answers and why to look at the next one. Follow the same data through inputs, key transformations, reads, writes, and the final visible result. For asynchronous work, show how to correlate later processing and exactly what an acknowledgment proves.

Explain key choices where they affect behavior. Weigh benefits and costs against the constraints at the time. When the rationale comes from the implementation alone, label it as an inference. Follow actual error branches to show what the user sees and the resulting data state. In a concrete scenario, explain where to change a rule, which callers it affects, and which tests could verify it. For troubleshooting, identify the first signal to check and how to distinguish possible causes. A walkthrough grants no permission to edit code, run tests, or access live environments.

Use a diagram when relationships are complex. Choose an architecture diagram for module boundaries, a flowchart for branching, a sequence diagram for ordering across services, or a data flow diagram for origins and destinations. Match names, directions, conditions, and timing to the text and target version. Mark unverified parts. Plain text is enough for a simple path.

## Set the pace

By default, cover the requested scope in one chat response, including for "walk me through it" or "show me the code". Only switch to an interactive walkthrough when the user asks to pause between sections, follow along, or proceed step by step. Briefly outline the route, explain one section at a time, point out what to open and observe, then wait for a reply.

Answer interruptions first. Keep your place and jump ahead, continue, or stop as requested. Before resuming, recheck the version and relevant differences. Explain how any changes affect earlier steps, then resume at the appropriate point. When the user asks to finish in one go, cover all remaining material in the current response.
