"""
TaskPilot Unified Application Launcher.
Starts the FastAPI backend, Vite frontend dev server, or runs headless demo workflows.
"""
import os
import sys
import subprocess
import argparse
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def start_backend(host="127.0.0.1", port=8000):
    print(f"[*] Starting TaskPilot FastAPI Backend on http://{host}:{port}...")
    import uvicorn
    uvicorn.run("backend.api.server:app", host=host, port=port, reload=True)

def start_frontend():
    print("[*] Starting TaskPilot React + Vite Frontend on http://127.0.0.1:5173...")
    frontend_dir = BASE_DIR / "frontend"
    subprocess.run(["npm", "run", "dev"], cwd=str(frontend_dir), shell=True)

def run_headless_demo(demo_id: int):
    print(f"[*] Running Headless Demo Scenario #{demo_id}...")
    from backend.graph.workflow import run_workflow
    from backend.memory.database import db

    if demo_id == 1:
        prompt = "Prepare my final year project for submission."
        res = run_workflow(prompt)
        print(f"[✓] Demo 1 finished. Result: {res.get('final_response')}")
    elif demo_id == 2:
        prompt = "Create a project task tracker in Excel with 10 tasks."
        res = run_workflow(prompt)
        print(f"[✓] Demo 2 finished. Result: {res.get('final_response')}")
    elif demo_id == 3:
        prompt = "Organize my project folder."
        res = run_workflow(prompt)
        print(f"[✓] Demo 3 finished. Result: {res.get('final_response')}")
    elif demo_id == 4:
        prompt = "Create a 5-slide presentation about my AI project."
        res = run_workflow(prompt)
        print(f"[✓] Demo 4 finished. Result: {res.get('final_response')}")
    elif demo_id == 5:
        prompt = "Create a 5-slide presentation about my AI project (Forced Validation Replan Demo)"
        demo_tasks = [
            {
                "task_id": "T001",
                "title": "Generate AI Presentation with Initial Partial Slide Count",
                "action_type": "generate_pptx",
                "assigned_agent": "document_agent",
                "parameters": {
                    "filename": "Replanned_AI_Presentation.pptx",
                    "title": "TaskPilot Self-Healing Agent Architecture",
                    "slide_count": 5,
                    "simulate_partial_failure": True
                }
            },
            {
                "task_id": "T002",
                "title": "Validate 5-Slide Presentation Deck",
                "action_type": "validate_pptx",
                "assigned_agent": "validation_agent",
                "dependencies": ["T001"],
                "parameters": {
                    "filename": "Replanned_AI_Presentation.pptx",
                    "expected_slide_count": 5
                }
            }
        ]
        res = run_workflow(prompt, predefined_tasks=demo_tasks)
        print(f"[✓] Demo 5 finished. Replanning feedback loop verified! Result: {res.get('final_response')}")
    else:
        print(f"[!] Invalid demo ID {demo_id}. Available demos: 1, 2, 3, 4, 5.")

def main():
    parser = argparse.ArgumentParser(description="TaskPilot Unified Launcher")
    parser.add_argument("--backend", action="store_true", help="Start FastAPI backend server")
    parser.add_argument("--frontend", action="store_true", help="Start Vite React frontend")
    parser.add_argument("--demo", type=int, choices=[1, 2, 3, 4, 5], help="Run a specific demo scenario")
    parser.add_argument("--test", action="store_true", help="Run automated pytest test suite")

    args = parser.parse_args()

    if args.test:
        subprocess.run(["python", "-m", "pytest", "tests/", "-v"])
    elif args.demo:
        run_headless_demo(args.demo)
    elif args.frontend:
        start_frontend()
    elif args.backend:
        start_backend()
    else:
        print("=================================================================")
        print("TaskPilot: Multi-Agent Desktop Productivity & Task Planner")
        print("=================================================================")
        print("Usage:")
        print("  python run.py --backend   # Start FastAPI Backend (Port 8000)")
        print("  python run.py --frontend  # Start Vite Frontend (Port 5173)")
        print("  python run.py --demo [1-5] # Run a headless Demo Scenario")
        print("  python run.py --test      # Run automated pytest test suite")
        print("=================================================================")
        start_backend()

if __name__ == "__main__":
    main()
