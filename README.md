# 🧰 MCP Assistant — Groq + Math & Expense MCP

An AI-powered MCP Assistant built using **Streamlit, Groq and Model Context Protocol (MCP)**. It connects a local Math MCP server and a remote Expense MCP server, allowing the LLM to interact with tools and execute tasks through natural language.

## 🚀 Features

- 🤖 **Groq LLM Integration** — Powered by `openai/gpt-oss-120b`
- 🔢 **Math MCP Server** — Connects to a locally running MCP server using STDIO
- 💰 **Expense MCP Server** — Connects to a remote MCP server using HTTP
- 🔧 **Tool Calling** — Dynamically retrieves MCP tools and converts them into LangChain tools
- 🔄 **Multi-step Tool Execution** — Supports consecutive tool calls
- 💬 **Interactive Chat Interface** — Built with Streamlit
- 🧹 **Clear Chat** — Reset the conversation anytime

## 🛠️ Tech Stack

- Python
- Streamlit
- Groq
- LangChain
- FastMCP
- Model Context Protocol (MCP)
- Pydantic
- python-dotenv

## 📂 Project Structure

```text
MCP_CLIENT/
│
├── main2.py
├── requirements.txt
├── .env
└── README.md
```

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/2006181/-MCP-Assistant-Groq-Math-Expense-MCP.git
cd YOUR_REPOSITORY
```

### 2. Create a Virtual Environment

Using `uv`:

```bash
uv venv
```

Activate it in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
uv pip install -r requirements.txt
```

## 🔑 Environment Variables

Create a `.env` file in the project directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from:

https://console.groq.com/keys

## 🔌 MCP Server Configuration

### Math MCP Server

The application connects to a local Math MCP server using STDIO transport.

Update the following configuration in `main2.py` according to your local setup:

- `uv.exe` path
- Math MCP server directory
- `main.py` location

### Expense MCP Server

The application connects to a remote Expense MCP server through its MCP endpoint using HTTP.

Update the remote endpoint in `main2.py`:

```python
EXPENSE_URL = "YOUR_REMOTE_MCP_ENDPOINT"
```

The remote server must permit the authentication method used by the client. A server requiring OAuth or other authentication cannot be accessed anonymously merely by removing authentication from the client.

## ▶️ Run the Application

```bash
uv run streamlit run main2.py
```

The application will open in your browser.

## 💡 Example Queries

### Math MCP

- Calculate 25 multiplied by 48.
- Divide 144 by 12.
- Calculate the square root of 256.

### Expense MCP

- Add an expense of ₹500 for food.
- Show my recent expenses.
- Summarize my expenses.
- List my recorded transactions.

*Expense examples depend on the tools exposed by your connected Expense MCP server.*

## 📸 MCP Assistant Preview

<p align="center">
  <img src="Screenshot%202026-11-30%20225759.png" width="100%" alt="MCP Assistant Screenshot">
</p>

## 🧠 How It Works

```mermaid
flowchart TD
    A[User Input] --> B[Streamlit Interface]
    B --> C[Groq LLM]
    C --> D{Tool Required?}
    D -->|Yes| E[MCP Tool Selection]
    E --> F[Math MCP - STDIO]
    E --> G[Expense MCP - HTTP]
    F --> H[Tool Result]
    G --> H
    H --> C
    D -->|No| I[Final Response]
    C --> I
    I --> B
```

1. The user submits a query through the Streamlit interface.
2. Groq analyzes the query and determines whether an MCP tool is needed.
3. Available MCP tools are dynamically converted into LangChain tools.
4. The selected tool is executed through the appropriate MCP client.
5. Tool results are sent back to the LLM.
6. The assistant generates the final response.

## 🔐 Security

- Store API keys in environment variables.
- Never commit `.env` files.
- Use `.gitignore` to protect credentials.
- Only connect to trusted MCP servers.
- Remote MCP server authentication and access controls should be configured appropriately.

## 📌 Future Improvements

- Improved MCP connection management
- More MCP server integrations
- Expense analytics and visualizations
- Persistent conversation history
- Enhanced UI and tool execution monitoring

## 👨‍💻 Author

**Rahul Gupta**

AI/ML Developer | GenAI | Agentic AI | MCP

GitHub: https://github.com/2006181

---

Built with Python, Groq, Streamlit, LangChain and MCP.
