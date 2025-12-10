# Tredence AI Engineer Assignment - Workflow Engine

This repository contains a minimal workflow/agent engine implemented in Python with FastAPI.

## Features
- Minimal node/graph engine
- Tool registry for action nodes
- Example "Code Review Mini-Agent" workflow
- FastAPI endpoints to create/run/inspect graphs
- Dockerfile and GitHub Actions CI for quick deployment

## Quick start (local)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Docker
```bash
docker build -t tredence-agent .
docker run -p 8000:8000 tredence-agent
```

## CI
A simple GitHub Actions workflow is provided at `.github/workflows/ci.yml`.

## License
MIT
