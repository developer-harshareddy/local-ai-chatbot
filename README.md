# Local AI FinTech Assistant

A locally running AI-powered FinTech chatbot built with Python, FastAPI, Streamlit, Ollama, PostgreSQL, ChromaDB, and LangGraph.

This project demonstrates practical AI engineering concepts, including local LLM integration, Retrieval-Augmented Generation (RAG), persistent conversation memory, tool calling, agentic workflows, API security, automated testing, and Docker deployment.

It is designed as a hands-on AI engineering and portfolio project using synthetic banking data.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| LLM | Ollama, Qwen 2.5 1.5B |
| Backend API | FastAPI, Uvicorn |
| Frontend | Streamlit |
| AI Agent | LangGraph |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Relational Database | PostgreSQL 17 |
| PDF Processing | PyPDF |
| API Security | API key authentication, rate limiting, CORS, trusted hosts |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |


## Application Screenshots

### Main Dashboard

![Main Dashboard](demo/screenshots/01-main-dashboard.png)

### Normal Chat

![Normal Chat](demo/screenshots/02-normal-chat.png)

### Document RAG

![Document RAG](demo/screenshots/03-document-rag.png)

### Agentic FinTech Assistant

![Agentic FinTech Assistant](demo/screenshots/04-agentic-fintech.png)

## Architecture

The application provides two independent entry points to the LangGraph FinTech agent:

- **Streamlit UI:** Runs the agent directly for interactive agentic conversations.
- **FastAPI REST API:** Exposes the agent through a secured REST endpoint.

Both paths use the same LangGraph workflow and synthetic banking tools.

```mermaid
flowchart TB
    U[User]

    subgraph UI["Streamlit Application"]
        S[Streamlit UI]
        S1[Normal Chat and Document RAG]
        S2[Agentic FinTech Mode]
        S --> S1
        S --> S2
    end

    subgraph API["FastAPI REST Application"]
        R[REST Client]
        F[FastAPI]
        SEC[API Key Security and Rate Limiting]
        CS[Chat Service]
        R --> F --> SEC --> CS
    end

    subgraph AGENT["Shared Agent and AI Services"]
        LG[LangGraph FinTech Agent]
        O[Ollama Local LLM]
        RAG[Banking RAG Service]
        C[ChromaDB Vector Store]
        T[Mock Banking Tools]
        D[Synthetic Banking Data]

        LG --> O
        LG --> RAG
        RAG --> C
        LG --> T
        T --> D
    end

    DB[(PostgreSQL Conversation Storage)]

    U --> S
    U --> R
    S2 --> LG
    CS --> LG
    S2 --> DB
    CS --> DB
```

### Document ingestion and RAG

PDF documents and banking knowledge are processed into embeddings and stored in ChromaDB for semantic retrieval.

```mermaid
flowchart LR
    PDF[PDF Documents]
    EX[Text Extraction]
    CH[Text Chunking]
    EM[Embedding Model]
    VS[(ChromaDB)]
    Q[User Question]
    RET[Semantic Retrieval]
    LLM[Ollama LLM]
    ANS[Grounded Answer]

    PDF --> EX --> CH --> EM --> VS
    Q --> RET
    VS --> RET
    RET --> LLM --> ANS
```

### LangGraph Agent Workflow

The FinTech agent uses conditional routing to execute banking tools, handle deterministic requests, and enforce a maximum tool-call limit.

```mermaid
flowchart TD
    START([Start]) --> A[Agent Node]

    A --> ROUTE{Check agent result}

    ROUTE -->|Error or no tool calls| END([End])
    ROUTE -->|Tool calls at maximum limit| LIMIT[Tool Limit Node]
    ROUTE -->|Tool calls available| TOOLS[Tool Execution Node]

    LIMIT --> END

    TOOLS --> TOOL_ROUTE{Check tool result}

    TOOL_ROUTE -->|Error| END
    TOOL_ROUTE -->|Deterministic request| COMPLETE[Deterministic Completion Node]
    TOOL_ROUTE -->|LLM-driven request| A

    COMPLETE --> END
```

The workflow validates tool arguments, executes permitted banking operations, and either loops back to the agent or completes the request.

## Implemented Features

### 1. LLM Integration
- Local LLM integration using Ollama REST API.
- Qwen 2.5 1.5B model.
- Configurable connection and read timeouts.
- Retry handling for Ollama requests.

### 2. Chat Application
- Interactive Streamlit chatbot.
- Persistent conversation history.
- Chat session management.
- Clear conversation functionality.

### 3. RAG Implementation
- PDF document extraction.
- Text chunking and embedding generation.
- ChromaDB vector storage.
- Banking knowledge retrieval.
- Semantic search using sentence-transformer embeddings.

### 4. Agentic AI
- LangGraph StateGraph implementation.
- Deterministic financial intent detection.
- Multi-intent request handling.
- Banking tool execution.
- Persistent agent conversation memory.
- Tool-call limits and financial response validation.

