"""
Response parsing and validation for LLM outputs.

Handles:
- JSON extraction from potentially messy LLM responses
- Range validation and clamping
- Error handling for malformed responses
"""

import json
import logging
import re
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


# =============================================================================
# Parsing Exceptions
# =============================================================================


class ParseError(Exception):
    """Raised when response parsing fails."""

    def __init__(self, message: str, raw_response: str = ""):
        super().__init__(message)
        self.raw_response = raw_response


# =============================================================================
# Helper Functions
# =============================================================================


def clamp_to_range(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp a value to the specified range.

    Args:
        value: Value to clamp
        min_val: Minimum allowed value
        max_val: Maximum allowed value

    Returns:
        Clamped value
    """
    if value < min_val:
        logger.warning(f"Value {value} below minimum {min_val}, clamping")
        return min_val
    if value > max_val:
        logger.warning(f"Value {value} above maximum {max_val}, clamping")
        return max_val
    return value


def extract_json_from_response(text: str) -> dict:
    """
    Extract JSON object from LLM response text.

    Handles common LLM quirks:
    - JSON wrapped in markdown code blocks (```json ... ```)
    - Extra text before/after JSON
    - Minor formatting issues

    Args:
        text: Raw LLM response text

    Returns:
        Parsed JSON as dict

    Raises:
        ParseError: If no valid JSON found
    """
    # First, try to parse the entire text as JSON
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass

    # Try to extract JSON from markdown code block
    code_block_pattern = r"```(?:json)?\s*\n?(.*?)\n?```"
    matches = re.findall(code_block_pattern, text, re.DOTALL)
    for match in matches:
        try:
            return json.loads(match.strip())
        except json.JSONDecodeError:
            continue

    # Try to find a JSON object anywhere in the text
    # Look for content between { and }
    json_pattern = r"\{[^{}]*\}"
    matches = re.findall(json_pattern, text, re.DOTALL)
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue

    # Try a more permissive pattern for nested objects
    start = text.find("{")
    if start != -1:
        # Find matching closing brace
        depth = 0
        for i, char in enumerate(text[start:], start):
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start : i + 1])
                    except json.JSONDecodeError:
                        break

    raise ParseError(
        "Could not extract valid JSON from response",
        raw_response=text,
    )


# =============================================================================
# Event Interpretation Parsing
# =============================================================================


@dataclass
class EventInterpretationResult:
    """
    Parsed result of event interpretation for one archetype.

    All numeric values are validated and clamped to valid ranges.
    """

    valence: float  # [-1, 1] How positive/negative
    stress: float  # [0, 1] Stress impact
    relevance: float  # [0, 1] How relevant to this archetype
    reasoning: str  # Explanation


def parse_event_interpretation(response: str) -> EventInterpretationResult:
    """
    Parse LLM response for event interpretation.

    Expected format:
    {"valence": X.XX, "stress": X.XX, "relevance": X.XX, "reasoning": "..."}

    Args:
        response: Raw LLM response text

    Returns:
        Validated EventInterpretationResult

    Raises:
        ParseError: If response cannot be parsed
    """
    try:
        data = extract_json_from_response(response)
    except ParseError:
        raise

    # Validate required fields
    required_fields = ["valence", "stress", "relevance"]
    missing = [f for f in required_fields if f not in data]
    if missing:
        raise ParseError(
            f"Missing required fields: {missing}",
            raw_response=response,
        )

    # Parse and validate values
    try:
        valence = float(data["valence"])
        stress = float(data["stress"])
        relevance = float(data["relevance"])
    except (ValueError, TypeError) as e:
        raise ParseError(
            f"Could not parse numeric values: {e}",
            raw_response=response,
        )

    # Clamp to valid ranges
    valence = clamp_to_range(valence, -1.0, 1.0)
    stress = clamp_to_range(stress, 0.0, 1.0)
    relevance = clamp_to_range(relevance, 0.0, 1.0)

    # Get reasoning (optional)
    reasoning = str(data.get("reasoning", ""))

    return EventInterpretationResult(
        valence=valence,
        stress=stress,
        relevance=relevance,
        reasoning=reasoning,
    )


# =============================================================================
# Interview Response Parsing
# =============================================================================


def parse_interview_response(response: str, max_length: int = 500) -> str:
    """
    Parse and clean interview response from LLM.

    Handles:
    - Stripping surrounding quotes
    - Removing excessive whitespace
    - Truncating overly long responses

    Args:
        response: Raw LLM response text
        max_length: Maximum response length (truncates if exceeded)

    Returns:
        Cleaned response text
    """
    # Strip whitespace
    cleaned = response.strip()

    # Remove surrounding quotes if present
    if (cleaned.startswith('"') and cleaned.endswith('"')) or (
        cleaned.startswith("'") and cleaned.endswith("'")
    ):
        cleaned = cleaned[1:-1]

    # Remove any markdown formatting
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)  # Bold
    cleaned = re.sub(r"\*([^*]+)\*", r"\1", cleaned)  # Italic

    # Normalize whitespace
    cleaned = " ".join(cleaned.split())

    # Truncate if too long
    if len(cleaned) > max_length:
        # Try to truncate at sentence boundary
        truncated = cleaned[:max_length]
        last_period = truncated.rfind(".")
        last_question = truncated.rfind("?")
        last_exclaim = truncated.rfind("!")

        # Find the last sentence boundary
        last_sentence = max(last_period, last_question, last_exclaim)

        if last_sentence > max_length // 2:
            cleaned = truncated[: last_sentence + 1]
        else:
            # No good sentence boundary, just truncate
            cleaned = truncated.rstrip() + "..."

        logger.warning(f"Interview response truncated from {len(response)} chars")

    return cleaned


# =============================================================================
# Sentiment Summary Parsing
# =============================================================================


def parse_sentiment_summary(response: str, max_sentences: int = 3) -> str:
    """
    Parse and clean sentiment summary from LLM.

    Ensures summary is:
    - Clean and properly formatted
    - 2-3 sentences max
    - Free of unnecessary formatting

    Args:
        response: Raw LLM response text
        max_sentences: Maximum number of sentences

    Returns:
        Cleaned summary text
    """
    # Strip whitespace
    cleaned = response.strip()

    # Remove any markdown formatting
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)  # Bold
    cleaned = re.sub(r"\*([^*]+)\*", r"\1", cleaned)  # Italic
    cleaned = re.sub(r"#{1,6}\s+", "", cleaned)  # Headers

    # Remove bullet points if present
    cleaned = re.sub(r"^[-*]\s+", "", cleaned, flags=re.MULTILINE)

    # Normalize whitespace
    cleaned = " ".join(cleaned.split())

    # Split into sentences and limit
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    sentences = [s.strip() for s in sentences if s.strip()]

    if len(sentences) > max_sentences:
        sentences = sentences[:max_sentences]
        logger.debug(f"Summary truncated to {max_sentences} sentences")

    return " ".join(sentences)


# =============================================================================
# Fallback Values
# =============================================================================


def get_fallback_event_interpretation(archetype_id: int) -> EventInterpretationResult:
    """
    Get fallback interpretation when LLM fails.

    Returns a neutral interpretation with a note that it's a fallback.

    Args:
        archetype_id: The archetype ID

    Returns:
        Neutral EventInterpretationResult
    """
    return EventInterpretationResult(
        valence=0.0,
        stress=0.3,
        relevance=0.5,
        reasoning=f"Fallback interpretation for archetype {archetype_id} (LLM unavailable)",
    )


def get_fallback_interview_response(archetype_name: str) -> str:
    """
    Get fallback interview response when LLM fails.

    Args:
        archetype_name: Name of the archetype

    Returns:
        Generic placeholder response
    """
    return (
        f"As a {archetype_name}, I'm still processing recent events. "
        "It's hard to say exactly how I feel right now."
    )


def get_fallback_sentiment_summary(direction: str) -> str:
    """
    Get fallback sentiment summary when LLM fails.

    Args:
        direction: 'positive', 'negative', or 'neutral'

    Returns:
        Generic placeholder summary
    """
    if direction == "positive":
        return "The population showed a positive sentiment shift following the event."
    elif direction == "negative":
        return "The population showed a negative sentiment shift following the event."
    else:
        return "The population showed minimal sentiment change following the event."
