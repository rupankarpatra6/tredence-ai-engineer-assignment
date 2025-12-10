from typing import Any, Dict, List, Optional
from pydantic import BaseModel

class NodeSpec(BaseModel):
    name: str
    type: str
    tool: Optional[str] = None
    params: Optional[Dict[str, Any]] = {}
    next: Optional[Dict[str, str]] = {}

class GraphSpec(BaseModel):
    nodes: List[NodeSpec]
    edges: Dict[str, str] = {}
    start_node: Optional[str] = None

class ExecutionLogItem(BaseModel):
    step: int
    node: str
    action: str
    state_snapshot: Dict[str, Any]

class RunState(BaseModel):
    run_id: str
    graph_id: str
    current_node: Optional[str]
    state: Dict[str, Any]
    finished: bool = False
    logs: List[ExecutionLogItem] = []