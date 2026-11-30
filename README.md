
# SpecSentinel

### AI-Powered API Contract Intelligence & Change Risk Analyzer

SpecSentinel is an AI-powered developer tool that identifies breaking
changes between OpenAPI specifications, retrieves potentially affected
downstream services, and generates contextual risk assessments and
migration recommendations.

The application combines deterministic contract analysis with
retrieval-augmented generation (RAG), local LLM inference, semantic
embeddings, structured output validation, and evidence-based evaluation.

It supports local AI inference through Ollama without requiring
paid external API services.

## Application Demo

![SpecSentinel Dashboard](screenshots/dashboard_analysis.png)

## Problem Statement

In distributed systems and microservice architectures, modifying an API
contract can introduce compatibility issues across downstream services.

Traditional API comparison tools identify contract changes but may not
provide sufficient context about affected consumers, business impact,
or recommended migration steps.

SpecSentinel addresses this problem by answering:

- What changed between two API versions?
- Which changes introduce compatibility risks?
- Which downstream services may be affected?
- What should engineering teams validate before deployment?
- What evidence supports the generated recommendations?

## Key Features

- OpenAPI 3.x specification ingestion using JSON and YAML.
- Deterministic detection of common API breaking changes.
- Semantic consumer retrieval using vector embeddings.
- Local LLM inference using Qwen 2.5 through Ollama.
- Optional OpenAI provider integration.
- Retrieval-augmented risk assessment.
- Structured JSON generation using Pydantic schemas.
- Finding reference normalization and invalid ID filtering.
- Cosine similarity-based consumer ranking.
- TF-IDF retrieval fallback.
- Deterministic assessment fallback.
- Evidence coverage and unsupported-reference evaluation.
- Interactive Streamlit dashboard.
- REST API endpoints with Swagger documentation.
- Downloadable analysis reports.
- Backend execution logging and error handling.

## System Architecture

