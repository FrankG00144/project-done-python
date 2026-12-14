---
name: project-retro
description: Use for project retrospectives, incident postmortems, engineering lessons, growth reviews, or guided code walkthroughs such as "walk me through this feature" or "help me get familiar with this project". Suggest a retrospective at project close and reusable lessons when relevant. Wait for confirmation. Automatically document significant findings or the end of a difficult production investigation only with applicable maintenance permission. Routine status updates, debugging, development, and code review alone do not trigger a retrospective or walkthrough.
---

# Project Retro

Turn experience into practical judgment. Six months from now, could someone use this to diagnose a similar problem, choose an approach, or avoid the same mistake? Prioritize what the user asks for. Skip routine fixes that add no useful lesson.

Use the user's language for replies and records unless instructed otherwise. Default to Chinese for Chinese-speaking users. Follow the project's conventions for code comments.

## Decide when to act

When the user asks for a retrospective, walkthrough, lesson, search, or summary, proceed within the stated scope without asking again. Deliver in chat by default. If the user asks only to discuss or inspect, specifies read-only work, or prohibits saving, do not write anything, even with standing maintenance permission.

When the user has made no direct request, look for these opportunities in the current conversation.

- At project close, **suggest a retrospective** and identify a decision or outcome worth revisiting. Wait for confirmation before conducting it.
- For a transferable practice, a mistake likely to recur, or a useful tradeoff, **propose a personal lesson** and explain why it matters. Wait for confirmation before developing the lesson. A brief reminder is fine for a particularly valuable insight.
- For a **difficult production incident** with applicable maintenance permission, automatically record significant findings as they emerge and the outcome when the investigation ends. If the issue remains unresolved, you can still record what has been ruled out and what to check next. Without permission, suggest documenting it and stop there.

Describe the proposed deliverable. If saving is involved, specify its category and location. Verify permission separately by category, project, directory, and duration. A one-time request applies once. Development, troubleshooting, and Project Log permissions grant no retrospective write access. Permission to record an incident does not authorize turning it into a personal lesson. No background job is needed.

## Work from evidence

Project Retro works independently. Use the current conversation, user-provided materials, or records you may read. When used together, Project Log handles progress and handoffs, and Project Exec handles investigation and implementation. Read original sources only as needed and leave them unchanged. Do not independently access production or send external messages.

Identify what actually changed the decision. Distinguish facts, inferences, and recommendations. Cite sources, applicable versions, and limits of verification. Check implementation, review, test results, release, and observed impact separately. Preserve conflicts and open questions. Redact before quoting. Retain only necessary excerpts or traceable references. Never save credentials or raw sensitive content.

- For a **walkthrough** of the implementation, guided code reading, or maintenance handover, read [Project walkthrough](references/walkthrough.md). For a standalone walkthrough, follow a business scenario through the implementation. When combined with a retrospective, explain decisions and lessons at the relevant code steps without repeating them. A routine retrospective needs no walkthrough.
- For a **retrospective**, adapt the [retrospective formats](references/templates.md). Use a specific choice, success, or detour to explain a principle, tradeoff, or blind spot. Give practical next steps and the conditions where they apply. Include insights where they add value. Never force criticism, invent benefits or contributions, or attribute an AI mistake to a person.
- To **retrieve lessons or review growth**, search across records by symptom, key decision, or technical clue. Give sources, common patterns, and differences in applicability. Treat earlier experience as a lead and verify it against current evidence. For deeper principles, comparisons, source study, exercises, or a growth review, read [Deeper learning and growth](references/growth.md). Claims about personal change require evidence from both before and after.

## Save and reuse

**Save a walkthrough only when the user explicitly asks to save this particular walkthrough, and only in an authorized location.** Project Log, retrospective, and incident maintenance permissions do not cover walkthrough documents. For combined requests, check each permission separately. Never append an unauthorized walkthrough to a saved retrospective.

Save retrospective work only on an explicit request to save it or under applicable write permission. Prefer a user-specified location or confirmed directory. Reuse existing layouts and names without renaming legacy records. For a new layout, these are candidate paths under the configured progress root and configured retrospective root.

- Project retrospective at `<progress-root>/<project>/retro.md`
- Personal lesson at `<retro-root>/lessons/<topic>.md`
- Difficult production incident at `<retro-root>/incidents/<date>-<issue>.md`

If a needed location is unset, propose a private location and ask the user to confirm it once, together with any unresolved write permissions. A path alone grants no permission.

Before saving a retrospective, check for duplicates within the authorized scope by topic, symptom, and event time. Cite an existing lesson if it covers the point. Update only what is new and keep the source, reason for the change, and scope of the earlier conclusion. Add follow-ups on the same incident to its existing record. Independent incidents may have separate records even with a shared cause. Keep similar symptoms with different root causes in separate, cross-linked records. Across categories, link to relevant conclusions to avoid maintaining duplicates.

Reread targets before writing and preserve manual edits. Create only necessary files and directories. No index is required. If a related file is outside write scope, link only from the authorized side. Clarify only unresolved questions of ownership or permission that affect saving. After writing, check the diff, links, and redaction. Report key conclusions, evidence gaps, and actual save locations. If a save fails, explain why, identify unsaved portions, and provide usable content in chat.
