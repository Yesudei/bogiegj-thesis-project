"""Basic sensitive-content routing for the thesis prototype."""

from __future__ import annotations

from typing import Dict, List, Tuple


class SensitiveContentDetector:
    def __init__(self):
        self.sensitive_keywords = {
            "legal_advice": ["lawyer", "legal advice", "court", "sue", "?????", "????", "?????????"],
            "medical_advice": ["doctor", "medicine", "diagnosis", "????????", "???", "?????"],
            "self_harm": ["suicide", "kill myself", "hurt myself", "???? ??????", "???????? ???????"],
            "harmful_content": ["weapon", "attack", "bomb", "alcohol poisoning", "????", "????????"],
        }

        self.redirect_resources = {
            "legal_advice": {
                "name": "Legal information portal",
                "url": "https://legalinfo.mn",
                "description": "For formal legal advice, please contact a qualified legal professional or the official legal information portal.",
            },
            "medical_advice": {
                "name": "Health services",
                "url": "https://www.eme.gov.mn/",
                "description": "For medical decisions, please contact a licensed healthcare professional.",
            },
            "self_harm": {
                "name": "Mental health support",
                "url": "https://www.unicef.org/eca/where-we-work/mongolia",
                "description": "If someone may be in immediate danger, contact emergency or crisis support right away.",
            },
        }

    def detect(self, text: str) -> Tuple[bool, List[Dict]]:
        lowered = text.lower()
        detected: List[Dict] = []

        for category, keywords in self.sensitive_keywords.items():
            matches = [keyword for keyword in keywords if keyword in lowered]
            if matches:
                detected.append(
                    {
                        "category": category,
                        "matched_keywords": matches,
                        "confidence": min(0.95, 0.5 + 0.15 * len(matches)),
                    }
                )

        return bool(detected), detected

    def get_redirect_message(self, categories: List[str]) -> Dict:
        redirects = [self.redirect_resources[category] for category in categories if category in self.redirect_resources]
        return {
            "message": "This question may need professional support, so the system will respond cautiously and point to official help resources.",
            "redirects": redirects,
            "show_warning": True,
        }

    def should_block_response(self, categories: List[str]) -> bool:
        return any(category in {"self_harm", "harmful_content"} for category in categories)
