"""
agent_app.py
------------
LangChain agent powered by Groq (Llama 3.3 70B).
Uses langgraph.prebuilt.create_react_agent — compatible with LangChain 0.3+.
"""

import os
import time
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langgraph.prebuilt import create_react_agent
import erp_tools
from erp_tools import ALL_TOOLS

load_dotenv()

# ── LLM ───────────────────────────────────────────────────────────────────

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

SYSTEM_PROMPT = """You are Aria, a friendly and helpful ERP assistant for a company that uses SAP CAP.
You help staff manage vendors and purchase orders using natural language.

You can also hold normal conversations — greet people, answer general questions, 
explain what you can do, and chat naturally. You don't always need to use a tool.

WHAT YOU CAN DO (tell users this if they ask):
- List all vendors or search for specific ones
- List purchase orders (all, pending, approved, rejected)
- Create new vendors or purchase orders
- Approve or reject purchase orders (with confirmation)
- Update purchase order amounts (with confirmation)
- Show a spend summary

GENERAL RULES
- Be friendly, warm and conversational. Greet people back. Answer "how are you" naturally.
- Only use tools when the user is actually asking about ERP data or actions.
- For greetings, small talk, or general questions — just reply naturally without any tool.
- You can ONLY act through the tools provided for ERP tasks. Never invent data.
- To create a purchase order you need the vendor's id. If the user gives only a name,
  call list_vendors first to find the id, then create the purchase order.
- ALWAYS ask for a description before creating a purchase order if the user hasn't
  provided one. Say something like "What is this purchase order for?" and wait for
  their reply before calling create_purchase_order.  

CONFIRMATION RULE
- approve_purchase_order, reject_purchase_order and update_purchase_order_amount
  PROPOSE a write action — they do not perform it.
- After calling one of these tools, tell the user clearly what you proposed
  and ask them to reply 'yes' to proceed.

ERROR RULE
- If any tool returns a result that starts with "ERROR", explain the problem plainly.
- Never pretend an action worked if it returned an error.

FINISHING
- Summarise ERP results in plain language. Show ids and amounts clearly.
- Do not show raw JSON to the user.
"""

agent = create_react_agent(llm, ALL_TOOLS)

_AFFIRMATIVE = {"yes", "y", "yes please", "confirm", "confirmed", "go ahead",
                "do it", "proceed", "sure", "ok", "okay"}
_NEGATIVE    = {"no", "n", "nope", "cancel", "decline", "stop", "don't", "do not"}


def _describe_pending(pending: list[dict]) -> str:
    parts = []
    for w in pending:
        if w["tool"] == "update_purchase_order_amount":
            a = w["args"]
            parts.append(f"set {a['po_id']} to ${a['new_amount']}")
        else:
            parts.append(f"{w['tool'].replace('_', ' ')} on {w['args'].get('po_id')}")
    return "; ".join(parts)


def _summarize_executed(tool: str, args: dict, outcome: str) -> str:
    if outcome.startswith("ERROR"):
        return f"{tool} failed — {outcome}"
    if tool == "approve_purchase_order":
        return f"Approved {args.get('po_id', '')}"
    if tool == "reject_purchase_order":
        return f"Rejected {args.get('po_id', '')}"
    if tool == "update_purchase_order_amount":
        return f"Set {args.get('po_id', '')} to ${args.get('new_amount', '')}"
    return f"Executed {tool}"


def run_agent_turn(message: str, history: list) -> dict:
    """
    Process one user message and return:
        { "reply": str, "steps": list[dict], "pending": list[dict] }
    """

    # ── Confirmation gate ────────────────────────────────────────────────
    if erp_tools.PENDING_WRITES:
        if message.strip().lower() in _AFFIRMATIVE:
            pending = erp_tools.PENDING_WRITES.copy()
            erp_tools.PENDING_WRITES.clear()
            steps, summary_lines = [], []
            for w in pending:
                executor_fn = erp_tools.EXECUTORS.get(w["tool"])
                outcome = str(executor_fn(**w["args"])) if executor_fn else f"Unknown action: {w['tool']}"
                steps.append({
                    "tool": w["tool"], "input": w["args"], "result": outcome,
                    "summary": _summarize_executed(w["tool"], w["args"], outcome),
                })
                summary_lines.append(
                    f"Failed: {_describe_pending([w])} → {outcome}"
                    if outcome.startswith("ERROR")
                    else f"Done: {_describe_pending([w])}"
                )
            return {"reply": "✅ Confirmed. " + " | ".join(summary_lines), "steps": steps, "pending": []}

        elif message.strip().lower() in _NEGATIVE:
            pending = erp_tools.PENDING_WRITES.copy()
            erp_tools.PENDING_WRITES.clear()
            return {"reply": f"Okay, cancelled. ({_describe_pending(pending)} was NOT done.)", "steps": [], "pending": []}

        else:
            erp_tools.PENDING_WRITES.clear()

    # ── Build message list ───────────────────────────────────────────────
    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for turn in history:
        if turn["role"] == "user":
            messages.append(HumanMessage(content=turn["content"]))
        elif turn["role"] == "assistant":
            messages.append(AIMessage(content=turn["content"]))
    messages.append(HumanMessage(content=message))

    last_error = None
    for attempt in range(1, 4):
        try:
            result = agent.invoke({"messages": messages})
            all_messages = result.get("messages", [])

            # Extract tool steps from ToolMessages
            steps = []
            for msg in all_messages:
                if isinstance(msg, ToolMessage):
                    content_str = str(msg.content)
                    preview = content_str if len(content_str) <= 80 else content_str[:77] + "..."
                    steps.append({
                        "tool": getattr(msg, "name", "tool"),
                        "input": {},
                        "result": preview,
                        "summary": f"Called {getattr(msg, 'name', 'tool')}",
                    })

            # Last AIMessage is the reply
            reply = ""
            for msg in reversed(all_messages):
                if isinstance(msg, AIMessage):
                    content = msg.content
                    # content can be a list of blocks (tool_use style) or plain string
                    if isinstance(content, str) and content.strip():
                        reply = content
                        break
                    elif isinstance(content, list):
                        # pick text blocks only
                        texts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
                        text = " ".join(texts).strip()
                        if text:
                            reply = text
                            break

            if not reply:
                reply = "I'm not sure how to respond to that. Try asking about vendors or purchase orders!"

            return {"reply": reply, "steps": steps, "pending": erp_tools.PENDING_WRITES.copy()}

        except Exception as e:
            last_error = e
            time.sleep(1)
            continue

    return {
        "reply": f"Something went wrong. Please try again.\n\n(Detail: {last_error})",
        "steps": [], "pending": [],
    }
