---
name: codex-worker
description: >-
  Fallback CLI orchestration & spec-template toolkit for local OpenAI Codex CLI (`codex exec` via
  `run-codex.ps1` / `run-codex.sh`). When the `codex-in-anti` MCP App plugin tools (`start_codex_task` /
  `wait_codex_task`) are available, prefer `codex-worker-mcp` first for live inline UI and whitelist
  isolation; activate this skill only as a fallback when MCP is unavailable or when piping an oversized
  (>16KB) spec file via stdin.
---

# Codex Worker CLI Fallback & Spec Templates Skill

> **Priority Rule**: When the `codex-in-anti` plugin (`start_codex_task` / `wait_codex_task`) is loaded, **use `codex-worker-mcp` as the primary channel** (live inline UI + `--ignore-user-config` token savings + Git worktree support). Use this CLI skill only when MCP is unavailable or when piping a very large spec file over stdin.

When this skill is active, operate strictly in an **Architect + Worker + Reviewer** split:

- **Your Role (Antigravity — Gemini / Opus)**: Chief Architect, Spec Writer, and Strict Quality Gatekeeper.
- **Codex CLI's Role (`codex exec`)**: Sandboxed Implementation / Research Worker executing inside the workspace.
- **Hard Boundary**: For any task routed to `codex-worker`, do **NOT** directly modify project business or test source files with `edit_file` or `write_file`. You only author task specification files inside `<workspace>/.codex-tasks/` (plus process/documentation artifacts you own, such as `openspec/` docs, and Git operations when authorized). All production/test code changes must be performed by Codex CLI and verified by you.

---

## Default Routing & Workflow Compatibility

### 1. When to Dispatch vs. Handle Directly
- **Dispatch to `codex-worker` (Default)**:
  - Feature development, refactoring, bug investigation & fixing, test authoring/fixing, or any non-trivial code edit (logic changes, multi-file changes, or ~15–20+ lines) → `-Sandbox workspace-write`.
  - Unfamiliar module tracing, multi-file codebase exploration, architecture audits, or root-cause analysis → `-Sandbox read-only`.
- **Handle Directly (Bypass Whitelist)**:
  - Obvious micro-edits: typos, copy tweaks, 1–5 line trivial changes, or simple config edits.
  - Frontend visual/UI design, localized styling polish, and final pixel-level layout/CSS touch-ups (for new pages or large redesigns, Antigravity locks down exact visual specs/tokens first and forbids Codex from improvising colors, typography, or layout).
  - Pure Q&A / design discussion, documentation / README / Rules / Skills / `openspec/` maintenance.
  - Git operations (`status`, `diff`, `commit`, `branch`, `merge`, cleanup) and running verification commands.
  - User explicitly opts out (e.g., "直接改，不用 Codex").

### 2. Compatibility with `development-workflow`
`development-workflow` remains the cross-tool workflow source of truth (Direct / Lightweight / Full OpenSpec, documentation lifecycle, verification standards, Git completion). `codex-worker` operates purely as the **execution & research backend** underneath it:
- **Direct**: You clarify & design → Codex implements → You independently review `git diff` & verify.
- **Lightweight / Full OpenSpec**: You author and maintain `openspec/` artifacts (`proposal`, `specs`, `design`, `tasks`), verify acceptance criteria, and execute archive / Git completion. Translate code & test tasks into `.codex-tasks/` specs for Codex to implement, then review, verify, and check off `- [x]` yourself.

---

## Pre-Flight Check: Git Repository Baseline

`codex exec` requires a Git repository by default, and `git diff` is essential for your review gate. Before dispatching a task in a workspace:

1. Run `git rev-parse --is-inside-work-tree` (sandboxed) in the workspace.
2. **If already a Git repo**:
   - Check `git status --short` so you know if there are pre-existing uncommitted changes before Codex starts.
   - Note: `run-codex.ps1` / `run-codex.sh` automatically adds `.codex-tasks/` to `.git/info/exclude` so task files never pollute `git status` or the project's committed `.gitignore`.
   - Special edge case: if the Git repo was just `git init`-ed with **zero commits** (`git rev-parse --verify HEAD` fails), ask or create an initial baseline commit first so `git diff` works cleanly.
3. **If NOT a Git repo**:
   - Ask the user whether to initialize local Git first (`git init -b main`, `git add .`, `git commit -m "chore: initial baseline"` — **recommended**), or pass `-SkipGitCheck` / `--skip-git-check` if they explicitly prefer running without Git.

---

## 5-Stage Delegation Lifecycle

### Stage 1: DEFINE (Research & Architecture)
1. **Context-Efficient Scouting**:
   - For small, localized tasks, inspect the 2–3 relevant files, types, interfaces, tests, and build scripts yourself.
   - For unfamiliar modules or multi-file exploration, **dispatch a `read-only` reconnaissance pass first** using [research-task.md](./resources/research-task.md) so Codex scans the codebase and returns a concise report with exact file paths, symbol names, and line numbers. Then read only that report plus the key interface files to conserve your own context budget.
2. Make all architectural and design decisions upfront (data structures, function signatures, file layout, edge cases). Do not leave architectural ambiguity for Codex to guess.
3. If user requirements are ambiguous, clarify with the user **before** writing the spec.

