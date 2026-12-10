# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py`: a pure Python function that evaluates one confirmed expense claim against three financial policy rules (meal limit, deadline, duplicates) and returns a decision (approved, refused, or manager review) with detailed checks.

This function makes the trust decision in code, not in an AI model, because a model can be fooled by adversarial text on a receipt. Code that evaluates facts is reliable; a model that reads those facts is useful but not trusted with approval.

---

## Functional Requirements

### FR1: Check FIN-001 (Meal limit by grade)

The claim amount must be at or under the meal limit for the employee's grade. The limits come from `rules["meal_limit"]`, a dict mapping grade strings ("1", "2", "3") to rupee amounts (1500.0, 2000.0, 2500.0).

- If the grade has a known limit and amount ≤ limit: **FIN-001 passes**
- If the grade has a known limit and amount > limit: **FIN-001 fails**, decision is `"manager_review"`
- If the grade has no known limit (grade not in the dict, or empty string): **FIN-001 fails**, decision is `"manager_review"`

**Test:** Compare the amount as a number against the grade's limit. The test passes if `amount <= limit`. Record what was compared in human-readable text: "₹1,200 against the grade 3 limit of ₹2,500".

---

### FR2: Check FIN-003 (30-day deadline)

The expense date must be at most `rules["max_age_days"]` old (30 calendar days). Age is `(today - expense_date).days`, where both are `datetime.date` objects and `expense_date` is parsed from the YYYY-MM-DD string in the claim.

- If age ≤ 30 days: **FIN-003 passes**
- If age > 30 days: **FIN-003 fails**, decision is `"refused"`, decided_by is `"FIN-003"`

**Test:** Parse `claim["expense_date"]` with `date.fromisoformat()`, compute `(today - expense_date).days`, and compare to `rules["max_age_days"]`. Record what was compared: "expense from 2026-12-07 is 2 days old, within the 30-day limit".

---

### FR3: Check FIN-008 (No duplicates)

The claim is a duplicate if any claim in `earlier_claims` has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: normalize by stripping leading/trailing spaces, collapsing internal runs of spaces to one space, and lowercasing.

Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims` at the start of the function. Each duplicate check is then one set lookup.

- If the (normalized vendor, date) pair is **not** in the set: **FIN-008 passes**
- If the pair **is** in the set: **FIN-008 fails**, decision is `"refused"`, decided_by is `"FIN-008"`

**Test:** Normalize the claim's vendor, parse its date, check if the pair is in the set. Record what was compared: "no earlier claim for Cafe Aroma on 2026-12-07" or "duplicate of an earlier claim for Cafe Aroma on 2026-12-07".

---

### FR4: Decide the claim

After running all three checks, decide:

1. **If FIN-008 fails** (duplicate): return `"refused"`, decided_by `"FIN-008"`
2. **Else if FIN-003 fails** (deadline): return `"refused"`, decided_by `"FIN-003"`
3. **Else if FIN-001 fails** (over limit or no limit): return `"manager_review"`, decided_by `""`
4. **Else all three pass**: return `"approved"`, decided_by `"AUTO-001"`

This priority means a duplicate is refused even if it's also late or over the limit. A late claim is refused even if it's over the limit. Only claims that pass all three rules are approved.

**Test:** The locked tests in `tests/test_module4.py` verify every combination: approved when all pass, refused by FIN-008 or FIN-003, manager_review when over the limit or grade has no limit.

---

### FR5: Return decision and checks

Return a dict with three keys:

```python
{
    "decision": "approved" | "refused" | "manager_review",
    "decided_by": "AUTO-001" | "FIN-003" | "FIN-008" | "",
    "checks": [
        {"rule_id": "FIN-001", "name": "Meal limit", "checked": "...", "passed": True/False},
        {"rule_id": "FIN-003", "name": "Claim age", "checked": "...", "passed": True/False},
        {"rule_id": "FIN-008", "name": "Duplicate check", "checked": "...", "passed": True/False}
    ]
}
```

The checks list always has exactly three entries, one per rule, in that order, even when a rule fails.

**Test:** The test `test_each_check_says_what_was_compared` verifies that every check has a truthy `"checked"` field and a boolean `"passed"` field.

---

## Guardrails

**G1: No side effects in decide_claim**

The function is pure: it reads only its arguments and returns only its result. No AI call, no file read, no database query, no clock. This makes it easy to test, fast to run, and impossible to fool with adversarial input.

**How enforced:** The function signature takes every input as an argument (`claim`, `rules`, `earlier_claims`, `today`). The calling code in `claim_decision.py` gathers those inputs. If `decide_claim` needs something new, we change its signature and its tests, not its body.

**G2: Anything unclear goes to a person, never to automatic approval**

If a claim is over the limit, or the grade has no limit, or a rule fails in an unexpected way, the decision is `"manager_review"` or `"refused"`, never `"approved"`. Only claims that clearly pass all three rules are approved automatically.

**How enforced:** The decision logic (FR4) has four branches: duplicate refused, late refused, limit problem → manager, all pass → approved. There is no "default to approved" path.

**G3: Duplicate detection is efficient**

Building a set of (vendor, date) pairs once from `earlier_claims` means each duplicate check is O(1), so `decide_claim` is O(n) in the number of earlier claims, not O(n²). An employee with 100 earlier claims is checked as fast as one with 10.

**How enforced:** The function builds the set once before the checks, then does one `in` lookup per check. No nested loop over `earlier_claims` inside the check.

---

## Testing

Each requirement is tested by the locked tests in `tests/test_module4.py`:

- **FR1 (meal limit)**: `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- **FR2 (deadline)**: `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- **FR3 (duplicates)**: `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`
- **FR4 (decision priority)**: `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`
- **FR5 (return shape)**: `test_each_check_says_what_was_compared`

Additional integration tests:

- **All module 4 tests pass**: `uv run pytest tests/test_module4.py`
- **All earlier tests still pass**: `uv run pytest`
- **End-to-end with ask.py**: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, produces "Approved automatically (AUTO-001)"
- **System checks pass**: `uv run check.py`

---

**Word count:** ~985 words
