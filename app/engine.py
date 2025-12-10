import asyncio
from typing import Dict, Any
import uuid
from .models import GraphSpec, RunState, ExecutionLogItem, NodeSpec
from . import tools

GRAPHS: Dict[str, GraphSpec] = {}
RUNS: Dict[str, RunState] = {}

class Engine:
    def create_graph(self, graph_spec: GraphSpec) -> str:
        graph_id = str(uuid.uuid4())
        names = [n.name for n in graph_spec.nodes]
        if len(names) != len(set(names)):
            raise ValueError("node names must be unique")
        GRAPHS[graph_id] = graph_spec
        return graph_id

    def get_graph(self, graph_id: str) -> GraphSpec:
        return GRAPHS[graph_id]

    def get_run(self, run_id: str) -> RunState:
        return RUNS[run_id]

    async def run_graph(self, graph_id: str, initial_state: Dict[str, Any]) -> str:
        graph = GRAPHS[graph_id]
        run_id = str(uuid.uuid4())
        start = graph.start_node or (graph.nodes[0].name if graph.nodes else None)
        run = RunState(
            run_id=run_id, graph_id=graph_id, current_node=start,
            state=initial_state.copy(), finished=False, logs=[]
        )
        RUNS[run_id] = run
        asyncio.create_task(self._execute(run_id))
        return run_id

    async def _execute(self, run_id: str):
        run = RUNS[run_id]
        graph = GRAPHS[run.graph_id]
        node_map = {n.name: n for n in graph.nodes}
        step = 0
        max_steps = 500
        while run.current_node and step < max_steps:
            step += 1
            node_spec: NodeSpec = node_map.get(run.current_node)
            if node_spec is None:
                run.logs.append(ExecutionLogItem(
                    step=step, node=run.current_node or "unknown",
                    action="node_not_found", state_snapshot=run.state.copy()))
                run.finished = True
                break

            action_desc = ""
            result = {}
            try:
                if node_spec.type == "action":
                    tool_name = node_spec.tool
                    if tool_name not in tools.TOOLS:
                        action_desc = f"tool_not_found:{tool_name}"
                    else:
                        action_desc = f"tool:{tool_name}"
                        fn = tools.TOOLS[tool_name]
                        if asyncio.iscoroutinefunction(fn):
                            result = await fn(run.state, node_spec.params or {})
                        else:
                            loop = asyncio.get_running_loop()
                            result = await loop.run_in_executor(None, lambda: fn(run.state, node_spec.params or {}))
                        if isinstance(result, dict):
                            run.state.update(result)
                elif node_spec.type == "condition":
                    expr = (node_spec.params or {}).get("expr")
                    action_desc = f"condition:{expr}"
                    s = run.state
                    cond_val = eval(expr, {"__builtins__": {}}, {"s": s})
                    result = {"condition": bool(cond_val)}
                    run.state.update(result)
                else:
                    action_desc = node_spec.type
            except Exception as e:
                run.logs.append(ExecutionLogItem(
                    step=step, node=node_spec.name,
                    action=f"error:{repr(e)}", state_snapshot=run.state.copy()))
                run.finished = True
                break

            run.logs.append(ExecutionLogItem(
                step=step, node=node_spec.name,
                action=action_desc, state_snapshot=run.state.copy()))

            next_node = None
            if node_spec.next:
                if node_spec.type == "condition":
                    cond = run.state.get("condition", False)
                    next_node = node_spec.next.get("true" if cond else "false")
                else:
                    next_node = node_spec.next.get("default") or node_spec.next.get("next")
            if not next_node:
                next_node = graph.edges.get(node_spec.name)
            if not next_node:
                idx = next(i for i,n in enumerate(graph.nodes) if n.name == node_spec.name)
                if idx + 1 < len(graph.nodes):
                    next_node = graph.nodes[idx+1].name
                else:
                    next_node = None

            if node_spec.type == "end" or next_node is None:
                run.current_node = None
                run.finished = True
                break
            run.current_node = next_node
            await asyncio.sleep(0.01)

        if step >= max_steps:
            run.logs.append(ExecutionLogItem(
                step=step, node="__engine__", action="max_steps_reached",
                state_snapshot=run.state.copy()))
            run.finished = True

        run.finished = True
        RUNS[run_id] = run