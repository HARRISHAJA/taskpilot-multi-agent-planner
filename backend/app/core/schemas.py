from pydantic import BaseModel
from typing import Optional, List

class CommandRequest(BaseModel):
    text: str
    audio_base64: Optional[str] = None

class Subtask(BaseModel):
    name: str
    driver: str
    status: str
    result: Optional[str] = None

class Task(BaseModel):
    id: str
    status: str
    subtasks: List[Subtask]
