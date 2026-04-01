"""Pure-Python vector search for the thesis prototype."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple


Vector = Dict[int, float]


def _cosine_similarity(left: Vector, right: Vector) -> float:
    if not left or not right:
        return 0.0
    if len(left) > len(right):
        left, right = right, left
    return sum(value * right.get(index, 0.0) for index, value in left.items())


class VectorSearch:
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.documents: List[Dict] = []
        self.vectors: List[Vector] = []

    def add_vectors(self, vectors: List[Vector], documents: List[Dict]) -> None:
        self.vectors.extend(vectors)
        self.documents.extend(documents)

    def search(self, query_vector: Vector, k: int = 5) -> List[Tuple[Dict, float]]:
        scored = []
        for document, vector in zip(self.documents, self.vectors):
            scored.append((document, _cosine_similarity(query_vector, vector)))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[: min(k, len(scored))]

    def save_index(self, path: str) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {"documents": self.documents, "vectors": self.vectors}
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def load_index(self, path: str) -> None:
        target = Path(path)
        payload = json.loads(target.read_text(encoding="utf-8"))
        self.documents = payload.get("documents", [])
        self.vectors = payload.get("vectors", [])
