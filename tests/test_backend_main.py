from fastapi.testclient import TestClient
from backend.main import app
from backend.main import get_embedding_async_client
import pytest


class MockEmbeddingsAsyncClient:        
    async def generate_embeddings(self, company_list):
        return {}

    async def get_similar_companies(self, company_id: str):
       return {
                "company_id": company_id,
                "similar_companies": [12345,6789,101112]
            }


mock_async_client = MockEmbeddingsAsyncClient()

def get_mock_async_client():
    return mock_async_client


@pytest.fixture(autouse=True)
def override_async_client():
    app.dependency_overrides[get_embedding_async_client] =  get_mock_async_client
    yield
    app.dependency_overrides.clear()


def test_get_similar_companies():
    client = TestClient(app)

    r = client.get("/similar-companies?company_id=1009")

    assert r.status_code == 200
    assert r.json() == {'similar_companies': {'company_id': '1009', 'similar_companies': [12345, 6789, 101112]}}
     
        


