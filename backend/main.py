from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from app.agent import run_agent
from app.database import (
    add_interaction,
    get_interaction,
    get_interactions,
    initialize_db,
    update_interaction,
)


load_dotenv()


class InteractionCreate(BaseModel):
    title: str
    hcp_name: str
    interaction_type: str
    notes: str
    priority: str
    source: str


class InteractionUpdate(BaseModel):
    title: Optional[str] = None
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    notes: Optional[str] = None
    priority: Optional[str] = None
    source: Optional[str] = None


class AgentChatRequest(BaseModel):
    message: str


app = FastAPI(
    title="AI-first CRM HCP Module",
    version="0.1.0",
    description="FastAPI backend for the AI-first CRM log interaction screen.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    initialize_db()


@app.get("/api/interactions")
def read_interactions():
    return {"items": get_interactions()}


@app.post("/api/interactions")
def create_interaction_endpoint(payload: InteractionCreate):
    item_id = add_interaction(
        title=payload.title,
        hcp_name=payload.hcp_name,
        interaction_type=payload.interaction_type,
        notes=payload.notes,
        priority=payload.priority,
        source=payload.source,
    )
    item = get_interaction(item_id)
    if item is None:
        raise HTTPException(status_code=500, detail="Failed to create interaction")
    return item


@app.put("/api/interactions/{interaction_id}")
def update_interaction_endpoint(interaction_id: int, payload: InteractionUpdate):
    changed = update_interaction(interaction_id, payload.dict(exclude_unset=True))
    if not changed:
        raise HTTPException(status_code=404, detail="Interaction not found")
    item = get_interaction(interaction_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return item


@app.post("/api/agent/chat")
def agent_chat(payload: AgentChatRequest):
    return run_agent(payload.message)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
