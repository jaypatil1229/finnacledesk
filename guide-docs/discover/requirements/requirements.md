# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only real sources: rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable passages
The function `split_into_rules(text)` in `build_index.py` splits the cleaned handbook text into one passage per rule.

**Input:** Cleaned markdown text from the handbook.

**Output:** A list of dicts, in handbook order, each containing:
- `rule_id`: The rule ID (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's paragraph, from the end of its heading to the start of the next heading or end of handbook, whitespace trimmed
- `full_content`: The embedded text, formatted as `"{rule_id} {title}\n\n{text}"`

**Implementation details:**
- Use the given `RULE_ID_PATTERN` to find all rule headings
- Skip sections without a valid rule ID (such as the handbook preamble)
- Return an empty list if the handbook text is empty or contains no valid rule headings
- Preserve the original policy content without unnecessary transformations

**How it's tested:** The locked test `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are returned with valid IDs. The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has the right title and text, and that FIN-003 is not in FIN-001's text.

### FR2: Search for relevant passages
The function `search(question)` in `handbook_search.py` finds the TOP_K (5) handbook passages closest to the question by meaning.

**Input:** A question string.

**Output:** A list of up to TOP_K passages, best match first, each a dict containing:
- `rule_id`, `title`, `text`, `source`: From the passage's metadata in Chroma
- `score`: Similarity score from 0 to 1, calculated as `max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance

**Implementation details:**
- Use the given `embed_question()` to convert the question to a vector (one call per search)
- Use the given `open_collection()` to access the Chroma index
- If the index is missing, propagate the `FileNotFoundError` from `open_collection()` asking to run `build_index.py` - do not catch or suppress it
- Return an empty list if Chroma finds no passages, without causing indexing or logging errors
- Preserve Chroma's original best-first ordering, including when multiple results have equal scores after clamping
- Avoid redundant embedding calls or database queries

**How it's tested:** The locked test `test_the_closest_rule_comes_first(fake_index)` checks that FIN-003 comes first with score > 0.99. The test `test_passages_are_best_first_with_all_their_fields(fake_index)` verifies scores are descending, all between 0 and 1, and all required fields are present.

### FR3: Filter out made-up rule IDs
The function `found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from Gemini's reply, keeping only IDs that the search actually found.

**Input:** 
- `reply`: Gemini's reply text
- `passages`: The list of passages returned by `search()`

**Output:** A list of rule IDs (strings) that appear in both the reply and the passages, in the order they first appear in the reply, with no duplicates.

**Implementation details:**
- Use plain Python only - no AI calls
- Handle empty replies or empty passage lists safely by returning an empty list
- Use the RULE_ID pattern for extraction with case-sensitive matching (only uppercase IDs like FIN-001, not fin-001)
- Use sets for efficient membership checking while preserving first-occurrence order
- Deduplicate: return each rule ID only once, even if mentioned multiple times in the reply

**How it's tested:** The locked test `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099" in the reply is filtered out when only FIN-001 and FIN-003 were found. The test `test_a_made_up_rule_is_never_shown_as_a_source()` verifies handler integration: the reply mentions FIN-099, but only FIN-001 appears in citations.

## Guardrails

### G1: No invented sources
A rule ID that Gemini mentions but the search didn't find must never appear as a citation. This protects against hallucinated references.

**Enforcement:** `found_rule_ids()` uses a set of passage rule IDs to filter the reply's IDs, keeping only real matches.

### G2: No data loss in splitting
Every rule in the handbook must become exactly one passage, with its text stopping at the next heading, not swallowing neighboring rules.

**Enforcement:** `split_into_rules()` uses regex `finditer()` to find all headings, then extracts text between consecutive matches. Each rule's text ends where the next rule's heading starts.

### G3: Score fidelity
Search scores must accurately represent similarity: 1 for identical vectors, 0 for orthogonal, never outside 0-1 range.

**Enforcement:** `search()` clamps `1 - distance` to [0, 1] using `max(0, min(1, ...))`.

### G4: Case-sensitive matching
Only exact uppercase rule IDs (matching `\b[A-Z]+-\d{3}\b`) are recognized. Lowercase or mixed-case IDs in replies are ignored.

**Enforcement:** The RULE_ID pattern and `found_rule_ids()` use case-sensitive regex matching.

### G5: Preserve given code
The download, embedding, Chroma storage, `open_collection()`, `embed_question()`, `handler.py`, tests, and all UI code remain unchanged.

**Enforcement:** Only `split_into_rules()`, `search()`, and `found_rule_ids()` are implemented. Code review checks no other files are modified.

## Success Verification

Each requirement is verified by:

1. **Full test suite:** `uv run pytest tests/test_module2.py` passes all tests (the live test is skipped unless RUN_LIVE=1).

2. **Index building:** `uv run build_index.py` ends with "Rules indexed: 12", confirming all 12 rules are split and indexed correctly.

3. **Missing index handling:** With no index, `uv run ask.py "Test" --as E012` shows the error message asking to run `build_index.py`.

4. **Integration - real citation:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and only rules the reply names appear in citations.

5. **Integration - fake citation filtered:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

6. **System health:** `uv run check.py` passes every line (environment settings, endpoints, Gemini API, LangSmith tracing, handbook index).
