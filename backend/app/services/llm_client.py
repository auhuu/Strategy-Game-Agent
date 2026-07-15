import json
from os import getenv
from typing import Any, Dict, List, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from backend.app.core.env_loader import load_env_file


load_env_file()


class LLMClient:
    """Provider-neutral JSON LLM client for Creator Agent outputs."""

    def __init__(self, provider: Optional[str] = None, api_key: Optional[str] = None, model: Optional[str] = None) -> None:
        self.provider = (provider or getenv("LLM_PROVIDER", "openai")).strip().lower()
        self.api_key = api_key if api_key is not None else self._api_key_for_provider()
        self.model = model or self._model_for_provider()

    def complete_json(self, system_prompt: str, user_prompt: str) -> Any:
        if self.provider == "ollama":
            return self._complete_ollama(system_prompt, user_prompt)
        if self.provider == "gemini":
            return self._complete_gemini(system_prompt, user_prompt)
        if self.provider in {"openai", "openrouter", "groq", "deepseek"}:
            return self._complete_openai_compatible(system_prompt, user_prompt)
        raise RuntimeError(f"Unsupported LLM_PROVIDER: {self.provider}.")

    def _complete_openai_compatible(self, system_prompt: str, user_prompt: str) -> Any:
        if not self.api_key:
            raise RuntimeError(f"{self._api_key_name()} is required when LLM_PROVIDER={self.provider}.")

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
        }
        response = self._post_json(self._chat_completions_url(), payload, self._auth_headers())
        return self._parse_json(self._chat_response_text(response))

    def _complete_gemini(self, system_prompt: str, user_prompt: str) -> Any:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is required when LLM_PROVIDER=gemini.")

        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": f"{system_prompt}\n\n{user_prompt}",
                        }
                    ],
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
            },
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        response = self._post_json(url, payload, {"Content-Type": "application/json"})
        return self._parse_json(self._gemini_response_text(response))

    def _complete_ollama(self, system_prompt: str, user_prompt: str) -> Any:
        payload = {
            "model": self.model,
            "prompt": f"{system_prompt}\n\n{user_prompt}",
            "stream": False,
            "format": "json",
        }
        base_url = getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        response = self._post_json(f"{base_url}/api/generate", payload, {"Content-Type": "application/json"})
        return self._parse_json(str(response.get("response", "")))

    def _post_json(self, url: str, payload: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"{self.provider} LLM request failed with HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise RuntimeError(f"{self.provider} LLM request failed: {exc.reason}") from exc

    def _response_text(self, response: Any) -> str:
        if isinstance(response, dict):
            return self._response_text_from_dict(response)

        output_text = getattr(response, "output_text", None)
        if output_text:
            return str(output_text)

        output: List[Any] = getattr(response, "output", []) or []
        chunks: List[str] = []
        for item in output:
            for content in getattr(item, "content", []) or []:
                text = getattr(content, "text", None)
                if text:
                    chunks.append(str(text))

        if chunks:
            return "\n".join(chunks)

        raise RuntimeError("OpenAI response did not include output text.")

    def _response_text_from_dict(self, response: Dict[str, Any]) -> str:
        output_text = response.get("output_text")
        if output_text:
            return str(output_text)

        chunks: List[str] = []
        for item in response.get("output", []) or []:
            for content in item.get("content", []) or []:
                text = content.get("text")
                if text:
                    chunks.append(str(text))

        if chunks:
            return "\n".join(chunks)

        raise RuntimeError("OpenAI response did not include output text.")

    def _chat_response_text(self, response: Dict[str, Any]) -> str:
        choices = response.get("choices", [])
        if choices:
            message = choices[0].get("message", {})
            content = message.get("content")
            if content:
                return str(content)
        raise RuntimeError(f"{self.provider} response did not include message content.")

    def _gemini_response_text(self, response: Dict[str, Any]) -> str:
        candidates = response.get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            chunks = [str(part.get("text")) for part in parts if part.get("text")]
            if chunks:
                return "\n".join(chunks)
        raise RuntimeError("Gemini response did not include text content.")

    def _parse_json(self, text: str) -> Any:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = self._strip_code_fence(cleaned)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise RuntimeError("LLM response was not valid JSON.") from exc

    def _strip_code_fence(self, text: str) -> str:
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        return "\n".join(lines).strip()

    def _api_key_for_provider(self) -> str:
        key_names = {
            "openai": "OPENAI_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
            "groq": "GROQ_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY",
            "gemini": "GEMINI_API_KEY",
            "ollama": "",
        }
        key_name = key_names.get(self.provider, "OPENAI_API_KEY")
        return getenv(key_name, "") if key_name else ""

    def _model_for_provider(self) -> str:
        model_names = {
            "openai": ("OPENAI_MODEL", "gpt-4.1"),
            "openrouter": ("OPENROUTER_MODEL", "google/gemini-2.0-flash-exp:free"),
            "groq": ("GROQ_MODEL", "llama-3.1-8b-instant"),
            "deepseek": ("DEEPSEEK_MODEL", "deepseek-chat"),
            "gemini": ("GEMINI_MODEL", "gemini-1.5-flash"),
            "ollama": ("OLLAMA_MODEL", "qwen2.5:7b"),
        }
        env_name, default = model_names.get(self.provider, ("OPENAI_MODEL", "gpt-4.1"))
        return getenv(env_name, default)

    def _api_key_name(self) -> str:
        return {
            "openai": "OPENAI_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
            "groq": "GROQ_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY",
        }.get(self.provider, "API key")

    def _chat_completions_url(self) -> str:
        if self.provider == "deepseek":
            base_url = getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
            if base_url.endswith("/chat/completions"):
                return base_url
            return f"{base_url}/chat/completions"
        return {
            "openai": "https://api.openai.com/v1/chat/completions",
            "openrouter": "https://openrouter.ai/api/v1/chat/completions",
            "groq": "https://api.groq.com/openai/v1/chat/completions",
        }[self.provider]

    def _auth_headers(self) -> Dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        if self.provider == "openrouter":
            headers["HTTP-Referer"] = getenv("OPENROUTER_SITE_URL", "http://localhost:3000")
            headers["X-Title"] = getenv("OPENROUTER_APP_NAME", "AI Strategy Game Agent")
        return headers


def normalize_llm_items(payload: Any) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]]
    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict) and isinstance(payload.get("items"), list):
        items = payload["items"]
    elif isinstance(payload, dict) and isinstance(payload.get("creator_outputs"), list):
        items = payload["creator_outputs"]
    else:
        raise RuntimeError("LLM JSON must be a list or contain an items/creator_outputs list.")

    return [_normalize_creator_output_item(item) for item in items]


def _normalize_creator_output_item(item: Dict[str, Any]) -> Dict[str, Any]:
    normalized = dict(item)
    candidate = normalized.get("candidate")
    if isinstance(candidate, dict):
        normalized["candidate"] = _normalize_candidate_fields(candidate)
    return normalized


def _normalize_candidate_fields(candidate: Dict[str, Any]) -> Dict[str, Any]:
    normalized = dict(candidate)
    alias_map = {
        "revision_revision_reason": "revision_reason",
        "revision_reasons": "revision_reason",
        "reason_for_revision": "revision_reason",
        "risk_tips": "risk_warning",
        "publish_suggestion": "publishing_suggestion",
    }
    for alias, canonical in alias_map.items():
        if canonical not in normalized and alias in normalized:
            normalized[canonical] = normalized[alias]
        normalized.pop(alias, None)

    allowed_fields = {
        "version_id",
        "title",
        "body",
        "topic_tags",
        "cover_suggestion",
        "strategy_tags",
        "revision_reason",
        "risk_warning",
        "publishing_suggestion",
    }
    return {key: value for key, value in normalized.items() if key in allowed_fields}
