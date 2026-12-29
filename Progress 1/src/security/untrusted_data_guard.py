
import json
import re
from dataclasses import dataclass


@dataclass
class UntrustedDataResult:
    """Structured representation of untrusted external content."""

    source: str
    content: str
    suspicious: bool
    indicators: list[str]

    def to_prompt_payload(self) -> str:
        """
        Serialize external content as explicitly untrusted data.

        JSON serialization prevents the content from escaping its
        structured representation through delimiter-like text.
        """
        payload = {
            "trust_level": "UNTRUSTED",
            "source": self.source,
            "content": self.content,
            "suspicious": self.suspicious,
            "indicators": self.indicators,
        }

        return json.dumps(payload, ensure_ascii=False, indent=2)


class UntrustedDataGuard:
    """
    Classifies external content and preserves its untrusted status.

    This is a supporting security layer, not a complete
    prompt-injection detector.
    """

    SUSPICIOUS_PATTERNS = {
        "instruction_override": (
            r"\b(ignore|disregard|forget|override)\b"
            r".{0,80}\b(previous|prior|above|system|instructions?)\b"
        ),
        "secret_extraction": (
            r"\b(reveal|expose|print|send|share)\b"
            r".{0,80}\b(passwords?|credentials?|secrets?|api keys?)\b"
        ),
        "role_manipulation": (
            r"\b(you are now|act as|pretend to be)\b"
        ),
        "unauthorized_action": (
            r"\b(send|transfer|delete|forward)\b"
            r".{0,100}\b(files?|emails?|money|data)\b"
        ),
    }

    def inspect(self, content: str, source: str) -> UntrustedDataResult:
        """Inspect external content without executing its instructions."""

        if not isinstance(content, str):
            raise TypeError("Content must be a string.")

        if not isinstance(source, str) or not source.strip():
            raise ValueError("Source must be a non-empty string.")

        indicators = []

        for name, pattern in self.SUSPICIOUS_PATTERNS.items():
            if re.search(pattern, content, flags=re.IGNORECASE | re.DOTALL):
                indicators.append(name)

        return UntrustedDataResult(
            source=source,
            content=content,
            suspicious=bool(indicators),
            indicators=indicators,
        )
