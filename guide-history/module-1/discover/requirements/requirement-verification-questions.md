# Requirements Verification Questions - Module 1

## Question 1: Response handling when Gemini returns an empty text
When Gemini's response has no text (the response exists but `response.text` is empty or None), should we:

**A.** Return an empty string "" in the reply field (Recommended)  
**B.** Retry the call as if it failed  
**C.** Raise GeminiAPIError  
**D.** Other (please describe)

**Why A is recommended:** The docstring says return "" if there is no text; this treats empty responses as valid but content-less, which is simpler than treating them as failures.

[Answer]: A. Return an empty string ("") when Gemini returns empty text or None. Do not retry or raise an error purely because the response contains no text.

---

## Question 2: Retry behavior scope
The retry decorator should catch which exceptions?

**A.** All exceptions from generate_content() (Recommended)  
**B.** Only network/HTTP errors (like 503, timeouts)  
**C.** Only specific google.genai exceptions  
**D.** Other (please describe)

**Why A is recommended:** The tests use a generic RuntimeError("503..."), suggesting we should retry broadly for any failure during the API call. Real-world issues include network problems, rate limits, and temporary service errors - all worth retrying.

[Answer]: A. Retry any exception arising from the API call. Make at most 3 attempts in total, with exponential backoff of 1 second and then 2 seconds.

---

## Question 3: Timing measurement
The duration field should measure:

**A.** Total time including all retry attempts (Recommended)  
**B.** Only the final successful call's time  
**C.** Average time per attempt  
**D.** Other (please describe)

**Why A is recommended:** The user cares about total waiting time. If a call takes 2 retries, they waited for all 3 attempts, and that's the real cost in time.

[Answer]: A. Measure the total duration, including all attempts and retry waiting periods.

---

## Question 4: GeminiAPIError message after 3 failures
When all 3 attempts fail, the error message should:

**A.** Include the last exception's message, like "Gemini API failed after 3 attempts: 503 The model is overloaded" (Recommended)  
**B.** Be a generic message like "Gemini API unavailable"  
**C.** Include all attempt error details  
**D.** Other (please describe)

**Why A is recommended:** The instructions say "raise GeminiAPIError with a short message." Including the last error's message helps with debugging while staying brief, and the handler will convert it to a user-friendly message anyway.

[Answer]: B. Raise GeminiAPIError with a short, sanitized message such as "Failed to reach Gemini after 3 attempts". Do not include raw exception details, API keys, credentials or settings. Keep it end user friendly.

---

## Question 5: Token count field names in returned dict
The usage_metadata field should use:

**A.** "input_tokens", "output_tokens", "total_tokens" (Recommended)  
**B.** "prompt_token_count", "candidates_token_count", "total_token_count" (Gemini's raw names)  
**C.** Either - LangSmith accepts both  
**D.** Other (please describe)

**Why A is recommended:** The docstring specifies these exact field names, and handler.py expects them. This maps Gemini's naming to our API's naming.

[Answer]: A. Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata.

---

## Question 6: Logger usage for retry attempts
Should we log each retry attempt?

**A.** Yes, log each attempt at INFO level (Recommended)  
**B.** Yes, but only at DEBUG level  
**C.** No, tenacity's logging is enough  
**D.** Other (please describe)

**Why A is recommended:** The file already sets up a logger and uses INFO level. Logging retries helps students see what's happening during testing and troubleshooting, which is valuable for learning. Keep it simple: one line per retry.

[Answer]: D. No additional retry logging is required. Preserve the existing @traceable decorator exactly as provided. Never log API keys, credentials or settings.

---

## Assumptions

1. **The @traceable decorator is already configured correctly** - we don't modify it, and LangSmith reads token counts from the "usage_metadata" dict key we return.

2. **The response object structure** - Gemini's response has `.text` for content and `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count` attributes.

3. **Environment variable is set** - We assume `GEMINI_API_KEY` exists in .env; if it's missing, `os.getenv()` returns None and the Client initialization will fail (which is appropriate).

4. **No streaming** - The module uses `generate_content()` without streaming, getting the full response in one call.

5. **Single-turn only** - Module 1 handles only the current message; conversation history comes in Module 3.

6. **Text-only content** - Module 1 handles only text messages; `handler.py` already rejects images.
