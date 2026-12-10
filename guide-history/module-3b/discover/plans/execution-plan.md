# Execution Plan — Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a case-insensitive regex to find staff IDs: `\b[Ee]\d{3,4}\b` (the letter E, upper or lowercase, followed by 3 or 4 digits as a whole word).
- Extract all staff IDs from the text.
- If any ID other than the asker's is found (case-insensitive comparison), return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`.
- Otherwise return `None`.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `langgraph` classes: `StateGraph`, `END`, and `TypedDict` for the state.
- Define the state schema with fields: `contents`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, and `session` (to pass the MCP session to the tool step) and `asker_id` (to pass to `call_tool`).
- Build a `StateGraph` with two nodes (`model_step` and `tool_step`) and one conditional edge after the model step.
- Initialize the state with the employee's message as the first Content.
- The **model step** calls `list_tools(session)` and `call_model(contents, tools)`, updates the state's `contents`, `steps`, `ai_calls`, tokens, and `reply` (if the result has text). State changes happen only inside this step.
- The **routing edge** checks: if the model asked for tools and `ai_calls < MAX_AI_CALLS`, go to `tool_step`; otherwise go to `END`.
- The **tool step** calls each tool (catching exceptions), updates `steps` and `tool_results`, appends `tool_reply()` to `contents`, and returns. State changes happen only inside this step. The edge after the tool step always goes back to `model_step`.
- Compile the graph and invoke it with the initial state.
- Return a dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`.

## Tests to Write

No new test files. The locked tests in `tests/test_module3b.py` cover all the requirements:
- The guard refuses another employee's ID (case-insensitive) and lets through no ID or the asker's own.
- A refused message makes no AI call and no tool call.
- The agent calls the tool then answers (2 AI calls).
- The steps are in the order they happened (ai, tool, ai).
- The tokens are summed correctly.
- The agent stops after 4 AI calls.
- Two messages in a row through the chat page's route work (each with its own MCP connection).

## What We Will Not Do

- Change any file other than `guard.py` and `agent.py` (the given files stay as they are).
- Change the locked test file `tests/test_module3b.py`.
- Build conversation memory, questions back to the user, or a tool allow-list (those are in the full build).
- Add retry logic for failed tool calls (the model sees the error and can decide what to do next within the 4-call limit).

## Order of Work

1. Fill in `guard.py` (the simpler of the two).
2. Fill in `agent.py` (the LangGraph StateGraph).
3. Run the tests and the success criteria checks.
