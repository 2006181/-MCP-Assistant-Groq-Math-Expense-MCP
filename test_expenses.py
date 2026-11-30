import asyncio
from fastmcp import Client

client = Client(
    "https://aware-pink-hummingbird.fastmcp.app/mcp",
    auth="oauth"
)

async def main():
    print("Connecting to MCP server...")

    async with client:
        print("Connected successfully!")

        tools = await client.list_tools()

        for tool in tools:
            print(tool)

if __name__ == "__main__":
    asyncio.run(main())