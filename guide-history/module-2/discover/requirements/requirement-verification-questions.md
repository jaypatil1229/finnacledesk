# Requirements Verification Questions - Module 2

Before I write the requirements, I need to clarify a few design choices. Each question has options A to D, plus "Other". Please fill in your answer on the `[Answer]:` line under each question.

---

## Question 1: How should `split_into_rules()` handle the handbook structure?

The handbook has a main heading, version info, and then rules starting with `### **FIN-001 Meals**`. Should the function:

**A.** Find all headings matching the pattern, extract text between consecutive headings, and stop at the next heading or end of file. (Recommended)

**B.** Split on the pattern and handle the preamble (version info) separately.

**C.** Use a more complex parser that understands Markdown section hierarchy.

**D.** Other (please describe)

**Why I recommend A:** The pattern already identifies rule headings precisely. Extracting text between consecutive matches is simple, correct, and matches how the handbook is structured.

[Answer]:  A. Use the given RULE_ID_PATTERN to identify rule headings. Extract each rule's text from the end of its heading to the start of the next rule heading or the end of the handbook. Skip sections without a valid rule ID.
Handle empty handbook text or text containing no valid rule headings gracefully by returning an empty list. Preserve the original policy content and required passage structure without unnecessary transformations.

---

## Question 2: What should happen if a rule heading has no text before the next heading?

If the handbook has two consecutive rule headings with no content between them:

**A.** Include the rule with empty text field. (Recommended)

**B.** Skip the rule entirely.

**C.** Raise an error and stop indexing.

**D.** Other (please describe)

**Why I recommend A:** The tests expect 12 rules. Including empty-text rules keeps the count predictable and doesn't hide data issues.

[Answer]: A. Include the rule with an empty text field if it has a valid rule heading but no content. Skip sections without a valid rule ID.

---

## Question 3: How should `search()` handle Chroma's distance values?

Chroma returns cosine distance (0 = identical, 2 = opposite). The spec says score is `1 - distance`, kept between 0 and 1:

**A.** Use `max(0, min(1, 1 - distance))` to clamp the score. (Recommended)

**B.** Use `1 - distance` directly, assuming Chroma always returns valid distances.

**C.** Use `1 - (distance / 2)` to normalize the 0-2 range to 0-1.

**D.** Other (please describe)

**Why I recommend A:** Chroma's cosine distance should be 0-2, so `1 - distance` gives -1 to 1. Clamping to 0-1 handles any edge cases safely.

[Answer]: A. Calculate the similarity score using max(0, min(1, 1 - distance)). A higher score should indicate a closer match.
Preserve Chroma's original best-first result ordering, including when multiple results have equal scores after clamping.

---

## Question 4: Should `found_rule_ids()` be case-sensitive when matching rule IDs?

The rule ID pattern is `\b[A-Z]+-\d{3}\b` (uppercase). If Gemini's reply says "fin-001" or "Fin-001":

**A.** Match case-insensitively, so "fin-001" in the reply matches "FIN-001" from search. (Recommended)

**B.** Match case-sensitively, so only exact uppercase matches count.

**C.** Normalize both to uppercase before matching.

**D.** Other (please describe)

**Why I recommend A:** Gemini might vary case. Case-insensitive matching is more robust while still requiring the correct ID format.

[Answer]: B. Use case-sensitive matching with the given RULE_ID pattern. Only exact uppercase rule IDs should match. Do not normalize IDs or introduce case-insensitive matching.

---

## Question 5: What order should `found_rule_ids()` return when a reply mentions the same ID multiple times?

If the reply says "FIN-001 covers meals (see FIN-001 for limits)":

**A.** Return each ID once, in the order it first appears. (Recommended)

**B.** Return each ID once, in the order it last appears.

**C.** Return every occurrence, including duplicates.

**D.** Other (please describe)

**Why I recommend A:** The spec says "in the order the reply first names them." Deduplicating makes the citations list cleaner.

[Answer]: A. Return each rule ID only once, in the order it first appears in the reply. Keep only IDs present in the retrieved passages. Use plain Python without any AI calls. Made-up IDs such as FIN-099 must never be returned as citations unless actually retrieved.
Handle an empty reply or empty retrieved passages by returning an empty list. Use sets for efficient membership checking and duplicate prevention while preserving the first occurrence order of valid rule IDs.

---

## Question 6: How should the search handle Chroma returning fewer than TOP_K results?

If the index has only 12 rules and TOP_K is 5, Chroma will return all 5. But if the collection were smaller:

**A.** Return however many results Chroma gives, up to TOP_K. (Recommended)

**B.** Pad with empty passages to always return exactly TOP_K.

**C.** Raise an error if fewer than TOP_K exist.

**D.** Other (please describe)

**Why I recommend A:** Returning all available results is natural. The handler already checks `if passages:`, so it handles any count.

[Answer]: A. Return however many results Chroma provides, up to TOP_K, in best-first order. Return an empty list if the search finds no results, and ensure empty results do not cause indexing or logging errors.
Handle empty Chroma query results safely, including any logging that accesses the first result. Do not make redundant embedding requests or database queries. Preserve the existing return structure and compatibility with handler.py.

Add lightweight edge-case tests in a separate test file if necessary. Never modify the instructor's locked tests, given helpers, dependencies or files outside the permitted implementation scope.

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **The handbook structure is stable:** Each rule starts with `### **RULE-ID Title**` as the pattern shows, and the saved handbook has exactly 12 rules.

2. **Chroma query returns results best-first:** The collection uses cosine distance, and Chroma's `query()` returns nearest neighbors in order of increasing distance (closest first).

3. **The given helpers are correct:** `embed_question()` returns a valid vector, `open_collection()` returns the right collection, and `handler.py` uses the functions correctly.

4. **Rule IDs in replies are standalone tokens:** The regex `\b[A-Z]+-\d{3}\b` with word boundaries will match rule IDs in natural text like "Per FIN-001, meals are..." but not inside other words.

5. **No race conditions:** The index is built once and read many times; no concurrent writes.

If any assumption is wrong, please note it in your answers.