### Stage 2: COMPOSE (Write Task Specification)
1. Pick the matching template from `./resources/`:
   - Feature / refactoring: [implementation-task.md](./resources/implementation-task.md)
   - Bug investigation & fix: [bugfix-task.md](./resources/bugfix-task.md)
   - Read-only exploration / second opinion: [research-task.md](./resources/research-task.md)
2. Write the filled specification to `<workspace>/.codex-tasks/<task-id>-spec.md` (e.g., `.codex-tasks/001-auth-middleware-spec.md`).
3. Always keep the rule in the spec forbidding Codex from running `git commit`, `git push`, `git reset --hard`, or `git checkout --` so every modification remains visible in the working tree for your inspection.

### Stage 3: SPAWN (Dispatch to Local Codex CLI)

> If the `codex-in-anti` plugin tools (`start_codex_task` / `wait_codex_task`) are available and your prompt fits comfortably (<16KB), use `codex-worker-mcp` instead. Use the launcher below only as a fallback when MCP is unavailable or when piping an oversized spec file via stdin.

Resolve `<skill-dir>` as the directory containing this `SKILL.md` file and invoke the launcher matching the host OS:
- **Windows (`pwsh`)**: [run-codex.ps1](./scripts/run-codex.ps1)
- **macOS / Linux (`bash`)**: [run-codex.sh](./scripts/run-codex.sh)

- **Execution Rule**: Because `codex` reads authentication from `~/.codex` and connects to the OpenAI API over the network, set `WaitMsBeforeAsync: 10000` when calling `run_command` (and if your `run_command` tool schema exposes a `BypassSandbox` parameter, set `BypassSandbox: true` ONLY on this dispatch command while keeping your own inspection/review commands sandboxed).
- **Async Handling**: Coding tasks often take 30–180+ seconds. If the command moves to background after 10 seconds, **stop calling tools and wait** — the system automatically wakes you when the background task finishes. Never poll in a loop.
- **Command Shape** (resolve `<skill-dir>` and `<workspace-abs-path>` to concrete literal paths — avoid `$(...)` or shell variables so user approval prefix-matches cleanly):

```powershell
# Windows (PowerShell) — Implementation or Bugfix:
pwsh -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>/scripts/run-codex.ps1" -WorkDir "<workspace-abs-path>" -SpecFile "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" -SummaryFile "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" -Sandbox workspace-write

# Windows (PowerShell) — Read-only Research / Audit:
pwsh -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>/scripts/run-codex.ps1" -WorkDir "<workspace-abs-path>" -SpecFile "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" -SummaryFile "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" -Sandbox read-only
```

```bash
# macOS / Linux (Bash):
bash "<skill-dir>/scripts/run-codex.sh" --work-dir "<workspace-abs-path>" --spec-file "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" --summary-file "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" --sandbox workspace-write
```

Optional flags supported by `run-codex.ps1` (and `--kebab-case` equivalents in `run-codex.sh`):
- `-Model "<model-slug>"` (`--model`): Overrides Codex's default model for this run. Only set when the user asks for a specific model; omit otherwise to use `~/.codex/config.toml` default.
- `-ReasoningEffort "<level>"` (`--reasoning-effort`): Overrides Codex's thinking effort (`minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `ultra`) via `-c model_reasoning_effort=...`. Set when the user requests a specific thinking intensity; omit otherwise to use `~/.codex/config.toml` default.
- `-ResumeLast` (`--resume-last`): Resumes the most recent Codex session in `-WorkDir` (use for Stage 5 rework when dispatched via CLI).
- `-SkipGitCheck` (`--skip-git-check`): Allows execution outside a Git repository when explicitly requested.
- `-Image "<file-path>"` (`--image`): Attaches reference screenshot/mockup file(s) to the prompt.

### Stage 4: REVIEW (Strict Independent Acceptance)
**Never trust Codex's summary at face value.** Perform all three checks yourself (in Standard Sandbox Mode):

1. **Read Worker Summary**: Read `<workspace>/.codex-tasks/<task-id>-summary.md` to understand Codex's claimed changes, test runs, and caveats.
2. **Inspect Actual Diffs**:
   - Run `git status --short` (check for untracked files or unexpected deletions).
   - Run `git diff` (and read new untracked files with `read_file`) to review every changed line against your Stage 2 spec:
     - Did Codex follow the exact architecture and interfaces?
     - Did it touch any forbidden files?
     - Are error handling, types, security, and edge cases properly handled?
3. **Run Independent Verification**: Run the project's test suite, typechecker, or linter yourself to confirm everything passes cleanly.

### Stage 5: VERDICT (Approve or Rework)
- **If Review Fails**:
  1. Write concrete, actionable feedback (exact file paths, line numbers, design deviations, or compiler/test error output) to `<workspace>/.codex-tasks/<task-id>-rework-1.md`.
  2. Dispatch rework by re-running the launcher with `-ResumeLast` (`--resume-last`), pointing `-SpecFile` to the rework file and `-SummaryFile` to `<task-id>-rework-1-summary.md`.
  3. Repeat Stage 4 review. Limit automatic rework to **at most 2 rounds**; if Codex still fails after 2 rounds, halt and report the exact blocker to the user.
- **If Review Passes**:
  Report concisely to the user:
  1. Architectural design summary;
  2. Files created/modified by Codex;
  3. Your independent review & test verification results;
  4. Remind the user that changes are ready in the working tree for their final look or `git commit`.
