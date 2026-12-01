import sys
from pathlib import Path

# Ensure project root is in sys.path for direct execution
ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.graph.workflow import build_taskpilot_graph, run_workflow

def build_graph():
    """Construct the LangGraph workflow.
    The graph is:
    Intent (Task Analyzer) -> Planning (DAG Scheduler) -> Execution (Workers) 
    -> Verification (Validation Agent) -> Recovery (Replanning Loop).
    """
    return build_taskpilot_graph()

def run(prompt: str = "Create a project task tracker in Excel with 10 tasks."):
    """Execute the multi-agent orchestration workflow."""
    print("=" * 70)
    print("TaskPilot Multi-Agent Orchestrator (LangGraph)")
    print("=" * 70)
    print(f"[*] Goal: {prompt}\n")
    print("[*] Executing state graph workflow...")
    
    result = run_workflow(prompt)
    
    print("\n" + "=" * 70)
    print("[SUCCESS] Multi-Agent Workflow Execution Complete!")
    print(f"[*] Final Step: {result.get('current_step')}")
    print(f"[*] Total Tasks Processed: {len(result.get('tasks', []))}")
    print(f"[*] Output Deliverable / Summary:\n{result.get('final_response')}")
    print("=" * 70)
    return result

if __name__ == "__main__":
    run()

