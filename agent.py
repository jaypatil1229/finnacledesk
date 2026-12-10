"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    session: ClientSession
    asker_id: str
    tools: list[dict]
    contents: list[types.Content]
    reply: str
    steps: Annotated[list[dict], operator.add]  # append in each step
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: Annotated[list[dict], operator.add]  # append in tool step


async def model_node(state: AgentState) -> dict:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["contents"], state["tools"])
    
    # Update counters
    new_ai_calls = state["ai_calls"] + 1
    usage = result["usage_metadata"]
    
    # Build the updated contents list
    updated_contents = state["contents"] + [result["content"]]
    
    # Determine the reply
    reply = result["text"] if result["text"] else state["reply"]
    
    # Build the step
    step = ai_step(new_ai_calls, result)
    
    return {
        "contents": updated_contents,
        "reply": reply,
        "steps": [step],
        "ai_calls": new_ai_calls,
        "input_tokens": state["input_tokens"] + usage["input_tokens"],
        "output_tokens": state["output_tokens"] + usage["output_tokens"],
        "total_tokens": state["total_tokens"] + usage["total_tokens"],
    }


async def call_tools_node(state: AgentState) -> dict:
    """Call the tools the model requested."""
    # Extract tool calls from the last message (the model's reply)
    last_message = state["contents"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Call each tool and collect results
    calls_and_results = []
    steps = []
    tool_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            calls_and_results.append((call, result))
            tool_results.append({"name": call.name, "data": result})
        except Exception as e:
            calls_and_results.append((call, e))
            # Don't add exceptions to tool_results (handler.py needs clean data for citations)
        
        seconds = round(time.time() - start, 2)
        steps.append(tool_step(call.name, calls_and_results[-1][1], seconds))
    
    # Build the tool reply message for the model
    reply_message = tool_reply(calls_and_results)
    updated_contents = state["contents"] + [reply_message]
    
    return {
        "contents": updated_contents,
        "steps": steps,
        "tool_results": tool_results,
    }


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step."""
    # Check if the model asked for tools
    last_message = state["contents"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    # Check if we're under the AI call limit
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    # Go to tool step if both conditions are true
    if has_tool_calls and under_limit:
        return "call_tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the MCP tools once
    tools = await list_tools(session)
    
    # Build the initial state
    initial_state = {
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("call_tools", call_tools_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model)
    graph.add_edge("call_tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
