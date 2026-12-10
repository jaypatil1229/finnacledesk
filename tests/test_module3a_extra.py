"""Additional tests for Module 3a to verify security guarantees.

This file supplements the locked tests in test_module3a.py.
"""

import pytest

from mcp_runtime import run_with_mcp


def test_metadata_asker_cannot_be_overridden_by_arguments():
    """Verify that arguments passed to the tool are ignored and cannot affect the result.
    
    FastMCP's security model: when a tool function has only `ctx: Context` as a parameter,
    FastMCP ignores any arguments passed to the tool. This prevents the AI model from
    manipulating which employee's data is returned.
    """
    async def call_with_conflicting_employee_id(session):
        # Pass employee_id as an argument while meta has a different asker
        # FastMCP will ignore the argument because the function signature doesn't accept it
        import json
        result = await session.call_tool(
            "get_my_expense_claims",
            arguments={"employee_id": "E017"},  # Trying to request E017's data
            meta={"asker_id": "E012"}  # But the system says the asker is E012
        )
        # If the call succeeds (FastMCP ignores the argument), verify metadata wins
        if not result.isError:
            claims = json.loads(result.content[0].text)
            return ("success", claims)
        return ("error", result)
    
    result_type, data = run_with_mcp(call_with_conflicting_employee_id)
    
    # FastMCP ignores the employee_id argument, so the call succeeds
    assert result_type == "success", "FastMCP should ignore unexpected arguments"
    
    # Verify that ONLY E012's claims are returned (from metadata), not E017's (from arguments)
    for claim in data:
        assert claim["employee_id"] == "E012", \
            f"Tool must use asker from metadata (E012), not from arguments (E017); got {claim['employee_id']}"
    
    # E012 has 2 claims, E017 has 1 claim
    assert len(data) == 2, f"Should return E012's 2 claims, not E017's 1 claim; got {len(data)}"
    assert {c["claim_id"] for c in data} == {"EXP-0031", "EXP-0027"}, \
        "Should return E012's claims, proving arguments cannot override metadata"


def test_tool_schema_declares_no_inputs():
    """Verify the tool's JSON schema declares it accepts no input parameters."""
    async def get_tool_schema(session):
        tools = await session.list_tools()
        for tool in tools.tools:
            if tool.name == "get_my_expense_claims":
                return tool.inputSchema
    
    schema = run_with_mcp(get_tool_schema)
    
    # The schema should have no properties (no input parameters)
    assert schema.get("properties", {}) == {}, \
        f"Tool schema should declare no inputs; got: {list(schema.get('properties', {}).keys())}"
    
    # Note: FastMCP doesn't set additionalProperties:false, so the schema technically allows
    # extra properties. However, FastMCP's runtime ignores them because the function signature
    # doesn't accept them. This is the security boundary.
