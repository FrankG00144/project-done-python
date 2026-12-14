# Contributing to Project Done

Start with an example where a skill made the wrong decision. Include the prompt, what you expected, what happened, and the smallest change that would help. A synthetic example is best. Remove credentials, real project details, private paths and personal settings from every attachment and commit.

## Making a change

1. Edit the relevant English instructions under [skills](skills). Each skill should still work alone, without private configuration. Keep the entry point short. Put specialized guidance in a linked reference.
2. Check the skill name, description, metadata and links. Keep the [English guide](docs/en/guide.md) and [Chinese guide](docs/zh-CN/guide.md) in sync when user-facing behavior changes. Do the same for the two READMEs and any affected examples.
3. Try one prompt that should activate the behavior and one that should stop before it. For example, compare “show me the plan, read only” with “implement this approved plan through local tests.” Check that no record is written for the first prompt.
4. Try a handoff in a fresh conversation. Can it find the latest decision, identify stale evidence and respect the original permission limits? Check output in both languages when changing language behavior.
5. Describe the actual checks and remaining gaps in the pull request. Preview Markdown and diagrams on GitHub. Inspect new files and commit metadata for private content before pushing.

Please use an [issue](https://github.com/iamy1m/project-done/issues) for wider workflow changes so others can discuss the tradeoff first. Keep reports free of sensitive information.
