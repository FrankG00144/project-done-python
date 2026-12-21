<!--
PR template for contributing to iamy1m/project-done.
Based on that repository's CONTRIBUTING.md. Copy this file to
.github/PULL_REQUEST_TEMPLATE.md in the original repository when proposing a
change. Keep every report free of credentials, real project details, private
paths and personal settings.
-->

## Summary

<!-- What decision did a skill get wrong? One or two sentences. -->

## Reproduction (fictional, sanitized)

<!-- Per CONTRIBUTING.md: start with a small example where a skill made the
     wrong decision. A synthetic example is best. Remove credentials, real
     project details, private paths and personal settings. -->

**Prompt used:**

```text
<!-- the exact prompt that triggered the wrong behaviour -->
```

**Expected stopping point / behaviour:**

<!-- e.g. "stop after the plan, write no record" -->

**What actually happened:**

<!-- what the skill did -->

## Smallest change proposed

<!-- Which English instruction under skills/ changes? Why is this the minimal
     fix? Keep the entry point short; put specialized guidance in a linked
     reference. -->

- File(s) changed:
- Rationale:

## Consistency checklist

- [ ] Edited the English instructions under `skills/`; each skill still works alone.
- [ ] Checked skill name, description, metadata and links.
- [ ] Kept `docs/en/guide.md` and `docs/zh-CN/guide.md` in sync (user-visible behaviour).
- [ ] Kept `README.md` and `README.zh-CN.md` in sync.
- [ ] Updated affected examples in both languages.
- [ ] This is a small instruction fix, **or** I opened an issue first for a wider workflow change.

## Checks actually run

<!-- Per CONTRIBUTING.md: describe the real checks and remaining gaps.
     If your harness supports an agent-backed golden set (the Python port
     exposes `golden --adapter command`), include its result here; otherwise
     state explicitly that only the manual prompts were tried. -->

- [ ] Prompt that should activate the behaviour: `...` → result: `...`
- [ ] Prompt that should stop before acting: `...` → result: `...`
- [ ] No record was written for the read-only prompt.
- [ ] Handoff in a fresh conversation found the latest decision and respected the original permission limits.
- [ ] Output checked in both languages when language behaviour changed.

## Remaining gaps

<!-- What was NOT verified? Be explicit. -->

## Privacy check

- [ ] No credentials, real project details, private paths or personal settings in the diff, attachments or commit metadata.
- [ ] Markdown and diagrams previewed on GitHub.
