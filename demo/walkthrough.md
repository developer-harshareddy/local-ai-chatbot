# LocalAI FinTech Assistant - Project Walkthrough

## 1. Project Overview

LocalAI FinTech Assistant demonstrates local LLM integration, Retrieval-Augmented Generation (RAG), agentic workflows, persistent conversation history, and a secured REST API.

The project uses synthetic banking data to demonstrate practical FinTech AI capabilities without connecting to real banking systems.

## 2. Technology Stack

- Python 3.12
- FastAPI
- Streamlit
- LangGraph
- Ollama
- PostgreSQL
- ChromaDB
- Sentence Transformers
- Docker and Docker Compose
- GitHub Actions
- GitHub Container Registry (GHCR)
- Pytest

## 3. Application Features

- Normal Chat using a locally hosted LLM.
- Document RAG with PDF indexing and semantic search.
- FinTech tools for account summaries and transaction information.
- LangGraph-based agentic FinTech assistant.
- Persistent conversation history using PostgreSQL.
- Persistent document indexing using ChromaDB.
- Duplicate PDF detection.
- Secured and rate-limited REST API.

## 4. API Demonstration

Base URL: `http://localhost:8001`

| Endpoint | Purpose |
|---|---|
| GET /api/v1/health | API health |
| GET /api/v1/ready | Database and Ollama readiness |
| POST /api/v1/chat | Authenticated agentic chat |
| GET /api/v1/metrics | Protected application metrics |

API authentication uses the `X-API-Key` request header.

## 5. Verified Results

- API health: UP
- Application readiness: READY
- Database connectivity: UP
- Ollama connectivity: UP
- Authenticated chat: successful
- Missing API key: HTTP 401
- Conversation session continuity: verified
- Agent tool execution: successful
- PDF indexing and duplicate detection: verified
- Automated tests: 246 passed

## 6. Deployment

The project supports Docker Compose deployment, GitHub Actions CI, and GitHub Container Registry image publishing.

Deployment and rollback PowerShell scripts are provided in the `scripts/` directory.

## 7. Safety and Limitations

- Uses synthetic banking data.
- Does not connect to real bank accounts.
- Does not process real payments.
- API authentication and application security controls are implemented for demonstration.
- Additional security, operational, regulatory, and compliance work is required before real-world deployment.
