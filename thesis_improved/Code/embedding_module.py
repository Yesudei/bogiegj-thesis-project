"""Pure-Python embedding helpers for the thesis prototype."""

from __future__ import annotations

import hashlib
import math
import re
from typing import Dict, Iterable, List


Vector = Dict[int, float]


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


class EmbeddingGenerator:
    def __init__(self, model_name: str = "hash-embedding", fallback_dimension: int = 256):
        self.model_name = model_name
        self.fallback_dimension = fallback_dimension

    def _hash_embedding(self, text: str) -> Vector:
        normalized = _normalize_text(text)
        vector: Vector = {}

        for token in normalized.split():
            token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
            index = int(token_hash[:8], 16) % self.fallback_dimension
            sign = 1.0 if int(token_hash[8:16], 16) % 2 == 0 else -1.0
            weight = 1.0 + math.log(len(token) + 1)
            vector[index] = vector.get(index, 0.0) + sign * weight

        norm = math.sqrt(sum(value * value for value in vector.values()))
        if norm > 0:
            vector = {index: value / norm for index, value in vector.items()}
        return vector

    def create_embedding(self, text: str) -> Vector:
        return self._hash_embedding(text)

    def create_embeddings(self, texts: Iterable[str]) -> List[Vector]:
        return [self._hash_embedding(text) for text in texts]

    def get_embedding_dimension(self) -> int:
        return self.fallback_dimension
