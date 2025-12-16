"""
OpenRouter API client with retry logic and cost tracking.

Provides async HTTP client for calling DeepSeek v3 via OpenRouter,
with exponential backoff retry for transient failures.
"""

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Optional

import httpx

from config import (
    OPENROUTER_BASE_URL,
    LLM_MODEL,
    LLM_PROVIDER,
    LLM_INPUT_COST_PER_M,
    LLM_OUTPUT_COST_PER_M,
    LLM_MAX_RETRIES,
    LLM_RETRY_DELAY_BASE,
    LLM_REQUEST_TIMEOUT,
    LLM_DEFAULT_TEMPERATURE,
)

logger = logging.getLogger(__name__)


# =============================================================================
# Cost Tracking
# =============================================================================


@dataclass
class CostTracker:
    """
    Track token usage and costs for LLM API calls.

    Accumulates input and output tokens across multiple calls
    and computes total cost based on DeepSeek v3 pricing.
    """

    input_tokens: int = 0
    output_tokens: int = 0
    call_count: int = 0

    # Per-call history for debugging
    call_history: list[dict] = field(default_factory=list)

    def add(
        self,
        input_tokens: int,
        output_tokens: int,
        prompt_type: str = "unknown",
    ) -> None:
        """
        Record token usage from an API call.

        Args:
            input_tokens: Number of input tokens used
            output_tokens: Number of output tokens generated
            prompt_type: Type of prompt (for tracking)
        """
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.call_count += 1

        self.call_history.append({
            "prompt_type": prompt_type,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": self._compute_cost(input_tokens, output_tokens),
        })

    def _compute_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Compute cost for given token counts."""
        input_cost = input_tokens / 1_000_000 * LLM_INPUT_COST_PER_M
        output_cost = output_tokens / 1_000_000 * LLM_OUTPUT_COST_PER_M
        return input_cost + output_cost

    @property
    def total_cost(self) -> float:
        """
        Compute total cost in USD based on accumulated tokens.

        Returns:
            Total cost in USD
        """
        return self._compute_cost(self.input_tokens, self.output_tokens)

    def reset(self) -> None:
        """Reset all counters to zero."""
        self.input_tokens = 0
        self.output_tokens = 0
        self.call_count = 0
        self.call_history = []

    def get_summary(self) -> dict:
        """
        Get a summary of token usage and costs.

        Returns:
            Dict with usage statistics
        """
        return {
            "total_input_tokens": self.input_tokens,
            "total_output_tokens": self.output_tokens,
            "total_tokens": self.input_tokens + self.output_tokens,
            "total_cost_usd": self.total_cost,
            "call_count": self.call_count,
            "avg_input_per_call": (
                self.input_tokens / self.call_count if self.call_count > 0 else 0
            ),
            "avg_output_per_call": (
                self.output_tokens / self.call_count if self.call_count > 0 else 0
            ),
        }


# =============================================================================
# Exceptions
# =============================================================================


class LLMError(Exception):
    """Base exception for LLM-related errors."""

    pass


class LLMRateLimitError(LLMError):
    """Raised when rate limit is exceeded."""

    pass


class LLMAPIError(LLMError):
    """Raised when API returns an error."""

    def __init__(self, message: str, status_code: int, response_body: str = ""):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class LLMTimeoutError(LLMError):
    """Raised when request times out."""

    pass


# =============================================================================
# OpenRouter Client
# =============================================================================


class OpenRouterClient:
    """
    Async client for OpenRouter API with retry logic.

    Uses DeepSeek v3 model by default. Implements exponential backoff
    retry for transient failures (rate limits, server errors).
    """

    def __init__(
        self,
        api_key: str,
        model: str = LLM_MODEL,
        base_url: str = OPENROUTER_BASE_URL,
    ):
        """
        Initialize the client.

        Args:
            api_key: OpenRouter API key
            model: Model identifier (default: DeepSeek v3)
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

        # Request headers
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://temporal-society-sim.demo",
            "X-Title": "Temporal Society Simulator",
        }

    async def complete(
        self,
        messages: list[dict],
        max_tokens: int = 200,
        temperature: float = LLM_DEFAULT_TEMPERATURE,
        cost_tracker: Optional[CostTracker] = None,
        prompt_type: str = "unknown",
    ) -> tuple[str, int, int]:
        """
        Send a completion request to the API.

        Implements retry with exponential backoff for:
        - Rate limit errors (429)
        - Server errors (5xx)
        - Connection errors

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            cost_tracker: Optional tracker to record token usage
            prompt_type: Type of prompt for tracking purposes

        Returns:
            Tuple of (response_content, input_tokens, output_tokens)

        Raises:
            LLMRateLimitError: If rate limit exceeded after retries
            LLMAPIError: If API returns an error
            LLMTimeoutError: If request times out after retries
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "provider": LLM_PROVIDER,
        }

        last_error: Optional[Exception] = None

        for attempt in range(LLM_MAX_RETRIES):
            try:
                async with httpx.AsyncClient(
                    timeout=LLM_REQUEST_TIMEOUT
                ) as client:
                    response = await client.post(
                        self.base_url,
                        headers=self.headers,
                        json=payload,
                    )

                    # Handle rate limiting
                    if response.status_code == 429:
                        delay = LLM_RETRY_DELAY_BASE * (2 ** attempt)
                        logger.warning(
                            f"Rate limited, retrying in {delay}s "
                            f"(attempt {attempt + 1}/{LLM_MAX_RETRIES})"
                        )
                        await asyncio.sleep(delay)
                        continue

                    # Handle server errors
                    if response.status_code >= 500:
                        delay = LLM_RETRY_DELAY_BASE * (2 ** attempt)
                        logger.warning(
                            f"Server error {response.status_code}, retrying in {delay}s "
                            f"(attempt {attempt + 1}/{LLM_MAX_RETRIES})"
                        )
                        await asyncio.sleep(delay)
                        continue

                    # Handle other errors
                    if response.status_code != 200:
                        raise LLMAPIError(
                            f"API error: {response.status_code}",
                            status_code=response.status_code,
                            response_body=response.text,
                        )

                    # Parse successful response
                    data = response.json()

                    content = data["choices"][0]["message"]["content"]

                    # Extract token usage
                    usage = data.get("usage", {})
                    input_tokens = usage.get("prompt_tokens", 0)
                    output_tokens = usage.get("completion_tokens", 0)

                    # Track costs if tracker provided
                    if cost_tracker is not None:
                        cost_tracker.add(input_tokens, output_tokens, prompt_type)

                    logger.debug(
                        f"LLM call completed: {input_tokens} in, {output_tokens} out"
                    )

                    return content, input_tokens, output_tokens

            except httpx.TimeoutException as e:
                last_error = LLMTimeoutError(f"Request timed out: {e}")
                if attempt < LLM_MAX_RETRIES - 1:
                    delay = LLM_RETRY_DELAY_BASE * (2 ** attempt)
                    logger.warning(
                        f"Timeout, retrying in {delay}s "
                        f"(attempt {attempt + 1}/{LLM_MAX_RETRIES})"
                    )
                    await asyncio.sleep(delay)

            except httpx.ConnectError as e:
                last_error = LLMError(f"Connection error: {e}")
                if attempt < LLM_MAX_RETRIES - 1:
                    delay = LLM_RETRY_DELAY_BASE * (2 ** attempt)
                    logger.warning(
                        f"Connection error, retrying in {delay}s "
                        f"(attempt {attempt + 1}/{LLM_MAX_RETRIES})"
                    )
                    await asyncio.sleep(delay)

            except LLMAPIError:
                # Don't retry client errors (4xx except 429)
                raise

        # All retries exhausted
        if last_error:
            raise last_error

        raise LLMError("Max retries exceeded")

    async def complete_batch(
        self,
        prompts: list[tuple[list[dict], int, str]],
        temperature: float = LLM_DEFAULT_TEMPERATURE,
        cost_tracker: Optional[CostTracker] = None,
        concurrency: int = 4,
    ) -> list[tuple[str, int, int]]:
        """
        Send multiple completion requests with controlled concurrency.

        Args:
            prompts: List of (messages, max_tokens, prompt_type) tuples
            temperature: Sampling temperature
            cost_tracker: Optional tracker for token usage
            concurrency: Max concurrent requests

        Returns:
            List of (content, input_tokens, output_tokens) tuples
        """
        semaphore = asyncio.Semaphore(concurrency)

        async def limited_complete(
            messages: list[dict],
            max_tokens: int,
            prompt_type: str,
        ) -> tuple[str, int, int]:
            async with semaphore:
                return await self.complete(
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    cost_tracker=cost_tracker,
                    prompt_type=prompt_type,
                )

        tasks = [
            limited_complete(messages, max_tokens, prompt_type)
            for messages, max_tokens, prompt_type in prompts
        ]

        return await asyncio.gather(*tasks)
