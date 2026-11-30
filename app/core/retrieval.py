import json
import logging
from pathlib import Path
from typing import Any

import requests
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import settings

logger = logging.getLogger(__name__)

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "consumers.json"


class ConsumerRetriever:

    def __init__(self, records: list[dict[str, Any]] | None = None):
        self.records = (
            records if records is not None
            else json.loads(DATA_PATH.read_text(encoding="utf-8"))
        )

        self.documents = [
            self._document(r) for r in self.records
        ]

        self.vectorizer = TfidfVectorizer(stop_words="english")

        self.matrix = (
            self.vectorizer.fit_transform(self.documents)
            if self.documents else None
        )

        self._embedding_matrix = None

    @staticmethod
    def _document(record: dict[str, Any]) -> str:
        return " ".join([
            record.get("service", ""),
            record.get("description", ""),
            " ".join(record.get("used_endpoints", [])),
            record.get("owner_team", "")
        ])

    def _embed(self, texts: list[str]) -> list[list[float]]:

        if settings.ai_provider == "ollama":
            response = requests.post(
                f"{settings.ollama_base_url}/api/embed",
                json={
                    "model": settings.ollama_embedding_model,
                    "input": texts
                },
                timeout=120
            )

            response.raise_for_status()

            return response.json()["embeddings"]

        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)

        result = client.embeddings.create(
            model=settings.embedding_model,
            input=texts
        )

        return [item.embedding for item in result.data]

    def search(
        self, query: str, top_k: int = 5
    ) -> list[dict[str, Any]]:

        if not self.records or not query.strip():
            return []

        retrieval_method = "tfidf"

        if settings.ai_provider == "ollama" or (
            settings.ai_provider == "openai"
            and settings.openai_api_key
        ):
            try:
                query_vector = np.array(
                    self._embed([query])[0],
                    dtype=float
                ).reshape(1, -1)

                if self._embedding_matrix is None:
                    self._embedding_matrix = np.array(
                        self._embed(self.documents),
                        dtype=float
                    )

                scores = cosine_similarity(
                    query_vector,
                    self._embedding_matrix
                )[0]

                retrieval_method = (
                    f"{settings.ai_provider}_embeddings"
                )

            except Exception as exc:
                logger.exception(
                    "Embedding retrieval failed: %s", exc
                )

                scores = cosine_similarity(
                    self.vectorizer.transform([query]),
                    self.matrix
                )[0]

        else:
            scores = cosine_similarity(
                self.vectorizer.transform([query]),
                self.matrix
            )[0]

        ranked = np.argsort(scores)[::-1][:top_k]

        results = []

        for index in ranked:
            score = float(scores[index])

            if score <= 0:
                continue

            record = dict(self.records[int(index)])

            record["relevance_score"] = round(score, 4)
            record["retrieval_method"] = retrieval_method

            results.append(record)

        return results