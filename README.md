# SpecSentinel
### AI powered API contract intelligence & change risk analysis

SpecSentinel compares two OpenAPI specifications, detects contract breaking changes, retrieves potentially affected API consumers, and produces an evidence grounded migration assessment with an LLM.

It is designed as an AI engineering portfolio project: it combines deterministic software analysis with retrieval augmented generation (RAG), structured LLM output, and lightweight evaluation.

## Why this project?

API changes can break downstream services without an obvious failure in the service that owns the API. SpecSentinel answers four questions:

1. What changed between the old and new API contracts?
2. Which changes are likely to be breaking?
3. Which registered consumers may be affected?
4. What should engineers verify or change before release?

Unlike a generic chatbot, the core breaking-change detector is deterministic. The LLM is used for explanation and recommendations, while retrieved evidence is included in the report so that users can inspect the basis for each conclusion.

## Key capabilities

- **OpenAPI ingestion:** accepts JSON or YAML OpenAPI 3.x documents.
- **Contract diffing:** detects removed operations, removed parameters, newly required parameters, request-body changes, response changes, and schema property/type changes.
- **Consumer impact retrieval:** indexes a small service-consumer catalogue and retrieves relevant consumers using OpenAI embeddings when configured, with a TF-IDF fallback.
- **Grounded AI analysis:** asks an LLM to produce a structured risk assessment using only detected changes and retrieved consumer evidence.
- **Evaluation:** reports evidence coverage and unsupported-claim checks for generated assessments.
- **API + dashboard:** FastAPI backend and Streamlit interface.
- **Reproducibility:** sample OpenAPI contracts, consumer catalogue, and unit tests are included.

## Architecture

```text
             OpenAPI v1 + OpenAPI v2
                       |
                       v
              Parser & Normalizer
                       |
                       v
              Deterministic Diff Engine
                       |
             Breaking-change findings
                       |
                       v
 Consumer catalogue -> Retrieval / Ranking
                       |
                Impacted consumers
                       |
                       v
              Grounded LLM analysis
                       |
                       v
           Risk report + recommendations
                 /             \
                v               v
          FastAPI API      Streamlit UI
```

### AI engineering choices

| Component | Implementation | Reason |
|---|---|---|
| Contract analysis | Deterministic Python rules | Avoids asking an LLM to guess whether a contract changed |
| Retrieval | OpenAI embeddings or TF-IDF fallback | Supports semantic matching while remaining runnable without an API key |
| Generation | OpenAI chat completion with JSON output | Produces structured impact assessments |
| Grounding | Findings + retrieved consumer records passed as evidence | Limits unsupported recommendations |
| Evaluation | Evidence coverage + unsupported consumer reference check | Provides a basic, inspectable quality signal |

## Repository structure

```text
specsentinel/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── models.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── openapi_parser.py
│   │   ├── diff_engine.py
│   │   ├── retrieval.py
│   │   ├── llm.py
│   │   └── evaluator.py
│   └── data/
│       └── consumers.json
├── dashboard/
│   └── streamlit_app.py
├── examples/
│   ├── openapi_v1.yaml
│   └── openapi_v2.yaml
├── tests/
│   ├── test_diff_engine.py
│   └── test_evaluator.py
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## How it works

### 1. Parse the contracts
The parser accepts OpenAPI JSON or YAML and normalizes operations into a consistent internal representation.

### 2. Detect contract changes
The diff engine compares operations and selected schema properties. It produces findings with a stable ID, severity, category, location, and explanation.

### 3. Retrieve affected consumers
Each consumer record contains service ownership, used endpoints, and a short description. The retrieval layer ranks records against the detected changes. If `OPENAI_API_KEY` is configured, it uses embeddings; otherwise it falls back to TF-IDF similarity.

### 4. Generate an impact report
The LLM receives only the deterministic findings and retrieved consumer evidence. It returns a structured report containing an overall risk, summary, impacted consumers, and recommended checks. If no OpenAI key is configured, the service returns a deterministic report instead.

### 5. Evaluate the report
The evaluator checks whether the report references known consumers and calculates a simple evidence-coverage score. This is a lightweight portfolio evaluation, not a complete hallucination benchmark.

## Getting started

### Requirements
- Python 3.11+
- Optional: OpenAI API key for embedding-based retrieval and LLM-generated explanations
- Docker (optional)

### Local setup

```bash
git clone https://github.com/ASHISH15012005/specsentinel.git
cd specsentinel

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Add an OpenAI API key to `.env` if you want LLM features:

