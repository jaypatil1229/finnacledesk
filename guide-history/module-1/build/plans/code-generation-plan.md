# Code Generation Plan: Module 1 - Gemini API Call

## Implementation Steps

### Step 1: Add the retry decorator and timing wrapper
- [x] Create a helper function `_make_gemini_call()` that takes the same parameters as `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This helper will contain the actual API call logic (create client, call generate_content, extract response)

**Why a helper:** The existing `@traceable` decorator must stay on `call_gemini()`. We'll put `@retry` on a helper function that the main function calls, so we can measure total duration including retries.

### Step 2: Implement the main function body
- [x] In `call_gemini()`, record the start time using `time.time()`
- [x] Call the helper function inside a try/except block
- [x] On success, calculate duration and return the result dict
- [x] On retry exhaustion (tenacity.RetryError), raise `GeminiAPIError` with the message "Failed to reach Gemini after 3 attempts"

### Step 3: Implement the helper function - API call
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why this order:** Follow the exact API signature from the requirements. The client needs the key, the config needs the instruction, and generate_content needs all three pieces.

### Step 4: Implement the helper function - extract response data
- [x] Get the reply text: `reply = response.text if response.text else ""`
- [x] Get usage metadata from response: `usage = response.usage_metadata`
- [x] Map token counts: create dict with `input_tokens: usage.prompt_token_count`, `output_tokens: usage.candidates_token_count`, `total_tokens: usage.total_token_count`
- [x] Return dict with `reply` and `usage_metadata` keys

### Step 5: Complete the main function - build final response
- [x] After helper returns successfully, calculate `duration = time.time() - start_time`
- [x] Add the duration to the helper's returned dict
- [x] Return the complete dict with reply, usage_metadata, and duration

### Step 6: Import tenacity retry components
- [x] Add import at the top: `from tenacity import retry, stop_after_attempt, wait_exponential, RetryError`

**Why last:** We write the code first to understand what we need, then add the import. But we'll actually add this import before testing.

## Verification After Each Step

After completing all steps:
- [x] Read the code to verify the `@traceable` decorator is unchanged
- [x] Read the code to verify it uses the exact API calls specified in requirements
- [x] Read the code to verify no logging, printing, or file writing of the API key
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass
