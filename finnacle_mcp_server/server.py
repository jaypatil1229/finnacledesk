"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Empty input model - this tool takes no parameters."""
    model_config = {"extra": "forbid"}


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Retrieve expense claims for the requesting employee.

    Input: Takes no input parameters. The employee identity comes from the system, not from the AI model.

    Returns: A JSON array of expense claim objects for the requesting employee, sorted by expense_date
    (newest first). Each claim object contains:
    - claim_id: string, the unique claim identifier (e.g., "EXP-0033")
    - employee_id: string, the employee who submitted the claim (e.g., "E017")
    - expense_date: string, date of the expense in YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: string, where the expense was incurred (e.g., "The Bay Leaf")
    - category: string, type of expense (e.g., "client_entertainment", "meal", "local_conveyance")
    - amount: integer, expense amount in rupees (e.g., 4200)
    - status: string, approval status (e.g., "pending", "approved")
    - decided_by: string, who approved/rejected the claim (may be empty for pending claims)
    - submitted_on: string, date claim was submitted in YYYY-MM-DD format (e.g., "2026-12-08")

    Returns an empty array [] if the employee has no claims.
    """
    # Extract asker from request metadata
    asker = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker:
        raise ValueError("No asker_id found in request meta")
    
    logger.info("get_my_expense_claims called by %s", asker)
    
    # Read CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Filter claims for the requesting employee
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker]
    
    # Sort by expense_date descending (newest first)
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Convert amount to integer
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])
    
    return json.dumps(my_claims, ensure_ascii=False)