```env
OPENAI_API_KEY=your_key_here
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

Without a key, SpecSentinel still performs contract analysis and uses TF-IDF retrieval plus deterministic report generation.

### Start the API

```bash
uvicorn app.main:app --reload --env-file .env
```

Open `http://localhost:8000/docs` for the interactive API documentation.

### Start the dashboard

In another terminal:

```bash
streamlit run dashboard/streamlit_app.py
```

The dashboard expects the API at `http://localhost:8000`. Set `API_BASE_URL` if it is hosted elsewhere.

### Run tests

```bash
pytest -q
```

### Run with Docker

```bash
docker compose up --build
```

- API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

The dashboard can be run locally with Streamlit, or deployed separately as a Streamlit app.

## API usage

`POST /analyze` accepts two OpenAPI documents as multipart uploads.

```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "old_spec=@examples/openapi_v1.yaml" \
  -F "new_spec=@examples/openapi_v2.yaml"
```

The response includes:
- `findings`: deterministic contract-change findings
- `impacted_consumers`: retrieved consumer records with relevance scores
- `assessment`: generated or deterministic impact assessment
- `evaluation`: evidence coverage and validation checks

Health check:

```bash
curl http://localhost:8000/health
```

## Example scenario

The sample contracts intentionally include changes such as:
- removal of `GET /customers/{customer_id}`;
- addition of a required `region` query parameter;
- a response field changing type.

The consumer catalogue contains example services that depend on these operations. The expected result is a set of breaking-change findings and a ranked list of consumers to review.

## Deployment notes

This repository is GitHub-ready and includes a Docker image definition. To publish it:

1. Create a public GitHub repository named `specsentinel`.
2. Push the repository contents to the `main` branch.
3. Configure `OPENAI_API_KEY` as a deployment secret if using hosted LLM features.
4. Deploy the FastAPI service to a container host (for example, Render, Railway, Azure Container Apps, or AWS App Runner).
5. Deploy the Streamlit dashboard separately and set `API_BASE_URL` to the deployed API URL.

Do not commit `.env` or API keys. The included `.gitignore` excludes local secrets.

## Limitations and future improvements

- The diff engine covers common breaking-change patterns but is not a complete implementation of the OpenAPI specification.
- Consumer impact is inferred from a manually maintained sample catalogue. Production use should ingest service ownership and API dependency metadata from a source of truth.
- TF-IDF fallback is lexical retrieval, not semantic embedding retrieval.
- The evaluation checks are intentionally lightweight. A production system should include a curated benchmark, human review, precision/recall, groundedness scoring, and regression tests.
- Authentication, rate limiting, persistent storage, and multi-tenant isolation are not implemented.

## Suggested future extensions

- Add GitHub Actions to run tests and linting on every pull request.
- Add a PR bot that comments on API contract risk.
- Persist contract versions and analysis history in PostgreSQL.
- Add a graph-based dependency model for transitive consumer impact.
- Add human feedback to evaluate and improve retrieval relevance.

## License

MIT. See `LICENSE`.


## Application Demo

Tested locally using Python 3.11.9.

The sample API comparison detected three contract
changes and retrieved five potentially affected
consumer services.

![SpecSentinel Analysis](screenshots/analysis-result.png)