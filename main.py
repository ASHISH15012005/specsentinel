from fastapi import FastAPI, File, HTTPException, UploadFile
from app.core.openapi_parser import load_spec
from app.core.diff_engine import compare_specs
from app.core.retrieval import ConsumerRetriever
from app.core.llm import generate_assessment
from app.core.evaluator import evaluate_assessment
from app.models import AnalysisResponse

app = FastAPI(
    title="SpecSentinel API",
    description="Evidence-grounded API contract change and consumer impact analysis.",
    version="1.0.0"
)

retriever = ConsumerRetriever()

@app.get("/health")
def health():
    return {"status": "ok", "service": "specsentinel"}

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(old_spec: UploadFile = File(...), new_spec: UploadFile = File(...)):
    try:
        old_document = load_spec(await old_spec.read())
        new_document = load_spec(await new_spec.read())
        findings = compare_specs(old_document, new_document)
        query = " ".join(
            [f"{item.location} {item.message} {item.category}" for item in findings]
        ) or "OpenAPI API consumer compatibility review"
        consumers = retriever.search(query, top_k=5)
        assessment = generate_assessment(findings, consumers)
        evaluation = evaluate_assessment(assessment, retriever.records)
        return AnalysisResponse(
            findings=findings,
            impacted_consumers=consumers,
            assessment=assessment,
            evaluation=evaluation
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {type(exc).__name__}") from exc
