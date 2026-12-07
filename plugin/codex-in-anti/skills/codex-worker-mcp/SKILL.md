---
name: codex-worker-mcp
description: >-
  Deep-engineering, cross-file scouting, and read-only Architecture Critic backend via Codex Worker
  MCP (`start_codex_task`, `wait_codex_task`, `open_codex_panel`). Use for multi-file reconnaissance,
  second-opinion design reviews, high-risk backend domains (money, ledger, inventory, order state
  machines, concurrency locks, idempotency, auth boundaries, DB migrations), complex cross-service
  refactors, and complex integration regressions. Keep frontend UI/UX, <=150 LOC single-module edits,
  simple BFF passthroughs, OpenSpec/docs, and Git/deploy directly in Antigravity.
---

# Codex Worker MCP Orchestration

Underneath `development-workflow`, Antigravity owns **architecture, frontend UI/UX, small-to-medium edits, and final review**; Codex owns **deep-water backend engineering, cross-file scouting, and read-only Architecture Critic reviews**.

## 1. Routing Boundary
- **Handle Directly**: Frontend UI/UX & copy/styling polish; clear single-module edits/bugfixes (<=~150 LOC); simple BFF passthroughs & config tweaks; `openspec/`/docs/rules/skills; Git, deploy & verification; explicit user opt-out.
- **Delegate to Codex**:
  - Cross-file scouting → `mode: "read-only"`.
  - **Architecture Critic** before locking major designs, OpenSpec proposals, DB schemas, or high-risk rollouts → `mode: "read-only"`.
  - High-risk backend (money/ledger, inventory, order state machines, concurrency locks, idempotency, auth boundaries, DB migrations), cross-service refactors, complex integration regressions → `mode: "write"`, `persist: true`.

## 2. Architecture Critic (`mode: "read-only"`)
Send the concise proposal draft, target files/schemas, and key decisions. Require Codex to focus strictly on:
1. Verifying real codebase constraints (exact paths, symbols, line numbers);
2. Hidden assumptions & blind spots (FKs, concurrency/locks, permissions, compatibility, rollback);
3. Concrete better alternatives with trade-offs.
**Filter before presenting**: strip hedging/filler, verify contested claims yourself, and synthesize actionable options for the user.

## 3. Tiered `effort` & Model Routing (Default: `high`)
`worker.config.toml` defaults to `gpt-6.2-sol` + `high` + `priority` (Fast). Never hard-run everything at `xhigh`:
- `medium`: mechanical bulk edits, simple targeted test additions, tightly bounded localized changes.
- `high` (**default**): complex features, cross-file scouting, Architecture Critic reviews, routine cross-module refactors.
- `xhigh`: money/ledger, concurrency locks, DB migrations & least-privilege grants, auth boundaries, multi-service idempotent recovery, hard bug root-cause hunts.
- `max` / `ultra` (optional `model: "gpt-6.2-astra"`): strictly for extreme architecture breakthroughs, multi-round unresolved concurrency/prod incidents, or critical design stress-tests; pass explicitly.

## 4. Dispatch & Anti-Over-Defense Rules
1. **Call flow**: `start_codex_task` (`cwd`, concise `prompt`, `mode`, `effort`, `persist: true` for write/multi-step, default `timeout: 1200`) → immediately `wait_codex_task(run_id)`. Each wait slice caps at 120s (under Antigravity's 180s MCP timeout); if `wait_timed_out: true` and `status: "running"`, call `wait_codex_task` again. Use `open_codex_panel` when the user wants the live monitor.
2. **Verification convergence**: specify exact targeted test/typecheck/lint commands in `prompt`; forbid unilaterally running unrelated 10+ min full regression suites.
3. **Concise reporting**: require core conclusions, changed files, exact targeted verification results, and real actionable risks; forbid "do not equate A with B" boilerplate, unnecessary per-file SHA-256 attestations, or off-topic SOP rewrites.
4. **Backend vs. frontend defense separation**: keep strict invariants/auditing in DB/transaction/auth layers; do not leak internal audit fields, forced manual reasons, or internal rollout jargon into frontend UX. If Codex touches locked frontend specs, forbid improvising colors/typography/layout.
5. **Git, environment & length**: forbid `git commit`/`push`/`reset --hard`/`checkout --`; pass known `python`/`pytest`/`pg_ctl` paths upfront (especially in Git worktrees where Windows sandbox blocks `AppData`); keep prompt <16KB or fall back to `codex-worker` CLI.

## 5. Independent Review & Rework
Never trust Codex's self-report blindly: inspect `git status --short`, `git diff`, and new files; run targeted verification yourself; filter filler from handoff. On failure, resume via `session_id` (`persist: true`, max 2 rework rounds) before escalating the exact blocker.
