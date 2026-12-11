# Requirements Verification Questions — Module 5

## 1. Token format validation depth
When `check_token()` encounters a malformed token (wrong number of parts, non-hex signature, non-digits in expiry, wrong decision word), should it:

A) Return `("invalid", "", "")` immediately without checking the signature  
B) Attempt to verify the signature even if the form is wrong  
C) Parse what it can and return partial claim_id/decision even on "invalid"  
D) Other (please describe)

**Recommended: A** — The docstring says "wrong form" is invalid. We should validate structure before attempting cryptographic operations.

[Answer]: A. Return ("invalid", "", "") for malformed tokens

---

## 2. Exact expiry boundary
When `now` equals `expires_at` exactly (same second), is the token:

A) Still valid ("ok")  
B) Expired  
C) Other (please describe)

**Recommended: B** — The docstring says "now is at or after the expiry" means expired. The test `test_an_expired_link_is_refused` confirms `check_token(make_token(..., NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: B. At or after the expiry timestamp, return ("expired", claim_id, decision).

---

## 3. Claim ID pattern enforcement
Should `check_token()` enforce that claim_id matches the pattern `EXP-\d+`, or accept any string in that position?

A) Enforce the pattern — reject tokens with claim IDs like "nonsense" or "EXP-"  
B) Accept any string in the claim_id position  
C) Other (please describe)

**Recommended: A** — The docstring says "claim IDs look like EXP-0035". The test suite uses proper claim IDs, and accepting invalid ones could cause confusion later.

[Answer]: A. Enforce the complete "EXP-" followed by digits pattern.

---

## 4. Decision word validation
Should `check_token()` accept only "approve" and "reject", or accept any string in the decision position?

A) Accept only "approve" and "reject"  
B) Accept any string  
C) Other (please describe)

**Recommended: A** — The docstring says "the decision is approve or reject". The tests only use these two words, and `approvals.py` expects them in `DECISIONS = {"approve": "approved", "reject": "rejected"}`.

[Answer]: A. Accept only approve and reject.

---

## 5. record_decision return value on database error
If the guarded UPDATE fails (not because status isn't "manager_review", but because of a database error like constraint violation), should `record_decision()`:

A) Let the exception propagate (the caller handles it)  
B) Return False  
C) Return True  
D) Other (please describe)

**Recommended: A** — The docstring doesn't mention error handling, and `approvals.py` wraps the call in a try/except that rolls back on `BaseException`. Letting exceptions through is the Python convention.

[Answer]: A. Let database exceptions propagate.

---

## 6. Whitespace handling in tokens
Should `check_token()` strip leading/trailing whitespace from the token before processing, or treat it as invalid?

A) Treat any whitespace as invalid  
B) Strip whitespace first (the caller `approvals.py` already does `token.strip()`)  
C) Other (please describe)

**Recommended: B** — Even though `approvals.check_token()` calls `(token or "").strip()` before passing it to `links.check_token()`, it's safer to handle it in our function too. The test suite doesn't test this case, so either approach works, but being defensive is better.

[Answer]: A. Validate the exact token format. An empty token must return ("invalid", "", "").

---

## Assumptions

1. The secret key is always exactly 32 bytes (the tests use `KEY = b"k" * 32`, and `approvals._load_key()` creates 32 random bytes).

2. `expires_at` is a Unix timestamp in seconds (integer), not milliseconds.

3. The token signature is always lowercase hexadecimal (the test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))`).

4. `record_decision()` updates only the `status` and `decided_by` columns, leaving other claim fields unchanged.

5. The database connection passed to `record_decision()` has foreign keys enabled and uses the `claims` table schema from earlier modules.

6. Claims with status other than "manager_review" (like "approved", "rejected", "refused") must never be changed by `record_decision()`, even if called with their claim_id.

