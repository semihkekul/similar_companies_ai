from abc import ABC, abstractmethod
import chromadb
from dataclasses import dataclass
from typing import List, Optional
import os

CHROMA_DB_HOST = os.getenv("CHROMA_DB_HOST", "localhost")
CHROMA_DB_PORT = int(os.getenv("CHROMA_DB_PORT", 8000)) # chroma db default port is 8000
SIMILAR_THRESHOLD = float(os.getenv("SIMILAR_THRESHOLD", 0.25)) 
TOP_K = int(os.getenv("TOP_K", 10))
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "company_embeddings")

@dataclass
class SimilarObject:
    id: str
    distance: Optional[float] = None

class VectorDatabaseAdapter(ABC):

    @abstractmethod
    def get_embeddings_by_id(self, embedding_id:str) -> List[float]:
        pass

    @abstractmethod
    def set_embeddings_by_id(self, id: str, embeddings: List[float]) -> None:
        pass    

    @abstractmethod
    def get_similar_objects(self, embeddings: List[float], count: int, threshold: float) -> List[SimilarObject]:
        pass

    @abstractmethod
    def _get_db(self):
        pass

class ChromaAdapter(VectorDatabaseAdapter):    
    def __init__(self):
        self._chroma_client: chromadb.ClientAPI = None
        self._db: chromadb.Collection = None


    def _get_db(self):
        if self._chroma_client is None:
            try:
                self._chroma_client = chromadb.HttpClient(host=CHROMA_DB_HOST, port=CHROMA_DB_PORT)
                #self._chroma_client = chromadb.PersistentClient()
                self._chroma_client.heartbeat()
                self._db = self._chroma_client.get_or_create_collection(
                    name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"} # Hierarchical Navigable Small World, cosine similarity
                )
            except Exception as ex:
                self._chroma_client = None
                self._db = None
                raise RuntimeError(f"Database connection problem: {ex}") from ex

        return self._db

    def get_embeddings_by_id(self, embedding_id:str) -> Optional[List[float]]:
    
        result = self._get_db().get(ids=[embedding_id], include=["embeddings"])
        
        return result["embeddings"][0].tolist()
    
    def set_embeddings_by_id(self, embedding_id: str, embeddings: List[float]) -> None:     
        
        self._get_db().upsert(ids=[embedding_id], embeddings=[embeddings])

        
    def get_similar_objects( self, id: str, embeddings: List[float], n: int = TOP_K, threshold: float = SIMILAR_THRESHOLD) -> List[SimilarObject]:
        db_result = self._get_db().query( query_embeddings=[embeddings], n_results=n, include=["embeddings", "distances"])

        result = list()

        for i in range(len(db_result["ids"][0])):

            similar_id=db_result["ids"][0][i]

            if similar_id == id:
                continue
            
            if db_result["distances"][0][i] > threshold:
                break

            result.append(
                SimilarObject(
                    similar_id,
                    distance=db_result["distances"][0][i],  # distance is NOT the same as similarity; lower distance means higher similarity
                )
            )

        return result 


class VectorDatabaseFactory:

    def build(self, vector_database_type: str) -> VectorDatabaseAdapter:
        if vector_database_type == "chroma":
            return ChromaAdapter()
        elif vector_database_type == "faiss":
            raise NotImplementedError( "faiss adapter is not implemented") 
        else:
            raise Exception(f"Unknown vector db type [{self.vector_database_type}]")

   
