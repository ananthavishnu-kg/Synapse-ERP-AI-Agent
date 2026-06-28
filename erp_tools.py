"""
erp_tools.py  —  mock in-memory ERP backend
---------------------------------------------
No SAP account needed. All data lives in Python dictionaries in memory.
Data resets every time you restart the server — that's fine for local dev.

When you're ready to connect a real SAP CAP backend later, you only need
to swap this file out. agent_app.py and agent_api.py don't need any changes.
"""

import json
from langchain_core.tools import tool

# ── Seed data ─────────────────────────────────────────────────────────────
# Edit these to add your own vendors and purchase orders.

_vendors: dict[str, dict] = {
    "V001": {"ID": "V001", "name": "Acme Corp",        "category": "IT",         "status": "active"},
    "V002": {"ID": "V002", "name": "Global Supplies",  "category": "Operations", "status": "active"},
    "V003": {"ID": "V003", "name": "TechPeak",         "category": "IT",         "status": "active"},
    "V004": {"ID": "V004", "name": "SafeGuard",        "category": "Security",   "status": "active"},
    "V005": {"ID": "V005", "name": "SecureTech",       "category": "Security",   "status": "active"},
    "V006": {"ID": "V006", "name": "Office Essentials", "category": "Operations","status": "active"},
    "V007": {"ID": "V007", "name": "Tech Solutions",    "category": "IT",        "status": "active"},
    "V008": {"ID": "V008", "name": "SupplyCo",          "category": "Operations","status": "active"},
    "V009": {"ID": "V009", "name": "SecureLink",        "category": "Security",  "status": "active"},
    "V010": {"ID": "V010", "name": "Global Tech",       "category": "IT",        "status": "active"},
}

_purchase_orders: dict[str, dict] = {
    "PO1001": {"ID": "PO1001", "vendor_ID": "V001", "amount": 3200,  "status": "pending",  "description": "Laptop batch"},
    "PO1002": {"ID": "PO1002", "vendor_ID": "V002", "amount": 1800,  "status": "approved", "description": "Office supplies"},
    "PO1003": {"ID": "PO1003", "vendor_ID": "V003", "amount": 5500,  "status": "pending",  "description": "Server upgrade"},
    "PO1004": {"ID": "PO1004", "vendor_ID": "V004", "amount": 950,   "status": "approved", "description": "CCTV cameras"},
    "PO1005": {"ID": "PO1005", "vendor_ID": "V001", "amount": 7200,  "status": "pending",  "description": "Network equipment"},
    "PO1006": {"ID": "PO1006", "vendor_ID": "V005", "amount": 1500,  "status": "rejected", "description": "Security software"},
    "PO1007": {"ID": "PO1007", "vendor_ID": "V006", "amount": 2200,  "status": "pending",  "description": "Office furniture"},
    "PO1008": {"ID": "PO1008", "vendor_ID": "V007", "amount": 3500,  "status": "pending",  "description": "IT equipment"},

}

# ── ID generators ─────────────────────────────────────────────────────────

def _next_vendor_id() -> str:
    nums = [int(k[1:]) for k in _vendors if k[1:].isdigit()]
    return f"V{(max(nums) + 1):03d}" if nums else "V001"

def _next_po_id() -> str:
    nums = [int(k[2:]) for k in _purchase_orders if k[2:].isdigit()]
    return f"PO{(max(nums) + 1)}" if nums else "PO1001"

# ── Confirmation gate state ───────────────────────────────────────────────
# Write tools only stage a proposal here; agent_app.py executes it after
# the user confirms with "yes".

PENDING_WRITES: list[dict] = []

def _stage_write(tool_name: str, args: dict) -> None:
    for w in PENDING_WRITES:
        if w["tool"] == tool_name and w["args"] == args:
            return  # already staged, skip duplicate
    PENDING_WRITES.append({"tool": tool_name, "args": args})

# ── Tools ─────────────────────────────────────────────────────────────────

@tool
def list_vendors(note: str = "") -> str:
    """List all vendors in the ERP system, including their id, name, category and status.
    Use this when the user asks about vendors, or when you need a vendor's id before
    creating a purchase order. The 'note' parameter is unused."""
    return json.dumps(list(_vendors.values()))


@tool
def create_vendor(name: str, category: str = "General") -> str:
    """Create a new vendor. Provide the vendor 'name' and optionally a 'category'
    (e.g. Supplies, Transport, IT). Returns the new vendor including its generated id."""
    new_id = _next_vendor_id()
    vendor = {"ID": new_id, "name": name, "category": category, "status": "active"}
    _vendors[new_id] = vendor
    return json.dumps(vendor)


