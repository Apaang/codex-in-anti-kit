# Implementation Task Specification: {{TASK_ID}}

## 1. Objective
<!-- State clearly in 1-3 sentences what feature, core backend invariant, or refactoring is being built and why. -->

## 2. Scope & File Boundaries
- **Files to Create / Modify**:
  - `path/to/target_file` — purpose of changes
- **Read-Only Reference Files** (inspect for types/conventions, do NOT modify):
  - `path/to/reference_file`
- **Strict Constraints (Forbidden Actions)**:
  - Do NOT modify files outside the allowed scope above unless strictly required for compilation (if so, document why in your summary).
  - Do NOT run `git commit`, `git push`, `git reset --hard`, or `git checkout --`. Leave all edits unstaged in the working tree for architectural review.
  - Do NOT touch `.codex-tasks/`.
  - **Backend vs. Frontend Defense Separation**: Keep strict invariants, locking, and audit trails in the database, transaction, and auth layers. Do NOT leak internal audit columns, forced manual reason inputs, or internal rollout jargon into clunky frontend UX.

## 3. Architectural Design & Implementation Plan
<!-- Provide concrete, unambiguous engineering instructions: data models, function/method signatures, invariants, error handling, and edge cases. -->
1. **Step 1**: ...
2. **Step 2**: ...
3. **Edge Cases & Error Handling**: ...

## 4. Verification Convergence (Targeted Only)
Run **ONLY** the directly relevant targeted verification command(s) below and fix any errors introduced by your changes. Do **NOT** unilaterally expand scope to run unrelated 10+ minute full regression suites unless explicitly listed here:
```text
{{VERIFY_COMMANDS}}
```

## 5. Required Final Summary Format (Concise & Actionable)
Focus strictly on actionable engineering output. Do **NOT** pad with boilerplate disclaimers (e.g., repetitive "do not equate A with B" caveats), unnecessary per-file SHA-256 attestations, or off-topic SOP rewrites.
1. **Core Conclusion**: 1-3 sentences on what was implemented and whether acceptance criteria are met.
2. **Changed Files**: List of every created/modified file and a 1-line summary of each change.
3. **Targeted Verification Output**: Exact command(s) run and pass/fail status.
4. **Actionable Risks / Deviations**: Only real unresolved risks, assumptions, or edge cases requiring the architect's decision.
