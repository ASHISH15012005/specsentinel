from typing import Any, Literal
from pydantic import BaseModel, Field

class ChangeFinding(BaseModel):
    finding_id: str
    category: str
    severity: Literal["critical", "high", "medium", "low"]
    location: str
    message: str
    evidence: dict[str, Any] = Field(default_factory=dict)

class ConsumerMatch(BaseModel):
    service: str
    owner_team: str
    description: str
    used_endpoints: list[str]
    relevance_score: float

class ImpactedConsumer(BaseModel):
    service: str
    owner_team: str
    impact: str
    recommended_action: str
    supporting_findings: list[str]

class Assessment(BaseModel):
    overall_risk: Literal["critical", "high", "medium", "low", "none"]
    executive_summary: str
    impacted_consumers: list[ImpactedConsumer] = Field(default_factory=list)
    release_checks: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    generated_by: str = "deterministic-fallback"

class Evaluation(BaseModel):
    evidence_coverage: float
    consumer_references_valid: bool
    unsupported_consumer_names: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)

class AnalysisResponse(BaseModel):
    findings: list[ChangeFinding]
    impacted_consumers: list[ConsumerMatch]
    assessment: Assessment
    evaluation: Evaluation
