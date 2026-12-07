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

When this skill is active, operate strictly in a **Chief Architect + Deep-Engineering Specialist + Reviewer** split:

- **Your Role (Antigravity)**: Chief Architect, Direct Owner of Frontend UI/UX & Small-to-Medium Single-Module Edits, and Quality Gatekeeper.
- **Codex CLI's Role (`codex exec`)**: Deep-water backend engineer, cross-file scout, and read-only Architecture Critic.
- **Hard Boundary**: For any task routed to `codex-worker`, author the bounded specification inside `<workspace>/.codex-tasks/`, delegate execution to Codex CLI, and independently inspect `git diff` + run targeted verification yourself.

---

## 1. Routing Boundary & Workflow Compatibility

### Handle Directly in Antigravity vs. Delegate to Codex
- **Handle Directly in Antigravity**:
  - Frontend UI/UX interaction design, copy/styling polish, and localized visual touch-ups.
  - Single-module or small-to-medium (~150 LOC or less, clear path) feature edits and bugfixes.
  - Simple BFF route passthroughs and straightforward config tweaks.
  - `openspec/` artifacts, documentation/README/Rules/Skills maintenance, Git operations, deployments, and verification runs.
  - User explicitly asks to edit directly.
- **Delegate to Codex (Deep Engineering & Architecture Critic)**:
  - **Large-scope cross-file scouting** → `-Sandbox read-only` ([research-task.md](./resources/research-task.md)).
  - **Architecture Critic / Second-Opinion Review** before finalizing major designs, OpenSpec proposals, DB schemas, or high-risk releases → `-Sandbox read-only` ([architecture-review-task.md](./resources/architecture-review-task.md)). Focus on verifying real codebase constraints, surfacing hidden assumptions/blind spots (FKs, concurrency, permissions, compatibility, rollback), and proposing better alternatives; filter out filler before presenting to the user.
  - **High-risk core backend domains**: money/ledger, inventory, order state machines, concurrency locks, idempotency, auth boundaries, DB migrations → `-Sandbox workspace-write`.
  - **Complex cross-service refactors** and **complex integration regressions** → `-Sandbox workspace-write`.

### Compatibility with `development-workflow`
`development-workflow` remains the cross-tool workflow source of truth (Direct / Lightweight / Full OpenSpec, documentation lifecycle, verification standards, Git completion). `codex-worker` operates purely as the fallback execution/review backend underneath it.

---

## 2. Tiered `ReasoningEffort` & Model Routing (Default: `high`)

`run-codex.ps1` and `run-codex.sh` default explicitly to `high` so fallback runs do not inherit an unintended `xhigh` from `~/.codex/config.toml`. Pick the tier explicitly by complexity:

- `medium`: Mechanical bulk replacements, straightforward targeted test additions, or tightly bounded localized edits.
- `high` (**default**): Standard complex feature implementation, cross-file read-only scouting, Architecture Critic second-opinion reviews, routine cross-module refactors.
- `xhigh`: High-risk core domains (money/ledger, concurrency locks, DB migrations & least-privilege grants, auth/security boundaries, complex multi-service idempotent recovery) and hard root-cause bug hunts.
- `max` / `ultra` (and optional `-Model gpt-6.2-astra` when available): Reserved strictly for extreme architecture breakthroughs, multi-round unresolved concurrency/production incidents, or stress-testing critical designs.

---

## 3. Anti-Over-Defense & Verification Convergence Guards

Include these rules in every spec (already embedded in `./resources/*.md`):
1. **Verification Convergence**: Specify exact targeted test slices / typechecks / linters directly relevant to the change; forbid unilaterally running unrelated 10+ minute full regression suites.
2. **Concise Reporting**: Focus on core conclusions, changed files, exact targeted verification results, and real actionable risks. Forbid boilerplate disclaimers ("do not equate A with B"), unnecessary per-file SHA-256 attestations, or off-topic SOP rewrites.
3. **Backend vs. Frontend Defense Separation**: Keep strict invariants and auditing in DB/transaction/auth layers; do not leak internal audit fields, forced manual reason inputs, or internal rollout jargon into clunky frontend UX.

---

## 4. Pre-Flight Check: Git Repository Baseline

1. Run `git rev-parse --is-inside-work-tree` (sandboxed) in the workspace.
2. If already a Git repo, inspect `git status --short` (note: launcher scripts automatically exclude `.codex-tasks/` via `.git/info/exclude`). If the repo has zero commits, create an initial baseline commit so `git diff` works.
3. If not a Git repo, ask whether to initialize Git first or pass `-SkipGitCheck` / `--skip-git-check`.

