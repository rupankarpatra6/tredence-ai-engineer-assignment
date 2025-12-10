from .models import GraphSpec, NodeSpec

def code_review_graph():
    nodes = [
        NodeSpec(name="start", type="start"),
        NodeSpec(name="extract", type="action", tool="extract_functions"),
        NodeSpec(name="complexity", type="action", tool="check_complexity"),
        NodeSpec(name="detect", type="action", tool="detect_issues"),
        NodeSpec(name="suggest", type="action", tool="suggest_improvements"),
        NodeSpec(
            name="check_quality",
            type="condition",
            params={"expr": "s.get('quality_score', 0) >= (s.get('threshold', 6))"},
            next={"true": "end", "false": "suggest"}
        ),
        NodeSpec(name="end", type="end"),
    ]

    edges = {
        "start": "extract",
        "extract": "complexity",
        "complexity": "detect",
        "detect": "suggest",
        "suggest": "check_quality",
    }
    return GraphSpec(nodes=nodes, edges=edges, start_node="start")