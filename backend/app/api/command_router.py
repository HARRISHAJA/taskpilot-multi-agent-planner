from fastapi import APIRouter
from pydantic import BaseModel
from ..core.schemas import CommandRequest

router = APIRouter()

@router.post("/", response_model=dict)
async def submit_command(request: CommandRequest):
    # Placeholder: forward to LangGraph orchestrator and return task ID
    return {"task_id": "placeholder-id", "status": "queued"}
