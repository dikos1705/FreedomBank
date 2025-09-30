import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from app.core.config import settings
from typing import Any

class ExternalClient:
    def __init__(self, timeout: int = None):
        self.timeout = timeout or settings.EXTERNAL_TIMEOUT
        self._client = httpx.AsyncClient(timeout=self.timeout, verify=True)

    @retry(stop=stop_after_attempt(settings.EXTERNAL_RETRIES), wait=wait_exponential(multiplier=1, min=1, max=10),
           retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)))
    async def post(self, url: str, json: dict, headers: dict = None) -> httpx.Response:
        resp = await self._client.post(url, json=json, headers=headers or {})
        resp.raise_for_status()
        return resp

    @retry(stop=stop_after_attempt(settings.EXTERNAL_RETRIES), wait=wait_exponential(multiplier=1, min=1, max=10),
           retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)))
    async def get(self, url: str, params: dict = None, headers: dict = None) -> httpx.Response:
        resp = await self._client.get(url, params=params or {}, headers=headers or {})
        resp.raise_for_status()
        return resp

    async def close(self):
        await self._client.aclose()
