# Requirements — Module 5: Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that enable the manager to approve or reject expense claims through secure, time-limited links. Each link carries a cryptographic signature proving it came from the desk, and only the first decision on each claim is recorded.

## Functional Requirements

### FR1: Cryptographic signature (sign and make_token)
`sign(payload, key)` computes HMAC-SHA256 of the payload string (UTF-8 encoded) using the secret key, returning 64 lowercase hexadecimal characters.

`make_token(claim_id, decision, expires_at, key)` assembles the token as `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature format, determinism (same input produces same output), and key dependence (different keys produce different signatures).

### FR2: Token validation (check_token)
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is "invalid", "expired", or "ok".

**Invalid** if the token:
- Is empty or has wrong structure (not exactly 4 dot-separated parts)
- Has a claim_id that doesn't match pattern `EXP-\d+`
- Has a decision other than "approve" or "reject"
- Has an expiry that isn't all digits
- Has a signature that isn't 64 hexadecimal characters
- Has a signature that doesn't match (compare with `hmac.compare_digest`, never `==`)

**Expired** if the token is well-formed and correctly signed, but `now >= expires_at`.

**Ok** if the token is well-formed, correctly signed, and `now < expires_at`.

For "invalid", return empty strings for claim_id and decision. For "expired" and "ok", return the parsed claim_id and decision.

**Test:** `test_a_good_link_works` verifies a valid token returns "ok". `test_a_changed_letter_is_refused` and `test_a_link_signed_with_another_key_is_refused` verify signature protection. `test_a_badly_formed_token_is_refused` checks structure validation. `test_an_expired_link_is_refused` confirms expiry boundary (at or after expiry timestamp means expired).

### FR3: First click wins (record_decision)
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still waiting. Returns `True` if this was the first click, `False` if someone already decided.

Uses one guarded UPDATE:
```sql
UPDATE claims SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

The row count tells us: 1 means first click (return `True`), 0 means already decided (return `False`).

Does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision` verifies the first call returns `True` and updates the database. `test_a_second_click_changes_nothing` verifies the second call returns `False` and leaves the first decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` verifies claims with other statuses are never touched.

## Guardrails

### G1: Signature comparison must be timing-safe
Use `hmac.compare_digest()` to compare signatures, never `==`. This prevents timing attacks where measuring how long the comparison takes reveals how many characters matched.

**Enforcement:** Code review (the workflow requires this in the code generation plan checklist).

### G2: Race-safe decision recording
Two clicks at the same moment must not both succeed. Never read status and then write in separate statements; use one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. The database's atomicity ensures only one click wins.

**Enforcement:** Code structure (one UPDATE with guarded WHERE) and test `test_a_second_click_changes_nothing` (simulates two rapid clicks on the same claim).

### G3: No key exposure
The secret key is never printed, logged, committed to git, or included in error messages. `data/approval.key` is already in `.gitignore`.

**Enforcement:** Code review (never pass the key to `print()` or `logging` calls) and the finish checklist (key check on staged files must find nothing).

### G4: Immutable decisions
Once recorded, a decision can never be changed, even by another valid link. Claims with status other than "manager_review" are ignored by `record_decision()`.

**Enforcement:** The guarded UPDATE's WHERE clause, and test `test_a_claim_that_is_not_waiting_is_never_changed`.

## Changes

- `links.py`: Fill in four functions (`sign`, `make_token`, `check_token`, `record_decision`). No other files change.
- Imports needed: `hmac`, `hashlib`, `re` (for claim ID pattern matching).

