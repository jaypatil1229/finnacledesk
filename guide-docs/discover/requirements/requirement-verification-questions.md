# Requirements Verification Questions - Module 3a

## Question 1: Empty result handling
When an employee has no expense claims in the system (like E999 or a new employee), what should the tool return?

**Options:**
A. An empty JSON array `[]`  
B. An error message saying "No claims found"  
C. `null`  
D. Other (please describe)

**Recommendation:** A - Return an empty array `[]`, matching standard REST API patterns and what the test expects.

**Why:** The test `test_an_unknown_employee_gets_no_claims()` expects an empty list, and an empty array is easier for the AI model to handle than distinguishing error conditions from no-data conditions.

**[Answer]:** A. Return an empty JSON array [] when the employee has no claims or does not exist in the CSV. Return every column of the CSV for matching claims, with no pagination.

---

## Question 2: Error message specificity
When a request arrives with no asker_id in the meta, what level of detail should the error message contain?

**Options:**
A. Generic "Authentication required"  
B. Specific "No asker_id found in request meta"  
C. Technical details including the tool name and what field is missing  
D. Other (please describe)

**Recommendation:** B - Say "No asker_id found in request meta" or similar.

**Why:** The test checks that "asker" appears in the error message (lowercase), and being specific helps during development. This is an internal tool, not a public API, so technical clarity is valuable.

**[Answer]:** B. Raise an error saying "No asker_id found in request meta" when the asker is missing or empty.

---

## Question 3: Date format in CSV vs output
The CSV has dates like "2026-12-07". Should the tool validate that all dates parse correctly, or trust the data file?

**Options:**
A. Trust the CSV data as-is and pass through the date strings  
B. Parse each date to validate format, raise an error if invalid  
C. Parse dates and reformat them (even though the format is already YYYY-MM-DD)  
D. Other (please describe)

**Recommendation:** A - Trust the data file and pass through as-is.

**Why:** This is a learning module with curated synthetic data. Adding date validation adds complexity without educational value here. If a date is malformed, the test will catch it.

**[Answer]:** A. Trust the given CSV and preserve dates in YYYY-MM-DD format. Sort claims by expense_date in descending order, not submitted_on. Return amounts as whole numbers without the rupee symbol. Keep empty decided_by fields as empty values. The tool description should explain every returned field, its format and that the tool takes no inputs.

---

## Question 4: Logging detail
What should be logged when the tool is called successfully?

**Options:**
A. Just the asker_id: "get_my_expense_claims called by E017"  
B. Asker and count of claims returned: "get_my_expense_claims called by E017, returned 1 claim(s)"  
C. Asker, count, and claim IDs: "get_my_expense_claims called by E017, returned [EXP-0033]"  
D. Other (please describe)

**Recommendation:** A - Log only the asker_id, matching the existing `search_handbook` pattern.

**Why:** Consistency with the existing tool, and claim counts/IDs can be seen in the response itself. Too much logging clutters the stderr output during development.

**[Answer]:** A. Log only the asker ID using the existing logger. All logs should go to standard error. Avoid using print() and logging private claim details.
---

## Assumptions

1. **CSV file location:** The expense claims are in `data/expense_claims.csv` relative to the project root, and the file exists and is readable.

2. **CSV format:** The CSV has a header row with these exact column names: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **Sorting key:** "Newest first" means sorted by `submitted_on` date descending (most recent submission first), not by `expense_date`.

4. **Amount field:** The `amount` field in the CSV is numeric (integer or float) and represents rupees. We'll return it as a number in JSON, not formatted as a string with currency symbols.

5. **Missing decided_by:** Some claims (like pending ones) have an empty `decided_by` field. We'll include that field in the output even when it's an empty string.

6. **No pagination:** The tool returns all claims for the employee, with no limit or pagination. The test data is small enough that this is reasonable.

7. **Case sensitivity:** Employee IDs like "E017" are case-sensitive and must match exactly.

8. **MCP server restart:** The student will need to restart any running MCP server or desk application after the code changes, but we don't need to build tooling for that.
