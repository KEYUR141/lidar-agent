# Lidar-Agent: System Design & Architecture

An end-to-end, production-patterned LangChain + LangGraph agent for controlling and maintaining the **Eureka Forbes SmartClean Pro S2** (9000Pa LiDAR + 3S Wet Mopping) robotic vacuum cleaner, designed to practice every concept from LangChain Foundations (Modules 1–3) in a real-world backend.

---

## 1. High-Level Architecture

```mermaid
flowchart TB
    Client["Client (Web UI / curl / LangGraph Studio)"]

    subgraph Entrypoints["Entrypoints (Shared Agent Core)"]
        FastAPI["Production: FastAPI (api/main.py)<br/>/chat, /resume, /status"]
        Studio["Dev: langgraph dev (langgraph.json)<br/>Visual Graph + Built-in HITL UI"]
    end

    subgraph AgentCore["LangGraph Agent Core (agent/)"]
        Middleware["Middleware Layer<br/>• Dynamic Model Routing (Flash-Lite vs Pro)<br/>• Dynamic System Prompt (Live Bot State)<br/>• Dynamic Tools (Guest / Low-Battery Guard)<br/>• Message Trimming / Summarization<br/>• HITL Interrupts (Mop / Max 9000Pa Approval)"]
        Supervisor["Multi-Agent Orchestrator"]
        ControlAgent["Control Agent<br/>(Start, Pause, Dock, Suction/Mop)"]
        MaintAgent["Maintenance & Diagnostics Agent<br/>(Manual RAG, SQL History, Tavily Search, Vision)"]
    end

    subgraph ToolsAndData["Tools, Knowledge & Persistence"]
        MCP["MCP Hardware Server<br/>(hardware/mcp_server.py)"]
        RAG["Manual RAG<br/>(knowledge/rag.py)"]
        SQL["SQLite Logs & Checkpointer<br/>(data/lidar_agent.db)"]
        Tavily["Tavily Web Search"]
    end

    subgraph Hardware["Hardware Abstraction (hardware/base.py)"]
        Sim["Simulator (simulator.py)<br/>Safe Local Testing"]
        Tuya["TinyTuya Client (tuya_client.py)<br/>Eureka Forbes Pro S2 (Local Wi-Fi)"]
    end

    Client --> FastAPI
    Client --> Studio
    FastAPI --> Middleware
    Studio --> Middleware
    Middleware --> Supervisor
    Supervisor --> ControlAgent
    Supervisor --> MaintAgent
    ControlAgent --> MCP
    MaintAgent --> RAG
    MaintAgent --> SQL
    MaintAgent --> Tavily
    MCP --> Sim
    MCP --> Tuya
```

---

## 2. Folder Structure

```text
lidar-agent/
├── .env                        # API keys (GOOGLE_API_KEY, TAVILY_API_KEY, TUYA_*)
├── .gitignore                  # Ignores .venv/, .env, *.db, .langgraph_api/
├── pyproject.toml              # uv dependencies & project metadata
├── langgraph.json              # Optional entrypoint for `langgraph dev`
├── docs/
│   └── system_design.md        # Architecture, folder structure, and design notes
├── data/
│   ├── pro_s2_manual.md        # Eureka Forbes SmartClean Pro S2 manual/care guide (RAG)
│   └── lidar_agent.db          # SQLite DB (cleaning run logs + LangGraph checkpoints)
└── src/
    └── lidar_agent/
        ├── __init__.py
        ├── config.py           # Typed settings loaded from .env (VACUUM_MODE=simulator|tuya)
        ├── hardware/
        │   ├── __init__.py
        │   ├── base.py         # VacuumInterface (ABC) + VacuumStatus Pydantic schema
        │   ├── simulator.py    # Simulated Pro S2 (battery drain, suction/mop, errors)
        │   ├── tuya_client.py  # Real TinyTuya local Wi-Fi controller for Pro S2
        │   └── mcp_server.py   # MCP server exposing vacuum controls as standard MCP tools
        ├── knowledge/
        │   ├── __init__.py
        │   ├── rag.py          # Document chunking, Gemini embeddings, and retriever
        │   └── db.py           # SQLite helper for logging and querying cleaning runs
        ├── agent/
        │   ├── __init__.py
        │   ├── state.py        # Custom AgentState + RuntimeContext (user_role, etc.)
        │   ├── tools.py        # @tool definitions (MCP client, RAG, SQL, Tavily)
        │   ├── middleware.py   # Dynamic model/prompt/tools, HITL interrupt, message trimming
        │   └── graph.py        # Multi-agent graph builder & compiler
        └── api/
            ├── __init__.py
            ├── schemas.py      # FastAPI request/response Pydantic models
            └── main.py         # Standalone FastAPI server (/chat, /resume, /status)
```