---

## 5. 5-Stage Delegation Lifecycle

### Stage 1: DEFINE (Research & Architecture)
1. For unfamiliar multi-file areas, dispatch a `read-only` scouting pass ([research-task.md](./resources/research-task.md)).
2. For major designs, OpenSpec proposals, DB schemas, or high-risk releases, dispatch a `read-only` Architecture Critic pass ([architecture-review-task.md](./resources/architecture-review-task.md)) before locking the plan.
3. Clarify ambiguous requirements with the user before writing an implementation spec.

### Stage 2: COMPOSE (Write Task Specification)
1. Pick the matching template from `./resources/`:
   - Feature / core backend / refactoring: [implementation-task.md](./resources/implementation-task.md)
   - Bug investigation & fix: [bugfix-task.md](./resources/bugfix-task.md)
   - Read-only exploration / audit: [research-task.md](./resources/research-task.md)
   - Architecture Critic / second-opinion review: [architecture-review-task.md](./resources/architecture-review-task.md)
2. Write the filled spec to `<workspace>/.codex-tasks/<task-id>-spec.md`.
3. Keep the Git guard forbidding `git commit`, `git push`, `git reset --hard`, or `git checkout --`, and specify exact targeted verification commands.

### Stage 3: SPAWN (Dispatch to Local Codex CLI)

> Prefer `codex-worker-mcp` (`start_codex_task` / `wait_codex_task`) whenever MCP is available and prompt size is under ~16KB.

Resolve `<skill-dir>` and invoke the launcher matching the host OS:
- **Windows (`pwsh` / `powershell`)**: [run-codex.ps1](./scripts/run-codex.ps1)
- **macOS / Linux (`bash`)**: [run-codex.sh](./scripts/run-codex.sh)

- Set `WaitMsBeforeAsync: 10000` and `BypassSandbox: true` ONLY on this dispatch command (keep inspection/review commands sandboxed). If it backgrounds after 10s, stop calling tools and wait for completion.
- Use literal paths (avoid `$(...)` or shell variables):

```powershell
# Windows — Implementation / Bugfix (default effort: high; pass -ReasoningEffort xhigh for high-risk core domains):
pwsh -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>/scripts/run-codex.ps1" -WorkDir "<workspace-abs-path>" -SpecFile "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" -SummaryFile "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" -Sandbox workspace-write -ReasoningEffort high

# Windows — Read-Only Scouting / Architecture Critic:
pwsh -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>/scripts/run-codex.ps1" -WorkDir "<workspace-abs-path>" -SpecFile "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" -SummaryFile "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" -Sandbox read-only -ReasoningEffort high
```

```bash
# macOS / Linux:
bash "<skill-dir>/scripts/run-codex.sh" --work-dir "<workspace-abs-path>" --spec-file "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" --summary-file "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" --sandbox workspace-write --reasoning-effort high
```

Optional flags (`run-codex.ps1` / `run-codex.sh`):
- `-Model "<model-slug>"` (`--model`): Override model (e.g., `gpt-6.2-astra` for extreme breakthroughs).
- `-ReasoningEffort "<level>"` (`--reasoning-effort`): Defaults to `high`; accepts `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `ultra`.
- `-ResumeLast` (`--resume-last`): Resume the most recent Codex session in `-WorkDir` for rework.
- `-SkipGitCheck` (`--skip-git-check`): Allow execution outside a Git repo when explicitly requested.
- `-Image "<file-path>"` (`--image`): Attach reference screenshot/mockup file(s).

### Stage 4: REVIEW (Strict Independent Acceptance)
**Never trust Codex's summary blindly.** Perform all checks yourself (in Standard Sandbox Mode):
1. Read `<workspace>/.codex-tasks/<task-id>-summary.md` and filter out any non-actionable boilerplate.
2. Run `git status --short` and `git diff` (plus read untracked files) to verify architecture conformance, boundaries, and edge cases.
3. Independently run the targeted verification commands yourself.

### Stage 5: VERDICT (Approve or Rework)
- **If Review Fails**: Write concrete file/line/error feedback to `<workspace>/.codex-tasks/<task-id>-rework-1.md`, re-run with `-ResumeLast`, and limit automatic rework to **at most 2 rounds** before escalating the exact blocker.
- **If Review Passes**: Present a concise summary (core conclusions, changed files, independent targeted verification results, and any real remaining risks) and remind the user that edits are ready in the working tree for review / `git commit`.