@tool
def list_purchase_orders(status: str = "") -> str:
    """List purchase orders. Optionally filter by status: 'pending', 'approved', or 'rejected'.
    Leave status empty to get all orders."""
    orders = list(_purchase_orders.values())
    if status:
        orders = [o for o in orders if o["status"].lower() == status.lower()]
    return json.dumps(orders)


@tool
def create_purchase_order(vendor_id: str, amount: float, description: str = "") -> str:
    """Create a new purchase order for an existing vendor.
    You MUST pass a real vendor_id (like 'V001'). If you only know the vendor's name,
    call list_vendors first to find the id. 'amount' is a number."""
    if vendor_id not in _vendors:
        return f"ERROR: Vendor '{vendor_id}' not found. Call list_vendors to see valid ids."
    new_id = _next_po_id()
    po = {"ID": new_id, "vendor_ID": vendor_id, "amount": amount,
          "status": "pending", "description": description}
    _purchase_orders[new_id] = po
    return json.dumps(po)


@tool
def approve_purchase_order(po_id: str) -> str:
    """Propose approving a purchase order by its id (like 'PO1001').
    IMPORTANT: this does NOT actually approve it yet — it stages the change.
    Tell the user what you are proposing and ask them to reply 'yes' to proceed."""
    if po_id not in _purchase_orders:
        return f"ERROR: Purchase order '{po_id}' not found."
    _stage_write("approve_purchase_order", {"po_id": po_id})
    return (f"PROPOSED (not yet done): approve {po_id}. "
            f"Ask the user to confirm with 'yes' before this takes effect.")


@tool
def reject_purchase_order(po_id: str) -> str:
    """Propose rejecting a purchase order by its id (like 'PO1001').
    IMPORTANT: this does NOT actually reject it yet — it stages the change.
    Tell the user what you are proposing and ask them to reply 'yes' to proceed."""
    if po_id not in _purchase_orders:
        return f"ERROR: Purchase order '{po_id}' not found."
    _stage_write("reject_purchase_order", {"po_id": po_id})
    return (f"PROPOSED (not yet done): reject {po_id}. "
            f"Ask the user to confirm with 'yes' before this takes effect.")


@tool
def search_vendors(query: str) -> str:
    """Search for vendors whose name or category contains the given text."""
    q = query.lower()
    results = [v for v in _vendors.values()
               if q in v["name"].lower() or q in v["category"].lower()]
    return json.dumps(results)


@tool
def update_purchase_order_amount(po_id: str, new_amount: float) -> str:
    """Propose changing the amount of a pending purchase order.
    IMPORTANT: this does NOT change it yet — it stages the change.
    Tell the user what you are proposing and ask them to reply 'yes' to proceed."""
    if po_id not in _purchase_orders:
        return f"ERROR: Purchase order '{po_id}' not found."
    _stage_write("update_purchase_order_amount", {"po_id": po_id, "new_amount": new_amount})
    return (f"PROPOSED (not yet done): change {po_id} to ${new_amount}. "
            f"Ask the user to confirm with 'yes' before this takes effect.")


@tool
def get_spend_summary(note: str = "") -> str:
    """Get a summary of purchase-order spend: count and total amount per status.
    Use when the user asks for totals, a summary, or 'how much is pending/approved'."""
    summary: dict[str, dict] = {}
    for po in _purchase_orders.values():
        s = po["status"]
        if s not in summary:
            summary[s] = {"status": s, "count": 0, "totalAmount": 0}
        summary[s]["count"] += 1
        summary[s]["totalAmount"] += po["amount"]
    return json.dumps(list(summary.values()))


ALL_TOOLS = [
    list_vendors,
    create_vendor,
    list_purchase_orders,
    create_purchase_order,
    approve_purchase_order,
    reject_purchase_order,
    search_vendors,
    update_purchase_order_amount,
    get_spend_summary,
]

# ── Real executors (called by agent_app.py after the user confirms) ───────

def execute_approve_purchase_order(po_id: str) -> str:
    if po_id not in _purchase_orders:
        return f"ERROR: '{po_id}' not found."
    _purchase_orders[po_id]["status"] = "approved"
    return json.dumps(_purchase_orders[po_id])

def execute_reject_purchase_order(po_id: str) -> str:
    if po_id not in _purchase_orders:
        return f"ERROR: '{po_id}' not found."
    _purchase_orders[po_id]["status"] = "rejected"
    return json.dumps(_purchase_orders[po_id])

def execute_update_purchase_order_amount(po_id: str, new_amount: float) -> str:
    if po_id not in _purchase_orders:
        return f"ERROR: '{po_id}' not found."
    _purchase_orders[po_id]["amount"] = new_amount
    return json.dumps(_purchase_orders[po_id])

EXECUTORS = {
    "approve_purchase_order":       execute_approve_purchase_order,
    "reject_purchase_order":        execute_reject_purchase_order,
    "update_purchase_order_amount": execute_update_purchase_order_amount,
}