Implemented demonstration tools:

- `get_account_summary`
- `get_transaction_status`
- `get_recent_transactions`

### 5. FinTech Demonstration
- Mock savings and current accounts.
- Mock transaction information.
- Transaction status queries.
- Banking knowledge retrieval.
- Synthetic banking data for demonstrations.

All account and transaction information is simulated. This application does not connect to real banking systems.

### 6. FastAPI Backend
Implemented endpoints:

| Endpoint | Authentication | Purpose |
|---|---|---|
| `/api/v1/health` | Public | Application liveness check |
| `/api/v1/ready` | Public | Database and Ollama readiness |
| `/api/v1/chat` | API key required | Authenticated chatbot interaction |
| `/api/v1/metrics` | API key required | HTTP request and latency metrics |

Additional backend capabilities:

- API key authentication.
- Request validation and body-size limits.
- Rate limiting.
- CORS configuration.
- Trusted host validation.
- Structured JSON logging.
- Safe error handling.
- Application lifecycle management.
- Application liveness and dependency readiness checks.
- Request count and response latency monitoring.
- Production configuration validation.
- API integration and security tests.


### 7. Testing and Evaluation
- Pytest unit and integration tests.
- API authentication tests.
- Configuration and security tests.
- Financial intent regression tests.
- Multi-intent detection tests.
- Agent evaluation framework.
- Docker deployment verification.

The latest full regression test run completed successfully:
- **246 tests passed**
- No test failures.
- Test coverage includes agent workflows, RAG, API security, metrics, configuration, database operations, and Docker-related application behavior.

### 8. Docker Deployment
- Dockerized FastAPI application.
- PostgreSQL 17 container.
- Persistent PostgreSQL, ChromaDB, and model-cache volumes.
- CPU-only PyTorch Docker image.
- Non-root application user.
- Container health checks.
- Automatic restart policies.
- Development and production-oriented Compose configurations.
- Resource limits for production-oriented configuration.

## Project Structure

```text
localai-chatbot/
|
+-- .github/
|   +-- workflows/
|       +-- ci.yml
|
+-- agent/                  # LangGraph agent and financial workflows
+-- api/                    # FastAPI application, routes, and security
+-- docker/
|   +-- postgres/
|       +-- init.sql        # Initial PostgreSQL schema
|
+-- evaluation/             # Agent evaluation scenarios and reports
+-- knowledge/              # Banking knowledge sources
+-- scripts/
|   +-- deploy.ps1          # GHCR deployment with readiness checks
|   +-- rollback.ps1        # SHA-tagged image rollback
|
+-- app.py                  # Streamlit user interface
+-- chatbot.py              # Chat application logic
+-- config.py               # Centralized application settings
+-- database.py             # PostgreSQL persistence
+-- compose.yaml            # Development Compose configuration
+-- compose.prod.yaml       # Production-oriented override
+-- compose.ghcr.yaml       # GHCR deployment override
+-- Dockerfile              # API container image
+-- requirements.txt        # Project dependencies
+-- requirements-lock       # Locked dependencies
+-- requirements-test.txt   # Test dependencies
+-- README.md
|
+-- test_*.py               # Automated test suite
```

Additional modules support RAG, document processing, embeddings, financial validation, tool execution, and automated testing.

## Prerequisites

- Windows 10/11 or compatible operating system.
- Python 3.12.
- Git.
- Docker Desktop with Docker Compose.
- Ollama.
- Qwen 2.5 1.5B model.
- VS Code or another Python IDE.

## Local Development Setup

Clone the repository:

```powershell
git clone https://github.com/developer-harshareddy/local-ai-chatbot.git
cd local-ai-chatbot
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create your environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required database, API key, and Ollama settings in `.env`. Generate your own strong API key. Never copy real credentials into source control.

Download the Ollama model:

```powershell
ollama pull qwen2.5:1.5b
```

Ensure Ollama is running before starting the local application.

Start Streamlit:

```powershell
python -m streamlit run app.py
```

Open:

http://localhost:8501

## Docker Development Setup

Configure `.env` with the required Docker database and application settings.

Start the development stack:

```powershell
docker compose up -d
```

Check container status:

```powershell
docker compose ps
```

Check API health:

```powershell
Invoke-RestMethod http://localhost:8000/api/v1/health
```

Check dependency readiness:

```powershell
Invoke-RestMethod http://localhost:8000/api/v1/ready
```

View application logs:

```powershell
docker compose logs --tail 100 api
```

Stop containers without deleting persistent data:

```powershell
docker compose down
```

**Important:** Do not use `docker compose down -v` unless you intentionally want to delete the associated Docker volumes and their stored data.

## Production-Oriented Docker Configuration

The repository includes a separate `compose.prod.yaml` override.

It provides:

- Production application environment.
- API bound to localhost.
- PostgreSQL host-port publishing disabled.
- API memory limit of 2 GB.
- PostgreSQL memory limit of 1 GB.
- API CPU limit of 2 cores.
- PostgreSQL CPU limit of 1 core.
- Production CORS and trusted-host configuration.

Validate the combined configuration without printing environment variables:

```powershell
docker compose -f compose.yaml -f compose.prod.yaml config --quiet
```

The production override is intended for configuration validation and local deployment preparation.

**Deployment limitation:** The API currently uses HTTP. Binding to localhost and allowing `https://localhost` as a CORS origin do not enable HTTPS. A properly configured HTTPS reverse proxy and valid TLS certificates are required before public deployment.

