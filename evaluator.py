from app.models import Assessment, Evaluation

def evaluate_assessment(assessment: Assessment, known_consumers: list[dict]) -> Evaluation:
    known = {item.get("service", "").casefold() for item in known_consumers}
    referenced = {item.service.casefold() for item in assessment.impacted_consumers}
    unsupported = sorted(name for name in referenced if name not in known)
    total = len(assessment.impacted_consumers)
    valid_count = total - len(unsupported)
    coverage = 1.0 if total == 0 else valid_count / total
    notes = [
        "Evidence coverage measures whether named impacted services exist in the supplied consumer catalogue.",
        "This check does not prove that every impact statement is factually correct."
    ]
    return Evaluation(
        evidence_coverage=round(coverage, 3),
        consumer_references_valid=len(unsupported) == 0,
        unsupported_consumer_names=unsupported,
        notes=notes
    )
