# G.U.I.D.E. Audit Trail - Module 3a

## Start, 2026-12-10T05:26:18Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code (MCP server, test file, data files, mcp_runtime) and created guide-docs structure
**Decision:** Starting Module 3a - moving to Requirements stage

## Requirements, 2026-12-10T05:45:26Z
**Student said:** "Done answered all"
**Done:** Wrote requirements.md with 6 functional requirements and 3 guardrails
**Decision:** Waiting for approval to proceed to Execution plan

## Requirements Approved, 2026-12-10T05:49:38Z
**Student said:** "Approve and continue with these minor corrections:  
- Return amounts as whole numbers, not floats.  
- Read the CSV on every call.  
- Ensure the empty Pydantic model rejects unexpected arguments.  
- Use exact employee ID matching.  
- Include the E999 manual done check.  
- Use "requesting employee" instead of "authenticated user", since actual authentication is not implemented.

- If CSV is corrupted or not valid as per requirements then system must throw an error  
  
Only modify finnacle_mcp_server/server.py. Preserve all given code and pinned dependencies. Keep existing tests unchanged and create a separate test file if additional tests are needed.  
  
Keep the implementation simple."
**Done:** Requirements approved with clarifications noted
**Decision:** Moving to Execution plan stage

## Execution Plan, 2026-12-10T05:53:00Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md - one file to change (server.py), 5 tests to run, simple CSV-reading approach
**Decision:** Moving to Code Generation Plan stage

## Code Generation Plan, 2026-12-10T05:55:33Z
**Student said:** "Approve and continue with implementation.

Ensure the empty Pydantic model is actually used for input validation, not just declared."
**Done:** Wrote code-generation-plan.md with 8 checkboxed steps
**Decision:** Approved, moving to implementation with Pydantic model validation

## Code and Test Run, 2026-12-10T06:12:57Z
**Student said:** "Before finishing, verify through an actual MCP tool call that unexpected arguments such as employee_id are rejected and cannot override the asker from metadata.

Also verify that all existing tests and given files remain unchanged. If additional tests are needed, create a separate test file.

Do not make unnecessary implementation changes. Show the actual test results."
**Done:** Implemented get_my_expense_claims tool, created tests/test_module3a_extra.py to verify security behavior. All 7 locked tests pass, 2 extra security tests pass, all system checks pass.
**Decision:** Security verified - FastMCP ignores arguments not in function signature, metadata asker cannot be overridden

## Finish, 2026-12-10T06:12:57Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Updated guide-docs files, ready to stage and commit
**Decision:** Proceeding to key check and commit
