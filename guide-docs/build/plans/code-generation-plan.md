# Code Generation Plan — Module 3b

## Step 1: Fill in `guard.py`
- [x] Import `re` for regex pattern matching.
- [x] Define the regex pattern `\b[Ee]\d{3,4}\b` to match staff IDs (E or e followed by 3 or 4 digits as a whole word).
- [x] In `refusal_for(text, asker_id)`: use `re.findall()` to extract all staff IDs from the text.
- [x] Normalize the asker's ID and all found IDs to uppercase for case-insensitive comparison.
- [x] If any found ID (uppercased) differs from the asker's ID (uppercased), return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`.
- [x] Otherwise return `None`.

## Step 2: Fill in `agent.py` — imports and state schema
- [x] Import `TypedDict` from `typing`, and `Annotated` with `operator.add` for list fields that append.
- [x] Import `StateGraph`, `END` from `langgraph.graph`.
- [x] Import `types` from `google.genai` for `Content`.
- [x] Import `ClientSession` from `mcp` (already in the stub).
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`.
- [x] Define `AgentState` as a `TypedDict` with fields:
  - `session`: `ClientSession` (passed to tool calls)
  - `asker_id`: `str` (passed to tool calls)
  - `tools`: `list[dict]` (MCP tools, fetched once)
  - `contents`: `list[types.Content]` (the conversation)
  - `reply`: `str` (the final text, "" if none)
  - `steps`: `Annotated[list[dict], operator.add]` (appends in each step)
  - `ai_calls`: `int` (incremented in model node)
  - `input_tokens`: `int` (summed in model node)
  - `output_tokens`: `int` (summed in model node)
  - `total_tokens`: `int` (summed in model node)
  - `tool_results`: `Annotated[list[dict], operator.add]` (appends in tool node)

## Step 3: Fill in `agent.py` — the model node
- [x] Define `async def model_node(state: AgentState) -> dict:`.
- [x] Call `call_model(state["contents"], state["tools"])` and store the result.
- [x] Increment `ai_calls` by 1.
- [x] Add the result's `usage_metadata` to `input_tokens`, `output_tokens`, `total_tokens`.
- [x] Append `state["contents"]` with the result's `content` (Gemini's own reply).
- [x] Create the ai_step: `ai_step(state["ai_calls"] + 1, result)` and append it to `steps`.
- [x] If the result has `text` (a final answer), save it to `reply`.
- [x] Return a dict with the updated fields: `{"contents": state["contents"], "reply": reply_value, "steps": [ai_step_dict], "ai_calls": new_count, "input_tokens": added_input, "output_tokens": added_output, "total_tokens": added_total}`.

## Step 4: Fill in `agent.py` — the tool node
- [x] Define `async def call_tools_node(state: AgentState) -> dict:` (renamed to avoid conflict with the `call_tool` helper).
- [x] Extract the tool calls from the last message in `state["contents"]` (it's the model's reply).
- [x] For each tool call, call `call_tool(state["session"], call.name, call.args, state["asker_id"])` inside a try/except, measuring the time.
- [x] Catch exceptions and store them as the result (the helper `tool_step` can handle exceptions).
- [x] Append `tool_step(call.name, result, seconds)` to the steps list.
- [x] Append `{"name": call.name, "data": result}` to the tool_results list (skip if result is an exception).
- [x] Build a `tool_reply(calls_and_results)` message from the list of `(call, result_or_exception)` tuples.
- [x] Append the tool_reply message to `state["contents"]`.
- [x] Return a dict with `{"contents": state["contents"], "steps": tool_steps_list, "tool_results": tool_results_list}`.

## Step 5: Fill in `agent.py` — the routing edge
- [x] Define `def route_after_model(state: AgentState) -> str:`.
- [x] Extract the last message from `state["contents"]` (the model's reply).
- [x] Check if it has `tool_calls` (parts with `function_call`), and if `state["ai_calls"] < MAX_AI_CALLS`.
- [x] If both are true, return `"call_tools"` (the name of the tool node).
- [x] Otherwise return `END`.

## Step 6: Fill in `agent.py` — build and run the graph
- [x] In `answer(session, text, asker_id)`, call `list_tools(session)` once to get the MCP tools.
- [x] Create the initial state dict with:
  - `session`, `asker_id`, `tools` (from list_tools)
  - `contents`: a list with one `types.Content(role="user", parts=[types.Part(text=text)])`
  - `reply`: `""`
  - `steps`, `tool_results`: empty lists
  - `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: 0
- [x] Create a `StateGraph(AgentState)`.
- [x] Add the model node: `graph.add_node("model", model_node)`.
- [x] Add the tool node: `graph.add_node("call_tools", call_tools_node)`.
- [x] Set the entry point: `graph.set_entry_point("model")`.
- [x] Add the conditional edge after the model node: `graph.add_conditional_edges("model", route_after_model)`.
- [x] Add the edge after the tool node back to model: `graph.add_edge("call_tools", "model")`.
- [x] Compile the graph: `app = graph.compile()`.
- [x] Invoke the graph with the initial state: `final_state = await app.ainvoke(initial_state)`.
- [x] Return a dict with the required fields: `{"reply": final_state["reply"], "steps": final_state["steps"], "ai_calls": final_state["ai_calls"], "input_tokens": final_state["input_tokens"], "output_tokens": final_state["output_tokens"], "total_tokens": final_state["total_tokens"], "tool_results": final_state["tool_results"]}`.

## Step 7: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and check that all tests pass.
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and check it cites FIN-001.
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and check it mentions EXP-0033.
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and check it's refused with no AI or tool call.
- [x] Run `uv run check.py` and check every line passes.

All steps tick off as I complete them. If a test fails, I fix it before moving to the next step.
