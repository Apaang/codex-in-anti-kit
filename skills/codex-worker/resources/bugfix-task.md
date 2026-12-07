# Bugfix Task Specification: {{TASK_ID}}

## 1. Symptom & Reproduction
- **Observed Bug**: <!-- Describe failing behavior, error message, or stack trace -->
- **Expected Behavior**: <!-- Describe exact expected behavior -->
- **Reproduction Command / Scenario**:
  ```text
  {{REPRO_COMMAND}}
  ```

## 2. Root-Cause Hypothesis & Scope
- **Suspected Location(s)**:
  - `path/to/file` (around function/lines ...)
- **Strict Constraints**:
  - Keep the fix minimal, targeted, and surgical — do NOT bundle unrelated refactoring or formatting sweeps.
  - Add or update a targeted regression test covering this exact bug.
  - Do NOT run `git commit`, `git push`, or destructive git commands. Leave changes in the working tree for review.
  - **Backend vs. Frontend Defense Separation**: Enforce strict invariants at the DB/transaction/auth boundary without introducing clunky frontend prompts or leaking internal technical state names into UI copy.

## 3. Fix Plan
1. Confirm the root cause in code (if the actual root cause differs from the hypothesis above, fix the real root cause and explain clearly in your summary).
2. Apply the minimal fix: ...
3. Add/update regression test in: ...

## 4. Verification Convergence (Targeted Only)
Run **ONLY** the targeted reproduction/regression test and directly related checks below; do **NOT** unilaterally expand scope to run unrelated 10+ minute full regression suites:
```text
{{VERIFY_COMMANDS}}
```

## 5. Required Final Summary Format (Concise & Actionable)
Avoid boilerplate disclaimers, unnecessary per-file SHA-256 attestations, or off-topic SOP rewrites.
1. **Confirmed Root Cause**: Exact file, symbol/line, and mechanism of the defect.
2. **Fix & Regression Test**: Summary of minimal code changes and test added.
3. **Targeted Verification Results**: Exact command(s) run and pass/fail summary.
4. **Real Remaining Risks** (if any): Only concrete follow-ups that actually need attention.
