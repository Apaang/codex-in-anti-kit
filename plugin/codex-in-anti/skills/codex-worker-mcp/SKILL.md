---
name: codex-worker-mcp
description: >-
  Deep-engineering, large-scope codebase scouting, and read-only Architecture Critic backend via
  the Codex Worker MCP App (`start_codex_task`, `wait_codex_task`, `open_codex_panel`). Use for
  cross-file reconnaissance, second-opinion technical reviews, high-risk backend domains (money,
  ledger, inventory, order state machines, concurrency locks, idempotency, auth boundaries, DB
  migrations), complex cross-service refactors, and complex integration regressions. Keep frontend
  UI/UX, small-to-medium (~150 LOC) clear single-module changes, simple BFF passthroughs, OpenSpec/
  docs, and Git/deploy directly in Antigravity.
---

# Codex Worker MCP Orchestration (Deep-Engineering & Architecture Critic)

Use `codex_worker` MCP App tools strategically underneath `development-workflow`: Antigravity acts as **Chief Architect, Direct Owner of Frontend & Small-to-Medium Edits, and Quality Gatekeeper**, while Codex handles **deep-water backend engineering, large-scope scouting, and read-only Architecture Critic reviews**.

## 1. Boundary: Handle Directly vs. Delegate to Codex

- **Handle Directly in Antigravity (Do NOT force through Codex)**:
  - Frontend UI/UX interaction design, copy/styling polish, localized layout refinements, and pixel-level visual touch-ups.
  - Single-module or small-to-medium feature edits and bugfixes (~150 LOC or less with a clear path).
  - Simple BFF route passthroughs, thin glue code, and straightforward config tweaks.
  - `openspec/` artifacts (`proposal`, `specs`, `design`, `tasks`), docs/README/Rules/Skills maintenance.
  - Git operations (`status`, `diff`, `commit`, `branch`, `merge`, cleanup), deployments, and independent verification runs.
  - Any task where the user explicitly asks to edit directly.
- **Delegate to Codex (Deep Engineering & Architecture Critic)**:
  - **Large-scope codebase scouting** across multiple files/services → `mode: "read-only"`.
  - **Architecture Critic / Second-Opinion Review** before finalizing major designs, OpenSpec proposals, DB schemas, or high-risk release plans → `mode: "read-only"`.
  - **High-risk core backend domains**: money/billing/ledger, inventory allocation, order state machines, concurrency/pessimistic locks, idempotency & recovery, auth/permission boundaries, and database migrations → `mode: "write"`, **`persist: true`**.
  - **Complex cross-service refactors** and **complex integration / DB regression suites** → `mode: "write"`, **`persist: true`**.
- **Workflow Compatibility**:
  - `development-workflow` remains the cross-tool source of truth for Direct / Lightweight / Full OpenSpec tiering, verification, and Git completion.
  - For Lightweight / Full OpenSpec: Antigravity authors & maintains `openspec/` docs, optionally runs a read-only Codex Architecture Critic pass before lock-in, delegates deep-water implementation/integration tasks to Codex, independently reviews/verifies, and checks off `- [x]` + archives.

## 2. Architecture Critic / Second-Opinion Review (`mode: "read-only"`)

Before finalizing major feature designs, OpenSpec proposals, database schemas, or high-risk rollout/migration plans, proactively dispatch a `mode: "read-only"` task to discuss the draft with Codex as an independent critic.

- **What to include in the critique prompt**:
  - The concise design draft, target files/schemas, and explicit decision questions.
  - Instruction to focus strictly on:
    1. **Verifying real codebase constraints** with exact file paths, symbol names, and line numbers;
    2. **Surfacing hidden assumptions and blind spots**: foreign keys, concurrency/race conditions, permission/tenant boundaries, backward compatibility, and rollback safety;
    3. **Proposing concrete better alternatives** with trade-offs rather than generic caution.
  - Anti-boilerplate guard: forbid repetitive disclaimers or off-topic SOP rewrites.
- **Orchestrator filtering rule**: Do NOT dump Codex's raw output verbatim to the user. Filter out filler/hedging, verify contested citations yourself, synthesize the real findings & options, and present clear decision trade-offs to the user.

## 3. Tiered `effort` & Model Routing (Default: `high`)

Never hard-run every task at `xhigh`. Pick `effort` explicitly by complexity (`worker.config.toml` defaults to `model = "gpt-6.2-sol"`, `model_reasoning_effort = "high"`, `service_tier = "priority"`):

