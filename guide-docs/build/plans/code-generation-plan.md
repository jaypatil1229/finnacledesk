# Module 4: Code Generation Plan

## File: `claim_rules.py`

### Step 1: Add the vendor normalization helper function
- [x] Write `_normalize_vendor(vendor: str) -> str`
- [x] Strip leading and trailing spaces with `.strip()`
- [x] Collapse internal runs of spaces to single space with `" ".join(vendor.split())`
- [x] Lowercase the result with `.lower()`
- [x] Return the normalized vendor string

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set for `earlier_pairs`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim, normalize its vendor with `_normalize_vendor()`
- [x] Parse its `expense_date` string to `datetime.date` with `date.fromisoformat()`
- [x] Add the tuple `(normalized_vendor, date)` to the set
- [x] Handle any claims with missing or malformed dates gracefully (skip them)

### Step 3: Parse the new claim's data
- [x] Normalize the claim's vendor: `normalized_vendor = _normalize_vendor(claim["vendor"])`
- [x] Parse the claim's expense date: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Extract amount, grade from the claim dict

### Step 4: Check FIN-001 (Meal limit)
- [x] Get the meal limit for the claim's grade from `rules["meal_limit"].get(claim["grade"])`
- [x] If the grade has a known limit and `claim["amount"] <= limit`: set `fin001_passed = True`, build check text with amount and limit
- [x] If the grade has a known limit and `claim["amount"] > limit`: set `fin001_passed = False`, build check text showing amount exceeds limit
- [x] If the grade has no known limit: set `fin001_passed = False`, build check text saying no limit known for this grade
- [x] Create the FIN-001 check dict: `{"rule_id": "FIN-001", "name": "Meal limit", "checked": "...", "passed": fin001_passed}`

### Step 5: Check FIN-003 (Deadline)
- [x] Calculate claim age in days: `age_days = (today - expense_date).days`
- [x] Get max age from rules: `max_age = rules["max_age_days"]`
- [x] If `age_days <= max_age`: set `fin003_passed = True`, build check text saying claim is N days old, within the limit
- [x] If `age_days > max_age`: set `fin003_passed = False`, build check text saying claim is N days old, exceeds the M-day limit
- [x] Create the FIN-003 check dict: `{"rule_id": "FIN-003", "name": "Claim age", "checked": "...", "passed": fin003_passed}`

### Step 6: Check FIN-008 (Duplicate)
- [x] Build the pair: `claim_pair = (normalized_vendor, expense_date)`
- [x] Check if the pair is in the earlier_pairs set: `is_duplicate = claim_pair in earlier_pairs`
- [x] If not a duplicate: set `fin008_passed = True`, build check text saying no earlier claim for this vendor and date
- [x] If a duplicate: set `fin008_passed = False`, build check text saying duplicate of an earlier claim for this vendor and date
- [x] Create the FIN-008 check dict: `{"rule_id": "FIN-008", "name": "Duplicate check", "checked": "...", "passed": fin008_passed}`

### Step 7: Decide the claim based on check results
- [x] Create the checks list: `checks = [fin001_check, fin003_check, fin008_check]`
- [x] If `not fin008_passed` (duplicate): set `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if `not fin003_passed` (late): set `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if `not fin001_passed` (over limit or no limit): set `decision = "manager_review"`, `decided_by = ""`
- [x] Else all three passed: set `decision = "approved"`, `decided_by = "AUTO-001"`

### Step 8: Return the result
- [x] Return the dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] Remove the `raise NotImplementedError` line

---

## Implementation Notes

- **Rupee formatting:** Use `f"₹{amount:,.0f}"` for whole rupees (e.g., "₹2,500") and `f"₹{amount:,.2f}"` for decimal amounts
- **Date text:** Format dates as YYYY-MM-DD with `str(expense_date)` or `expense_date.isoformat()`
- **Error handling:** If an earlier claim has a malformed date, skip it rather than crashing (the new claim's date is validated by the receipt flow)
- **Import:** Add `from datetime import date` at the top if not already present

---

## Testing After Implementation

1. `uv run pytest tests/test_module4.py` — all 11 tests pass
2. `uv run pytest` — all earlier tests still pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)"
4. `uv run check.py` — all checks pass
