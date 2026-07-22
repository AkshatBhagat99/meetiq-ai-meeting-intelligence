from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


FILLER_PATTERN = re.compile(r"\b(?:um+|uh+|you know|kind of|sort of|basically)\b", re.I)


@dataclass
class TranscriptLine:
    speaker: str
    text: str
    line_number: int


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", str(text))
    text = text.replace("’", "'").replace("“", '"').replace("”", '"')
    text = FILLER_PATTERN.sub("", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_speaker_lines(raw_text: str) -> list[TranscriptLine]:
    """Parse lines formatted as 'Speaker: statement'.

    Lines without a speaker prefix are assigned to 'Unknown'.
    """
    results: list[TranscriptLine] = []
    current_speaker = "Unknown"
    for idx, raw_line in enumerate(raw_text.splitlines(), start=1):
        line = normalize_text(raw_line)
        if not line:
            continue
        match = re.match(r"^([A-Za-z][A-Za-z .'-]{0,50}):\s*(.+)$", line)
        if match:
            current_speaker = match.group(1).strip()
            content = match.group(2).strip()
        else:
            content = line
        results.append(TranscriptLine(current_speaker, content, idx))
    return results


def sentence_split(text: str) -> list[str]:
    text = normalize_text(text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
    return [part.strip() for part in parts if part.strip()]
