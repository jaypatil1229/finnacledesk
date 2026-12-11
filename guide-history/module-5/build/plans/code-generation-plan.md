# Code Generation Plan — Module 5

## Steps

- [x] **Step 1:** Add imports to `links.py`
  - Import `hmac` for HMAC-SHA256 computation
  - Import `hashlib` for SHA256 algorithm
  - Import `re` for claim ID pattern validation

- [x] **Step 2:** Implement `sign(payload, key)`
  - Encode payload as UTF-8 bytes
  - Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
  - Return hexdigest (64 lowercase hex characters)
  - Verify test: `test_the_signature_is_hmac_sha256_in_hex`

- [x] **Step 3:** Implement `make_token(claim_id, decision, expires_at, key)`
  - Build payload by joining claim_id, decision, and expires_at with dots
  - Call `sign(payload, key)` to get signature
  - Return `payload.signature` (four dot-separated parts)
  - Verify test: `test_a_good_link_works`

- [x] **Step 4:** Implement `check_token(token, key, now)` — structure validation
  - Check for empty token (return `("invalid", "", "")`)
  - Split by dots, verify exactly 4 parts
  - Parse: claim_id, decision, expiry_str, signature
  - Validate claim_id matches `^EXP-\d+$` using `re.fullmatch()`
  - Validate decision is "approve" or "reject"
  - Validate expiry_str is all digits
  - Validate signature is exactly 64 hexadecimal characters
  - Return `("invalid", "", "")` if any validation fails
  - Verify test: `test_a_badly_formed_token_is_refused`

- [x] **Step 5:** Implement `check_token(token, key, now)` — signature verification
  - Recompute expected signature by calling `sign()` on first three parts
  - Compare with `hmac.compare_digest()`, not `==`
  - Return `("invalid", "", "")` if signatures don't match
  - Verify tests: `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`

- [x] **Step 6:** Implement `check_token(token, key, now)` — expiry check
  - Convert expiry_str to integer
  - If `now >= expires_at`, return `("expired", claim_id, decision)`
  - Otherwise return `("ok", claim_id, decision)`
  - Verify test: `test_an_expired_link_is_refused`

- [x] **Step 7:** Implement `record_decision(conn, claim_id, new_status)`
  - Execute one UPDATE with WHERE clause: `claim_id = ? AND status = 'manager_review'`
  - Set `status = new_status` and `decided_by = 'manager'`
  - Get row count from cursor: 1 means first click, 0 means already decided
  - Return `True` if row count is 1, `False` otherwise
  - Do not commit (caller manages transaction)
  - Verify tests: `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`

- [x] **Step 8:** Run all Module 5 tests
  - Run `uv run pytest tests/test_module5.py`
  - Verify all 9 tests pass

- [x] **Step 9:** Run full test suite
  - Run `uv run pytest`
  - Verify all tests pass (earlier modules + Module 5)

- [x] **Step 10:** Integration test with terminal commands
  - Run `uv run approvals.py list` (file RC-10 as E013 first if needed)
  - Verify waiting claim appears with Approve and Reject links
  - Copy the Approve link
  - Run `uv run approvals.py decide "<approve link>"`
  - Verify prints "Decision recorded: approved"
  - Run same command again
  - Verify prints "Decision already recorded"

- [x] **Step 11:** Run project checks
  - Run `uv run check.py`
  - Verify all checks pass

