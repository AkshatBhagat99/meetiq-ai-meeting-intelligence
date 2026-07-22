from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from datetime import date
from typing import Iterable

from .date_utils import parse_relative_date
from .preprocessing import TranscriptLine, normalize_text

ACTION_PATTERNS = [
    re.compile(r"\b(?:i will|i'll|i can|let me)\s+(.+)", re.I),
    re.compile(r"\b([A-Z][a-z]+)\s+will\s+(.+)", re.I),
    re.compile(r"\bwe need to\s+(.+)", re.I),
    re.compile(r"\baction item[:\s]+(.+)", re.I),
]
DECISION_PATTERN = re.compile(
    r"\b(?:we agreed to|we decided to|the decision is to|approved to|we will proceed with|the team confirmed)\b",
    re.I,
)
RISK_PATTERN = re.compile(
    r"\b(?:there is a risk|risk that|blocked by|cannot proceed|may delay|could delay|waiting for|dependency on|concern that)\b",
    re.I,
)
QUESTION_PATTERN = re.compile(r"\?$|\b(?:what|why|when|where|who|which|how|has|have|is|are|can|could|should|do|does|did)\b.+\?", re.I)
DEADLINE_PATTERN = re.compile(
    r"\b(?:by|before|on)\s+(today|tomorrow|next\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|end of (?:week|month)|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{1,2}(?:,\s*\d{4})?)",
    re.I,
)


@dataclass
class ExtractedItem:
    item_type: str
    source_line: int
    speaker: str
    text: str
    owner: str | None = None
    due_date: str | None = None
    confidence: float = 0.0


def classify_sentence(text: str) -> tuple[str, float]:
    clean = normalize_text(text)
    if DECISION_PATTERN.search(clean):
        return "decision", 0.95
    if RISK_PATTERN.search(clean):
        return "risk", 0.91
    if QUESTION_PATTERN.search(clean):
        return "question", 0.94
    if any(pattern.search(clean) for pattern in ACTION_PATTERNS):
        return "action", 0.90
    return "general", 0.65


def _strip_deadline(action_text: str) -> tuple[str, str | None]:
    match = DEADLINE_PATTERN.search(action_text)
    if not match:
        return action_text.rstrip("."), None
    deadline_phrase = match.group(1)
    cleaned = (action_text[: match.start()] + action_text[match.end() :]).strip(" ,.")
    return cleaned, deadline_phrase


def extract_action(text: str, speaker: str, reference_date: date, line_number: int) -> ExtractedItem | None:
    clean = normalize_text(text)
    for pattern in ACTION_PATTERNS:
        match = pattern.search(clean)
        if not match:
            continue
        if pattern.pattern.startswith("\\b([A-Z]"):
            owner = match.group(1)
            body = match.group(2)
        else:
            owner = speaker if not clean.lower().startswith("we need to") else "Team"
            body = match.group(1)
        action_text, deadline_phrase = _strip_deadline(body)
        parsed = parse_relative_date(deadline_phrase, reference_date) if deadline_phrase else None
        return ExtractedItem(
            item_type="action",
            source_line=line_number,
            speaker=speaker,
            text=action_text,
            owner=owner,
            due_date=parsed.isoformat() if parsed else None,
            confidence=0.92 if parsed else 0.86,
        )
    return None


def analyze_lines(lines: Iterable[TranscriptLine], reference_date: date) -> list[dict]:
    items: list[dict] = []
    for line in lines:
        label, confidence = classify_sentence(line.text)
        if label == "action":
            action = extract_action(line.text, line.speaker, reference_date, line.line_number)
            if action:
                items.append(asdict(action))
        elif label != "general":
            items.append(
                asdict(
                    ExtractedItem(
                        item_type=label,
                        source_line=line.line_number,
                        speaker=line.speaker,
                        text=line.text.rstrip("."),
                        confidence=confidence,
                    )
                )
            )
    return items
