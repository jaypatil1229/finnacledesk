# Execution Plan: Module 1 - Gemini API Call

## Files to Change

### 1. `gemini_client.py` - Fill the body of `call_gemini()`
**Current state:** Function raises `NotImplementedError`  
**Changes:**
- Add tenacity's `@retry` decorator above the function (or create a wrapped helper function) with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` to handle retries automatically
- Measure start time before the call
- Create Gemini client with API key from environment
- Call generate_content() with model, message text, and system instruction config
- Extract text from response (or empty string if none)
- Extract token counts from usage_metadata and map to our field names
- Calculate duration
- Return dict with reply, usage_metadata, and duration
- Catch retry exhaustion and raise GeminiAPIError with brief message

**Why:** This is the only file we need to change. Everything else already works.

## Tests to Write

No new test files needed. The locked test file `tests/test_module1.py` already covers all scenarios:
- Successful call returns answer
- Real token counts extracted from response
- Question and instruction sent correctly
- Duration reported
- Retry on failure
- Give up after 3 attempts

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. **Integration via CLI:** `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts
3. **Full system check:** `uv run check.py` - all lines pass

## What We Will Not Do

- Not changing handler.py, main.py, ask.py, check.py, or ui/ (already work)
- Not changing the locked test file tests/test_module1.py
- Not modifying the @traceable decorator or imports in gemini_client.py
- Not adding logging for retries (preserving existing code)
- Not handling conversation history (that's Module 3)
- Not handling images (handler.py already rejects them)
- Not adding configuration for retry behavior (use the specified settings)

## Order of Work

1. Write the implementation in `gemini_client.py`
2. Run unit tests
3. Test with real API via ask.py
4. Run full system check

This is one focused unit of work: implement the function body according to the requirements and the specified API calls.
