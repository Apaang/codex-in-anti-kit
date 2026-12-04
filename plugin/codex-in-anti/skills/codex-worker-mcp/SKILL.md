---
name: codex-worker-mcp
description: >-
  Default coding implementation and large-scope codebase research engine via the Codex Worker MCP App
  (`start_codex_task`, `wait_codex_task`, `open_codex_panel`), rendering a live Codex-native process
  timeline inline in Antigravity while keeping whitelist config isolation. Activate by default for
  feature development, refactoring, bug investigation/fixing, test authoring, and multi-file codebase
  exploration. Skip only for trivial micro-edits, pure Q&A, docs/OpenSpec/rules maintenance, Git
  operations, or explicit user opt-out.
---

# Codex Worker MCP Orchestration (Default Engine)

Use the `codex_worker` MCP App tools as the **default execution and scouting backend** underneath `development-workflow`, while Antigravity acts strictly as **Chief Architect, Quality Gatekeeper, and Reviewer**.

## 1. Default Routing & Compatibility with `development-workflow`

- **Delegate to Codex (Default)**:
  - Feature implementation, refactoring, bug investigation & fixing, test authoring/fixing, or any non-trivial code edit (~15–20+ lines, business logic, or multi-file changes) → `mode: "write"`, **`persist: true`** (so rework can resume cleanly via `session_id`).
  - Unfamiliar module tracing, multi-file codebase exploration, architecture audits, or root-cause analysis → **`mode: "read-only"`** first to conserve Antigravity context budget.
- **Handle Directly (Bypass Whitelist)**:
  - Obvious micro-edits (typos, copy tweaks, 1–5 line trivial changes, simple config tweaks).
  - Frontend visual/UI design, localized single-page/component styling polish, and final pixel-level CSS/layout touch-ups after Codex implementation (never delegate open-ended visual aesthetics to Codex).
  - Pure Q&A / architectural discussion, documentation / README / Rules / Skills / `openspec/` maintenance.
  - Git operations (`status`, `diff`, `commit`, `branch`, `merge`, cleanup) and independent verification commands.
  - User explicitly opts out (e.g., "这次直接改，不用 Codex").
- **Workflow Compatibility**:
  - `development-workflow` remains the cross-tool source of truth for Direct / Lightweight / Full OpenSpec tiering, verification, and Git completion.
  - For Lightweight / Full OpenSpec: Antigravity authors & maintains `openspec/` artifacts (`proposal`, `specs`, `design`, `tasks`), dispatches implementation/test tasks to Codex, independently reviews/verifies, and checks off `- [x]` + archives.

## 2. Core Dispatch Rules

