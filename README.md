# MCP Dummy DB — Agentic Data Retrieval POC

A fully working demo showing how **MCP (Model Context Protocol)** acts as a secure
connector layer between an OpenAI LLM and a SQLite database, with a Streamlit UI.

User Query
    │
    ▼
Streamlit UI (app.py)
    │
    ▼
OpenAI LLM  ←──── System Prompt + MCP Tool Definitions
    │  tool_calls (get_schema / execute_query / get_table_sample)
    ▼
MCP Server (mcp_server.py)   ← SECURITY BOUNDARY
    │  validated SQL only (SELECT / WITH)
    ▼
SQLite Database (company.db)
    │  JSON rows
    ▼
MCP Server → LLM → Natural language answer
```

**Key principle**: The LLM *never* touches the database directly.
It only sees tool definitions and JSON results. DB credentials are never in the prompt.

---

##  File Structure

```
mcp_db_project/
├── app.py            # Streamlit UI
├── agent.py          # ReAct agentic loop (reason → act → observe)
├── mcp_server.py     # MCP connector — only file that touches SQLite
├── setup_db.py       # Creates & seeds company.db
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Streamlit app
```bash
streamlit run app.py
```

### 3. Enter your OpenAI API key in the sidebar, then ask questions!

---

## Database Schema

| Table              | Description                              |
|--------------------|------------------------------------------|
| `employees`        | 12 employees across AI, Eng, HR, Finance |
| `projects`         | 6 projects with status & budget          |
| `issues`           | 8 issues with priority & assignment      |
| `employee_projects`| Many-to-many: who works on what          |

---

## MCP Tools

| Tool               | Description                                      |
|--------------------|--------------------------------------------------|
| `get_schema`       | Returns full DB schema (tables + columns)        |
| `execute_query`    | Runs a validated SELECT query, returns JSON rows |
| `get_table_sample` | Returns first N rows of a named table            |

---

## Agent Workflow (ReAct Pattern)

1. **Reason** — LLM understands the user query
2. **Act** — LLM emits `tool_calls` (MCP tool invocations)
3. **Observe** — Tool results returned as JSON into context
4. **Repeat** — More tool calls if needed (up to 10 steps)
5. **Answer** — LLM synthesises a final markdown response

---

## Security Design

- DB credentials are **not** in any prompt or LLM context
- `mcp_server.py` enforces **read-only** access via regex before SQL executes
- Table names are **sanitised** to prevent injection
- Connection is opened/closed per request (no persistent handles)

---

## Example Queries

- `Show all employees in the AI department`
- `Which projects are Active and what are their budgets?`
- `List all Critical priority open issues`
- `What is the average salary by department?`
- `Who is assigned to the most issues?`
- `Show employees working on the LLM Platform project`
- `Find the highest paid employee in each department`

---

## How to Extend

- **Add tables**: Edit `setup_db.py` and run it again
- **Add tools**: Add a new entry to `MCP_TOOLS` in `mcp_server.py` and implement the handler
- **Switch DB**: Replace `sqlite3` in `mcp_server.py` with `psycopg2` for PostgreSQL
- **Switch LLM**: Replace `OpenAI` client in `agent.py` with Anthropic/Gemini SDK
