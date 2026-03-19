import streamlit as st # type: ignore
import json
import os
import sqlite3
import pandas as pd
from setup_db import create_database, DB_PATH

st.set_page_config(
    page_title="MCP Database Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

/* ── dark background ── */
.stApp {
    background: #0d1117;
    color: #e6edf3;
}

/* ── sidebar ── */
section[data-testid="stSidebar"] {
    background: #161b22;
    border-right: 1px solid #30363d;
}

/* ── header banner ── */
.header-banner {
    background: linear-gradient(135deg, #1f6feb 0%, #388bfd 50%, #58a6ff 100%);
    border-radius: 12px;
    padding: 28px 36px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.header-banner::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: rgba(255,255,255,0.05);
    border-radius: 50%;
}
.header-banner h1 {
    color: white;
    font-size: 1.8rem;
    font-weight: 700;
    margin: 0 0 6px 0;
}
.header-banner p {
    color: rgba(255,255,255,0.85);
    font-size: 0.95rem;
    margin: 0;
}

/* ── cards ── */
.card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 12px;
}
.card-title {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #8b949e;
    margin-bottom: 8px;
}

/* ── agent step cards ── */
.step-tool {
    background: #0d2137;
    border: 1px solid #1f6feb;
    border-left: 4px solid #388bfd;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 10px 0;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.82rem;
}
.step-answer {
    background: #0a2116;
    border: 1px solid #238636;
    border-left: 4px solid #3fb950;
    border-radius: 8px;
    padding: 16px 20px;
    margin: 10px 0;
}
.step-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.badge-tool { background: #1f6feb33; color: #58a6ff; border: 1px solid #1f6feb; }
.badge-answer { background: #23863633; color: #3fb950; border: 1px solid #238636; }

/* ── example queries ── */
.query-chip {
    display: inline-block;
    background: #1c2128;
    border: 1px solid #30363d;
    border-radius: 20px;
    padding: 5px 14px;
    margin: 4px;
    font-size: 0.82rem;
    cursor: pointer;
    color: #c9d1d9;
    transition: all 0.15s;
}
.query-chip:hover { background: #21262d; border-color: #58a6ff; color: #58a6ff; }

/* ── schema table ── */
.schema-table td, .schema-table th {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.8rem;
}

/* ── dataframe ── */
.stDataFrame { border-radius: 8px; overflow: hidden; }

/* ── input box ── */
.stTextArea textarea {
    background: #161b22 !important;
    border: 1px solid #30363d !important;
    color: #e6edf3 !important;
    border-radius: 8px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
}
.stTextArea textarea:focus {
    border-color: #388bfd !important;
    box-shadow: 0 0 0 3px rgba(56,139,253,0.15) !important;
}

/* ── buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1f6feb, #388bfd);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 10px 24px;
    font-size: 0.9rem;
    transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #388bfd, #58a6ff);
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(56,139,253,0.35);
}

/* ── metrics ── */
[data-testid="metric-container"] {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 14px !important;
}
[data-testid="stMetricValue"] { color: #58a6ff !important; font-size: 1.8rem !important; }
[data-testid="stMetricLabel"] { color: #8b949e !important; font-size: 0.8rem !important; }

/* ── flow diagram ── */
.flow-container {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0;
    flex-wrap: wrap;
    padding: 16px 0;
}
.flow-box {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 12px 20px;
    text-align: center;
    min-width: 120px;
}
.flow-box .icon { font-size: 1.5rem; }
.flow-box .label { font-size: 0.75rem; color: #8b949e; margin-top: 4px; }
.flow-arrow {
    color: #58a6ff;
    font-size: 1.4rem;
    padding: 0 6px;
}
</style>
""", unsafe_allow_html=True)


if not os.path.exists(DB_PATH):
    create_database()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent_logs" not in st.session_state:
    st.session_state.agent_logs = []
if "api_key" not in st.session_state:
    st.session_state.api_key = ""
if "current_log" not in st.session_state:
    st.session_state.current_log = []

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    api_key = st.text_input(
        "OpenAI API Key",
        value=st.session_state.api_key,
        type="password",
        placeholder="sk-...",
        help="Your OpenAI API key — never stored or logged.",
    )
    if api_key:
        st.session_state.api_key = api_key

    model = st.selectbox(
        "Model",
        ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
        index=0,
        help="gpt-4o-mini is fast & cheap; gpt-4o is most capable.",
    )

    st.divider()

    # ── DB Stats ──
    st.markdown("### 📊 Database Stats")
    try:
        conn = sqlite3.connect(DB_PATH)
        tables = ["employees", "projects", "issues", "employee_projects"]
        for t in tables:
            count = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            st.markdown(
                f"<div style='display:flex;justify-content:space-between;"
                f"padding:4px 0;border-bottom:1px solid #21262d;font-size:0.85rem'>"
                f"<span style='color:#8b949e'>{t}</span>"
                f"<span style='color:#58a6ff;font-weight:600'>{count} rows</span></div>",
                unsafe_allow_html=True,
            )
        conn.close()
    except Exception as e:
        st.error(f"DB error: {e}")

    st.divider()

    # ── Architecture ──
    st.markdown("### 🏗️ MCP Architecture")
    st.markdown("""
<div style='font-size:0.82rem;color:#8b949e;line-height:1.8'>
<b style='color:#58a6ff'>User Query</b><br>
&nbsp;&nbsp;&nbsp;↓<br>
<b style='color:#58a6ff'>LLM (OpenAI)</b><br>
&nbsp;&nbsp;&nbsp;↓ tool_calls<br>
<b style='color:#58a6ff'>MCP Server</b><br>
&nbsp;&nbsp;&nbsp;↓ SQL (read-only)<br>
<b style='color:#58a6ff'>SQLite DB</b><br>
&nbsp;&nbsp;&nbsp;↓ rows<br>
<b style='color:#58a6ff'>MCP Server</b><br>
&nbsp;&nbsp;&nbsp;↓ JSON result<br>
<b style='color:#58a6ff'>LLM → Answer</b>
</div>
""", unsafe_allow_html=True)

    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.agent_logs = []
        st.session_state.current_log = []
        st.rerun()


# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-banner">
  <h1>🤖 MCP Database Agent</h1>
  <p>Ask questions in plain English — the agent writes SQL, executes it through MCP, and returns insights.</p>
</div>
""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_chat, tab_schema, tab_flow, tab_raw = st.tabs(
    ["💬 Chat", "🗄️ Schema Explorer", "🔄 How It Works", "🔍 Raw Agent Log"]
)

# ════════════════════════════════════════════
#  TAB 1 — CHAT
# ════════════════════════════════════════════
with tab_chat:
    # Example queries
    st.markdown("**⚡ Example Queries:**")
    examples = [
        "Show all AI department employees",
        "Which projects are currently Active?",
        "List Critical priority open issues",
        "Average salary by department",
        "Who is assigned to the most issues?",
        "Show employees working on LLM Platform",
        "Highest paid employee per department",
        "Count issues by status",
    ]
    cols = st.columns(4)
    for i, ex in enumerate(examples):
        if cols[i % 4].button(ex, key=f"ex_{i}", use_container_width=True):
            st.session_state["prefill"] = ex

    st.divider()

    # Chat history
    chat_area = st.container()
    with chat_area:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"],
                                 avatar="🧑" if msg["role"] == "user" else "🤖"):
                st.markdown(msg["content"])

    # Input
    prefill = st.session_state.pop("prefill", "")
    user_input = st.chat_input(
        "Ask anything about the company database...",
        key="chat_input",
    )
    query = user_input or (prefill if prefill else None)

    if query:
        if not st.session_state.api_key:
            st.error("⚠️ Please enter your OpenAI API key in the sidebar first.")
            st.stop()

        # Show user message
        st.session_state.messages.append({"role": "user", "content": query})
        with chat_area:
            with st.chat_message("user", avatar="🧑"):
                st.markdown(query)

        # Run agent
        with chat_area:
            with st.chat_message("assistant", avatar="🤖"):
                status_box = st.empty()
                answer_box = st.empty()

                collected_log = []

                def on_step(step):
                    collected_log.append(step)
                    if step["type"] == "tool_call":
                        tool = step["tool"]
                        args = step["arguments"]
                        sql_hint = f" → `{args.get('sql','')[:60]}...`" if "sql" in args else ""
                        status_box.markdown(
                            f"🔧 **MCP Tool:** `{tool}`{sql_hint}  \n"
                            f"*(Step {step['step']})*"
                        )
                    elif step["type"] == "final_answer":
                        status_box.empty()
                        answer_box.markdown(step["content"])

                try:
                    from agent import MCPDatabaseAgent
                    agent = MCPDatabaseAgent(
                        api_key=st.session_state.api_key,
                        model=model,
                    )
                    answer = agent.run(query, stream_callback=on_step)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )
                    st.session_state.current_log = collected_log
                    st.session_state.agent_logs.append(
                        {"query": query, "steps": collected_log}
                    )
                except Exception as e:
                    status_box.empty()
                    answer_box.error(f"❌ Agent error: {e}")


# ════════════════════════════════════════════
#  TAB 2 — SCHEMA EXPLORER
# ════════════════════════════════════════════
with tab_schema:
    st.markdown("### 🗄️ Database Schema")

    try:
        conn = sqlite3.connect(DB_PATH)

        tab_names = ["employees", "projects", "issues", "employee_projects"]
        sub_tabs = st.tabs([f"📋 {t}" for t in tab_names])

        for i, table in enumerate(tab_names):
            with sub_tabs[i]:
                # Schema
                cur = conn.cursor()
                cur.execute(f"PRAGMA table_info({table})")
                cols_info = cur.fetchall()
                schema_df = pd.DataFrame(
                    cols_info, columns=["cid", "name", "type", "notnull", "dflt", "pk"]
                )[["name", "type", "pk"]]
                schema_df["pk"] = schema_df["pk"].map({0: "", 1: "🔑"})

                col_s, col_d = st.columns([1, 2])
                with col_s:
                    st.markdown("**Columns**")
                    st.dataframe(schema_df, use_container_width=True, hide_index=True)

                with col_d:
                    st.markdown("**Sample Data**")
                    df = pd.read_sql_query(
                        f"SELECT * FROM {table} LIMIT 8", conn
                    )
                    st.dataframe(df, use_container_width=True, hide_index=True)

        conn.close()
    except Exception as e:
        st.error(f"Error loading schema: {e}")


# ════════════════════════════════════════════
#  TAB 3 — HOW IT WORKS
# ════════════════════════════════════════════
with tab_flow:
    st.markdown("### 🔄 MCP Architecture & Agent Flow")

    st.markdown("""
<div class="card">
  <div class="card-title">MCP Connector Flow</div>
  <div class="flow-container">
    <div class="flow-box"><div class="icon">🧑</div><div class="label">User</div></div>
    <div class="flow-arrow">→</div>
    <div class="flow-box"><div class="icon">💬</div><div class="label">Streamlit UI</div></div>
    <div class="flow-arrow">→</div>
    <div class="flow-box"><div class="icon">🤖</div><div class="label">OpenAI LLM</div></div>
    <div class="flow-arrow">→</div>
    <div class="flow-box" style="border-color:#1f6feb"><div class="icon">🔌</div><div class="label">MCP Server</div></div>
    <div class="flow-arrow">→</div>
    <div class="flow-box"><div class="icon">🗄️</div><div class="label">SQLite DB</div></div>
  </div>
</div>
""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
<div class="card">
<div class="card-title">🔌 MCP Tools Exposed</div>

<b style='color:#58a6ff'>get_schema</b><br>
<span style='color:#8b949e;font-size:0.85rem'>Returns all table names, columns & types.<br>Called first to orient the LLM.</span><br><br>

<b style='color:#58a6ff'>execute_query</b><br>
<span style='color:#8b949e;font-size:0.85rem'>Runs a validated SELECT statement.<br>Only read-only SQL is permitted.</span><br><br>

<b style='color:#58a6ff'>get_table_sample</b><br>
<span style='color:#8b949e;font-size:0.85rem'>Returns N rows from a table.<br>Useful for data inspection.</span>
</div>
""", unsafe_allow_html=True)

    with col2:
        st.markdown("""
<div class="card">
<div class="card-title">🔁 ReAct Agent Loop</div>

<b style='color:#3fb950'>Step 1 — Reason</b><br>
<span style='color:#8b949e;font-size:0.85rem'>LLM decides what data it needs.</span><br><br>

<b style='color:#3fb950'>Step 2 — Act (Tool Call)</b><br>
<span style='color:#8b949e;font-size:0.85rem'>LLM emits a tool_call → MCP handles it.</span><br><br>

<b style='color:#3fb950'>Step 3 — Observe</b><br>
<span style='color:#8b949e;font-size:0.85rem'>Tool result added back to context.</span><br><br>

<b style='color:#3fb950'>Step 4 — Repeat / Answer</b><br>
<span style='color:#8b949e;font-size:0.85rem'>Loops until final answer is ready.</span>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div class="card">
<div class="card-title">🔒 Security Design</div>
<span style='color:#8b949e;font-size:0.88rem'>
• The LLM <b style='color:#e6edf3'>never</b> receives DB credentials — only JSON tool results.<br>
• <b style='color:#e6edf3'>mcp_server.py</b> enforces read-only access via regex validation before any SQL executes.<br>
• Table names are sanitised to prevent injection even in helper queries.<br>
• The DB connection is opened and closed per request (no persistent handles exposed).
</span>
</div>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════
#  TAB 4 — RAW AGENT LOG
# ════════════════════════════════════════════
with tab_raw:
    st.markdown("### 🔍 Agent Step-by-Step Log")

    if not st.session_state.current_log:
        st.info("Run a query in the Chat tab to see the agent's reasoning steps here.")
    else:
        for step in st.session_state.current_log:
            if step["type"] == "tool_call":
                st.markdown(f"""
<div class="step-tool">
<span class="step-badge badge-tool">Step {step['step']} · MCP Tool Call</span><br>
<b style='color:#58a6ff'>🔧 {step['tool']}</b><br>
""", unsafe_allow_html=True)
                if step["arguments"]:
                    st.markdown("**Arguments:**")
                    st.json(step["arguments"])
                result = step["result"]
                rows = result.get("rows", [])
                if rows:
                    st.markdown(f"**Result:** `{result.get('count', len(rows))} rows`")
                    st.dataframe(
                        pd.DataFrame(rows[:10]),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.markdown("**Result:**")
                    st.json(result)

            elif step["type"] == "final_answer":
                st.markdown(f"""
<div class="step-answer">
<span class="step-badge badge-answer">Step {step['step']} · Final Answer</span>
</div>
""", unsafe_allow_html=True)
                st.markdown(step["content"])

    # Past sessions
    if len(st.session_state.agent_logs) > 1:
        st.divider()
        st.markdown("### 📚 Past Sessions")
        for i, session in enumerate(reversed(st.session_state.agent_logs[:-1])):
            with st.expander(f"Query: {session['query'][:60]}..."):
                for s in session["steps"]:
                    if s["type"] == "tool_call":
                        st.markdown(f"**Step {s['step']}** — `{s['tool']}` {json.dumps(s['arguments'])[:80]}")
                    else:
                        st.markdown(f"**Final:** {s['content'][:200]}...")
