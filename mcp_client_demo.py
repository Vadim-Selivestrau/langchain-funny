import asyncio
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BASE_DIR = Path(__file__).resolve().parent
SERVER_PATH = BASE_DIR / "mcp_server.py"


async def main():
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "--project", str(BASE_DIR), str(SERVER_PATH)],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()


            tools = await session.list_tools()
            
            print("Инструменты:", [t.name for t in tools.tools])
            querry = "столица франции"
            k = -5
            tool_res = await session.call_tool("search_notes", arguments={"query": querry, "k":k})
            print(tool_res)


            


if __name__ == "__main__":
    asyncio.run(main())