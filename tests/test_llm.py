
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from app.core import llm
from app.models import Assessment, ChangeFinding


@pytest.fixture
def findings():
    return [
        ChangeFinding(
            finding_id="F001",
            category="removed_operation",
            severity="critical",
            location="GET /customers/{customer_id}",
            message="Customer endpoint was removed.",
            evidence={}
        ),
        ChangeFinding(
            finding_id="F002",
            category="required_parameter",
            severity="high",
            location="GET /customers",
            message="Region parameter is now required.",
            evidence={}
        )
    ]


@pytest.fixture
def consumers():
    return [
        {
            "service": "Customer Service",
            "owner_team": "Customer Platform",
            "description": "Manages customer information.",
            "used_endpoints": [
                "GET /customers/{customer_id}",
                "GET /customers"
            ],
            "relevance_score": 0.95
        }
    ]


@pytest.fixture(autouse=True)
def configure_ollama(monkeypatch):
    monkeypatch.setattr(
        llm,
        "settings",
        SimpleNamespace(
            ai_provider="ollama",
            ollama_base_url="http://localhost:11434",
            ollama_chat_model="qwen2.5:3b"
        )
    )


def build_response(supporting_findings=None, risk="critical"):
    return {
        "overall_risk": risk,
        "executive_summary": "Customer API compatibility risk.",
        "impacted_consumers": [
            {
                "service": "Customer Service",
                "owner_team": "Customer Platform",
                "impact": "Customer endpoint is affected.",
                "recommended_action": "Update API integration.",
                "supporting_findings": (
                    supporting_findings
                    if supporting_findings is not None
                    else ["F001", "F002"]
                )
            }
        ],
        "release_checks": [
            "Run consumer contract tests."
        ],
        "assumptions": [
            "Consumer catalogue is current."
        ]
    }


def mock_ollama(monkeypatch, payload):
    response = Mock()

    response.json.return_value = {
        "message": {
            "content": json.dumps(payload)
        }
    }

    post = Mock(return_value=response)

    monkeypatch.setattr(
        llm.requests,
        "post",
        post
    )

    return post


def test_valid_llm_response(
    monkeypatch, findings, consumers
):
    post = mock_ollama(
        monkeypatch,
        build_response()
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert isinstance(result, Assessment)
    assert result.generated_by == "qwen2.5:3b"
    assert result.overall_risk == "critical"
    assert len(result.impacted_consumers) == 1

    post.assert_called_once()

    assert post.call_args.args[0].endswith("/api/chat")

    request_body = post.call_args.kwargs["json"]

    assert request_body["stream"] is False
    assert request_body["format"] == Assessment.model_json_schema()


def test_invalid_finding_references_removed(
    monkeypatch, findings, consumers
):
    mock_ollama(
        monkeypatch,
        build_response(["F001", "INVALID_ID"])
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert result.generated_by == "qwen2.5:3b"

    assert (
        result.impacted_consumers[0].supporting_findings
        == ["F001"]
    )


def test_duplicate_finding_references_removed(
    monkeypatch, findings, consumers
):
    mock_ollama(
        monkeypatch,
        build_response(["F001", "F001", "F002", "F002"])
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert result.generated_by == "qwen2.5:3b"

    assert (
        result.impacted_consumers[0].supporting_findings
        == ["F001", "F002"]
    )


def test_dictionary_references_normalized(
    monkeypatch, findings, consumers
):
    mock_ollama(
        monkeypatch,
        build_response([
            {"finding_id": "F001"},
            {"finding_id": "F002"},
            {"finding_id": "UNKNOWN"},
            123,
            None
        ])
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert result.generated_by == "qwen2.5:3b"

    assert (
        result.impacted_consumers[0].supporting_findings
        == ["F001", "F002"]
    )


def test_llm_provider_failure(
    monkeypatch, findings, consumers
):
    monkeypatch.setattr(
        llm.requests,
        "post",
        Mock(
            side_effect=requests.ConnectionError(
                "Ollama unavailable"
            )
        )
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert result.generated_by == "deterministic-fallback"
    assert result.overall_risk == "critical"
    assert len(result.impacted_consumers) == 1


def test_invalid_json_response(
    monkeypatch, findings, consumers
):
    response = Mock()

    response.json.return_value = {
        "message": {
            "content": "Invalid JSON response"
        }
    }

    monkeypatch.setattr(
        llm.requests,
        "post",
        Mock(return_value=response)
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert result.generated_by == "deterministic-fallback"
    assert result.overall_risk == "critical"


def test_invalid_response_schema(
    monkeypatch, findings, consumers
):
    mock_ollama(
        monkeypatch,
        {"overall_risk": "high"}
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert result.generated_by == "deterministic-fallback"
    assert result.overall_risk == "critical"


@pytest.mark.parametrize(
    "llm_risk",
    ["high", "medium", "low", "none"]
)
def test_llm_cannot_downgrade_critical_risk(
    monkeypatch, findings, consumers, llm_risk
):
    mock_ollama(
        monkeypatch,
        build_response(risk=llm_risk)
    )

    result = llm.generate_assessment(
        findings, consumers
    )

    assert result.generated_by == "qwen2.5:3b"
    assert result.overall_risk == "critical"


def test_no_findings_returns_no_risk():
    result = llm.deterministic_assessment([], [])

    assert result.overall_risk == "none"
    assert result.impacted_consumers == []
    assert result.generated_by == "deterministic-fallback"