```mermaid
flowchart TD
    A[Streamlit Dashboard] --> B[FastAPI Backend]
    B --> C[OpenAPI Parser]
    C --> D[Deterministic Diff Engine]
    D --> E[Contract Change Findings]

    F[Consumer Catalogue] --> G[Consumer Retrieval Engine]
    E --> G
    H[Nomic Embed Text] --> G

    G --> I[Ranked Consumer Evidence]
    E --> J[LLM Assessment Engine]
    I --> J

    K[Ollama - Qwen 2.5] --> J
    L[Optional OpenAI Provider] --> J

    J --> M[Response Normalization]
    M --> N[Pydantic Validation]
    N --> O[Evidence Evaluation]

    J -->|Provider or validation failure| P[Deterministic Fallback]
    P --> O

    O --> Q[Risk Assessment Report]
    Q --> A
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Backend | FastAPI, Uvicorn, REST APIs |
| Frontend | Streamlit |
| Generative AI | Qwen 2.5, OpenAI |
| Local AI Runtime | Ollama |
| Embeddings | Nomic Embed Text |
| Information Retrieval | Cosine Similarity, TF-IDF |
| Data Processing | NumPy, Scikit-learn |
| Data Validation | Pydantic |
| API Specifications | OpenAPI, YAML, JSON |
| Testing | Pytest |
| Containerization | Docker |
| Version Control | Git, GitHub |

## How It Works

### 1. OpenAPI Specification Parsing

The application accepts two versions of an OpenAPI specification
and converts their operations and selected schema definitions
into a normalized representation.

### 2. Deterministic Contract Analysis

The diff engine compares the old and new API contracts to detect
common compatibility issues, including:

- Removed API operations.
- Removed parameters.
- Newly required parameters.
- Request body changes.
- Response changes.
- Schema property changes.
- Schema data type changes.

Each finding contains a unique identifier, severity, category,
location, and explanation.

### 3. Semantic Consumer Retrieval

The consumer catalogue contains example downstream services,
service ownership information, endpoint dependencies,
and service descriptions.

The retrieval engine converts contract findings and consumer
descriptions into vector embeddings using Nomic Embed Text.

Cosine similarity ranks potentially relevant consumers.

If embedding generation fails, the application falls back
to TF-IDF-based retrieval.

### 4. Retrieval-Augmented Generation

The detected contract changes and retrieved consumer records
are provided to the LLM as contextual evidence.

Qwen 2.5 generates a structured assessment containing:

- Overall risk classification.
- Executive summary.
- Potentially impacted consumers.
- Supporting finding references.
- Recommended migration actions.
- Release validation checks.
- Assumptions.

### 5. Structured Output Validation

LLM responses are constrained using a Pydantic-generated
JSON schema when using Ollama.

A response normalization layer converts finding objects
into finding IDs, removes duplicate references, and filters
invalid finding identifiers.

The normalized response is validated before being returned
to the frontend.

### 6. Evidence Evaluation

The evaluator checks generated assessments for known consumer
references and calculates an evidence coverage score.

These checks provide basic quality signals rather than
a comprehensive measurement of LLM accuracy.

### 7. Fault-Tolerant Execution

If the configured LLM provider is unavailable or returns an
invalid response, the application generates a deterministic
assessment instead of failing the complete analysis request.

## Engineering Decisions

| Component | Implementation | Rationale |
|---|---|---|
| Contract detection | Deterministic Python rules | Predictable detection of contract changes |
| Semantic retrieval | Nomic Embed Text | Local embedding generation without external API charges |
| Consumer ranking | Cosine similarity | Rank consumers using semantic relevance |
| Retrieval fallback | TF-IDF | Maintain functionality when embeddings are unavailable |
| Local generation | Qwen 2.5 3B | Support inference on consumer-grade hardware |
| Structured generation | JSON schema | Reduce malformed LLM responses |
| Response validation | Pydantic | Enforce the expected assessment structure |
| Reference normalization | Finding ID filtering | Remove invalid and duplicate references |
| Assessment fallback | Deterministic generation | Maintain availability during provider failures |
| Evaluation | Evidence coverage and reference checks | Provide inspectable quality signals |

## Repository Structure

```text
specsentinel/
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |-- config.py
|   |-- models.py
|   |-- core/
|   |   |-- __init__.py
|   |   |-- openapi_parser.py
|   |   |-- diff_engine.py
|   |   |-- retrieval.py
|   |   |-- llm.py
|   |   `-- evaluator.py
|   `-- data/
|       `-- consumers.json
|-- dashboard/
|   `-- streamlit_app.py
|-- examples/
|   |-- openapi_v1.yaml
|   `-- openapi_v2.yaml
|-- screenshots/
|   |-- backend_logs.png
|   |-- contract_findings.png
|   |-- dashboard_analysis.png
|   `-- pytest_logs.png
|-- tests/
|   |-- test_diff_engine.py
|   `-- test_evaluator.py
|-- .env.example
|-- .gitignore
|-- .dockerignore
|-- Dockerfile
|-- docker-compose.yml
|-- pyproject.toml
|-- requirements.txt
|-- LICENSE
`-- README.md
```

## Getting Started

### Prerequisites

- Python 3.11 or later.
- Git.
- Ollama.
- Approximately 8 GB or more RAM recommended for the 3B model,
  depending on available memory and other running applications.
- Docker (optional).

### 1. Clone the Repository

```bash
git clone https://github.com/ASHISH15012005/specsentinel.git
cd specsentinel
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Install Ollama

Download Ollama from:

https://ollama.com/download

Verify the installation:

```bash
ollama --version
```

Download the required models:

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

Verify the installed models:

```bash
ollama list
```

Ensure the Ollama service is running on port 11434.

### 5. Configure Environment Variables

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Configure `.env`:

```env
AI_PROVIDER=ollama

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=qwen2.5:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text

OPENAI_API_KEY=
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

API_BASE_URL=http://localhost:8000
```

No OpenAI API key is required when using Ollama.

### 6. Start the FastAPI Backend

```bash
python -m uvicorn app.main:app --reload --env-file .env
```

Backend:

http://localhost:8000

Swagger API documentation:

http://localhost:8000/docs

### 7. Start the Streamlit Dashboard

Open another terminal and activate the virtual environment.

```bash
python -m streamlit run dashboard/streamlit_app.py
```

Dashboard:

http://localhost:8501

### 8. Analyze Sample Contracts

Upload the following files through the dashboard:

- `examples/openapi_v1.yaml`
- `examples/openapi_v2.yaml`

Click **Analyze API changes** to generate the report.

## Optional OpenAI Integration

To use OpenAI instead of Ollama, update `.env`:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_api_key
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

OpenAI usage may incur API charges.

## API Documentation

### Health Check

```http
GET /health
```

Example response:

```json
{
  "status": "ok",
  "service": "specsentinel"
}
```

### Analyze API Contracts

```http
POST /analyze
```

The endpoint accepts two multipart file uploads.

| Parameter | Description |
|---|---|
| old_spec | Previous OpenAPI specification |
| new_spec | Updated OpenAPI specification |

Example request:

