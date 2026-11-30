
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from app.core import retrieval
from app.core.retrieval import ConsumerRetriever


@pytest.fixture
def records():
    return [
        {
            "service": "Customer Service",
            "owner_team": "Customer Platform",
            "description": "Customer profile management",
            "used_endpoints": ["GET /customers"]
        },
        {
            "service": "Payment Service",
            "owner_team": "Payments Platform",
            "description": "Payment transaction processing",
            "used_endpoints": ["POST /payments"]
        }
    ]


@pytest.fixture(autouse=True)
def configure_ollama(monkeypatch):
    monkeypatch.setattr(
        retrieval,
        "settings",
        SimpleNamespace(
            ai_provider="ollama",
            ollama_base_url="http://localhost:11434",
            ollama_embedding_model="nomic-embed-text",
            openai_api_key=""
        )
    )


def test_semantic_embedding_retrieval(
    monkeypatch, records
):
    retriever = ConsumerRetriever(records)

    mock_embed = Mock(
        side_effect=[
            [[1.0, 0.0]],
            [[1.0, 0.0], [0.0, 1.0]]
        ]
    )

    monkeypatch.setattr(
        retriever,
        "_embed",
        mock_embed
    )

    results = retriever.search(
        "customer profile",
        top_k=2
    )

    assert len(results) == 1
    assert results[0]["service"] == "Customer Service"
    assert results[0]["retrieval_method"] == "ollama_embeddings"
    assert results[0]["relevance_score"] == pytest.approx(1.0)


def test_embedding_failure_uses_tfidf(
    monkeypatch, records
):
    retriever = ConsumerRetriever(records)

    monkeypatch.setattr(
        retriever,
        "_embed",
        Mock(
            side_effect=requests.ConnectionError(
                "Embedding provider unavailable"
            )
        )
    )

    results = retriever.search(
        "customer profile",
        top_k=2
    )

    assert len(results) > 0
    assert results[0]["service"] == "Customer Service"
    assert results[0]["retrieval_method"] == "tfidf"


def test_embedding_matrix_is_cached(
    monkeypatch, records
):
    retriever = ConsumerRetriever(records)

    mock_embed = Mock(
        side_effect=[
            [[1.0, 0.0]],
            [[1.0, 0.0], [0.0, 1.0]],
            [[0.0, 1.0]]
        ]
    )

    monkeypatch.setattr(
        retriever,
        "_embed",
        mock_embed
    )

    first = retriever.search("customer")
    second = retriever.search("payment")

    assert first[0]["service"] == "Customer Service"
    assert second[0]["service"] == "Payment Service"

    assert mock_embed.call_count == 3
    assert retriever._embedding_matrix is not None


def test_ollama_embedding_api_request(
    monkeypatch, records
):
    retriever = ConsumerRetriever(records)

    response = Mock()

    response.json.return_value = {
        "embeddings": [[0.8, 0.2]]
    }

    post = Mock(return_value=response)

    monkeypatch.setattr(
        retrieval.requests,
        "post",
        post
    )

    result = retriever._embed(["customer"])

    assert result == [[0.8, 0.2]]

    post.assert_called_once_with(
        "http://localhost:11434/api/embed",
        json={
            "model": "nomic-embed-text",
            "input": ["customer"]
        },
        timeout=120
    )


def test_empty_query_returns_no_results(records):
    retriever = ConsumerRetriever(records)

    assert retriever.search("") == []
    assert retriever.search("   ") == []


def test_empty_catalogue_returns_no_results():
    retriever = ConsumerRetriever([])

    assert retriever.search("customer") == []


def test_top_k_limits_results(
    monkeypatch, records
):
    retriever = ConsumerRetriever(records)

    monkeypatch.setattr(
        retriever,
        "_embed",
        Mock(
            side_effect=[
                [[1.0, 1.0]],
                [[1.0, 0.0], [0.0, 1.0]]
            ]
        )
    )

    results = retriever.search(
        "customer payment",
        top_k=1
    )

    assert len(results) == 1
