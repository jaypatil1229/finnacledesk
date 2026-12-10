# Requirements Verification Questions — Module 3b

Before I write the requirements, I need to clarify a few design choices. Each question has options A to D, plus "Other (please describe)". My recommended option is marked with **(recommended)**.

---

## Question 1: Staff ID pattern matching

Should the guard check for staff IDs with any letter prefix, or only E (the prefix in the examples and test data)?

A. Only E prefix (E012, e012) — the examples show E, and that's what employees use.  
B. Any letter prefix (E012, A123, B999) — the desk may one day have contractors with different prefixes.  
C. Only uppercase E (E012), case-sensitive — staff IDs are formal and should be uppercase.  
D. Configure the prefix in a constant or settings file — makes it easy to change later.  

**(recommended: A)** The tests and examples use E, and the module's prompt says "for example E012 or e012", which suggests E is the only prefix we handle now. We can expand it later if needed.

[Answer]: A. Only the letter E, uppercase or lowercase, followed by three or four digits as a whole word.

---

## Question 2: What counts as "naming" a staff ID?

If the message is "my manager E012 approved this" or "E012 is out today", should that be refused?

A. Refuse any mention of another employee's ID, in any context — strict privacy rule.  
B. Allow it if the ID is not the sentence's subject or object — "E012 approved" is different from "show E012's claims".  
C. Use a simple regex anywhere in the text — easiest to code and understand.  
D. Parse the sentence and check only direct object requests — requires NLP, more complex.  

**(recommended: C)** The module says "names a staff ID other than the asker's", which suggests any mention counts. A simple regex matches the prompt's wording and is easy to test and maintain. The guard's job is to be strict, so the model never sees another employee's ID.

[Answer]: C. Use regex to find staff IDs anywhere in the message. Allow the employee's own ID, but refuse the request if any other employee's ID is mentioned, regardless of case. The guard must run before any AI or tool call. Use the following refusal - Title: Only your own claims, Reason: You can only see your own expense claims. Other employees' claims are private.

---

## Question 3: How should the routing edge decide where to go?

The edge sends the work back to the model after a tool call, or ends it. What should the decision logic check?

A. If the model asked for tools **and** we haven't hit MAX_AI_CALLS yet, go to the tool step; otherwise end.  
B. If the model asked for tools, go to the tool step (no call count check in the edge); the model step itself refuses to run if at the limit.  
C. Count AI calls in the edge and end there if at the limit, so the model step doesn't need to check.  
D. Check both conditions (tools requested and call count) in the edge, and also check the count in the model step as a safety net.  

**(recommended: A)** The edge checks both conditions: the model requested tools, and we haven't made MAX_AI_CALLS yet. This is the standard LangGraph pattern: the edge decides the route, and the loop stops when either condition fails.

[Answer]: A. Count AI calls inside the model step. Go to the tool step only if a tool is requested and fewer than 4 AI calls have been made. After the tool step, always return to the model.

---

## Question 4: What happens when the agent stops at the MAX_AI_CALLS limit?

If the model keeps asking for tools and we stop after 4 AI calls, what should the reply be?

A. Return an empty reply ("") — the success criteria say the reply is "" if stopped at the limit.  
B. Return a fallback message like "I couldn't answer that" — more user-friendly.  
C. Return whatever text the model gave in its last call, even if it was just a tool request with no text.  
D. Mark the reply as incomplete and show a warning to the user.  

**(recommended: A)** The agent.py docstring says `reply: the model's final text ("" if it stopped at the limit without one)`, so an empty string is correct. The handler will then replace it with FINANCE_TEAM_REPLY ("I couldn't answer that here. Please contact the Finance team."), which the user sees.

[Answer]: A. Stop after 4 AI calls without executing another tool. If no final answer is available, return an empty reply and let the existing handler show the fallback message.

---

## Question 5: Should the agent retry a failed tool call?

If call_tool() raises an exception (for example the tool doesn't exist or the server is down), should the agent:

A. Catch the exception, turn it into a tool_step with an error detail, and let the model see the error — the model might ask for a different tool or answer without it.  
B. Catch the exception, end immediately, and return an error reply — don't waste AI calls on a broken tool.  
C. Let the exception bubble up to handler.py, which catches it and returns "Sorry, something went wrong" — consistent with the existing error handling.  
D. Retry the tool call up to 3 times with exponential backoff, then fail.  

**(recommended: A)** The model_tools.py file already has tool_step() that can show a failure: `tool_step(name, result, seconds)` where result can be an Exception. If a tool fails, the model sees the error and can decide what to do next (use another tool, or answer without it). This matches how real agentic systems work.

[Answer]: A. Pass the tool error to the model using the given helpers. Let the model decide what to do next within the 4-call limit.

---

## Question 6: Where should the conversation history be stored?

The LangGraph state needs the conversation (the list of Content objects). Should it be:

A. In a state field called `conversation` or `messages` — standard name in LangGraph examples.  
B. In a state field called `contents` — matches the model_tools.py parameter name.  
C. Stored and updated only in the model and tool steps, never in the edge — LangGraph rule.  
D. Both B and C — use the name `contents` and update it only in the steps.  

**(recommended: D)** The state field should match model_tools.call_model(contents, tools), so `contents` is clearer than `messages`. And LangGraph ignores state changes in edges, so we must update contents only in the steps. Both matter.

[Answer]: D. Use contents for the current conversation. Store counters, tokens, steps, tool results and reply in the state. Update state only inside nodes, never edges. Preserve Gemini's original replies and execution order. No conversation memory between requests.

---

## Assumptions

I'm making these assumptions unless you say otherwise:

1. The guard uses a **case-insensitive regex** to find staff IDs: `\bE\d{3}\b` or `\b[Ee]\d{3}\b`. This matches E012, e012, E001, but not E12 (too short) or E0123 (too long).

2. The refusal message is **plain and brief**: something like "I can only answer questions about your own expense claims and FinWorks policies." The student is learning, so the message should be clear, not formal or jargon-filled.

3. The agent's state includes: `contents` (the conversation), `reply` (the final text), `steps` (the "What I did" list), `ai_calls` (the count), `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` (what the tools returned, for the citations logic in handler.py).

4. The LangGraph flow is: **START → model → (edge checks) → tool or END**. The edge after the model step decides: if tools were requested and ai_calls < MAX_AI_CALLS, go to tool; otherwise go to END. The edge after the tool step always goes back to model.

5. The model step appends the AI call's result (the Content) to the state's contents, and the tool step appends the tool_reply() message. This keeps the conversation intact for the next AI call.

6. I'll use **TypedDict** for the state schema, so the fields are clear and the code is easier to test.

Please fill in your answers above, or just say "proceed" if the recommended options and assumptions all look good to you.