```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "old_spec=@examples/openapi_v1.yaml" \
  -F "new_spec=@examples/openapi_v2.yaml"
```

On Windows PowerShell:

```powershell
curl.exe -X POST "http://localhost:8000/analyze" `
  -F "old_spec=@examples/openapi_v1.yaml" `
  -F "new_spec=@examples/openapi_v2.yaml"
```

The response contains:

- Deterministic contract change findings.
- Retrieved consumer records and relevance scores.
- Structured risk assessment.
- Supporting evidence references.
- Recommended release checks.
- Evaluation results.

## Example Analysis

The included sample specifications introduce three
contract changes:

| Change | Description |
|---|---|
| Removed operation | GET /customers/{customer_id} |
| Required parameter | The region query parameter becomes mandatory |
| Schema type change | A schema property changes from integer to string |

### Contract Change Detection

![Contract Findings](screenshots/contract_findings.png)

### Observed Local Execution Results

| Metric | Observed Result |
|---|---|
| Detected contract changes | 3 |
| Retrieved potential consumers | 5 |
| LLM provider | Ollama |
| Chat model | Qwen 2.5 3B |
| Embedding model | Nomic Embed Text |
| Retrieval method | ollama_embeddings |
| Analysis execution time | 52.21 seconds |
| HTTP response | 200 OK |
| Structured response validation | Successful |
| External AI API charges | None |

The execution time represents one observed local run and
is not an averaged performance benchmark.

Results and inference latency may vary depending on
hardware, model configuration, and input specifications.

### Backend Execution Logs

![Backend Logs](screenshots/backend_logs.png)

## Testing

Run the existing automated tests:

```bash
python -m pytest -v
```

The test suite currently verifies:

- Removed API operation detection.
- Newly required parameter detection.
- Schema type change detection.
- Unknown consumer reference detection.

### Observed Test Results

```text
tests/test_diff_engine.py::test_detects_removed_operation_and_new_required_parameter PASSED
tests/test_diff_engine.py::test_detects_schema_type_change PASSED
tests/test_evaluator.py::test_flags_unknown_consumer_reference PASSED

3 passed
```

![Pytest Results](screenshots/pytest_logs.png)

The existing tests cover deterministic contract analysis
and reference evaluation. Additional automated tests for
LLM integration and response normalization are planned.

## Development and Debugging

Run the backend with detailed logging:

```bash
python -m uvicorn app.main:app --reload --env-file .env --log-level debug
```

The application logs the major analysis stages:

1. OpenAPI specification parsing.
2. API contract comparison.
3. Consumer retrieval.
4. AI assessment generation.
5. Assessment evaluation.
6. Response construction.

Check currently loaded Ollama models:

```bash
ollama ps
```

If the assessment engine displays `deterministic-fallback`,
inspect the backend logs for provider, timeout, or validation errors.

## Containerization

The repository includes a Dockerfile and Docker Compose
configuration for containerizing the backend.

Local Ollama inference from inside a container requires
the Ollama endpoint to be reachable from that container.

For Docker Desktop, this may require configuring:

```env
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

The primary verified execution environment is the local
Python setup. Containerized Ollama connectivity requires
additional configuration and validation.

## Security Considerations

- Local environment variables are excluded from Git tracking.
- API keys should never be committed to the repository.
- Specification and consumer content are treated as untrusted data.
- LLM responses undergo structured validation.
- Invalid finding references are filtered.
- Provider failures trigger deterministic fallback.

These safeguards reduce certain risks but do not eliminate
prompt injection or unsupported LLM-generated claims.

## Limitations

- Contract comparison covers selected OpenAPI breaking-change
  patterns rather than the complete OpenAPI specification.
- Consumer dependencies are inferred from a sample catalogue.
- Semantic similarity does not establish actual service dependency.
- LLM recommendations require engineering review.
- Evidence coverage is not equivalent to factual accuracy.
- Local inference latency depends on available hardware.
- Authentication, rate limiting, persistent storage, and
  multi-tenant isolation are not currently implemented.
- The current automated test suite does not fully cover
  the AI integration.

## Future Improvements

- GitHub Actions-based continuous integration.
- Automated tests for LLM response normalization.
- Deterministic risk classification enforcement tests.
- Pull request-based API contract analysis.
- PostgreSQL-based contract version history.
- Graph-based service dependency analysis.
- Incremental embedding updates.
- Human feedback and recommendation evaluation.
- Curated retrieval and groundedness benchmarks.
- Production authentication and observability.

## License

This project is licensed under the MIT License.
See the LICENSE file for details.
