"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: strip, collapse spaces, lowercase."""
    return " ".join(vendor.split()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build duplicate detection set from earlier claims
    earlier_pairs = set()
    for earlier in earlier_claims:
        try:
            earlier_vendor_norm = _normalize_vendor(earlier["vendor"])
            earlier_date = date.fromisoformat(earlier["expense_date"])
            earlier_pairs.add((earlier_vendor_norm, earlier_date))
        except (KeyError, ValueError):
            # Skip malformed earlier claims
            continue
    
    # Parse the new claim's data
    normalized_vendor = _normalize_vendor(claim["vendor"])
    expense_date = date.fromisoformat(claim["expense_date"])
    amount = float(claim["amount"])
    grade = claim["grade"]
    
    # Check FIN-001: Meal limit
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    
    if limit is not None and amount <= limit:
        fin001_passed = True
        fin001_checked = f"₹{amount:,.0f} against the grade {grade} limit of ₹{limit:,.0f}"
    elif limit is not None and amount > limit:
        fin001_passed = False
        fin001_checked = f"₹{amount:,.0f} exceeds the grade {grade} limit of ₹{limit:,.0f}"
    else:
        fin001_passed = False
        fin001_checked = f"no meal limit known for grade '{grade}'"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Check FIN-003: Deadline (30 days)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    
    if age_days <= max_age:
        fin003_passed = True
        fin003_checked = f"expense from {expense_date} is {age_days} days old, within the {max_age}-day limit"
    else:
        fin003_passed = False
        fin003_checked = f"expense from {expense_date} is {age_days} days old, exceeds the {max_age}-day limit"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Claim age",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Check FIN-008: Duplicate
    claim_pair = (normalized_vendor, expense_date)
    is_duplicate = claim_pair in earlier_pairs
    
    if not is_duplicate:
        fin008_passed = True
        fin008_checked = f"no earlier claim for {claim['vendor']} on {expense_date}"
    else:
        fin008_passed = False
        fin008_checked = f"duplicate of an earlier claim for {claim['vendor']} on {expense_date}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Build checks list
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Decide based on check results (priority: duplicate > deadline > limit)
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
