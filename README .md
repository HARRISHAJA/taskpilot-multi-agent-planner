# Collaborative Multi-Agent AI Framework for Automated Desktop Task Execution
## Product Name: Multi-Agent Desktop Productivity & Task Planner (*TaskPilot*)

![TaskPilot Banner](https://img.shields.io/badge/LangGraph-Cyclic_State_Machine-teal?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React_18-TypeScript-61DAFB?style=for-the-badge&logo=react)
![SQLite](https://img.shields.io/badge/SQLite-Thread_Safe_Persistence-003B57?style=for-the-badge&logo=sqlite)
![Tests](https://img.shields.io/badge/Tests-21_passed-brightgreen?style=for-the-badge)

---

## 1. Executive Concept & System Architecture

**TaskPilot** is a working multi-agent AI prototype that converts natural-language productivity goals into structured, dependency-ordered tasks, delegates execution across 8 specialized AI agents governed by a **LangGraph** state machine, performs real filesystem and office document operations (Word, Excel, PowerPoint), rigorously validates outputs on disk, and automatically replans upon validation failure.

```
                    ┌──────────────────────────────────────┐
                    │       USER PRODUCTIVITY GOAL         │
                    │   (Natural Language / Voice Input)   │
                    └──────────────────┬───────────────────┘
                                       │
                                       ▼
                    ┌──────────────────────────────────────┐
                    │          COORDINATOR AGENT           │
                    │      (Workflow & State Conductor)    │
                    └──────────────────┬───────────────────┘
                                       │
                                       ▼
                    ┌──────────────────────────────────────┐
                    │       GOAL / TASK ANALYZER           │
                    │  (Intent Decomp & Req Clarification) │
                    └──────────────────┬───────────────────┘
                                       │
                                       ▼
                    ┌──────────────────────────────────────┐
                    │            PLANNING AGENT            │
                    │   (DAG Topological Sort & Priority)  │
                    └──────────────────┬───────────────────┘
                                       │
                                       ▼
                    ┌──────────────────────────────────────┐
                    │             TASK ROUTER              │
                    └──────┬───────────┼────────────┬──────┘
                           │           │            │
            ┌──────────────┘           │            └──────────────┐
            ▼                          ▼                           ▼
┌──────────────────────┐    ┌──────────────────────┐    ┌──────────────────────┐
│    DESKTOP AGENT     │    │    DOCUMENT AGENT    │    │    BROWSER AGENT     │
│ (Folders, Files, OS) │    │  (DOCX, XLSX, PPTX)  │    │  (Web Intelligence)  │
└───────────┬──────────┘    └──────────┬───────────┘    └──────────┬───────────┘
            │                          │                           │
            └──────────────────────────┼───────────────────────────┘
                                       │
                                       ▼
                    ┌──────────────────────────────────────┐
                    │           VALIDATION AGENT           │
                    │   (Deep Invariant & Schema Checks)   │
                    └──────────────────┬───────────────────┘
                                       │
                         ┌─────────────┴─────────────┐
                         │                           │
                   [VALIDATION PASSED]        [VALIDATION FAILED]
                         │                           │
                         ▼                           ▼
              ┌──────────────────────┐    ┌──────────────────────┐
              │     MEMORY AGENT     │    │   REPLANNING NODE    │
              │  (Persist to SQLite) │    │ (Adjust Parameters)  │
              └──────────┬───────────┘    └──────────┬───────────┘
                         │                           │
                         │                           └──────────► (Planner / Worker)
                         ▼
              [MORE TASKS? YES/NO]
                         │
                         ▼
              ┌──────────────────────┐
              │ COORDINATOR FINALIZE │
              └──────────────────────┘
```

---

## 2. The 8 Specialized Core Agents

| # | Agent Name | Primary Responsibility | Output / Tools |
|---|---|---|---|
| 1 | **Coordinator Agent** | Workflow lifecycle orchestration, global progress calculation, session initialization, and final synthesis. | StateGraph Conductor |
| 2 | **Goal / Task Analyzer** | Understands user objectives, detects missing required info, distinguishes required from optional context, and decomposes intent. | Structured JSON Subtasks |
| 3 | **Planning Agent** | Assigns priorities (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), orders tasks via topological DAG dependency resolution, and adjusts parameters upon replanning. | Execution Schedule & DAG |
| 4 | **Desktop Agent** | Real filesystem operations: creates directories, categorizes files, inspects files, and enforces destructive action confirmation. | OS / Safe Workspace APIs |
| 5 | **Document Agent** | Generates rich, populated Word documents (`.docx`), Excel spreadsheets with formulas and zebra styling (`.xlsx`), and multi-slide PowerPoint presentations (`.pptx`). | `python-docx`, `openpyxl`, `python-pptx` |
| 6 | **Browser Agent** | Live web research, technical documentation retrieval, and content summarization. | `httpx`, Web Scraper |
| 7 | **Validation Agent** | Verifies file existence, non-zero byte size, DOCX paragraph and word counts, XLSX worksheets and data rows, PPTX slide count and text content. | Invariant Inspector |
| 8 | **Memory Agent** | Enforces strict task state isolation from session state and persists audit history, logs, and traces in SQLite. | SQLite Data Layer |

---

## 3. Self-Healing Replanning Loop

TaskPilot never assumes that a task succeeded merely because an agent reported completion. The **Validation Agent** performs disk-level verification. If an invariant fails (e.g. expected 5 slides but found 2):

1. **Validation Failure Detected**: Generates structured diagnosis (`{valid: false, reason: "Expected 5 slides but found 2"}`).
2. **Replanning Node Triggered**: Increments `retry_count`, adjusts operational parameters, and passes feedback to the Planning Agent.
3. **Re-execution**: The designated worker agent re-runs with corrected parameters.
4. **Re-validation**: The output is re-inspected until valid or until hard retry bounds (`MAX_RETRIES=3`) are reached.

---

## 4. SQLite Database Schema

The database is automatically initialized at `data/taskpilot.db`:

- `sessions`: `(id, name, goal_summary, status, created_at, updated_at)`
- `goals`: `(id, session_id, user_prompt, title, summary, status, progress, created_at, completed_at)`
- `tasks`: `(task_id, goal_id, session_id, title, description, priority, status, estimated_duration, deadline, dependencies, assigned_agent, action_type, parameters, execution_result, validation_result, retry_count, step_order, created_at, updated_at)`
- `execution_logs`: `(id, session_id, goal_id, task_id, agent_name, log_level, message, payload, timestamp)`
- `agent_traces`: `(id, session_id, goal_id, task_id, agent_name, status, message, duration_ms, timestamp)`
- `pending_confirmations`: `(id, session_id, task_id, action_type, message, details, status, created_at)`

---

## 5. API Reference

### Core Endpoints
- `GET /api/health` — System health, LLM provider status, DB path.
- `POST /api/goal/analyze` — Decompose high-level goal into structured tasks.
- `POST /api/goal/plan` — Generate topological DAG execution plan.
- `POST /api/workflow/run` — Run full LangGraph multi-agent workflow.
- `POST /api/task/execute-single` — Run or retry an individual subtask.
- `GET /api/tasks?goal_id=...` — Retrieve tasks for a goal.
- `GET /api/sessions` — List recent productivity sessions.
- `GET /api/sessions/{id}` — Get full session audit trail and trace logs.
- `GET /api/stream/{session_id}` — Server-Sent Events (SSE) stream for live agent execution updates.
- `GET /api/output-files` — List generated deliverables with download links.
- `GET /api/download/{file_path}` — Download generated `.docx`, `.xlsx`, `.pptx` files.
- `POST /api/demos/{demo_id}` — 1-click launcher for Demo Scenarios 1 to 5.

---

## 6. Official Academic & Enterprise Demo Scenarios

### Demo 1: Final Year Project Submission
- **Input**: `"Prepare my final year project for submission."`
- **Execution**: Analyzer generates 5 tasks -> Desktop Agent provisions folder tree -> Document Agent creates `Final_Project_Report.docx`, `Project_Defense_Presentation.pptx`, and `Submission_Task_Tracker.xlsx` -> Validation Agent confirms all artifacts.

### Demo 2: 10-Task Excel Project Tracker
- **Input**: `"Create a project task tracker in Excel with 10 tasks."`
- **Execution**: Document Agent creates `output/Project_Task_Tracker.xlsx` with custom navy header, summary formulas (`COUNTA`, `SUM`, `AVERAGE`), and 10 task records -> Validation Agent verifies sheet and rows.

### Demo 3: Workspace Directory Organization
- **Input**: `"Organize my project folder."`
- **Execution**: Desktop Agent creates categorized directories (`Documents`, `Images`, `Source_Code`, `Data`) and classifies files -> Validation Agent verifies layout.

### Demo 4: 5-Slide AI Architecture Presentation
- **Input**: `"Create a 5-slide presentation about my AI project."`
- **Execution**: Document Agent creates `output/AI_Project_Presentation.pptx` with exactly 5 structured slides -> Validation Agent verifies slide count and content volume.

### Demo 5: Forced Validation Failure & Automatic Replanning
- **Input**: `"Create a 5-slide presentation about my AI project (Forced Validation Replan Demo)"`
- **Execution**: Document Agent generates partial 2-slide deck on attempt #1 -> Validation Agent rejects output -> Replanner triggers -> Document Agent regenerates 5 slides -> Validation passes with 100% success.

---

## 6A. My Role

I designed the idea and requirements for this project: the 8-agent architecture, the disk-level validation step, and the self-healing replanning loop. I built it with the help of AI coding assistants, writing the prompts, reviewing the output, and verifying it with an automated test suite (21 tests, all passing on my machine).

## 6B. Limitations

- Demo 5 uses a *simulated* partial failure (`simulate_partial_failure`) to demonstrate the replanning loop.
- The built-in rule engine works offline; the optional LLM providers (Groq, Ollama) need their own keys or setup.
- This is a prototype for learning and demonstration, not a hardened production system.

---

## 7. How to Run Locally

### Prerequisites
- Python 3.10+
- Node.js 18+

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

### Step 3: Run the Application

**Option A: 1-Click Launcher (Windows)**
Simply double-click:
```bash
start.bat
```
*(This automatically launches the FastAPI Backend, the React Frontend, and opens http://127.0.0.1:5173 in your default browser. To stop all services, double-click `stop.bat`.)*

**Option B: Terminal Launcher**
```bash
python run.py --backend
```
In a second terminal:
```bash
python run.py --frontend
```

**Option C: Direct Commands**
- Backend: `uvicorn backend.api.server:app --host 127.0.0.1 --port 8000 --reload`
- Frontend: `cd frontend && npm run dev`

Open your browser at **http://127.0.0.1:5173**.

---

## 8. How to Run Automated Tests

Run the complete 21-test pytest suite:
```bash
python -m pytest tests/ -v
```

All 21 unit, invariant, replanning, and end-to-end multi-agent orchestration tests will execute and report pass/fail verdicts.

---

## 9. Configuration

Copy `.env.example` to `.env` and fill in only the values you need. The Groq key is optional.

## 10. Author

Mohamed Harris H, B.Tech AI & Data Science, Rajalakshmi Engineering College, Chennai.
