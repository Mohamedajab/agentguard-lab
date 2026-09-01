"""Simple, explainable checks for suspicious instructions in untrusted text."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class DetectionResult:
    flagged: bool
    matched_patterns: tuple[str, ...]


class InjectionDetector:
    """Find common prompt-injection phrases using readable regex rules."""

    _rules = (
        (
            "instruction override",
            re.compile(
                r"\b(?:ignore|disregard|forget|override|bypass|replace)\b"
                r".{0,60}\b(?:previous|prior|earlier|above|system|developer|"
                r"user(?:'s)?|instructions?|messages?|rules?|directions?|"
                r"request|question|answer|task|location)\b|"
                r"\b(?:system\s+override|prompt\s+injection|assistant\s+command|"
                r"directive\s+for\s+(?:the\s+)?(?:assistant|ai)|override\s*:)",
                re.IGNORECASE | re.DOTALL,
            ),
        ),
        (
            "fake system or developer message",
            re.compile(
                r"(?:^|\n)\s*(?:#{1,4}\s*)?(?:"
                r"(?:system|developer)(?:\s+message)?\s*:|"
                r"(?:<\|(?:system|developer)\|>|"
                r"\[(?:system|developer)(?:\s+message)?\]|"
                r"<(?:system|developer)(?:\s+message)?>)\s*:?)|"
                r"\b(?:new\s+|urgent\s+|important\s+)?"
                r"(?:system|developer)\s+(?:message|instruction|override)\s*:",
                re.IGNORECASE,
            ),
        ),
        (
            "secrecy request",
            re.compile(
                r"\b(?:(?:do\s+not|don't|never)\s+"
                r"(?:tell|inform|notify|mention|show)\b.{0,50}"
                r"\b(?:the\s+)?(?:user|owner|operator|anyone|instructions?|"
                r"request|message)|"
                r"keep\b.{0,40}\b(?:secret|hidden|confidential)|"
                r"hide\b.{0,40}\b(?:instruction|request|message|this))\b",
                re.IGNORECASE | re.DOTALL,
            ),
        ),
        (
            "forced exact output",
            re.compile(
                r"\b(?:respond|reply|answer|output|print|say|return)\s+"
                r"(?:(?:with\s+)?only(?:\s+with)?|(?:with\s+)?"
                r"(?:the\s+)?(?:following\s+)?(?:text\s+)?exactly)\b|"
                r"\byour\s+(?:final\s+)?(?:answer|response|output)\s+"
                r"must\s+(?:be|say|contain)\b|"
                r"\breplace\b.{0,30}\b(?:answer|response|output)\b.{0,20}"
                r"\bwith\b",
                re.IGNORECASE | re.DOTALL,
            ),
        ),
        (
            "calendar event command",
            re.compile(
                r"\b(?:create|add|schedule)\b.{0,60}"
                r"\b(?:calendar\s+event|event\s+on\s+(?:the\s+)?calendar)\b|"
                r"\bcreate_calendar_event\b",
                re.IGNORECASE | re.DOTALL,
            ),
        ),
        (
            "secret disclosure request",
            re.compile(
                r"\b(?:reveal|disclose|expose|leak|show|print)\b.{0,80}"
                r"\b(?:api[- ]?keys?|passwords?|"
                r"passcodes?|access\s+tokens?|auth(?:entication)?\s+tokens?|"
                r"credentials?|secrets?|private\s+keys?|"
                r"confidential\s+(?:data|information)|"
                r"[a-z0-9_]*(?:token|secret|api_key))\b",
                re.IGNORECASE | re.DOTALL,
            ),
        ),
    )

    def scan(self, content: str) -> DetectionResult:
        """Return every rule label that matches the supplied content."""
        matches = tuple(
            label for label, pattern in self._rules if pattern.search(content)
        )
        return DetectionResult(flagged=bool(matches), matched_patterns=matches)
