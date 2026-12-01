from fastapi import APIRouter
from ..core.schemas import Task

router = APIRouter()

@router.get("/{task_id}", response_model=Task)
async def get_task(task_id: str):
    # Placeholder: fetch task from SQLite memory layer
    return Task(id=task_id, status="unknown", subtasks=[])
