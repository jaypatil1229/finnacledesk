# Code Generation Plan - Module 3a

## Implementation Steps

### Step 1: Create the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Inherit from `BaseModel`
- [x] Set `model_config = {"extra": "forbid"}` to reject unexpected arguments
- [x] Add docstring: "Empty input model - this tool takes no parameters"
- [x] No fields defined in the class body

**Why:** The empty model with `extra="forbid"` ensures the tool accepts no inputs, so the AI model cannot request another employee's data. This is a type-level guardrail.

---

### Step 2: Define the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model that includes:
  - Purpose: retrieve expense claims for the requesting employee
  - Input: explicitly state "Takes no input parameters"
  - Output: JSON array of claim objects
  - Each field description with format:
    - claim_id (string, e.g. EXP-0033)
    - employee_id (string, e.g. E017)
    - expense_date (string, YYYY-MM-DD format)
    - vendor (string)
    - category (string)
    - amount (integer, rupees)
    - status (string)
    - decided_by (string, may be empty)
    - submitted_on (string, YYYY-MM-DD format)
  - Sorted: newest expense_date first

**Why:** The docstring is the AI model's guide to using this tool. Clear field descriptions and format specifications help the model interpret the results correctly.

---

### Step 3: Extract and validate the asker
- [x] Get asker_id: `asker = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if asker is None or empty string
- [x] If invalid, raise `ValueError("No asker_id found in request meta")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker)`

**Why:** This enforces that every call has an authenticated requestor. The ValueError will be caught by the MCP framework and returned as a tool error. Logging helps with debugging and audit trails.

---

### Step 4: Read and parse the CSV file
- [x] Import `csv` and `Path` at top of file if not already imported
- [x] Define CSV path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open file: `with open(csv_path, "r", encoding="utf-8") as f:`
- [x] Create reader: `reader = csv.DictReader(f)`
- [x] Read all rows: `all_claims = list(reader)`

**Why:** Reading fresh on every call ensures we always have current data. Using `Path` for cross-platform compatibility. DictReader gives us row dictionaries with column names as keys. Any file or CSV parsing error will raise an exception naturally.

---

### Step 5: Filter claims for the requesting employee
- [x] Filter with list comprehension: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker]`

**Why:** Exact string comparison ensures only the requesting employee's claims are returned. This is the core privacy enforcement.

---

### Step 6: Sort claims by expense date descending
- [x] Sort: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** `reverse=True` gives us newest first. Sorting by expense_date string works because YYYY-MM-DD format sorts lexicographically in date order.

---

### Step 7: Convert amount field to integers
- [x] Loop through claims: `for claim in my_claims:`
- [x] Convert amount: `claim["amount"] = int(claim["amount"])`

**Why:** The CSV has numeric amounts but they're read as strings. Converting to int gives whole numbers as requested, and any non-numeric value will raise ValueError naturally.

---

### Step 8: Return JSON result
- [x] Return: `return json.dumps(my_claims, ensure_ascii=False)`

**Why:** Matching the pattern from search_handbook. `ensure_ascii=False` allows proper rendering of non-ASCII characters in vendor names if present.

---

### Step 9: Instantiate Pydantic model for input validation
- [x] Call `GetMyExpenseClaimsInput()` at the start of the function

**Why:** Actually using the Pydantic model ensures it validates the (empty) input. With `extra="forbid"`, any unexpected arguments passed to the tool will raise a validation error.

---

## Verification After Implementation

After writing the code, I will:
1. Run `uv run pytest tests/test_module3a.py` and quote the full output
2. Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
3. Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 appear in that order
4. Run `uv run tools_check.py --as E999` and verify empty array
5. Run `uv run check.py` and quote all pass/fail lines

Each checkbox will be ticked in the same response where I complete that step.

---

## Test Results

### 1. Unit Tests
```
uv run pytest tests/test_module3a.py
.......                                                                  [100%]
7 passed in 20.65s
```
✅ All 7 tests passed

### 2. Manual Check - E017
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    ...
  }
]
```
✅ Shows only EXP-0033, no other employee's claims

### 3. Manual Check - E012
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    ...
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    ...
  }
]
```
✅ Shows EXP-0031 (expense_date 2026-12-02) before EXP-0027 (expense_date 2026-11-20), confirming newest first

### 4. Manual Check - E999
```
Claims for E999: 0
[]
```
✅ Returns empty array for unknown employee

### 5. System Check
```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
Results: 8/8 checks passed
```
✅ All system checks pass
