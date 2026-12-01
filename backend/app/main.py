from fastapi import FastAPI
from .api import command_router, status_router

app = FastAPI(title="DesktopPilot AI Backend")

app.include_router(command_router.router, prefix="/commands")
app.include_router(status_router.router, prefix="/status")
