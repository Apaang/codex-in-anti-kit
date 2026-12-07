---
name: codex-worker
description: >-
  Fallback CLI orchestration & spec-template toolkit for local OpenAI Codex CLI (`codex exec` via
  `run-codex.ps1` / `run-codex.sh`). Prefer `codex-worker-mcp` whenever MCP is available; activate
  this skill only as a fallback when MCP is unavailable or piping an oversized (>16KB) spec via stdin.
---

# Codex Worker CLI Fallback

> **Priority**: Prefer `codex-worker-mcp` first. Use this CLI launcher only when MCP is unavailable or when piping >16KB specs via stdin.
> **Shared Rules**: Follow `codex-worker-mcp` for **Direct vs. Codex routing**, **Architecture Critic (`read-only`)**, **`effort` tiering** (`medium` / default `high` / `xhigh` / `max`·`ultra` + optional `gpt-6.2-astra`), and **anti-over-defense guards** (verification convergence, concise reporting, backend/frontend defense separation).

## 1. Pre-Flight & Spec Templates
1. Verify Git repo (`git rev-parse --is-inside-work-tree`) and baseline commit so `git diff` works (launcher auto-excludes `.codex-tasks/` via `.git/info/exclude`; pass `-SkipGitCheck` / `--skip-git-check` if non-Git).
2. Fill the matching template into `<workspace>/.codex-tasks/<task-id>-spec.md`:
   - Feature / core backend / refactor: [implementation-task.md](./resources/implementation-task.md)
   - Bug investigation & fix: [bugfix-task.md](./resources/bugfix-task.md)
   - Read-only scouting / audit: [research-task.md](./resources/research-task.md)
   - Architecture Critic / second-opinion review: [architecture-review-task.md](./resources/architecture-review-task.md)
3. Always keep the Git guard (no `commit`/`push`/`reset --hard`/`checkout --`) and exact targeted verification commands in the spec.

## 2. Launch Command
Resolve `<skill-dir>` and `<workspace-abs-path>` to literal paths. Set `WaitMsBeforeAsync: 10000` and `BypassSandbox: true` ONLY on this dispatch command (stop calling tools and wait if it backgrounds):

```powershell
# Windows (defaults to -ReasoningEffort high; use workspace-write or read-only):
pwsh -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>/scripts/run-codex.ps1" -WorkDir "<workspace-abs-path>" -SpecFile "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" -SummaryFile "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" -Sandbox workspace-write -ReasoningEffort high
```

```bash
# macOS / Linux (defaults to --reasoning-effort high):
bash "<skill-dir>/scripts/run-codex.sh" --work-dir "<workspace-abs-path>" --spec-file "<workspace-abs-path>/.codex-tasks/<task-id>-spec.md" --summary-file "<workspace-abs-path>/.codex-tasks/<task-id>-summary.md" --sandbox workspace-write --reasoning-effort high
```

Flags (`run-codex.ps1` / `run-codex.sh`): `-Model` (`--model`), `-ReasoningEffort` (`--reasoning-effort`, default `high`, supports `minimal|low|medium|high|xhigh|max|ultra`), `-ResumeLast` (`--resume-last`), `-SkipGitCheck` (`--skip-git-check`), `-Image` (`--image`).

## 3. Independent Review & Rework
Read `<task-id>-summary.md` (filtering boilerplate), inspect `git status --short` / `git diff` / new files, and run targeted verification yourself in Standard Sandbox Mode. On failure, write concrete feedback to `<task-id>-rework-1.md` and re-run with `-ResumeLast` (max 2 rounds).
