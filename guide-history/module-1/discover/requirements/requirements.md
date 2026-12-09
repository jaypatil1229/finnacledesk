# Requirements: Module 1 - Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini API and return answers with accurate token counts and timing. The function must handle temporary failures by retrying, ensuring the help desk stays reliable even when the AI service is briefly overloaded.

## Functional Requirements

### FR1: Send question to Gemini and return answer
The function creates a Gemini client using the API key from `.env`, calls `generate_content()` with the message text, model name, and system instruction, and returns the response text. If the response has no text, return an empty string "".

**Test:** Call with "What is FinnacleDesk?" and verify a text answer comes back; call with any input that returns empty text and verify reply is "" not None.

### FR2: Extract and return real token counts
Read the token counts from the response's `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count) and map them to input_tokens, output_tokens, total_tokens. Never estimate or invent counts: LangSmith's cost tracking depends on these exact numbers from Gemini.

**Test:** Verify the returned usage_metadata dict contains input_tokens, output_tokens, and total_tokens, and that they match the values from Gemini's response object.

### FR3: Measure total call duration
Measure the time from the start of the call to its completion, including all retry attempts and waiting periods. Return this as the duration field in seconds.

**Test:** Verify duration is a positive number; for a call that retries, verify duration includes all attempts (longer than a single successful call would be).

### FR4: Retry on failure, up to 3 attempts
If the API call fails for any reason (network error, rate limit, timeout, service overload), retry using tenacity's decorators: at most 3 attempts total, with exponential backoff (wait 1 second after first failure, 2 seconds after second failure, using `wait_exponential(multiplier=1, min=1, max=4)`).

**Test:** Inject a failure followed by success, verify the call succeeds after 2 attempts; inject 5 failures, verify exactly 3 attempts are made then GeminiAPIError is raised.

### FR5: Raise error after 3 failures
If all 3 attempts fail, raise `GeminiAPIError` with a short, user-friendly message like "Failed to reach Gemini after 3 attempts". Do not include raw exception details, API keys, or internal settings.

**Test:** Force 3 failures, catch the exception, verify it is GeminiAPIError with a brief message containing no sensitive data.

## Guardrails

### GR1: API key never exposed
The API key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to the client. It is never logged, printed, or written to any file. No part of the code or any log output will contain the key string.

**Enforced by:** Using `os.getenv()` to read the key and passing it directly to `genai.Client()` without storing it in a variable that could be logged. The existing logger configuration already filters httpx/httpcore logs, preventing accidental key leakage in HTTP debug output.

**Test:** Inspect the code to confirm no print, log, or file write of the key; run the function and verify no log output contains the key pattern (starts with "AIza").

### GR2: Use exact library APIs as specified
The function must call `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))` exactly as specified. The `@traceable` decorator remains unchanged.

**Enforced by:** Following the exact API signature given in the module instructions and docstring, and not modifying any existing code outside the function body.

**Test:** Read the generated code and verify it matches the specified API calls; verify the @traceable line is unmodified.

### GR3: Return structure matches handler expectations
The returned dict must have exactly three keys: "reply" (string), "usage_metadata" (dict with input_tokens, output_tokens, total_tokens), and "duration" (number). Handler.py depends on this structure.

**Enforced by:** Building the return dict with these exact keys and types, as documented in the function's docstring.

**Test:** Verify the returned dict has these three keys with correct types; verify handler.handle() correctly processes the response and builds its usage field.

## Success Criteria

1. **All tests pass:** `uv run pytest tests/test_module1.py` shows all passed (live test skipped).
2. **CLI tool works with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with usage showing real token counts > 0.
3. **Full system check passes:** `uv run check.py` shows PASS for every line, including the Gemini API check.
