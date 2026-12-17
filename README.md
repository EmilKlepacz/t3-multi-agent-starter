[![T3 Code workflow](https://img.shields.io/badge/T3_Code-multi--agent-6544AA)](#how-a-task-reaches-review)
[![Default agents: Codex and Claude](https://img.shields.io/badge/default_agents-Codex_%2B_Claude-40526B)](#configure-agentsjson)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)](#try-the-example-in-this-starter)
# T3 multi-agent starter

Describe a change in Markdown and send one message in T3 Code. A coder
implements it, a fresh reviewer checks each round, and the coordinator
opens a GitHub pull request. **A human must approve the PR before merge.**

## Use in a new or existing project

Copy only these files into the root of your Git repository, keeping their paths:

```text
AGENTS.md
TECH_STACK.md
RULES.md
agents.json
scripts/task.py
tasks/history/.gitkeep
```

If your project already has `AGENTS.md`, merge the workflow instructions
into it. The empty `.gitkeep` keeps the required history directory in Git.

### Define your project before the first task

**Complete both files before running any task, including the example.**
Replace each TODO with a project decision or `N/A` where it does not apply.

- [TECH_STACK.md](TECH_STACK.md) describes the languages, versions, frameworks,
  services and exact commands for building, running and testing the project.
- [RULES.md](RULES.md) defines architecture boundaries, coding conventions,
  security requirements, required tests and the definition of done.

For example, put the command `python3 -B -m unittest discover -s scripts`
in the tech stack and the rule “Every bug fix must include a regression
test” in the engineering rules if those choices fit your project.

The coordinator checks both documents before delegation. The coder follows
them and the reviewer uses them to assess the proposed PR. Keep both
files up to date as the project evolves.

[Create your first task](#add-a-task) under `tasks/` using the template
in this starter as a reference. Commit the files and task before using
worktree mode. The workflow uses the GitHub remote `origin` for pull requests.

## Try the example in this starter

Open this repository in T3 Code with Git, Python 3.9+, Codex and Claude
Agent signed in, and permission to push branches and open PRs on GitHub.
Use a thread that loads [AGENTS.md](AGENTS.md) and supports delegation
from child threads. Start on an up-to-date default branch and send:

```text
implement TASK_FEATURE_TEST1.MD
```

The [example task](tasks/TASK_FEATURE_TEST1.MD) adds a Python greeting
script. Expect a PR from `feature/test1` to the default branch containing
the script and the task move into `tasks/history/`. In worktree mode the
original checkout still shows the pending task until you pull the merge.

## What the reviewer checks

The reviewer acts as a senior developer reviewing a proposed PR. Each round
checks the entire change against the brief and project rules, including
failure cases, regressions and test coverage. Blocking findings identify
the affected lines, impact and a way to reproduce or test the issue.
Optional suggestions do not trigger another round. Missing prerequisites
produce a blocked verdict and leave the task pending.

## How a task reaches review

```mermaid
flowchart TD
    Start[Validate task and configuration] --> Setup[Prepare workspace]
    Setup --> Code[Coder implements or fixes findings]
    Code --> Test[Run acceptance checks]
    Test --> Review[Fresh reviewer inspects changes]
    Review -->|Changes requested| Budget{Rounds left?}
    Budget -->|Yes| Code
    Budget -->|No| Pending[Leave task pending and report findings]
    Review -->|Blocked| Pending
    Review -->|Approved and checks pass| Archive[Move task to history]
    Archive --> Publish[Commit and push task branch]
    Publish --> PR[Open GitHub PR]
    PR --> Human[Wait for manual approval]
```

History records automated acceptance. The PR can still be awaiting human
review. Agents never approve or merge it. To enforce this on GitHub, add a
ruleset for the default branch requiring a pull request and at least one
approving review. A collaborator other than the PR author must approve.
The starter does not change repository settings.

If review stops early, inspect the reported checkout and findings. If
publication fails after approval, resume from the reported commit and
check for an existing PR before creating another.

## Add a task

1. Copy [TASK_TEMPLATE.md](TASK_TEMPLATE.md) to a unique filename such as
   `tasks/TASK_FIX_LOGIN.md`. Use letters, digits, underscores and hyphens.
2. Set an unused branch such as `bugfix/login` or `feature/search`.
   Fill in both sections with specific requirements and observable outcomes.
3. In worktree mode commit the task and configuration first. Start with
   clean tracked files. In either mode avoid unrelated commits ahead of the base.
4. Send `implement TASK_FIX_LOGIN.md` in T3. Filename matching ignores case.

Validate inputs without launching agents with
`python3 scripts/task.py TASK_FIX_LOGIN.md`. The chat command is interpreted
through AGENTS.md. The Python helper only loads and validates inputs.

## Choose a workspace

Choose **worktree** to keep coding independently or run several tasks in
parallel. Choose **local** to follow one task in your current IntelliJ window
and debug changes as they appear. Set the `workspace` field in
[agents.json](agents.json) before starting a task.

Both modes use the same coder and reviewer loop, open a PR from the branch
named in the task, and leave approval to a human.

```mermaid
flowchart LR
    Repo[Current checkout] --> Mode{workspace}
    Mode -->|worktree| Separate[New directory on task branch]
    Separate --> Isolated[Edit and commit there]
    Mode -->|local| IDE[Edit in current IDE directory]
    IDE --> Snapshot[Commit reviewed changes on a separate branch without switching]
    Isolated --> Push[Push task branch and open PR]
    Snapshot --> Push
```

| What changes? | `worktree` (default) | `local` |
|---|---|---|
| Files in your current IDE | Unchanged | Updated as the coder works |
| Branch during implementation | Task branch in a separate checkout | Your current branch |
| Uncommitted edits | Excluded from the new checkout | Visible to the coder and reviewer |
| Parallel tasks | One checkout per independent task | Run one task at a time |
| After automated approval | Commit in the task worktree | Separate commit on the task branch, edits remain in your working directory |
| Disk usage | Extra files and potentially separate build outputs | No additional checkout |
| After merge | Remove the extra worktree | Reconcile remaining edits before pulling |

### Worktree mode

With `"workspace": "worktree"`, T3 creates a separate directory starting at
your current commit. Git shares repository history across directories, but
each has its own checked-out files, branch and staging area. Start with clean
tracked files and commit the task and configuration first.

For example, two independent tasks might look like this. T3 chooses the
actual paths.

```text
Repos/
├── my-project/                 main           ← your IntelliJ window
├── my-project-feature-login/   feature/login  ← first task
└── my-project-bugfix-payment/  bugfix/payment ← second task
```

You can continue editing the original project after the worktrees are
created. To run or debug a task, use **File → Open** in IntelliJ, select
the reported worktree path and open it in a new window. Running from the
original window still uses the original files.

Each checkout may need its own dependencies or ignored configuration
files. If you run two applications at once, give them different ports and
avoid sharing a test database. Separate directories do not isolate running
services. After merge, [remove the worktree](#clean-up-after-merge).

### Local mode

With `"workspace": "local"`, the coder edits the directory already open
in IntelliJ. You stay on your current branch throughout the task.

```text
Repos/
└── my-project/                 ← your IntelliJ window and the coder
    ├── src/                    ← watch implementation changes here
    └── tests/                  ← run or debug the updated tests here
```

Use IntelliJ’s Commit tool window to inspect the diff as it develops. You
can set breakpoints and run tests against the same files the reviewer sees.
Avoid editing the same files concurrently. If existing changes overlap and
cannot be separated safely, the workflow stops.

After approval, the coordinator creates a commit containing only the reviewed
changes and task move on the task branch. It leaves your current branch and
staging area intact. **Seeing the changes in IntelliJ after the PR opens is
expected.** Before pulling the merge, inspect `git status`, `git diff` and
`git diff --cached`. Save any work you need, including untracked files.
Compare the remaining edits with the merged PR to avoid committing them
twice or discarding unrelated work.

## Configure agents.json

[agents.json](agents.json) accepts exactly these fields. Both roles can use
any provider and model pair available for delegation in your T3 installation.
Ask T3 to list orchestrator capabilities for the exact IDs.

| Field | Default | Allowed values |
|---|---|---|
| `coder.providerInstanceId` | `codex` | Nonempty T3 provider instance ID |
| `coder.model` | `gpt-6.2-astra` | Model ID offered by that provider |
| `reviewer.providerInstanceId` | `claudeAgent` | Nonempty T3 provider instance ID |
| `reviewer.model` | `claude-opus-5-5` | Model ID offered by that provider |
| `maxIterations` | `3` | Positive integer including the first review |
| `workspace` | `worktree` | `worktree` or `local` |

Three rounds allow the initial review and up to two corrections with fresh
reviews. Approval ends the loop early. Missing models stop the workflow.

## Clean up after merge

Confirm the PR is **merged** in GitHub and the task thread has finished.
From the original checkout, find the exact task directory and check for
uncommitted and ignored files, including local configuration you may need.

```sh
git worktree list
task_dir="/absolute/path/from/worktree-list"
git -C "$task_dir" status --short --ignored
```

Save anything you need first. Removing the checkout frees disk space and
can delete ignored files such as build outputs. Never select your main
checkout. Once the task directory is safe to remove, run:

```sh
git worktree remove "$task_dir"
git fetch origin --prune
git worktree list
```

If Git refuses removal, inspect the reason and preserve outstanding work.
Avoid forcing removal. If a folder was already deleted outside Git, preview
stale metadata with `git worktree prune --dry-run` before `git worktree prune`.
Pruning metadata alone does not remove live directories.

Optionally, after updating your default branch, run `git branch -d feature/test1`
with the actual task branch. Squash or rebase merges can cause Git to refuse
deletion. Check the merged PR and remaining commits before deleting anything.

Run loader tests with `python3 -B -m unittest discover -s scripts`.
