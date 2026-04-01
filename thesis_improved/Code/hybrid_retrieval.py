"""Hybrid retrieval over vector similarity and lightweight keyword matching."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Tuple

from embedding_module import EmbeddingGenerator
from vector_search import VectorSearch


def _tokenize(text: str) -> List[str]:
    return re.findall(r"\w+", text.lower())


class HybridRetrieval:
    def __init__(
        self,
        documents: List[Dict],
        vector_weight: float = 0.7,
        keyword_weight: float = 0.3,
        embedding_generator: EmbeddingGenerator | None = None,
    ):
        self.vector_weight = vector_weight
        self.keyword_weight = keyword_weight
        self.documents = documents
        self.embedding_generator = embedding_generator or EmbeddingGenerator()
        self.document_map = {doc["id"]: doc for doc in documents}

        contents = [doc["content"] for doc in documents]
        self.document_embeddings = self.embedding_generator.create_embeddings(contents) if contents else []
        dimension = self.embedding_generator.get_embedding_dimension()
        self.vector_engine = VectorSearch(dimension=dimension)
        if documents:
            self.vector_engine.add_vectors(self.document_embeddings, documents)

        self.document_term_counts = {doc["id"]: Counter(_tokenize(doc["content"])) for doc in documents}
        self.document_lengths = {doc_id: sum(counter.values()) for doc_id, counter in self.document_term_counts.items()}
        self.average_document_length = (
            sum(self.document_lengths.values()) / len(self.document_lengths) if self.document_lengths else 0.0
        )

        document_frequency: Counter = Counter()
        for term_counts in self.document_term_counts.values():
            document_frequency.update(term_counts.keys())
        self.document_frequency = document_frequency

    def vector_search(self, query_embedding: Dict[int, float], top_k: int) -> List[Tuple[str, float]]:
        return [(doc["id"], score) for doc, score in self.vector_engine.search(query_embedding, k=top_k)]

    def keyword_search(self, query: str, top_k: int) -> List[Tuple[str, float]]:
        terms = _tokenize(query)
        if not terms or not self.documents:
            return []

        total_docs = len(self.documents)
        scores: Dict[str, float] = {}
        k1 = 1.5
        b = 0.75

        for doc_id, term_counts in self.document_term_counts.items():
            doc_len = self.document_lengths[doc_id] or 1
            score = 0.0
            for term in terms:
                tf = term_counts.get(term, 0)
                if tf == 0:
                    continue

                df = self.document_frequency.get(term, 0)
                idf = math.log(1 + (total_docs - df + 0.5) / (df + 0.5))
                denominator = tf + k1 * (1 - b + b * doc_len / max(self.average_document_length, 1))
                score += idf * ((tf * (k1 + 1)) / denominator)

            if score > 0:
                scores[doc_id] = score

        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        return ranked[:top_k]

    def hybrid_search(self, query: str, query_embedding: Dict[int, float] | None = None, top_k: int = 5) -> List[Tuple[Dict, float]]:
        if query_embedding is None:
            query_embedding = self.embedding_generator.create_embedding(query)

        vector_results = self.vector_search(query_embedding, top_k * 2)
        keyword_results = self.keyword_search(query, top_k * 2)

        combined_scores: Dict[str, float] = {}
        for doc_id, vector_score in vector_results:
            combined_scores[doc_id] = combined_scores.get(doc_id, 0.0) + vector_score * self.vector_weight

        for doc_id, keyword_score in keyword_results:
            combined_scores[doc_id] = combined_scores.get(doc_id, 0.0) + keyword_score * self.keyword_weight

        ranked = sorted(combined_scores.items(), key=lambda item: item[1], reverse=True)[:top_k]
        return [(self.document_map[doc_id], score) for doc_id, score in ranked]
