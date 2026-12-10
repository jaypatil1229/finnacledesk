# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill the `split_into_rules(text)` function (currently raises NotImplementedError).

**What it does:** Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the cleaned handbook text. For each match, extract the rule ID and title from the regex groups, then extract text from after the heading to the start of the next heading (or end of text). Return a list of dicts with `rule_id`, `title`, `text`, and `full_content`.

**Why:** This splits the handbook into individual searchable passages, one per rule, so each can be embedded and stored in Chroma separately.

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill the `search(question)` function (currently raises NotImplementedError).

**What it does:** Call `embed_question(question)` to get the question vector. Call `open_collection()` to access the Chroma index (propagating FileNotFoundError if missing). Query the collection with `n_results=TOP_K`. For each result, extract metadata and calculate score as `max(0, min(1, 1 - distance))`. Return the list of passage dicts.

**Why:** This finds the handbook passages most relevant to the user's question using semantic search (embedding similarity), so Gemini can answer from the right rules.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError).

**What it does:** Extract the set of rule IDs from passages. Use `RULE_ID.findall(reply)` to find all rule IDs in the reply text. Filter to keep only IDs present in the passage set, preserving first-occurrence order and deduplicating.

**Why:** This prevents hallucinated rule IDs (like FIN-099) from appearing as sources, ensuring only real handbook rules are cited.

## Tests to Run

### Unit tests (fake index, no key needed)
- `test_the_handbook_splits_into_its_12_rules` - Verifies 12 rules returned
- `test_each_rule_has_its_id_title_and_text` - Verifies FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` - Verifies best match first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Verifies ordering, score range, fields
- `test_only_rule_ids_the_search_found_are_kept` - Verifies FIN-099 filtered from passages
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verifies handler integration

### Integration tests (real Gemini API)
- `uv run build_index.py` - Build the full index with real embeddings
- `uv run ask.py "What is my meal limit?" --as E012` - Test real citation
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Test fake citation filtered
- `uv run check.py` - Verify system health

## What Will Not Be Done

- No changes to `handler.py`, `main.py`, `gemini_client.py`, or any UI files
- No changes to the given helpers: `open_collection()`, `embed_question()`, download, embedding, Chroma storage
- No changes to `tests/test_module2.py` (locked test file)
- No changes to dependencies or `chromadb` version (pinned at 1.5.9)
- No new features beyond the three functions specified in the task

## Scope

This is one unit of work: implement three functions that enable RAG (retrieval-augmented generation) over the company handbook. The functions form a pipeline: split → index → search → filter citations.
