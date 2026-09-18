"""Round-trip the live stdio server with the optional official MCP client."""

import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable,
                                   args=["-m", "abyss", "mcp", "cases/echo.json"],
                                   env={"PYTHONPATH": os.environ.get("PYTHONPATH", "")})
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            assert {tool.name for tool in (await client.list_tools()).tools} == {
                "explore", "preview_probe", "describe_case"}
            info = await client.call_tool("describe_case", {})
            assert info.structuredContent["budget"] == 3
            args = {"question": "archive", "observations": {}}
            answer = await client.call_tool("explore", args)
            assert answer.structuredContent["policy"]["probe"] == "ping"
            halves = await client.call_tool("preview_probe", {**args, "probe": "ping"})
            assert halves.structuredContent["yes"]["policy"]["probe"] == "disk_i"
            assert halves.structuredContent["no"]["policy"]["probe"] == "disk_n"
            bad = await client.call_tool("explore", {**args, "observations": {"ping": "yes"}})
            assert bad.isError
            print("ABYSS stdio client and server passed")


if __name__ == "__main__":
    asyncio.run(main())
