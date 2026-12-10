# Code Generation Plan - Module 2

## Implementation Steps

### ☑ Step 1: Implement `split_into_rules()` in `build_index.py`
- Use `RULE_ID_PATTERN.finditer(text)` to find all matches (rule headings)
- Build a list of matches with their positions
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Extract text from match end to next match start (or end of text)
- Strip whitespace from text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with all four fields
- Handle empty text: return empty list

### ☑ Step 2: Implement `search()` in `handbook_search.py`
- Call `open_collection()` first to get the collection (propagates FileNotFoundError if missing)
- Call `embed_question(question)` to get the query vector
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Handle empty results: if no results, return empty list
- Extract `ids`, `distances`, `metadatas` from query result
- For each result, build a dict with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return the list in Chroma's original order (best first)

### ☑ Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- Handle empty inputs: if reply or passages empty, return empty list
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all IDs from reply
- Filter to keep only IDs in the passage set
- Deduplicate while preserving first occurrence order
- Return the filtered list

### ☑ Step 4: Run unit tests
- Run `uv run pytest tests/test_module2.py -v`
- Verify all 6 tests pass (live test skipped)
- Fix any failures before proceeding

### ☑ Step 5: Build the index
- Run `uv run build_index.py`
- Verify output ends with "Rules indexed: 12"
- Check no errors during download, embedding, or storage

### ☑ Step 6: Run integration tests
- Run `uv run ask.py "What is my meal limit?" --as E012`
- Verify reply cites FIN-001 and citations list only real rules
- Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- Verify no citation for FIN-099 appears
- Run `uv run check.py`
- Verify all checks pass

### ☑ Step 7: Write test report
- Collect all test outputs
- Document what passed and any issues found
- Quote real output for each success criterion

## Key Constraints

- **No changes to test files:** `tests/test_module2.py` remains locked
- **No changes to given code:** handlers, helpers, UI, main, dependencies
- **Efficiency:** Open collection before embedding to avoid wasted API calls on missing index
- **Error handling:** Propagate FileNotFoundError, handle empty results safely
- **Case sensitivity:** Use case-sensitive matching for rule IDs (uppercase only)
- **Order preservation:** Keep Chroma's best-first order, deduplicate by first occurrence
