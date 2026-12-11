# Execution Plan — Module 5

## Files to change

1. **links.py** — Fill in four functions:
   - `sign()`: compute HMAC-SHA256 signature
   - `make_token()`: assemble token with signature
   - `check_token()`: validate structure, signature, and expiry
   - `record_decision()`: guarded UPDATE for first-click-wins

   Add imports: `hmac`, `hashlib`, `re`

## Tests to run

1. `uv run pytest tests/test_module5.py` — 9 locked tests for the four functions
2. `uv run pytest` — all tests including earlier modules
3. `uv run approvals.py list` — verify a waiting claim with links appears (RC-10 as E013)
4. `uv run approvals.py decide "<approve link>"` — verify decision recorded, then "already recorded" on second run
5. `uv run check.py` — all project checks

## What we will not do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or printing of the secret key
- Read status and then write in separate statements (use one guarded UPDATE)
- Create new web routes or database tables (the infrastructure exists)
- Handle token refresh or link re-issuance (out of scope; expired links stay expired)

