import httpx


class UpstreamError(Exception):
    pass


class UpstreamClient:
    def __init__(self, base_url: str, api_key: str = "", timeout: float = 30.0):
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout)
        self._headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}

    async def chat(self, payload: dict) -> dict:
        try:
            r = await self._client.post("/v1/chat/completions", json=payload, headers=self._headers)
            r.raise_for_status()
            return r.json()
        except (httpx.HTTPError, ValueError) as e:
            raise UpstreamError(str(e)) from e

    async def aclose(self):
        await self._client.aclose()