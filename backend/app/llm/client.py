"""The only module that talks to a model provider.

Default is a local Ollama server using its native API, because LFM3's thinking
mode behaves differently there: thinking must be disabled explicitly and JSON
output can be forced with format="json". The OpenAI and Anthropic branches exist
for other providers; they are not used by default and must not be pointed at a
coding-plan / harness endpoint.
"""

import json
import logging
import re
import time

import httpx

from ..config import get_settings

logger = logging.getLogger(__name__)


class LLMError(RuntimeError):
    pass


class LLMResponseError(LLMError):
    """The provider answered, but the content could not be used."""


class LLMClient:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        protocol: str | None = None,
        timeout: float | None = None,
    ):
        settings = get_settings()
        # None means "inherit the global credential"; "" means "no key", so a
        # rerank host override can never carry the parsing key to another host.
        self.api_key = settings.llm_api_key if api_key is None else api_key
        self.protocol = (protocol or settings.llm_protocol).lower()
        base = (base_url or settings.llm_base_url).rstrip("/")
        # Ollama's native endpoints sit at the root, not under /v1.
        self.base_url = base.removesuffix("/v1") if self.protocol == "ollama" else base
        self.timeout = timeout or settings.llm_timeout
        self.num_ctx = settings.llm_num_ctx

    @property
    def available(self) -> bool:
        return self.protocol == "ollama" or bool(self.api_key)

    def complete(
        self,
        system: str,
        user: str,
        *,
        model: str,
        max_tokens: int = 1024,
        temperature: float = 0.0,
        json_mode: bool = False,
        json_schema: dict | None = None,
        purpose: str = "",
    ) -> str:
        if not self.available:
            raise LLMError("No LLM configured. Is Ollama running and LLM_MODEL pulled?")

        if self.protocol == "ollama":
            return self._ollama(
                system, user, model, max_tokens, temperature, json_mode, json_schema,
                purpose,
            )
        if self.protocol == "anthropic":
            return self._anthropic(system, user, model, max_tokens, temperature)
        return self._openai(
            system, user, model, max_tokens, temperature, json_mode, json_schema,
            purpose,
        )

    def complete_json(
        self,
        system: str,
        user: str,
        *,
        model: str,
        max_tokens: int = 1024,
        json_schema: dict | None = None,
        purpose: str = "",
    ) -> object:
        raw = self.complete(
            system,
            user + "\n\nReturn ONLY valid JSON. No prose, no markdown fences.",
            model=model,
            max_tokens=max_tokens,
            json_mode=True,
            json_schema=json_schema,
            purpose=purpose,
        )
        try:
            return extract_json(raw)
        except LLMError as exc:
            raise LLMResponseError(str(exc)) from exc

    # --- providers -------------------------------------------------------

    def _ollama(
        self,
        system: str,
        user: str,
        model: str,
        max_tokens: int,
        temperature: float,
        json_mode: bool,
        json_schema: dict | None,
        purpose: str,
    ) -> str:
        payload: dict = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "think": False,  # LFM3 thinking mode returns empty content over chat APIs
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "num_ctx": self.num_ctx,
            },
        }
        if json_schema is not None:
            payload["format"] = json_schema
        elif json_mode:
            payload["format"] = "json"

        response = httpx.post(f"{self.base_url}/api/chat", json=payload, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        nanos = data.get("total_duration")  # Ollama reports nanoseconds
        logger.info(
            "llm_call model=%s purpose=%s prompt_tokens=%s completion_tokens=%s total_ms=%s",
            model,
            purpose or "-",
            data.get("prompt_eval_count", "-"),
            data.get("eval_count", "-"),
            round(nanos / 1_000_000) if isinstance(nanos, int) else "-",
        )
        return data.get("message", {}).get("content", "")

    def _anthropic(self, system: str, user: str, model: str, max_tokens: int, temperature: float) -> str:
        from anthropic import Anthropic, APIError

        client = Anthropic(
            api_key=self.api_key, base_url=self.base_url, timeout=self.timeout
        )
        try:
            message = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
        except APIError as exc:
            raise LLMError(f"anthropic call failed: {exc}") from exc
        return "".join(
            block.text for block in message.content if getattr(block, "type", "") == "text"
        )

    def _openai(
        self,
        system: str,
        user: str,
        model: str,
        max_tokens: int,
        temperature: float,
        json_mode: bool,
        json_schema: dict | None = None,
        purpose: str = "",
    ) -> str:
        from openai import APIError, OpenAI

        # Our retry/degrade policy lives in rerank.py; the SDK's hidden retries
        # would spend quota again on a 429 and delay degradation.
        client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout,
            max_retries=0,
        )
        kwargs: dict = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if json_schema is not None:
            # JSON mode only guarantees parseable JSON, not the required shape.
            # Hosted models (for example Groq's gpt-oss) otherwise invent their
            # own keys, so ask for a structured output when a schema is known.
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "response", "schema": json_schema},
            }
        elif json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        started = time.perf_counter()
        try:
            response = client.chat.completions.create(**kwargs)
        except APIError as exc:
            raise LLMError(f"openai-compatible call failed: {exc}") from exc
        usage = getattr(response, "usage", None)
        logger.info(
            "llm_call provider=openai model=%s purpose=%s prompt_tokens=%s "
            "completion_tokens=%s total_ms=%s",
            model,
            purpose or "-",
            getattr(usage, "prompt_tokens", "-"),
            getattr(usage, "completion_tokens", "-"),
            round((time.perf_counter() - started) * 1000),
        )
        return response.choices[0].message.content or ""


def extract_json(text: str) -> object:
    """Parse JSON even if the model wrapped it in prose or fences."""
    cleaned = re.sub(r"```(?:json)?", "", text).strip().strip("`").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    for opener, closer in (("{", "}"), ("[", "]")):
        start, end = cleaned.find(opener), cleaned.rfind(closer)
        if start != -1 and end > start:
            try:
                return json.loads(cleaned[start : end + 1])
            except json.JSONDecodeError:
                continue

    raise LLMError(f"Model did not return valid JSON: {cleaned[:200]!r}")
