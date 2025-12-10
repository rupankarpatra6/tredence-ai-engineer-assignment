from typing import Dict, Any
import re

TOOLS = {}

def register(name):
    def _wrap(fn):
        TOOLS[name] = fn
        return fn
    return _wrap

@register("extract_functions")
async def extract_functions(state: Dict[str, Any], params: Dict[str, Any]):
    code = state.get("code", "")
    func_names = re.findall(r"def\s+([a-zA-Z_]\w*)\s*\(", code)
    funcs = [{"name": name} for name in func_names]
    return {"functions": funcs}

@register("check_complexity")
async def check_complexity(state: Dict[str, Any], params: Dict[str, Any]):
    code = state.get("code", "")
    branches = len(re.findall(r"\b(if|for|while|elif|except)\b", code))
    lines = len(code.splitlines())
    score = branches + (lines / 10.0)
    return {"complexity_score": score}

@register("detect_issues")
async def detect_issues(state: Dict[str, Any], params: Dict[str, Any]):
    code = state.get("code", "")
    todos = len(re.findall(r"TODO", code, re.IGNORECASE))
    long_lines = sum(1 for l in code.splitlines() if len(l) > 120)
    bare_except = 1 if re.search(r"except\s*:\s*$", code, re.MULTILINE) else 0
    issues = todos + long_lines + bare_except
    complexity = state.get("complexity_score", 0)
    quality_score = max(0.0, 10.0 - (issues + complexity * 0.5))
    return {"issues": issues, "quality_score": quality_score,
            "todos": todos, "long_lines": long_lines}

@register("suggest_improvements")
async def suggest_improvements(state: Dict[str, Any], params: Dict[str, Any]):
    suggestions = []
    if state.get("todos", 0) > 0:
        suggestions.append("Address TODO comments")
    if state.get("long_lines", 0) > 0:
        suggestions.append("Wrap long lines >120 chars")
    if re.search(r"except\s*:\s*$", state.get("code", ""), re.MULTILINE):
        suggestions.append("Avoid bare except; catch specific exceptions")
    if state.get("complexity_score", 0) > 10:
        suggestions.append("Break large functions into smaller ones")
    return {"suggestions": suggestions}