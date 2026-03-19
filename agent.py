import json
import os
from openai import OpenAI # type: ignore
from mcp_server import MCP_TOOLS, handle_tool_call

SYSTEM_PROMPT = """You are an intelligent database analyst agent with access to a company SQLite database via MCP (Model Context Protocol) tools.

## Your Workflow (ReAct pattern)
1. **Reason**: Think about what information you need and which tool to call first.
2. **Act**: Call the appropriate MCP tool (get_schema, execute_query, get_table_sample).
3. **Observe**: Examine the tool result.
4. **Repeat** steps 1-3 as needed until you have enough data.
5. **Answer**: Provide a clear, well-formatted final answer with insights.

## Rules
- ALWAYS call get_schema first if you are unsure of the table structure.
- Write clean, efficient SQLite-compatible SQL (use JOIN, GROUP BY, subqueries freely).
- Only SELECT queries are permitted — you cannot modify data.
- When displaying results, use markdown tables for tabular data.
- Add brief analytical insights after presenting data (e.g., "Notice that...", "This suggests...").
- If a query returns 0 rows, explain why and suggest alternatives.

## Available Tables
employees, projects, issues, employee_projects
"""


class MCPDatabaseAgent:
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.conversation_history = []
        self.agent_log = []         # tracks every step for the Streamlit UI

    def reset(self):
        self.conversation_history = []
        self.agent_log = []

    def run(self, user_query: str, stream_callback=None) -> str:
        """
        Main agentic loop.
        stream_callback(step_dict) is called after each step so Streamlit
        can update the UI incrementally.
        """
        self.agent_log = []

        # Add user message
        self.conversation_history.append({"role": "user", "content": user_query})

        step_num = 0
        max_steps = 10   # safety cap

        while step_num < max_steps:
            step_num += 1

            # ── Call the LLM ──────────────────────────────────────────────
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}]
                         + self.conversation_history,
                tools=MCP_TOOLS,
                tool_choice="auto",
            )

            message = response.choices[0].message
            finish_reason = response.choices[0].finish_reason

            # ── Tool call branch ──────────────────────────────────────────
            if finish_reason == "tool_calls" and message.tool_calls:
                # Add assistant message with tool calls to history
                self.conversation_history.append(message)

                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    try:
                        arguments = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        arguments = {}

                    #  MCP call — DB access happens here (not in this file)
                    tool_result = handle_tool_call(tool_name, arguments)

                    step = {
                        "step": step_num,
                        "type": "tool_call",
                        "tool": tool_name,
                        "arguments": arguments,
                        "result": tool_result,
                    }
                    self.agent_log.append(step)
                    if stream_callback:
                        stream_callback(step)

                    # Add tool result to conversation
                    self.conversation_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(tool_result),
                    })

            # ── Final answer branch ───────────────────────────────────────
            elif finish_reason == "stop":
                final_answer = message.content or ""
                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_answer,
                })

                step = {
                    "step": step_num,
                    "type": "final_answer",
                    "content": final_answer,
                }
                self.agent_log.append(step)
                if stream_callback:
                    stream_callback(step)

                return final_answer

            else:
                # Unexpected finish reason
                break

        return "Agent reached maximum steps without a final answer."
