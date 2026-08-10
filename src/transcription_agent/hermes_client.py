from typing import Any

import httpx


class HermesClientError(RuntimeError):
    pass


class HermesClient:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model_id: str,
        *,
        transport: httpx.BaseTransport | None = None,
        timeout_seconds: float = 120,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._model_id = model_id
        self._transport = transport
        self._timeout = timeout_seconds

    def chat(self, session_id: str, session_key: str, text: str) -> str:
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "X-Hermes-Session-Id": session_id,
            "X-Hermes-Session-Key": session_key,
        }
        body = {
            "model": self._model_id,
            "messages": [{"role": "user", "content": text}],
            "stream": False,
        }

        try:
            with httpx.Client(
                base_url=self._base_url,
                transport=self._transport,
                timeout=self._timeout,
            ) as client:
                response = client.post("/chat/completions", headers=headers, json=body)
                response.raise_for_status()
        except httpx.TimeoutException as error:
            raise HermesClientError("Hermes request timed out") from error
        except httpx.HTTPStatusError as error:
            raise HermesClientError(
                f"Hermes returned HTTP {error.response.status_code}"
            ) from error
        except httpx.RequestError as error:
            raise HermesClientError("Hermes request failed") from error

        return self._extract_content(response.json())

    @staticmethod
    def _extract_content(payload: Any) -> str:
        try:
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise HermesClientError("Hermes returned a malformed response") from error
        if not isinstance(content, str) or not content.strip():
            raise HermesClientError("Hermes returned a malformed response")
        return content.strip()
