<div align="center">
<img src="https://capsule-render.vercel.app/api?type=waving&color=0,0A0F1E,0F6E56,1DB87A&height=200&section=header&text=Synapse%20ERP&fontSize=55&fontColor=fff&animation=fadeIn&fontAlignY=36&desc=AI-Powered%20ERP%20Assistant%20%7C%20FastAPI%20%7C%20LangChain%20%7C%20Groq&descAlignY=58&descSize=16" width="100%"/>
</div>

<div align="center">

[![GitHub](https://img.shields.io/badge/GitHub-ananthavishnu--kg-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/ananthavishnu-kg)
[![Repo](https://img.shields.io/badge/🤖_Synapse_ERP-View_Repository-1DB87A?style=for-the-badge&logoColor=white)](https://github.com/ananthavishnu-kg/Synapse-ERP-AI-Agent)
[![Live Demo](https://img.shields.io/badge/🌐_Live_Demo-Try_It_Here-1DB87A?style=for-the-badge&logoColor=white)](https://synapse-erp-ai-agent.onrender.com)

</div>

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-Agent-1C3C3C?style=flat-square&logo=chainlink&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-Llama%203.3%2070B-F55036?style=flat-square&logo=groq&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)

</div>

---

## 📌 Overview

**Synapse ERP** is an AI-powered Enterprise Resource Planning assistant that lets you manage vendors and purchase orders using plain English — no forms, no clicks, just conversation.

Powered by **Groq's Llama 3.3 70B** model through a **LangChain agent**, Synapse ERP understands natural language, reasons through multi-step tasks, and always asks for your confirmation before making any changes.

> 🤖 *"Talk to your ERP system like a human. Let AI handle the rest."*
</div>

<div align="center">

[![Live Demo](https://img.shields.io/badge/🌐_Live_Demo-Try_It_Here-1DB87A?style=for-the-badge&logoColor=white)](https://synapse-erp-ai-agent.onrender.com)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 **Aria AI Agent** | Conversational assistant powered by Groq Llama 3.3 70B |
| 📋 **Purchase Orders** | Create, approve, reject and update POs in plain English |
| 🏢 **Vendor Management** | List, search and create vendors instantly |
| ✅ **Confirmation Gate** | Write actions always ask "yes/no" before executing |
| 🔍 **Search & Filter** | Real-time search across PO id, vendor, description and status |
| 📊 **Live Metrics** | Pending, Approved and Rejected order counts with totals |
| 🔔 **Toast Notifications** | Instant popups when actions complete |
| 🌙 **Dark / Light Theme** | Toggle with preference saved across sessions |
| 🏢 **Synapse Branding** | Professional company header and footer bar |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                      Synapse ERP System                       │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  Browser (Frontend)                   │   │
│  │      HTML5 · CSS3 · Vanilla JS · Dark/Light Theme    │   │
│  └───────────────────────┬──────────────────────────────┘   │
│                          │  HTTP                             │
│                          ▼                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              FastAPI Server (agent_api.py)            │   │
│  │                                                      │   │
│  │   POST /api/chat  →  run_agent_turn()                │   │
│  │   GET  /api/state →  live PO + vendor data           │   │
│  │   GET  /          →  serves static/index.html        │   │
│  └───────────────────────┬──────────────────────────────┘   │
│                          │                                   │
│                          ▼                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           LangChain Agent (agent_app.py)              │   │
│  │                                                      │   │
│  │   User message → Groq LLM → Tool calls → Reply       │   │
│  │   Confirmation gate: write tools staged, not fired   │   │
│  └───────────────────────┬──────────────────────────────┘   │
│                          │                                   │
│                          ▼                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              ERP Tools (erp_tools.py)                 │   │
│  │                                                      │   │
│  │   list_vendors          create_vendor                │   │
│  │   list_purchase_orders  create_purchase_order        │   │
│  │   approve_purchase_order  reject_purchase_order      │   │
│  │   update_purchase_order_amount  get_spend_summary    │   │
│  └───────────────────────┬──────────────────────────────┘   │
│                          │                                   │
│                          ▼                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Mock In-Memory Backend / SAP CAP              │   │
│  │         (swap erp_tools.py to connect SAP)           │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

<div align="center">

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **AI Agent** | Groq API · Llama 3.3 70B | Natural language understanding and reasoning |
| **Agent Framework** | LangChain · LangGraph | Tool-calling agent with multi-step reasoning |
| **Backend** | FastAPI · Python 3.12 | REST API server, rate limiting, static serving |
| **Frontend** | HTML5 · CSS3 · Vanilla JS | Dashboard UI with dark/light theme |
| **ERP Backend** | Mock in-memory / SAP CAP | Purchase order and vendor data |
| **Environment** | python-dotenv | Secure API key management |

</div>

---

## 📁 Project Structure

```
Synapse-ERP-AI-Agent/
│
├── 📄 agent_api.py           → FastAPI server — routes, rate limiting, static files
├── 📄 agent_app.py           → LangChain agent — Aria AI, confirmation gate, history
├── 📄 erp_tools.py           → ERP tools — vendor & PO management (mock or SAP)
├── 📄 requirements.txt       → Python dependencies
├── 📄 env.example            → Template for environment variables
├── 📄 .gitignore             → Keeps .env and __pycache__ out of git
│
└── 📁 static/
    └── 📄 index.html         → Full dashboard UI (sidebar + chat + theme toggle)
```

---

## 🤖 How the AI Agent Works

```
You type:  "approve all pending orders under $5000"
              │
              ▼
         Aria (LLM) thinks:
         "I need to find pending orders first"
              │
              ▼
         Calls: list_purchase_orders(status="pending")
              │
              ▼
         Aria sees PO1001 ($3200) and PO1003 ($1800)
         Both under $5000 ✓
              │
              ▼
         Calls: approve_purchase_order("PO1001") → PROPOSED
         Calls: approve_purchase_order("PO1003") → PROPOSED
              │
              ▼
         Aria says: "I'd like to approve PO1001 and PO1003.
                     Reply yes to proceed."
              │
              ▼
         You type: "yes"
              │
              ▼
         Real approval executes — sidebar updates — toast pops up ✅
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.12 installed
- A free Groq API key from [console.groq.com](https://console.groq.com)

### Setup

```bash
# Clone the repository
git clone https://github.com/ananthavishnu-kg/Synapse-ERP-AI-Agent.git
cd Synapse-ERP-AI-Agent

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # On Windows
source .venv/bin/activate     # On Mac/Linux

# Install dependencies
pip install -r requirements.txt
pip install langgraph

# Set up environment variables
# Copy env.example to .env and add your Groq API key
```

```env
GROQ_API_KEY=your-groq-api-key-here
```

```bash
# Start the server
uvicorn agent_api:app --reload --port 8001
```

Open your browser and go to:
```
http://127.0.0.1:8001
```

---

## 💬 Example Commands

| What you type | What Aria does |
|---------------|----------------|
| `show me all vendors` | Lists all vendors with ID, name and category |
| `show pending purchase orders` | Filters and shows only pending POs |
| `approve PO1001` | Proposes approval, waits for your "yes" |
| `create a PO of $3000 for vendor V002` | Asks what it's for, then creates it |
| `reject all orders above $10000` | Stages rejections, confirms before executing |
| `spend summary` | Shows total spend per status |
| `find IT vendors` | Searches vendors by category |

---

## 🔮 Future Improvements

- [ ] **SAP BTP Integration** — Connect to real SAP CAP backend
- [ ] **User Authentication** — Role-based access (manager vs staff)
- [ ] **Deploy Online** — Host on Render or Railway
- [ ] **Export to CSV** — Download PO list as spreadsheet
- [ ] **Email Notifications** — Alert managers on pending approvals
- [ ] **Invoice Module** — Extend beyond purchase orders

---

## 👨‍💻 Developer

<div align="center">

**Ananthavishnu KG** — AI & Full Stack Developer

[![GitHub](https://img.shields.io/badge/GitHub-ananthavishnu--kg-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/ananthavishnu-kg)

</div>

---

<div align="center">

*Built with ❤️ using FastAPI · LangChain · Groq · HTML · CSS · JavaScript*

<img src="https://capsule-render.vercel.app/api?type=waving&color=0,1DB87A,0F6E56,0A0F1E&height=130&section=footer&animation=fadeIn" width="100%"/>

</div>
