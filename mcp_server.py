import sqlite3
import json
import os
import re
from typing import Any

DB_PATH = os.path.join(os.path.dirname(__file__), "company.db")

ALLOWED_STATEMENTS = re.compile(r"^\s*(SELECT|WITH)\b", re.IGNORECASE)


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row        # returns dict-like rows
    return conn


MCP_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_schema",
            "description": (
                "Returns the full database schema: all table names, column names, "
                "and data types. Call this FIRST before writing any SQL."
            ),
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "execute_query",
            "description": (
                "Executes a read-only SQL SELECT query against the company database "
                "and returns the results as a JSON array. "
                "Only SELECT / WITH statements are permitted."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {
                        "type": "string",
                        "description": "A valid SQLite SELECT statement.",
                    }
                },
                "required": ["sql"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_table_sample",
            "description": "Returns the first N rows of a given table for inspection.",
            "parameters": {
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": "Name of the table to sample.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of rows to return (default 5).",
                        "default": 5,
                    },
                },
                "required": ["table_name"],
            },
        },
    },
]



def handle_tool_call(tool_name: str, arguments: dict) -> Any:
    
    if tool_name == "get_schema":
        return _get_schema()

    elif tool_name == "execute_query":
        sql = arguments.get("sql", "").strip()
        if not ALLOWED_STATEMENTS.match(sql):
            return {"error": "Only SELECT / WITH statements are allowed."}
        return _run_query(sql)

    elif tool_name == "get_table_sample":
        table = arguments.get("table_name", "")
        limit = int(arguments.get("limit", 5))
        safe_table = re.sub(r"[^a-zA-Z0-9_]", "", table)   # sanitise
        return _run_query(f"SELECT * FROM {safe_table} LIMIT {limit}")

    else:
        return {"error": f"Unknown tool: {tool_name}"}


def _get_schema() -> dict:
    conn = _connect()
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row["name"] for row in cur.fetchall()]

    schema = {}
    for table in tables:
        cur.execute(f"PRAGMA table_info({table})")
        columns = [
            {"name": col["name"], "type": col["type"], "pk": bool(col["pk"])}
            for col in cur.fetchall()
        ]
        schema[table] = columns

    conn.close()
    return {"tables": tables, "schema": schema}


def _run_query(sql: str) -> dict:
    try:
        conn = _connect()
        cur = conn.cursor()
        cur.execute(sql)
        rows = [dict(row) for row in cur.fetchall()]
        conn.close()
        return {"rows": rows, "count": len(rows)}
    except sqlite3.Error as e:
        return {"error": str(e)}
