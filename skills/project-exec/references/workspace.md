# Repositories, workspaces, and permissions

## Identify the project

At the start of analysis, design, diagnosis, development, verification, review, or handoff, check the repository, workspace, and runtime in the actual target directory. For multiple repositories, start with the primary project and check each repository separately. Every new session and collaborator must repeat these checks.

1. In Git, run `git rev-parse --show-toplevel`, `git rev-parse --path-format=absolute --git-common-dir`, and `git worktree list --porcelain`. Compare the current root, common Git directory, registered main checkout, and worktrees. Identify the project by the main checkout's real location and stable repository name. Corroborate with project structure and configured remotes as needed, keeping credentials hidden. If `origin` is missing, continue with local evidence.
2. Check the branch or detached HEAD, base commit, staged and unstaged changes, and relevant untracked files. Useful commands include `git --no-optional-locks status --short --branch --untracked-files=all`, `git diff --cached`, and `git diff`. Inspect untracked contents separately. Record an empty baseline if there are no commits. Outside Git, use the actual path and verifiable file versions. When evidence conflicts, state the facts. Never infer project ownership from a directory, branch, or conversation name alone.
3. Follow applicable native instructions, team conventions, and project rules. Use indexes to find relevant topics. Resolve repository paths from the active workspace. If project guidance is missing, disclose this and continue with available instructions and code. Create no placeholders. If access fails, report the path, cause, and impact. For conflicts, identify the source and scope of each rule. Resolve critical uncertainties first, involving the user when necessary.
4. Check the actual module's languages, toolchain, dependency sources, and versions. Before editing, building, or testing, recheck location, baseline, existing changes, permissions, and possible side effects. Protect others' work and coordinate overlapping changes first. Never clean a workspace with a blanket reset, a checkout that overwrites work, or deletion of untracked files.

## Check each operation separately

Track permission and completion independently for editing, workspace transfer, branch or worktree creation, staging, local commits, merging, cherry-picking, squash merges, pushing, external changes, releases, and cleanup. Carry existing explicit permissions forward. When the user reserves the final commit, leave the entire diff available for review. Make local commits only with explicit approval on a separate task branch. Merging into the target branch requires its own authority.

Prefer isolation for concurrent writes in one repository and for high-risk work. Reuse a suitable existing workspace first. If a new worktree is necessary, check the repository, target branch, starting commit, registered worktrees, and active users. Follow the environment's prescribed mechanism. Check the target baseline and existing changes before an authorized handoff. Afterward, compare the actual target diff with the reviewed candidate.

## Retain or remove worktrees

After completion, cancellation, or integration, evaluate each task worktree. Consider it eligible for removal only when all of the following hold.

- The user and other collaborators have stopped using it.
- All uncommitted and untracked work has been accounted for. Commits worth keeping have reliable references and the work is recoverable.
- Required reviews, handoff, and integration are complete or the user explicitly abandoned the task. Required evidence has a stable, accessible copy.
- Removal will leave other tasks, history, internal session snapshots, and later verification intact.

Mark unknowns for follow-up. Explain why each worktree stays, what would allow removal, and what supported action comes next. Cleanup requires separate explicit permission. Prefer the verified removal procedure provided by the tool managing the worktree. Preserve conversations and snapshots. Never remove worktrees, force cleanup, or delete branches or historical commits without authorization.
