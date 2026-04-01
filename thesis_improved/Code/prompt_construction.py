"""Prompt and answer formatting helpers for the thesis prototype."""

from __future__ import annotations

from typing import Dict, List


SYSTEM_PROMPT = (
    "You are an assistant for a thesis prototype about gender equality, inclusion, "
    "and respectful communication. Base answers on retrieved documents, avoid making "
    "up facts, use neutral supportive language, and cite the sources you used."
)


class PromptBuilder:
    def __init__(self):
        self.system_prompt = SYSTEM_PROMPT

    def build_prompt(self, query: str, context_documents: List[Dict], include_citations: bool = True) -> str:
        context_text = "\n\n".join(
            f"[{index}] {doc['content']}" for index, doc in enumerate(context_documents, start=1)
        )

        citation_instruction = "Include source numbers in the answer." if include_citations else "No citations needed."
        return (
            f"{self.system_prompt}\n\n"
            f"Context:\n{context_text}\n\n"
            f"Question: {query}\n"
            f"Instruction: {citation_instruction}"
        )

    def draft_answer(self, query: str, context_documents: List[Dict]) -> str:
        if not context_documents:
            return "I could not find enough supporting information in the local knowledge base for that question."

        lead = f"Here is a grounded answer to: {query}"
        bullet_lines = []
        for index, document in enumerate(context_documents, start=1):
            snippet = document["content"][:220].strip()
            if len(document["content"]) > 220:
                snippet += "..."
            bullet_lines.append(f"- [{index}] {snippet}")

        return "\n".join([lead, "", *bullet_lines])

    def format_citations(self, answer: str, context_documents: List[Dict]) -> Dict:
        citations = []
        for index, doc in enumerate(context_documents, start=1):
            metadata = doc.get("metadata", {})
            citations.append(
                {
                    "id": index,
                    "title": doc.get("title") or metadata.get("title") or "Untitled source",
                    "url": doc.get("url") or metadata.get("url") or "",
                    "source_type": doc.get("source_type") or metadata.get("source_type") or "unknown",
                    "chunk_index": metadata.get("chunk_index"),
                }
            )

        return {"answer": answer, "citations": citations}