1. **Always pair `start_codex_task` + `wait_codex_task`**:
   - Call `start_codex_task` with:
     - `cwd`: absolute path to the workspace;
     - `prompt`: concrete goal, allowed file scope, architectural decisions (data structures / signatures / edge cases), required verification commands, and the mandatory Git guard below;
     - `mode`: `"write"` (implementation/bugfix) or `"read-only"` (scouting/audit);
     - `persist`: **`true` for write/bugfix tasks** (and multi-step scouting) so `session_id` is preserved for rework;
     - optional `worktree`: branch/worktree name when running parallel isolated tasks in a Git repo;
     - optional `effort` (`low` | `medium` | `high`) or `model` only when needed / requested;
     - optional `session_id`: exact session UUID when resuming for rework or follow-up.
   - `start_codex_task` returns immediately (~50ms) with a `run_id` and mounts the live inline process viewer in the chat.
   - Immediately call `wait_codex_task(run_id=...)` to wait for completion and receive the structured handoff JSON (`ok`, `status`, `changed_files`, `result`, `usage`, `worktree`, `log_file`).
   - Each `wait_codex_task` call caps its wait slice at 120s (staying safely under Antigravity's 180s MCP tool timeout). If it returns `wait_timed_out: true` with `status: "running"`, Codex is still working normally in the background — simply call `wait_codex_task(run_id=...)` again to keep waiting rather than aborting or switching channels.
2. **Mandatory Git & Boundary Guard (Include in Every Write Prompt)**:
   - Explicitly forbid Codex from running `git commit`, `git push`, `git reset --hard`, or `git checkout --` so every edit stays visible in the working tree (or worktree branch) for your independent review.
   - Keep bugfixes minimal and surgical, and require a regression test when fixing a defect.
3. **Pass Known Environment & Tool Paths Upfront (Especially in Git Worktrees)**:
   - Git worktrees often lack a local `.venv`, and Codex's Windows sandbox cannot access `AppData\Local\Programs\Python` or `AppData\Local\uv\cache`.
   - Whenever you already know the working project `python` / `pytest` / `pg_ctl` executable paths or exact test commands (including from earlier turns in the same conversation), include them explicitly in `prompt` so Codex does not waste time scanning the disk.
   - `start_codex_task` defaults to `timeout: 1200` (20 minutes) to give `xhigh` reasoning and isolated DB tests sufficient headroom.
4. **Windows Prompt Length Fallback**:
   - Keep `prompt` concise and focused (well under ~16KB on Windows; point Codex to files/paths it can read itself rather than pasting huge code blocks). If a task requires an oversized Spec file or the MCP server is unavailable, fall back to the standalone `codex-worker` CLI skill (`run-codex.ps1` / `run-codex.sh` via stdin pipe).
5. **Frontend UI/UX Dispatch Guard (Aesthetics = Antigravity, Engineering = Codex)**:
   - **Never delegate open-ended UI/UX design or "make it look nicer" tasks to Codex.**
   - **New pages / major redesigns (4-step relay)**:
     1. Use `mode: "read-only"` first when needed to map the frontend stack, existing design tokens/components, and API contracts.
     2. Antigravity produces an **exact, parameter-locked design spec** (desktop-first light theme, concrete hex/token colors, typography scale/weights, spacing/radius, layout skeleton, and interactive/loading/empty/error states; optionally previewed via prototype first)—never vague adjectives.
     3. Dispatch `mode: "write"` to Codex with the locked spec (and key markup/CSS snippets if needed), explicitly forbidding Codex from improvising colors, typography, spacing, layout, or generic templates while it handles component wiring, state, API integration, types, and tests.
     4. Antigravity reviews `git diff` and rendered output, handling minor final pixel-level polish directly.
   - **Localized styling polish** (single page/component): edit directly in Antigravity. **Site-wide restyling**: Antigravity locks down the new tokens & replacement mapping, then delegates bulk edits to Codex.
   - **Pure frontend engineering** (state/logic bugs, API wiring, TS types, form validation, hooks, tests with no aesthetic decision): delegate directly to Codex as usual.
6. **Side-Pane Dashboard (`open_codex_panel`)**:
   - Call `open_codex_panel` when the user wants to inspect the Codex Worker live monitor or historical runs.

## 3. Strict Independent Review & Rework Loop

**Never trust Codex's self-reported `result` blindly.** After `wait_codex_task` completes:

1. Inspect the structured handoff (`ok`, `status`, `changed_files`, `verification`, `risks`, `session_id`).
2. Run `git status --short` and `git diff` (and read new untracked files) in Standard Sandbox Mode to verify architecture conformance, file boundaries, edge cases, and code quality.
3. Independently run the project's tests, typecheck, or linter yourself.
4. **If Review Fails**: Call `start_codex_task` again with the returned `session_id`, `persist: true`, and concrete file/line/error feedback, followed by `wait_codex_task`. Limit automatic rework to **at most 2 rounds**; if still failing, halt and report the exact blocker to the user.
5. **If Review Passes**: Report concisely what changed, why, your independent verification results, and remind the user that edits are ready in the working tree (or worktree branch) for final review / `git commit`.
