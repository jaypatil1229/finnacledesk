"""Quick script to check the tool schema."""
import asyncio
import json
from mcp_runtime import run_with_mcp


async def get_tool_schema(session):
    tools = await session.list_tools()
    for tool in tools.tools:
        if tool.name == "get_my_expense_claims":
            print(f"Tool: {tool.name}")
            print(f"Input Schema: {json.dumps(tool.inputSchema, indent=2)}")
            return tool.inputSchema


schema = run_with_mcp(get_tool_schema)
