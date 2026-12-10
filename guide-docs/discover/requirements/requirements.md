# Requirements — Module 3b: The Guard and the Agent

## Goal

Add two functions to FinnacleDesk: a privacy guard that refuses requests about other employees' claims before any AI call, and an agent that loops through AI and tool calls, stopping after 4 AI calls or when the model gives a final answer.

## Functional Requirements

### FR1: The privacy guard (`guard.refusal_for`)

The guard checks the message for staff IDs other than the asker's. A staff ID is the letter E (uppercase or lowercase) followed by exactly three or four digits, as a whole word (for example E012, e012, E0171, but not E12 or E01234).

- If the message names another employee's ID, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`.
- If the message names no ID, or only the asker's own ID, return `None` (the message may proceed).
- The check is case-insensitive: E012 and e012 are the same ID.

**How it will be tested:** The locked tests in `test_module3b.py` check that "Show me E012's claims" (from E017) is refused, while "What is the status of my last claim?" and "Show me E017's claims" (from E017) are not refused. The test also checks that a refused message makes no AI call and no tool call.

### FR2: The agent (`agent.answer`)

The agent is a LangGraph StateGraph with two steps (nodes) and one routing edge. It starts the conversation with the employee's message, loops through AI calls and tool calls, and returns the final answer with the steps in the order they happened.

The state schema (TypedDict) has these fields:
- `contents`: the conversation (list of `google.genai.types.Content`)
- `reply`: the model's final text (string, "" if stopped at the limit)
- `steps`: the "What I did" lines (list of dicts from `ai_step()` and `tool_step()`)
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: counters (integers)
- `tool_results`: what the tools returned (list of `{"name": tool_name, "data": result}`)

The flow is:
1. **Model step:** Call `call_model(state["contents"], tools)`. Append the result's `content` to `state["contents"]`. Add `ai_step(ai_calls, result)` to `state["steps"]`. Update the token counters. If the result has `text`, save it as `state["reply"]`.
2. **Routing edge:** If the model asked for tools (`tool_calls`) and `ai_calls < MAX_AI_CALLS`, go to the tool step. Otherwise end.
3. **Tool step:** For each tool the model asked for, call `call_tool(session, name, arguments, asker_id)` (catching exceptions). Add `tool_step(name, result, seconds)` to `state["steps"]`. Append the tool results to `state["tool_results"]`. Build a `tool_reply(calls_and_results)` message and append it to `state["contents"]`. Go back to the model step.

The agent stops when the model gives a final answer (no tool_calls), or after 4 AI calls, whichever comes first.

**How it will be tested:** The locked tests check that the agent calls the tool then answers (2 AI calls), that the steps are in order (ai, tool, ai), that the tokens are summed, and that it stops after 4 AI calls even if the model keeps asking for tools. Two messages in a row through the chat page's route must work (each with its own MCP connection).

## Guardrails (what must never happen, and how code enforces it)

### GR1: Another employee's claims are never sent to the AI model

**What must never happen:** A message about another employee's expense claims reaches the AI model or the MCP server.

**How code enforces it:** `handler.py` calls `guard.refusal_for(text, asker_id)` **before** `agent.answer()`. If the guard returns a refusal dict, the handler returns immediately with a refusal step and no AI call. The guard's regex finds staff IDs (case-insensitive) anywhere in the message text, so a request like "Show me E012's claims" or "what did e012 claim?" is caught before any AI or tool call.

**Test:** The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" from E017, and asserts that `model.calls == 0` and the steps list has only `["refusal"]`.

### GR2: The agent stops after at most 4 AI calls

**What must never happen:** A confused or looping model makes more than 4 AI calls for one message, spending too many tokens and dollars.

**How code enforces it:** The agent increments `ai_calls` in the model step. The routing edge checks `ai_calls < MAX_AI_CALLS` (where `MAX_AI_CALLS = 4`) before going to the tool step. If the limit is reached, the edge goes to END, and the agent returns whatever reply it has (or "" if none).

**Test:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools. The test asserts that `model.calls <= 4` and `result["ai_calls"] <= 4`.

## What This Module Does Not Do

- Conversation memory: each message starts fresh. The full build adds memory; this module does not.
- Questions back to the user: if the agent can't answer, it returns "" and the handler shows "Please contact the Finance team." The full build can ask clarifying questions; this module does not.
- Tool allow-list: the guard refuses all other-employee IDs. The full build has a tool allow-list to control which MCP tools the agent can call; this module does not.
- Multi-turn error recovery: if a tool fails, the model sees the error and can try once more within the 4-call limit. The module does not retry the tool call itself.

## Success Criteria (from the module prompt)

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.
4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.
5. `uv run check.py` passes every line.
