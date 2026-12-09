# Test Report - Module 2

## Unit Tests (Step 4)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ ALL PASS

**Output:**
```
=================== test session starts ===================
platform win32 -- Python 3.12.14, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Jay Janardan Patil\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                         collected 7 items                                          
tests\test_module2.py ......s                        [100%]
============== 6 passed, 1 skipped in 3.74s ===============
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` ✓
- `test_each_rule_has_its_id_title_and_text` ✓
- `test_the_closest_rule_comes_first` ✓
- `test_passages_are_best_first_with_all_their_fields` ✓
- `test_only_rule_ids_the_search_found_are_kept` ✓
- `test_a_made_up_rule_is_never_shown_as_a_source` ✓

**Test skipped:** `test_live_the_meal_question_finds_fin_001` (requires RUN_LIVE=1)

---

## Index Building (Step 5)

**Command:** `uv run build_index.py`

**Result:** ✅ SUCCESS

**Key output lines:**
```
2026-12-09 16:44:31,709 - __main__ - INFO - Downloaded handbook: 3916 characters
2026-12-09 16:44:38,850 - __main__ - INFO - Generated 12 embeddings
2026-12-09 16:44:39,010 - __main__ - INFO - Stored 12 passages in ChromaDB collection 'finance_handbook'
2026-12-09 16:44:39,011 - __main__ - INFO -   - Rules indexed: 12
```

**Verification:** Output ends with "Rules indexed: 12" ✅

---

## Integration Test 1: Real Citation (Step 6)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ SUCCESS

**Reply excerpt:**
```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 (per meal, the whole bill)\n* **Grade 2:** ₹2,000 (per meal, the whole bill)\n* **Grade 3:** ₹2,500 (per meal, the whole bill)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "source": "FinWorks Finance Policy",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Verification:**
- Reply cites FIN-001 ✅
- Citations list contains only FIN-001 (a real rule that the search found) ✅
- No made-up rules in citations ✅

---

## Integration Test 2: Fake Citation Filtered (Step 6)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ SUCCESS

**Reply:**
```json
{
  "reply": "The provided handbook passages do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:**
- Reply correctly states FIN-099 is not in handbook ✅
- No "citations" field (no rule IDs in reply match passages) ✅
- Made-up FIN-099 is never shown as a source ✅

---

## System Health Checks (Step 6)

**Command:** `uv run check.py`

**Result:** ✅ ALL PASS

**Output:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Verification:** All 8 checks passed ✅

---

## Success Criteria Summary

| Criterion | Status | Evidence |
|-----------|--------|----------|
| 1. `uv run pytest tests/test_module2.py` passes | ✅ PASS | "6 passed, 1 skipped in 3.74s" |
| 2. `uv run build_index.py` ends with "Rules indexed: 12" | ✅ PASS | Final line: "Rules indexed: 12" |
| 3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 | ✅ PASS | Citations: `[{"id": "FIN-001", ...}]` |
| 4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 | ✅ PASS | No "citations" field in response |
| 5. `uv run check.py` passes every line | ✅ PASS | "8/8 checks passed" |

---

## Implementation Summary

**Three functions implemented:**

1. **`split_into_rules()` in `build_index.py`**
   - Uses `RULE_ID_PATTERN.finditer()` to find all rule headings
   - Extracts text between consecutive headings
   - Returns list of 12 rules with rule_id, title, text, full_content
   - Handles empty text by returning empty list

2. **`search()` in `handbook_search.py`**
   - Opens collection first to avoid wasted API calls if index missing
   - Embeds question using `embed_question()`
   - Queries Chroma for TOP_K=5 closest passages
   - Calculates score as `max(0, min(1, 1 - distance))`
   - Handles empty results by returning empty list

3. **`found_rule_ids()` in `handbook_search.py`**
   - Plain Python, no AI calls
   - Builds set of passage rule IDs for efficient lookup
   - Extracts IDs from reply using case-sensitive regex
   - Filters to keep only real IDs, deduplicates by first occurrence
   - Handles empty inputs by returning empty list

**No other files changed.** Given helpers, handler, tests, and UI remain unchanged.
