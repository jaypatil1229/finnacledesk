# Module 4: Requirement Verification Questions

These questions clarify design choices that affect what I'll build in `decide_claim()`.

---

## Question 1: Exact day count for the deadline

The rule says "at most max_age_days old", with the test showing 30 days passes and 31 fails. Should the age be measured as:

**A) Calendar days between expense_date and today, inclusive** (the test claim from 2026-11-09 checked on 2026-12-09 is exactly 30 days old)

**B) Exclusive difference** ((today - expense_date).days <= 30)

**C) Other (please describe)**

**Recommended:** A — the test expects 30 to pass and 31 to fail, which matches inclusive counting.

[Answer]: B. Calculate age using (today - expense_date).days, where today comes from APP_NOW through the given claim_decision.py. Use max_age_days from the rules. Exactly 30 days passes, while 31 days or more is refused under FIN-003.

---

## Question 2: Vendor normalization details

For duplicate detection, vendors match "ignoring capitals and extra spaces". Should normalization:

**A) Strip leading/trailing spaces, collapse internal runs of spaces to one, and lowercase** (e.g., "  Cafe  Aroma " becomes "cafe aroma")

**B) Remove all spaces and lowercase** ("cafe aroma" becomes "cafearoma")

**C) Strip and lowercase only, keeping internal spaces as-is** ("  Cafe  Aroma" becomes "cafe  aroma")

**D) Other (please describe)**

**Recommended:** A — this handles the test case ("Cafe  Aroma " vs "CAFE AROMA") and is a common normalization pattern.

[Answer]: A. Ignore capitalization and remove extra spaces from vendor names. Build a set of normalized (vendor, date) pairs once from earlier_claims for duplicate checking.

---

## Question 3: Order of refusal when multiple rules fail

If a claim is both a duplicate and past the deadline, the test expects `decided_by` to be "FIN-008" (duplicate wins). Should refusal priority be:

**A) FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (meal limit)** — check in that order, return the first refusal

**B) Check all three, return the most severe** 

**C) Other (please describe)**

**Recommended:** A — the test "a duplicate wins over the deadline" confirms FIN-008 has priority. I'll check duplicates first, then deadline, then limit.

[Answer]: B. Yes, record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008.

---

## Question 4: When a grade has no limit

If the employee's grade is not in `rules["meal_limit"]` (empty grade string, or a grade like "4"), should the check:

**A) Fail the FIN-001 check with passed=False** and go to manager_review

**B) Skip the FIN-001 check entirely** (no check entry for FIN-001)

**C) Other (please describe)**

**Recommended:** A — the requirement says "no limit known goes to manager review", and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects `decision="manager_review"`. Including a failed check makes the reason visible.

[Answer]: A. Mark FIN-001 as failed and send the claim to manager_review if the grade has no known limit. An amount exactly at the limit passes, while even ₹1 over goes to manager review.

---

## Question 5: Date format in earlier_claims

The `earlier_claims` list has `expense_date` for each claim. Should I assume:

**A) expense_date is always a string in YYYY-MM-DD format** (convert to date with `date.fromisoformat()`)

**B) expense_date might already be a date object** (handle both)

**C) Other (please describe)**

**Recommended:** A — the new claim's `expense_date` arrives as a string, and `claims_store` likely stores dates as ISO strings. I'll parse with `fromisoformat()`.

[Answer]: A. Use the given YYYY-MM-DD strings and convert them to datetime.date before comparison. Follow the existing input contract.

---

## Question 6: Structure of the checks list

Each check is `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. For the "checked" field, should I:

**A) Write a human-readable sentence** (e.g., "₹1,200.00 against the limit of ₹2,500.00 for grade 3")

**B) Write a terse phrase** (e.g., "1200 <= 2500")

**C) Other (please describe)**

**Recommended:** A — the test `test_each_check_says_what_was_compared` looks for `check["checked"]` to be truthy and informative. Human-readable text helps the student see what was compared and is consistent with how `claim_decision.py` writes its AUTO-001 checks.

[Answer]: A. Use simple, human-readable descriptions with amounts as whole rupees and commas, such as "₹1,200 against the grade 3 limit of ₹2,500". If all three checks pass, set decided_by to AUTO-001.

---

## Assumptions

1. **The claim dict has the exact shape described in the docstring:** employee_id, grade (string), vendor, expense_date (YYYY-MM-DD string), amount (number).

2. **The rules dict has the exact shape from claim_decision.py:** `{"meal_limit": {"1": 1500.0, ...}, "max_age_days": 30}`.

3. **earlier_claims is a list of dicts,** each with at least `vendor` and `expense_date`.

4. **today is a datetime.date object,** not a string.

5. **decide_claim is called only after the employee has confirmed the receipt,** so amount, vendor, and date are what they said they want to file.

6. **I'll return exactly three checks** (FIN-001, FIN-003, FIN-008), one per rule, in that order, even if a rule fails. This matches the test expectation that `result["checks"]` has three items.

---

Please fill in [Answer]: for each question (A, B, C, D, or describe another option). I'll wait for your answers before writing the requirements document.
