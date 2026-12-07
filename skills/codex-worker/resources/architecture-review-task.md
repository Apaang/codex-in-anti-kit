# Read-Only Architecture Critic / Second-Opinion Review: {{TASK_ID}}

## 1. Proposal / Design Draft Under Review
<!-- Summarize the proposed design, OpenSpec change, DB schema, or high-risk release plan -->
- **Goal**: ...
- **Proposed Approach**: ...
- **Key Open Questions**:
  1. ...
  2. ...

## 2. Codebase Scope to Verify Against
- Inspect target files/modules:
  - `path/to/module_or_schema`
- **Mode**: Read-only (`--sandbox read-only`). Do NOT modify any files or run heavy unrelated test suites.

## 3. Critic Focus Areas
Challenge this proposal rigorously against actual codebase reality:
1. **Real Codebase Constraints**: Verify whether the proposal contradicts existing schemas, contracts, callers, or runtime behavior (cite exact file paths, symbols, and line numbers).
2. **Hidden Assumptions & Blind Spots**: Explicitly probe foreign keys/constraints, concurrency & locking, idempotency/retry semantics, auth/permission/tenant boundaries, backward compatibility, and safe rollback paths.
3. **Better Alternatives**: If a simpler, safer, or more idiomatic architecture exists, propose it concretely with clear trade-offs.
4. **Backend vs. Frontend Defense Separation**: Flag any design that leaks internal audit columns, forced manual reason inputs, or internal rollout states into clunky frontend UX instead of enforcing invariants in DB/transaction/auth layers.

## 4. Required Output Format (Concise & Actionable)
Skip boilerplate disclaimers (no repetitive "do not equate A with B" filler), unnecessary per-file SHA-256 hashes, or off-topic SOP rewrites.
1. **Verdict**: Ready / Ready with targeted fixes / Needs redesign (1-2 sentences).
2. **Verified Constraints & Blind Spots**: Ranked by severity (`High` / `Medium`), each with exact code citation and concrete impact.
3. **Recommended Revisions / Alternatives**: Concrete design adjustments to resolve the findings.
4. **Real Residual Risks**: Only actionable risks worth surfacing to the decision-maker.
