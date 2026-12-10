# Execution Plan - Module 3a: Employee Expense Claims Tool

## Goal
Add the `get_my_expense_claims` tool to the MCP server that returns an employee's own expense claims with strict data privacy enforcement.

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the `search_handbook` tool.

**Changes:**
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with `extra="forbid"` to reject any unexpected arguments
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes `ctx: Context` parameter only
  - Has a detailed docstring describing the tool for the AI model
  - Reads asker ID from `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises an error if asker is missing or empty
  - Reads `data/expense_claims.csv` on every call
  - Filters claims by exact employee_id match
  - Sorts by expense_date descending
  - Converts amounts to integers (whole numbers)
  - Returns JSON array
  - Logs the call to stderr using the existing logger

**Why this file:** This is the MCP server where all tools are defined. The existing `search_handbook` tool shows the pattern to follow.

## Files That Will Not Change

- `mcp_runtime.py` - Already passes asker_id in meta correctly
- `tests/test_module3a.py` - Locked test file
- `data/expense_claims.csv` - Given data file
- `data/employees.csv` - Given data file  
- All other application files (main.py, handler.py, etc.)
- `pyproject.toml` - Dependencies stay pinned at mcp 1.30.0

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - Verifies tool interface, filtering, sorting, error handling
2. **Manual tool check as E017:** `uv run tools_check.py --as E017` - Should show only EXP-0033
3. **Manual tool check as E012:** `uv run tools_check.py --as E012` - Should show EXP-0031 and EXP-0027 in that order
4. **Manual tool check as E999:** `uv run tools_check.py --as E999` - Should show empty array (unknown employee)
5. **System check:** `uv run check.py` - Ensures nothing broke

## What We Will Not Do

- No caching of CSV data (read fresh on every call per your requirement)
- No pagination or limits (small dataset, return all matching claims)
- No date validation (trust curated data file, keep implementation simple)
- No new dependencies (use Python standard library csv module)
- No authentication system (the tool reads from meta, doesn't implement auth)
- No changes to test files or other application code
- No extra test file unless needed after initial implementation

## Implementation Notes

**Simple approach:** Read CSV with Python's csv.DictReader, filter with a list comprehension, sort with sorted() and a lambda, convert amount field to int, return as JSON. Total implementation: approximately 25-35 lines including the Pydantic model and docstring.

**CSV validation:** If the CSV cannot be read or parsed (file missing, malformed, wrong columns), Python's csv module or the file open will raise an exception that propagates as a tool error.

**Employee ID matching:** Use `==` for exact string comparison. Case-sensitive as specified.
