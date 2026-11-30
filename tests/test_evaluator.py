from app.core.evaluator import evaluate_assessment
from app.models import Assessment, ImpactedConsumer

def test_flags_unknown_consumer_reference():
    assessment = Assessment(
        overall_risk="high",
        executive_summary="Potential impact.",
        impacted_consumers=[
            ImpactedConsumer(
                service="unknown-service",
                owner_team="Unknown",
                impact="Potentially affected.",
                recommended_action="Review usage.",
                supporting_findings=[]
            )
        ]
    )
    result = evaluate_assessment(assessment, [{"service": "known-service"}])
    assert result.consumer_references_valid is False
    assert result.unsupported_consumer_names == ["unknown-service"]
