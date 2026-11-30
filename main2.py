
import asyncio
import json
import os

import streamlit as st
from dotenv import load_dotenv

from fastmcp import Client
from langchain_groq import ChatGroq
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage,
    SystemMessage,
)
from langchain_core.tools import StructuredTool
from pydantic import create_model

load_dotenv()

# ==================================================
# CONFIG
# ==================================================

MATH_SERVER = {
    "command": r"C:\Users\Rahul gupta\.local\bin\uv.exe",
    "args": [
        "run",
        "--no-sync",
        "fastmcp",
        "run",
        "main.py",
    ],
    "transport": "stdio",
    "cwd": r"C:\Users\Rahul gupta\OneDrive\Documents\MCP_MATH_LOCAL_SERVER",
}

EXPENSE_URL = "https://aware-pink-hummingbird.fastmcp.app/mcp"

SYSTEM_PROMPT = """
You are an assistant with access to Math and Expense MCP tools.

Use tools when relevant.
Do not narrate tool execution or provide filler status messages.
After executing tools, provide a concise and useful final answer.
Never claim a tool succeeded unless its result confirms it.
"""


# ==================================================
# CREATE FRESH CLIENTS
# ==================================================

def create_clients():

    math_client = Client(
        {
            "mcpServers": {
                "math": MATH_SERVER
            }
        }
    )

    # Remote MCP client without OAuth
    expense_client = Client(EXPENSE_URL)

    return math_client, expense_client


# ==================================================
# SCHEMA CONVERSION
# ==================================================

def schema_type(schema):

    name = schema.get("type", "string")

    if name == "integer":
        return int

    if name == "number":
        return float

    if name == "boolean":
        return bool

    if name == "array":
        return list

    if name == "object":
        return dict

    return str


def create_tool_model(tool):

    schema = getattr(tool, "inputSchema", None) or {}

    properties = schema.get("properties", {})
    required = schema.get("required", [])

    fields = {}

    for field_name, field_schema in properties.items():

        field_type = schema_type(field_schema)

        if field_name in required:
            fields[field_name] = (field_type, ...)
        else:
            fields[field_name] = (field_type, None)

    model_name = f"{tool.name.replace('-', '_')}_Args"

    return create_model(
        model_name,
        **fields
    )


# ==================================================
# RESULT CONVERSION
# ==================================================

def result_to_string(result):

    if hasattr(result, "model_dump"):

        result_data = result.model_dump()

    else:

        result_data = str(result)

    return json.dumps(
        result_data,
        ensure_ascii=False,
        default=str,
    )


# ==================================================
# MCP TOOL WRAPPER
# ==================================================

def make_langchain_tool(client, mcp_tool, prefix):

    tool_name = f"{prefix}_{mcp_tool.name}"

    args_model = create_tool_model(mcp_tool)

    async def tool_function(**kwargs):

        # Remove optional None arguments
        kwargs = {
            key: value
            for key, value in kwargs.items()
            if value is not None
        }

        result = await client.call_tool(
            mcp_tool.name,
            kwargs,
        )

        return result_to_string(result)

    return StructuredTool.from_function(
        coroutine=tool_function,
        name=tool_name,
        description=mcp_tool.description or tool_name,
        args_schema=args_model,
    )


# ==================================================
# FETCH TOOLS
# ==================================================

async def get_all_tools(math_client, expense_client):

    math_tools = await math_client.list_tools()

    expense_tools = await expense_client.list_tools()

    converted_tools = []

    for tool in math_tools:

        converted_tools.append(
            make_langchain_tool(
                math_client,
                tool,
                "math",
            )
        )

    for tool in expense_tools:

        converted_tools.append(
            make_langchain_tool(
                expense_client,
                tool,
                "expense",
            )
        )

    return converted_tools


# ==================================================
# PROCESS QUERY
# ==================================================

async def process_query(user_text):

    # Fresh clients for every query
    math_client, expense_client = create_clients()

    # Nested connection management
    async with math_client:

        async with expense_client:

            tools = await get_all_tools(
                math_client,
                expense_client,
            )

            tool_by_name = {
                tool.name: tool
                for tool in tools
            }

            llm_with_tools = st.session_state.llm.bind_tools(tools)

            st.session_state.history.append(
                HumanMessage(content=user_text)
            )

            # First LLM call
            response = await llm_with_tools.ainvoke(
                st.session_state.history
            )

            # Execute tool calls until final response
            while getattr(response, "tool_calls", None):

                st.session_state.history.append(response)

                tool_messages = []

                for tc in response.tool_calls:

                    tool_name = tc["name"]
                    tool_args = tc.get("args") or {}
                    tool_call_id = tc["id"]

                    tool = tool_by_name.get(tool_name)

                    if tool is None:

                        tool_result = (
                            f"Tool not found: {tool_name}"
                        )

                    else:

                        try:

                            tool_result = await tool.ainvoke(
                                tool_args
                            )

                        except Exception as e:

                            tool_result = (
                                f"Tool execution failed: {str(e)}"
                            )

                    tool_messages.append(
                        ToolMessage(
                            content=str(tool_result),
                            tool_call_id=tool_call_id,
                        )
                    )

                st.session_state.history.extend(
                    tool_messages
                )

                # Model continues with tool bindings
                response = await llm_with_tools.ainvoke(
                    st.session_state.history
                )

            # Final response
            answer = response.content or ""

            st.session_state.history.append(
                AIMessage(content=answer)
            )

            return answer


# ==================================================
# STREAMLIT UI
# ==================================================

st.set_page_config(
    page_title="MCP Assistant",
    page_icon="🧰",
    layout="centered",
)

st.title("🧰 MCP Assistant")

st.caption(
    "Groq AI | Local Math MCP | Remote Expense MCP"
)


# ==================================================
# INITIALIZE LLM & CHAT
# ==================================================

if "initialized" not in st.session_state:

    st.session_state.llm = ChatGroq(
        model="openai/gpt-oss-120b",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2,
    )

    st.session_state.history = [
        SystemMessage(content=SYSTEM_PROMPT)
    ]

    st.session_state.initialized = True


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.header("MCP Connections")

    st.success("Math MCP — Local STDIO")

    st.success("Expense MCP — Remote HTTP (No OAuth)")

    if st.button("Clear Chat", use_container_width=True):

        st.session_state.history = [
            SystemMessage(content=SYSTEM_PROMPT)
        ]

        st.rerun()


# ==================================================
# DISPLAY CHAT HISTORY
# ==================================================

for msg in st.session_state.history:

    if isinstance(msg, HumanMessage):

        with st.chat_message("user"):

            st.markdown(msg.content)

    elif isinstance(msg, AIMessage):

        # Skip intermediate tool-call messages
        if getattr(msg, "tool_calls", None):
            continue

        with st.chat_message("assistant"):

            st.markdown(msg.content or "")


# ==================================================
# USER INPUT
# ==================================================

user_text = st.chat_input("Ask something...")

if user_text:

    with st.chat_message("user"):

        st.markdown(user_text)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                answer = asyncio.run(
                    process_query(user_text)
                )

                st.markdown(answer)

            except Exception as e:

                st.error(
                    f"Error: {str(e)}"
                )
