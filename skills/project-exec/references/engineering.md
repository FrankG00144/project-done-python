# Implementation and contracts

## Check existing capabilities first

Make the smallest sufficient change where responsibility already belongs. Avoid incidental refactoring, optimization, renaming, or dependency upgrades. Before adding a dependency, utility, or abstraction, check existing project code, the standard library for the current language version, built-in framework and platform capabilities, and installed dependencies. Compare business semantics, data scope, compatibility, read and remote call costs, side effects, readability, and maintenance. Avoid reuse that requires unrelated joins, duplicate calls, or pushing complexity downstream.

Check how controllers receive parameters. Inspect existing request objects, response envelopes, user and tenant context, authentication and authorization entry points, exception handling, serialization, time semantics, pagination, transactions, and frontend calls. Reuse established login and token parsing, permission checks, binding, JSON libraries, exception handling, request wrappers, pagination, global state, and shared components. If a shared mechanism has a problem, report the evidence and impact. Avoid incidental rewrites.

For ordinary CRUD, use framework binding, required field and business validation, parameterized SQL, necessary transactions, and global exception handling. Avoid reading raw bytes, custom parsers, manual JSON tree binding, stricter rejection of unknown fields or duplicate parameters, and novel Unicode, whitespace, or ID rules by default. Hypothetical risks alone do not justify reading each field back after saving, synonymous status enums, generic validation frameworks, state machines, or database adapters. For any necessary new mechanism, explain the specific problem, the gap in existing capabilities, why simpler approaches fall short, and the maintenance and compatibility costs. Avoid adding business code just to accommodate an abstraction.

## Define the shared contract

Include only what integration requires. Cover the URL, HTTP method, request fields and validation, response fields and envelope, pagination, filtering, sorting, null and failure behavior, and confirmed business boundaries. Separate approved rules, current conventions, proposals, and environment unknowns. Keep frontend and backend on the same active version. Unconfirmed suggestions cannot become mandatory protocols or acceptance criteria.

- Check current time zones and time semantics first. Unless explicitly requested, never hardcode a time zone locally, change the runtime, database, or connection time zone, or reinterpret historical timestamps.
- Use the project's JSON library for escaping, encoding, and parsing. Match field formats to actual integration needs. Character-for-character identity is unnecessary unless required. Keep IDs that may exceed JavaScript's safe integer range as strings on the frontend and preserve precision in transit. Keep ordinary backend parameter types and binding. Avoid inventing a strict string protocol.
- Handle required fields, reasonable lengths, necessary types, explicit business constraints, empty data, and missing records. Frontend validation helps interaction. The backend still enforces required inputs and business rules. Check framework, upstream, database, and API nullability guarantees, actual execution paths, and each layer's responsibilities. Within one trust boundary, avoid repeating validation, conversion, or null checks on reliably non-null values at every layer. Retain external input checks, necessary backward compatibility, and exception safeguards.
- Let business exceptions propagate to existing global handling. Avoid separate local exception systems. Never catch everything and report success, swallow database, RPC, transaction, or business failures, or hide errors with defaults or empty collections. Limit compatibility handling to individually identifiable bad records. Never hide a failed query. Keep SQL, credentials, and full sensitive content out of client responses.

## Make the main flow easy to follow

Assess correctness, performance, readability, consistency, compatibility, and maintenance cost together. Do not optimize for counts of lines, layers, design patterns, or safeguards or treat those counts as evidence of quality. Name classes, methods, and variables for business meaning. Avoid vague names like `handle`, `process`, or `check`. Make sources, core decisions, transformations, and results visible along the main path.

- Give new classes a clear, lasting responsibility. Usually keep simple validation, null or boolean checks, defaults, single conversions, small assembly steps, and one-off state checks inline.
- Extract a method only for independent meaning, proven reuse, a clear reduction in complexity, a framework extension point, or real verification or maintenance value. Consider the effort to understand the whole flow. Avoid splitting for line counts, formal layering, shorter main methods, or speculative reuse.
- Avoid single-use utilities, helpers, wrappers, and empty layers that serve no independent purpose. Never duplicate logic just to reduce method counts. Keep details from overwhelming a single method.

## Check comments with every change

Every method and key step needs a clear comment. Check and complete comments for all methods added or affected by the change.

1. Add Javadoc to every Java method, including private methods.
2. Briefly describe frontend methods, asynchronous methods, and important callbacks.
3. Explain the purpose of new classes, fields, and constants.
4. Describe method responsibilities and relevant parameters, return values, and side effects.
5. Before each key step, explain the business intent behind the relevant data source, core rule, calculation, transformation, or result assembly.
6. Explain why important branches take their chosen approach.
7. Explain reasons and boundaries for database reads and writes, transactions, external calls, asynchronous handling, response isolation, failures, and compatibility.
8. Update comments when behavior changes and remove stale claims.

Avoid narrating individual lines or obvious assignments. Clarify confusing structure before adding long explanations.

## Assess model calls

Check triggers, input sources, actual model and version, prompts, context, output contract, result validation, and how the business uses results. Estimate requests, input and output tokens, latency, and cost across workload, batches, branches, concurrency, retries, and fallbacks. Check duplicate calls and actual effects after failure. If usage or pricing evidence is missing, list assumptions and measurements still needed. Separate estimates from measurements. Before live calls, check which data will leave the system, cost, and permission.

Use existing tracing and minimal redacted correlation identifiers to connect requests, response status, parsing, duration, usage, and business outcome. Never log secrets, full sensitive prompts, raw payloads, or personal data. Troubleshooting grants no extra permission to collect or transmit data.
