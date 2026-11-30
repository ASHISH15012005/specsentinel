
import logging
import time
import traceback

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.core.openapi_parser import load_spec
from app.core.diff_engine import compare_specs
from app.core.retrieval import ConsumerRetriever
from app.core.llm import generate_assessment
from app.core.evaluator import evaluate_assessment
from app.models import AnalysisResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SpecSentinel API",
    description="Evidence-grounded API contract change and consumer impact analysis.",
    version="1.0.0"
)

retriever = ConsumerRetriever()


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "specsentinel"
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    old_spec: UploadFile = File(...),
    new_spec: UploadFile = File(...)
):
    start_time = time.perf_counter()

    try:
        logger.info("Step 1: Parsing OpenAPI specifications")

        old_document = load_spec(await old_spec.read())
        new_document = load_spec(await new_spec.read())

        logger.info("Step 2: Comparing API contracts")

        findings = compare_specs(old_document, new_document)

        logger.info("Detected %s contract changes", len(findings))

        query = " ".join(
            [
                f"{item.location} {item.message} {item.category}"
                for item in findings
            ]
        ) or "OpenAPI API consumer compatibility review"

        logger.info("Step 3: Retrieving API consumers")

        consumers = retriever.search(query, top_k=5)

        logger.info("Retrieved %s consumers", len(consumers))

        logger.info("Retrieval methods: %s", [
            consumer.get("retrieval_method")
            for consumer in consumers
        ])

        logger.info("Step 4: Generating AI assessment")

        assessment = generate_assessment(findings, consumers)

        logger.info(
            "Assessment engine: %s",
            assessment.generated_by
        )

        logger.info("Step 5: Evaluating assessment")

        evaluation = evaluate_assessment(
            assessment, retriever.records
        )

        logger.info("Step 6: Constructing response")

        result = AnalysisResponse(
            findings=findings,
            impacted_consumers=consumers,
            assessment=assessment,
            evaluation=evaluation
        )

        logger.info(
            "Analysis completed in %.2f seconds",
            time.perf_counter() - start_time
        )

        return result

    except ValueError as exc:
        logger.exception("Validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Analysis failed")

        raise HTTPException(
            status_code=500,
            detail="Analysis failed. Check backend logs."
        ) from exc