---

## 3. LangChain Course Concepts Mapped to `lidar-agent`

| Module | Concept | How `lidar-agent` Implements It |
| :--- | :--- | :--- |
| **Module 1** | Foundational Models & Tools | Gemini (`init_chat_model`) + custom `@tool` wrappers for vacuum actions |
| **Module 1** | Web Search | Tavily search for Pro S2 error codes, troubleshooting, and spare parts |
| **Module 1** | Multimodal | Upload photo of a floor spill or blinking LED → Gemini selects mode/diagnosis |
| **Module 1** | Memory | Persistent conversation threads via `SqliteSaver` checkpointer |
| **Module 2** | MCP | `hardware/mcp_server.py` exposes vacuum hardware over Model Context Protocol |
| **Module 2** | Runtime Context & State | `RuntimeContext` (`owner` vs `guest`) + `AgentState` (`battery`, `mode`, `last_run`) |
| **Module 2** | Multi-Agent | Orchestrator routing between **Control Agent** and **Maintenance Agent** |
| **Module 2** | RAG & SQL | RAG over `data/pro_s2_manual.md` + SQLite cleaning run history |
| **Module 3** | Managing Messages | Trim/summarize long chat threads to keep context lean |
| **Module 3** | Human-in-the-Loop (HITL) | `interrupt()` before starting Wet Mop, Max 9000Pa, or cleaning at `< 25%` battery |
| **Module 3** | Dynamic Models | `gemini-3.5-flash-lite` for quick commands; stronger Gemini model for diagnostics |
| **Module 3** | Dynamic Prompts | Injects live vacuum status (battery, docked/cleaning, errors) into system prompt |
| **Module 3** | Dynamic Tools | Hides `start_clean` when battery `< 15%` or `user_role == "guest"` |

---

## 4. Production FastAPI vs `langgraph dev` (Side-by-Side)

Both entrypoints import the **same** compiled graph builder from `agent/graph.py`:

1. **Production Standalone (`api/main.py` via FastAPI + Uvicorn):**
   - FastAPI `lifespan` initializes `SqliteSaver` (or `AsyncPostgresSaver`) and compiles the graph once.
   - `POST /chat` passes `thread_id` + `RuntimeContext` into `graph.ainvoke()` / `graph.astream()`.
   - When `interrupt()` triggers, FastAPI returns the pending approval payload; `POST /resume` sends `Command(resume=...)` to continue.
2. **Development & Debugging (`langgraph dev` via `langgraph.json`):**
   - Uses the exact same graph without FastAPI, giving you LangGraph Studio's visual node-by-node inspector and built-in HITL approve/reject UI.

---

## 5. Build Roadmap

1. **Phase 1 — Hardware Layer (`config.py`, `hardware/base.py`, `simulator.py`, `tuya_client.py`)**
2. **Phase 2 — MCP Server (`hardware/mcp_server.py`)**
3. **Phase 3 — Knowledge & Persistence (`knowledge/rag.py`, `knowledge/db.py`)**
4. **Phase 4 — Agent Core & Middleware (`agent/state.py`, `tools.py`, `middleware.py`, `graph.py`)**
5. **Phase 5 — Production FastAPI & Optional Studio (`api/main.py`, `langgraph.json`)**
