# Requirements - Module 3a: Employee Expense Claims Tool

## Goal
Add a tool to the MCP server that lets an employee retrieve their own expense claims. The tool enforces data privacy: employees can only see their own claims, never someone else's, by reading the asker from system metadata that the AI model cannot manipulate.

## Functional Requirements

### FR1: Tool declaration and interface
The tool is named `get_my_expense_claims` and takes **no input parameters**. This prevents the AI model from requesting another employee's data. The tool uses a Pydantic model with no fields to enforce this constraint at the type level.

**Test:** `test_the_tool_takes_no_inputs()` verifies the tool's input schema has no properties.

### FR2: Identity from system metadata
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr()`, because meta is an object, not a dictionary. If the asker ID is missing or empty, the tool raises an error with the message "No asker_id found in request meta".

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without meta and checks that it fails with an error mentioning "asker".

### FR3: Return matching claims
The tool reads `data/expense_claims.csv`, filters to rows where `employee_id` matches the asker, and returns them as a JSON array of objects. Each object contains all CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims()` and `test_claims_come_newest_first()` verify filtering by employee and that all claims belong to the asker.

### FR4: Sorting and format
Claims are sorted by `expense_date` in descending order (newest expense first). Dates remain in YYYY-MM-DD format. Amounts are returned as numbers (integers or floats), representing rupees without currency symbols. Empty fields like `decided_by` for pending claims are included as empty strings.

**Test:** `test_claims_come_newest_first()` checks that E012's two claims appear in the order EXP-0031 (expense_date 2026-12-02) before EXP-0027 (expense_date 2026-11-20). `test_each_claim_has_the_described_fields()` verifies date format and all required fields.

### FR5: Empty result for unknown employees
If the employee ID does not appear in the CSV, or the employee has no claims, the tool returns an empty array `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims()` calls the tool with employee ID "E999" and expects an empty list.

### FR6: Tool description for AI model
The tool's docstring describes what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input. This helps the AI model understand when to use the tool and how to interpret its response.

**Test:** Verified manually by reading the tool's docstring and by observing successful test execution.

## Guardrails

### G1: No cross-employee data leakage
The tool **never** accepts an employee ID as input. The asker is read exclusively from server-side metadata that the AI model cannot control. This architectural constraint prevents prompt injection attacks where a user might ask "Show me claims for E999" — the model can call the tool, but the tool will only return the authenticated user's own claims.

**Enforcement:** Empty Pydantic input model, asker from `ctx.request_context.meta` only.  
**Test:** `test_the_tool_takes_no_inputs()` and `test_an_employee_sees_only_their_own_claims()` together verify that the tool has no way to request another employee's data and that it filters correctly.

### G2: Authentication required
Every call must have an asker ID. If `ctx.request_context.meta.asker_id` is missing, the tool raises an error immediately, before reading any data.

**Enforcement:** Check asker at the start of the tool function.  
**Test:** `test_a_call_with_no_asker_is_refused()`.

### G3: Logging privacy
Logs go to standard error (using the existing logger), not standard output, because stdout is the MCP protocol channel. The log message records only the asker ID, not claim details like amounts or vendors.

**Enforcement:** Use `logger.info()` with asker ID only, following the `search_handbook` pattern.  
**Test:** Manual review of log output during test runs.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` runs all locked tests, covering tool existence, input schema, filtering, sorting, field presence, error handling, and empty results.

2. **Command-line check:** `uv run tools_check.py --as E017` and `--as E012` call the tool through the MCP server as the desk will, verifying that each employee sees only their own claims with correct claim IDs.

3. **System check:** `uv run check.py` confirms the broader system (chat endpoint, Gemini API, handbook index) still works after adding this tool.

Each test maps to one or more functional requirements above. All tests must pass with real output quoted in the stop message.