Production documentation and API endpoints are also subject to the application's production settings.

## CI/CD Pipeline

GitHub Actions automates testing, Docker image validation, and container image publishing.

Workflow file: `.github/workflows/ci.yml`

The pipeline contains three jobs:

### 1. Automated testing

- Uses Python 3.12 and PostgreSQL 17.
- Installs project and test dependencies.
- Initializes the banking knowledge collection.
- Executes the pytest suite.

### 2. Docker image validation

- Builds the API Docker image.
- Verifies that the image can be inspected.
- Checks non-root container execution.
- Verifies the configured Docker health check.

### 3. GHCR publishing

- Runs after successful testing and Docker validation.
- Publishes images only for pushes to `main`.
- Uses GitHub Actions `GITHUB_TOKEN`.
- Publishes `latest` and commit-specific SHA tags.

Pull requests run testing and image validation but do not publish images.

## GHCR Image Deployment and Rollback

The project uses GitHub Actions to build and publish the API Docker image to GitHub Container Registry (GHCR).

The workflow publishes two image tags after a successful push to the main branch:

- `latest` - the most recently published main-branch image.
- `sha-<commit>` - an image tagged with its source Git commit.

Published image:

```text
ghcr.io/developer-harshareddy/local-ai-chatbot
```

### Deploy the published image

Configure the required environment variables in your local .env file and ensure the existing PostgreSQL and Ollama dependencies are available.

Deploy the latest published image:

```powershell
.\scripts\deploy.ps1 -ImageTag "latest"
```

Deploy a specific previously published SHA-tagged image:

```powershell
.\scripts\deploy.ps1 -ImageTag "sha-d7884f8"
```

Replace the example SHA tag with a tag available in GHCR.

The deployment script:

- Pulls the requested image.
- Recreates only the API container.
- Preserves the existing PostgreSQL service and persistent data.
- Checks API readiness before reporting success.
- Attempts automatic rollback to the previously deployed image if deployment fails.

The GHCR Compose configuration binds the API to 127.0.0.1:8001 on the host and port 8000 inside the container.

Check API health and dependency readiness:

```powershell
Invoke-RestMethod http://localhost:8001/api/v1/health
Invoke-RestMethod http://localhost:8001/api/v1/ready
```

### Roll back to a known image

Use the rollback script with a previously published SHA tag:

```powershell
.\scripts\rollback.ps1 -ImageTag "sha-d7884f8"
```

Use a known-good image tag when rolling back. The rollback script delegates deployment and readiness verification to the deployment script.

**Important:** These scripts manage the API container only. They do not recreate or delete PostgreSQL containers or persistent volumes.

## Running Tests

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Run the complete test suite:

```powershell
python -m pytest -v
```

Check dependency consistency:

```powershell
python -m pip check
```

## API Security

The API includes:

- X-API-Key authentication for protected chat requests.
- Public health endpoint.
- Request validation.
- Rate limiting.
- CORS restrictions.
- Trusted host validation.
- Environment-based configuration.
- Safe structured logging.
- Production documentation restrictions.

Never commit `.env`, passwords, API keys, or confidential customer information.

Use synthetic banking data for development and demonstrations.

## Security and Project Limitations

This is an AI engineering learning and portfolio project, not a production banking or payment-processing system.

It does not:
- Connect to actual bank accounts.
- Process real payments.
- Access real customer records.
- Replace banking authentication or authorization systems.

Any real-world deployment would require additional security reviews, operational monitoring, infrastructure hardening, and appropriate compliance controls.


## Documentation

This README contains the project architecture, implemented features, local setup instructions, API usage, testing, CI/CD pipeline, and GHCR deployment and rollback procedures.

Additional documentation:

- [Architecture Diagram Source](docs/architecture.mmd)
- [Project Walkthrough](demo/walkthrough.md)

## Future Enhancements

Potential future improvements include:

- Integration with banking sandbox APIs using appropriate security and compliance controls.
- Advanced multi-agent orchestration and more complex workflows.
- Expanded RAG evaluation datasets and retrieval-quality improvements.
- Centralized metrics aggregation and monitoring dashboards.
- Persistent metrics storage and historical performance analysis.
- Kubernetes deployment manifests and orchestration.
- Automated deployment to a target environment after image publishing.
- HTTPS reverse proxy and TLS configuration.
- Cloud deployment.


## Author

P HARSHA VARDHAN REDDY

## License

This project is currently a learning and portfolio project.
