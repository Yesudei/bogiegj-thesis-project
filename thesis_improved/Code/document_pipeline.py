"""Simple document cleaning and chunking pipeline for the thesis prototype."""

from __future__ import annotations

import html
import re
from typing import Dict, Iterable, List

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover - optional dependency
    BeautifulSoup = None


class DocumentProcessor:
    def __init__(self, chunk_size: int = 180, chunk_overlap: int = 30, min_chunk_words: int = 30):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_words = min_chunk_words

    def clean_text(self, text: str) -> str:
        cleaned = html.unescape(text or "")
        if BeautifulSoup is not None:
            cleaned = BeautifulSoup(cleaned, "html.parser").get_text(" ")
        cleaned = re.sub(r"=== PAGE \d+ ===", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned.strip()

    def split_into_chunks(self, text: str) -> List[str]:
        words = text.split()
        if not words:
            return []

        step = max(1, self.chunk_size - self.chunk_overlap)
        chunks: List[str] = []

        for start in range(0, len(words), step):
            chunk_words = words[start : start + self.chunk_size]
            if len(chunk_words) < self.min_chunk_words:
                continue
            chunks.append(" ".join(chunk_words))

        return chunks

    def extract_metadata(self, source: Dict, chunk_index: int, chunk_count: int) -> Dict:
        return {
            "title": source.get("title", ""),
            "source_type": source.get("type", source.get("source_type", "unknown")),
            "url": source.get("url", ""),
            "date": source.get("date", ""),
            "language": source.get("language", "mn"),
            "chunk_index": chunk_index,
            "chunk_count": chunk_count,
        }

    def process_document(self, text: str, source: Dict) -> List[Dict]:
        cleaned_text = self.clean_text(text)
        chunks = self.split_into_chunks(cleaned_text)

        processed: List[Dict] = []
        for index, chunk in enumerate(chunks):
            processed.append(
                {
                    "id": f"{source.get('id', source.get('title', 'source'))}-chunk-{index}",
                    "content": chunk,
                    "metadata": self.extract_metadata(source, index, len(chunks)),
                    "title": source.get("title", ""),
                    "url": source.get("url", ""),
                    "source_type": source.get("type", source.get("source_type", "unknown")),
                }
            )
        return processed

    def process_corpus(self, documents: Iterable[Dict]) -> List[Dict]:
        all_chunks: List[Dict] = []
        for document in documents:
            all_chunks.extend(self.process_document(document.get("content", ""), document))
        return all_chunks
