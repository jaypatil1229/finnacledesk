# Module 4: Execution Plan

## Goal

Fill in `decide_claim()` in `claim_rules.py` with the three-rule decision logic (meal limit, deadline, duplicates) and return the decision with detailed checks.

---

## Files to Change

### 1. `claim_rules.py`

**Current state:** Contains the empty `decide_claim()` function with a detailed docstring and a `raise NotImplementedError`.

**Changes:**
- Remove the `raise NotImplementedError` line
- Add a helper function `_normalize_vendor(vendor: str) -> str` to strip, collapse spaces, and lowercase
- Implement the main logic in `decide_claim()`:
  1. Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` for duplicate detection
  2. Parse the claim's `expense_date` string to a `datetime.date`
  3. Run three checks: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
  4. Decide based on which checks passed: duplicate → refused (FIN-008), late → refused (FIN-003), over limit → manager_review, all pass → approved (AUTO-001)
  5. Return `{"decision": ..., "decided_by": ..., "checks": [...]}`

**Why:** This is the only file that needs to change. The existing `claim_decision.py` already calls `decide_claim()` with the correct arguments (including `today` from `get_app_now().date()`), and the locked tests in `tests/test_module4.py` define the exact behavior.

---

## Files Not Changed

- `claim_decision.py` — given file, already gathers the inputs and calls `decide_claim()`
- `tests/test_module4.py` — locked tests
- All other existing files (`receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `main.py`, etc.)

---

## Tests

### Existing tests that must pass

1. **Module 4 tests:** `uv run pytest tests/test_module4.py` — 11 tests for `decide_claim()`
2. **All tests:** `uv run pytest` — all earlier module tests still pass
3. **System checks:** `uv run check.py` — environment, endpoints, Gemini, LangSmith, handbook index

### Integration test

4. **End-to-end with ask.py:**
   - `uv run ask.py --receipt receipts/RC-14.png --as E012` → shows the parsed receipt
   - `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)"

This tests the full flow: receipt reading → parsing → confirmation → `claim_decision.decide()` → `decide_claim()` → AUTO-001 approval.

---

## What We Will Not Do

- **No changes to the given files** (`claim_decision.py`, `receipt_reader.py`, etc.) — they already work
- **No new command-line tools or endpoints** — the existing `ask.py` and chat page are sufficient
- **No changes to the locked test file** — `tests/test_module4.py` is the contract
- **No extra test file** — the locked tests are comprehensive; if we want more tests later, we can add a new file

---

## Implementation Order

1. Write the helper function `_normalize_vendor()`
2. Implement the duplicate set builder at the start of `decide_claim()`
3. Parse the claim's expense date
4. Build the three checks (FIN-001, FIN-003, FIN-008) with human-readable "checked" text
5. Implement the decision logic based on which checks passed
6. Return the result dict

This order builds from the simplest piece (vendor normalization) to the complete decision, so each step can be reasoned about and tested incrementally.

---

## Summary

**One file changes:** `claim_rules.py`  
**One function implemented:** `decide_claim(claim, rules, earlier_claims, today)`  
**Three rules enforced:** FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates  
**Four tests run:** pytest module 4, pytest all, ask.py integration, check.py  

The existing `claim_decision.py` already passes `today` from `get_app_now().date()` as the fourth argument to `decide_claim()`, so no changes are needed there.
