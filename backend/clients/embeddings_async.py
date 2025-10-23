
from __future__ import annotations
import os
import httpx
from model.company_model import CompanyModel
from typing import List


EMBEDDINGS_SERVICE_URL = os.getenv("EMBEDDINGS_SERVICE_URL", "http://localhost:9191") 

class EmbeddingsAsyncClient:
    def __init__(self, base_url: str | None = None, timeout: float = 12000.0):
        self._base_url = base_url or EMBEDDINGS_SERVICE_URL
        self._timeout = timeout
        self._client: httpx.AsyncClient = httpx.AsyncClient(base_url=self._base_url, timeout=timeout)
        
    async def generate_embeddings(self, company_list:List[CompanyModel]):

        payload = [company.model_dump() for company in company_list]

        r = await self._client.post(
            "/generate-embeddings",
            json=payload,
            headers={"Content-Type": "application/json",},
            timeout=self._timeout
        )
        r.raise_for_status()
        return r.json()

    async def get_similar_companies(self, company_id: str):
        r = await self._client.get(
            "/get-similar",
            params={"company_id": company_id},
            headers={"Content-Type": "application/json",},
            timeout=self._timeout
        )
        r.raise_for_status()
        return r.json()       