import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.types import CallToolResult


def result_data(result: CallToolResult) -> dict | None:
    if result.is_error or result.structured_content is None:
        message = "\n".join(item.text for item in result.content if item.type == "text")
        print(message or "The MCP tool returned no structured result.", file=sys.stderr)
        return None
    return result.structured_content


async def demo(query: str) -> int:
    server = Path(__file__).resolve().parent / "server" / "main.py"
    params = StdioServerParameters(command=sys.executable, args=["-B", str(server)])
    if user_agent := os.getenv("OPEN_LIBRARY_USER_AGENT"):
        params.env = {"OPEN_LIBRARY_USER_AGENT": user_agent}

    async with Client(params, read_timeout_seconds=40) as client:
        tools = await client.list_tools()
        print("MCP tools:", ", ".join(tool.name for tool in tools.tools))

        matches = result_data(await client.call_tool("search_books", {"query": query, "limit": 1}))
        if matches is None:
            return 1
        print(json.dumps(matches, ensure_ascii=False, indent=2))
        if not matches["books"]:
            print("No matching works.")
            return 0

        # Leave room between requests for Open Library's unidentified-client limit.
        await asyncio.sleep(1.1)
        work_id = matches["books"][0]["work_id"]
        details = result_data(await client.call_tool("get_book_details", {"work_id": work_id}))
        if details is None:
            return 1
        print(json.dumps(details, ensure_ascii=False, indent=2))
        return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Try both Open Library tools over MCP STDIO.")
    parser.add_argument("query", nargs="?", default="the hobbit")
    sys.exit(asyncio.run(demo(parser.parse_args().query)))
