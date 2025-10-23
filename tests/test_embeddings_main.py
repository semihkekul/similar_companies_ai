from fastapi.testclient import TestClient
from embeddings_service.main import app
from embeddings_service.main import get_vector_database, get_llm
import pytest


class MockLLM:        
    def generate_embeddings(self):
        return [123,456,789]

mock_llm = MockLLM()

def get_mock_llm():
    return mock_llm

class MockVectorDB:        
    def get_embeddings_by_id(self, embedding_id):
        return [123,456,789] 
    
    def get_similar_objects(self, id: str, embeddings, n = 100, threshold= 0.5):
        return [12345, 6789, 101112]


mock_vector_db = MockVectorDB()

def get_mock_vector_db():
    return mock_vector_db

@pytest.fixture(autouse=True)
def override_dependencies():
    app.dependency_overrides[get_vector_database] =  get_mock_vector_db
    app.dependency_overrides[get_llm] = get_mock_llm
    yield
    app.dependency_overrides.clear()


def test_get_similar_companies():
    client = TestClient(app)

    r = client.get("/get-similar?company_id=1009")

    assert r.status_code == 200
    assert r.json() == {'company_id': 1009, 'similar_companies': [12345, 6789, 101112]}
     
        


