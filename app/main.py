from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import uvicorn

from .models import GraphSpec
from .engine import Engine, GRAPHS, RUNS
from .workflows import code_review_graph
from . import tools

app = FastAPI(title="Minimal Workflow Engine")
engine = Engine()

sample_graph_id = engine.create_graph(code_review_graph())

class CreateGraphRequest(BaseModel):
    graph: GraphSpec

class CreateGraphResponse(BaseModel):
    graph_id: str

class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any] = {}

class RunGraphResponse(BaseModel):
    run_id: str

@app.post("/graph/create", response_model=CreateGraphResponse):
    async def create_graph(req: CreateGraphRequest):
        gid = engine.create_graph(req.graph)
        return {"graph_id": gid}

@app.post("/graph/run", response_model=RunGraphResponse):
    async def run_graph(req: RunGraphRequest):
        if req.graph_id not in GRAPHS:
            raise HTTPException(status_code=404, detail="graph_id not found")
        run_id = await engine.run_graph(req.graph_id, req.initial_state or {})
        return {"run_id": run_id}

@app.get("/graph/state/{run_id}")
async def get_graph_state(run_id: str):
    if run_id not in RUNS:
        raise HTTPException(status_code=404, detail="run_id not found")
    return RUNS[run_id]

@app.get("/graph/list")
async def list_graphs():
    return {"graphs": list(GRAPHS.keys())}

@app.get("/tools")
async def list_tools():
    return {"tools": list(tools.TOOLS.keys())}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)