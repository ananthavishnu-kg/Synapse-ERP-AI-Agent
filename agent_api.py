"""
agent_api.py
------------
FastAPI server that:
  1. Exposes the agent as /api/chat (browsers can't run Python directly)
  2. Exposes /api/state for the live data panel (vendors, POs, summary)
  3. Serves the static dashboard at /

Run locally:
    uvicorn agent_api:app --reload --port 8001
Then open: http://127.0.0.1:8001
"""

import os
import json
from datetime import datetime, timezone
from collections import defaultdict
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from agent_app import run_agent_turn
import erp_tools

app = FastAPI(title="ERP Agent API")

PER_IP_DAILY_LIMIT = int(os.getenv("PER_IP_DAILY_LIMIT", "6"))
GLOBAL_DAILY_LIMIT = int(os.getenv("GLOBAL_DAILY_LIMIT", "20"))

_turn_counts_by_ip: dict[tuple[str, str], int] = defaultdict(int)
_global_turn_counts: dict[str, int] = defaultdict(int)


def _today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _check_rate_limit(client_ip: str) -> str | None:
    today = _today()
    if _global_turn_counts[today] >= GLOBAL_DAILY_LIMIT:
        return ("This demo has reached its shared daily usage limit. "
                "Please check back tomorrow.")
    if _turn_counts_by_ip[(today, client_ip)] >= PER_IP_DAILY_LIMIT:
        return (f"You've reached the limit of {PER_IP_DAILY_LIMIT} messages per day. "
                f"Please check back tomorrow.")
    _global_turn_counts[today] += 1
    _turn_counts_by_ip[(today, client_ip)] += 1
    return None


class ChatRequest(BaseModel):
    message: str
    history: list = []


class ChatResponse(BaseModel):
    reply: str
    steps: list = []
    pending: list = []


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request):
    limit_message = _check_rate_limit(_client_ip(request))
    if limit_message:
        return ChatResponse(reply=limit_message, steps=[], pending=[])
    result = run_agent_turn(req.message, req.history)
    return ChatResponse(**result)


def _safe_json(raw: str):
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return []


@app.get("/api/state")
def get_state():
    vendors_raw = erp_tools.list_vendors.invoke({})
    pos_raw     = erp_tools.list_purchase_orders.invoke({})
    summary_raw = erp_tools.get_spend_summary.invoke({})
    summary = _safe_json(summary_raw)
    if not isinstance(summary, dict):
        summary = {}
    return {
        "vendors": _safe_json(vendors_raw),
        "purchase_orders": _safe_json(pos_raw),
        "summary": summary,
        "erp_reachable": not str(vendors_raw).startswith("ERROR"),
    }


# Must be LAST — mounts a catch-all at "/" so routes above are still reachable.
app.mount("/", StaticFiles(directory="static", html=True), name="static")
