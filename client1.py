import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import ToolMessage
import json

load_dotenv()


SERVERS = {
    "math": {
        "transport": "stdio",
        "command": "C:\\Users\\Rahul gupta\\.local\\bin\\uv.exe",
        "args": [
            "run",
            "--no-sync",
            "fastmcp",
            "run",
            "main.py"
        ],
        "cwd": "C:\\Users\\Rahul gupta\\OneDrive\\Documents\\MCP_MATH_LOCAL_SERVER"
    },
    "expense": {
        "transport": "streamable_http",
        "url": "https://aware-pink-hummingbird.fastmcp.app/mcp"
    }
}


async def main():
    
    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools()


    named_tools = {}
    for tool in tools:
        named_tools[tool.name] = tool

    print("Available tools:", named_tools.keys())

    llm = ChatGoogleGenerativeAI(
    model="gemini-4-hydrogen"
    )

    llm_with_tools = llm.bind_tools(tools)

    prompt = "Draw a triangle rotating in place using the manim tool."
    response = await llm_with_tools.ainvoke(prompt)

    if not getattr(response, "tool_calls", None):
        print("\nLLM Reply:", response.content)
        return

    tool_messages = []
    for tc in response.tool_calls:
        selected_tool = tc["name"]
        selected_tool_args = tc.get("args") or {}
        selected_tool_id = tc["id"]

        result = await named_tools[selected_tool].ainvoke(selected_tool_args)
        tool_messages.append(ToolMessage(tool_call_id=selected_tool_id, content=json.dumps(result)))
        

    final_response = await llm_with_tools.ainvoke([prompt, response, *tool_messages])
    print(f"Final response: {final_response.content}")


if __name__ == '__main__':
    asyncio.run(main())