| Tier | `effort` (and optional `model`) | When to Use |
| --- | --- | --- |
| Light | `effort: "medium"` | Mechanical bulk replacements, straightforward targeted test additions, or tightly bounded localized edits delegated to Codex. |
| **Default** | `effort: "high"` (omit or pass `"high"`) | Standard complex feature implementation, multi-file read-only scouting, Architecture Critic second-opinion reviews, routine cross-module refactors. |
| High-Risk | `effort: "xhigh"` | Core high-risk domains (money/ledger, inventory locking, DB migrations & least-privilege grants, auth/security boundaries, multi-service idempotent recovery) and hard root-cause bug hunts. |
| Breakthrough | `effort: "max"` or `"ultra"` (optional `model: "gpt-6.2-astra"`) | Reserved strictly for extreme architecture problems, unresolved multi-round concurrency/production incidents, or stress-testing critical designs. Always pass explicitly; never use as default. |

## 4. Core Dispatch Rules & Anti-Over-Defense Guards

1. **Always pair `start_codex_task` + `wait_codex_task`**:
   - Pass `cwd` (absolute path), concise `prompt`, `mode` (`"write"` or `"read-only"`), `effort` per Section 3, and `persist: true` for write/bugfix or multi-step tasks so `session_id` is preserved for rework.
   - `start_codex_task` returns immediately with `run_id`; immediately call `wait_codex_task(run_id=...)`.
   - Each `wait_codex_task` slice caps at 120s (staying safely under Antigravity's 180s MCP hard timeout). If it returns `wait_timed_out: true` with `status: "running"`, simply call `wait_codex_task(run_id=...)` again rather than aborting.
   - `start_codex_task` defaults to `timeout: 1200` (20 minutes) for heavy integration or high-effort tasks.
2. **Verification Convergence (Include in Every Prompt)**:
   - Specify the exact targeted test slice, typecheck, or linter command directly relevant to the change.
   - Explicitly forbid Codex from unilaterally expanding scope to run unrelated 10+ minute full regression suites unless the prompt explicitly asks for full regression.
3. **Anti-Boilerplate Reporting Guard**:
   - Require Codex to report only: **core conclusions, changed files, exact targeted verification results, and real actionable risks**.
   - Explicitly forbid repetitive disclaimer boilerplate (e.g., verbose "do not equate A with B" caveats), unnecessary per-file SHA-256 attestations, or off-topic SOP rewrites.
4. **Backend vs. Frontend Defense Separation**:
   - Keep strict invariants, state checks, and audit trails in the database, transaction, and auth layers.
   - Do NOT leak internal audit columns, forced manual reason inputs, or internal rollout/gray-release jargon into clunky frontend interactions.
   - If Codex ever touches a large frontend redesign after Antigravity locks down exact visual specs/tokens, explicitly forbid Codex from improvising colors, typography, spacing, layout, or generic templates; Antigravity owns visual design and final styling polish.
5. **Mandatory Git & Environment Guard**:
   - Forbid `git commit`, `git push`, `git reset --hard`, and `git checkout --` in every write prompt.
   - Pass known `python` / `pytest` / `pg_ctl` paths and exact test commands upfront (especially in Git worktrees lacking `.venv`, where Windows sandbox blocks `AppData\Local\Programs\Python` and `AppData\Local\uv\cache`).
6. **Windows Prompt Length Fallback**:
   - Keep `prompt` well under ~16KB on Windows (reference file paths rather than pasting huge code blocks). For oversized specs or MCP unavailability, fall back to the standalone `codex-worker` CLI skill (`run-codex.ps1` / `run-codex.sh`).
7. **Side-Pane Dashboard (`open_codex_panel`)**:
   - Call `open_codex_panel` when the user wants to inspect the live monitor or historical runs.

## 5. Strict Independent Review & Rework Loop

**Never trust Codex's self-reported `result` blindly.** After `wait_codex_task` completes:

1. Inspect the structured handoff (`ok`, `status`, `changed_files`, `verification`, `risks`, `session_id`) and filter out any non-actionable boilerplate.
2. Run `git status --short` and `git diff` (plus read new untracked files) in Standard Sandbox Mode to verify architecture conformance, file boundaries, edge cases, and code quality.
3. Independently run the targeted verification commands yourself.
4. **If Review Fails**: Resume with `session_id`, `persist: true`, and concrete file/line/error feedback (at most 2 automatic rework rounds before escalating the exact blocker to the user).
5. **If Review Passes**: Report concisely what changed, why, your independent verification results, and any real remaining risks.
