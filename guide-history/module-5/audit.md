# Module 5 Audit Trail

## Start, 2026-12-11T05:05:31Z
**Student said:** "<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing code: `links.py` has four empty functions with docstrings; `approvals.py` manages the key and calls them; `approval_pages.py` shows the pages; `tests/test_module5.py` has the locked tests.
**Decision:** Module 5 begins. Next: Requirements stage.

## Requirements, 2026-12-11T05:20:09Z
**Student said:** "i have answered questions"
**Done:** Questions answered: validate form before signature, expiry at boundary is expired, enforce EXP-\d+ pattern, accept only approve/reject, let exceptions propagate, treat empty token as invalid.
**Decision:** Writing requirements.md now.

## Requirements approved, 2026-12-11T05:28:45Z
**Student said:** "Approve and continue"
**Done:** requirements.md written (FR1: cryptographic signature, FR2: token validation, FR3: first click wins; G1-G4: timing-safe comparison, race-safe UPDATE, no key exposure, immutable decisions).
**Decision:** Requirements approved. Next: Execution plan.

## Execution plan approved, 2026-12-11T05:30:39Z
**Student said:** "approved"
**Done:** execution-plan.md written (change only links.py, fill in four functions, add imports, run five tests, don't touch given files).
**Decision:** Execution plan approved. Next: Code generation plan.

## Code generation plan approved, 2026-12-11T05:32:18Z
**Student said:** "Approve and continue. Do not strip whitespace inside check_token(), as agreed earlier. Use re.fullmatch() for strict claim ID validation and handle malformed expiry values safely. Use parameterized SQL. Only modify links.py and keep locked tests unchanged."
**Done:** code-generation-plan.md written (11 steps: imports, sign, make_token, check_token in three parts, record_decision, five test runs).
**Decision:** Code generation plan approved with clarifications: no whitespace stripping in check_token, use re.fullmatch for claim ID, safe expiry parsing, parameterized SQL. Starting implementation.

## Code and test run complete, 2026-12-11T05:57:16Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 5: the manager decides\"."
**Done:** Implemented four functions in links.py (sign with HMAC-SHA256, make_token assembling four parts, check_token validating structure/signature/expiry with re.fullmatch and hmac.compare_digest, record_decision with guarded UPDATE). Tests: 9/9 Module 5 passed, 59/59 full suite passed. Terminal: EXP-0037 waiting with links, first approve recorded, second returns "already recorded". check.py: 9/9 passed.
**Decision:** All success criteria met. Preparing for finish.

