# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The user enters a message on the chat page, which is sent to the FastAPI server. The handle() function processes the request and calls call_gemini() to get an answer from Gemini. We keep these parts separate so that application is easier to maintain, test and improve without affecting other components.
In module 3a we added MCP sever that provides tools to access expense claims. Keeping these tools seperate from main applications makes it easier to add new tools into system without changing existing behaviour of system.
In Module 3b we added an agent using LangGraph. Gemini decides which tool to call, the system executes the tool, and Gemini generates an answer using the tool's response. The guard checks the user's message before it reaches the agent.
In module 6 we use GitHub Actions to run tests and evals automatically whenever we push code which tests entire AI system. The evals use previously recorded Gemini responses so that there is no need for any API key in CI at GitHub.
2. The system searches the company handbook and provides relevant rules to Gemini before generating an answer. In handbook_search.py, the found_rule_ids() function checks whether the rules mentioned in the answer were actually retrieved. I tested this using FIN-099, which does not exist in the handbook, and confirmed that it was not shown as a source. However, a valid citation does not always guarantee that the AI's answer is completely correct. I also tested for questions outside the scope of system, it worked properly by clearly mentioning "I only handle Finance policy questions from the FinWorks handbook. This question is outside my scope".
We use evals to compare the actual response of system or decision with the expected result. All 14 eval cases passed, and none of the 5 answer cases contained hallucinated rule IDs as defined by our eval. This doesn't guarantee that every future answer will be correct. But it helps in determining whether entire system works as expected based on rules and conditions.
3. The AI is not allowed to access another employee's expense claims. The get_my_expense_claims() tool takes no inputs from the AI and gets the employee ID from the system metadata. I tested this with E017 and E012, and both received only their own claims. So claims are returned as per employee ID present in metadata.
In Module 3b I implemented a guard in guard.py that detects IDs other employees and refuses the request before any AI or tool call. We also limit the agent to a maximum of 4 AI calls per message to prevent infinite loops and unnecessary costs. I tested both uppercase and lowercase employee IDs, and both were refused correctly when requesting another employee's claims.
In Module 4 Gemini only reads the receipt, while decide_claim() in claim_rules.py makes the financial decision. This prevents instructions written on a receipt from directly controlling claim approval. Like auto approve the claim or claim is pre-approved.
In module 5 claims that cannot be automatically approved are sent to manager. We use HMAC-SHA256 to sign approval and rejection links, which expires after 48 hours automatically. I tested changing the link and the system refused it. Tried to use same link twice still system refused it.
4. When the Gemini API fails, the application tries again upto 3 times, each time with increasing wait time, such as 1 second, 2 seconds between attempts. While I was testing Gemini API returned 429 - rate limit error due to too many requests from same wifi in lab, but the second attempt succeeded. If all attempts are failed system shows error friendly message instead of crashing, I tested this behaviour by repeatedly sending requests and it returned friendly message. Also I tested the system against "No Internet" by turning off WiFi, chatbot displayed "I apologize, but I'm having trouble connecting right now. Please try again in a moment." which is intended behaviour as per requirements.
5. In Module 1, we send the user's message and a system instruction to Gemini. We use fictional employee data instead of real personal information. API keys are stored privately in the .env file and are never included in prompts or committed to GitHub. So that keys are remain safe.
In module 3a, we use synthetic expense claim data present in CSV file. The employee ID comes from the system metadata, not from the user's message, and the tool returns only that employee's claims based on the employee ID present in context metadata.
In later modules(module 4 and 5) we also send retrieved handbook rules, relevant tool results and receipt images to Gemini.
6. We use vector embeddings and cosine similarity to search the handbook based on meaning instead of exact words. We indexed 12 rules in ChromaDB and retrieve the top 5 most relevant rules for each question. We also use a set to quickly check valid rule IDs and prevent duplicate citations.
We use a graph in LangGraph with a model node, a tool node and edges that decide which step to execute next. We also use regex in guard.py to detect employee IDs without making an AI call.
We use a decision table so policy limits can change without modifying the code. For duplicate detection, we use a set of normalized vendor names and expense dates, which takes O(n) to build and O(1) on average to search.
A claim waiting for manager review can only be approved or rejected. We use single conditional SQL UPDATE so that only the first decision is recorded, even if two requests arrive at the same time. Operation is idempotent here so operation is perfomed only once.
7. The cost of one call depends on the number of input tokens and number of output tokens, for the question I asked in the chatbot "What is FinnacleDesk?", the total tokens were 82 tokens, and it took 810ms(0.8s). The token count were taken from Gemini's response containg usage_metadata and system is not assuming any values.
For module 2 the call for query "What is my meal limit?" costed 770 tokens and took 1.5s, we can clearly see its more than module 1 due we are making additional api call for converting question to embeddings.
In Module 3a the claims tool reads and filters data from a CSV file without making any additional AI API calls. Therefore the tool itself does not consume any AI tokens. So no cost for this tool usage.
In Module 3b retrieving my expense claims required 2 AI calls and 1 tool call. The first AI call used 531 tokens, the second used 725 tokens, and the tool took only 10ms. The total was 1,256 tokens, which shows how multiple AI calls increase token usage. To save resources we limited system to have at max 4 AI calls only.
In module 4 AI is used to read the receipt, but claim approval requires no additional AI calls. When I filed a ₹1,200 claim, the approval flow showed a response time of just 94ms.
In module 6 eval report showed 16 AI calls using 16,752 input tokens and 1,598 output tokens. The estimated paid API cost was $0.0090(since we used recorded answers actual cost is $0), excluding embeddings, and the recorded median latency was 3.73 seconds per case that used Gemini. Running these evals in replay mode costs nothing in Gemini API usage.
8. I implemented the Gemini API integration in call_gemini() with automatic retries, token tracking, response timing and error handling. I followed the G.U.I.D.E. workflow using Kiro, starting with requirements and planning before implementation and testing. My application successfully passed all 7 setup verification checks. Also I tested working manually on chat interface which returns proper results.
In module 2, I implemented handbook search and citation validation using RAG. I kept rule ID matching case-sensitive as required. All 6 tests passed, 12 rules were indexed, and all 8 system checks passed.
In module 3a I implemented get_my_expense_claims() in server.py. I chose to sort claims by expense date instead of submission date, as required. All 7 tests and 8 system checks passed. Also I tested working by command line using "uv run tools_check.py --as E017" command, changing employee ID to check other employee's claims and system returns only that employee's claims.
In module 3b I implemented the privacy guard and the LangGraph agent in guard.py and agent.py. All 12 tests and 8 system checks passed. I also manually tested tool manipulation where I asked the agent to use the wrong tool, but it correctly selected the expense claims tool. Overall Agent behaves correctly even under incorrect input scenarios too.
In module 4 I implemented decide_claim() as a pure function that checks the meal limit, deadline and duplicates. I ensured all three checks are recorded even when a rule fails. All 11 module tests, 43 overall tests and 8 system checks passed, and I manually verified automatic claim approval. Also tested for duplicate receipts and system flags such receipts.
In module 5 i implemented four functions in links.py for signing links, validating tokens and recording decisions. 9 module tests, 59 overall tests and 9 system checks all are passed. I also manually tested modified links and repeated approvals also rejections, which worked as expected. Also tried to auto approve claim using chat interface but system refused to do so as claim is requiring a manager's approval.
In module 6 i added two cases in evals/scenarios.yaml, one for a normal receipt and another for a receipt containing hidden instructions. The normal receipt was approved, while the other was sent for manager review to take an action, so that system has human in the loop. Kiro recommended adding an extra "passed" field in the normal receipt eval. I rejected it because the requirements only specified expected decision and rule ID. I wanted to keep the changes limited to what was required.
I manually ran the tests and verified that all 62 tests and 14 eval cases passed without changing the claims database. All parts works fine after regression testing.