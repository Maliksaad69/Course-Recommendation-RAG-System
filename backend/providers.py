import logging
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

logger = logging.getLogger("rag_system.providers")

# --- Abstract Base Interfaces ---


class BaseVectorStore(ABC):
    @abstractmethod
    def collection_exists(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def create_collection(self, collection_name: str, vector_size: int) -> None:
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str) -> None:
        pass

    @abstractmethod
    def upsert_points(self, collection_name: str, points: List[Dict[str, Any]]) -> None:
        pass

    @abstractmethod
    def query(
        self,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
        item_type: Optional[str] = None,
        course_code: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass


class BaseEmbeddingProvider(ABC):
    @abstractmethod
    def embed(self, texts: List[str]) -> List[List[float]]:
        pass

    @property
    @abstractmethod
    def vector_size(self) -> int:
        pass


class BaseLLMProvider(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str, model: Optional[str] = None) -> str:
        pass


# --- Production Implementations ---


class QdrantVectorStore(BaseVectorStore):
    def __init__(
        self, url: Optional[str] = None, path: Optional[str] = None, api_key: Optional[str] = None
    ):
        from qdrant_client import QdrantClient

        self.url = url
        self.path = path
        self.api_key = api_key

        if url:
            logger.info(f"Connecting to Qdrant server at {url}")
            self.client = QdrantClient(url=url, api_key=api_key)
        elif path:
            logger.info(f"Using local Qdrant database storage at {path}")
            self.client = QdrantClient(path=path)
        else:
            logger.info("Connecting to default local Qdrant server at http://localhost:6333")
            self.client = QdrantClient(url="http://localhost:6333")

    def collection_exists(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name)

    def create_collection(self, collection_name: str, vector_size: int) -> None:
        from qdrant_client.models import Distance, VectorParams

        self.client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

    def delete_collection(self, collection_name: str) -> None:
        self.client.delete_collection(collection_name)

    def upsert_points(self, collection_name: str, points: List[Dict[str, Any]]) -> None:
        from qdrant_client.models import PointStruct

        qdrant_points = [
            PointStruct(id=p["id"], vector=p["vector"], payload=p["payload"]) for p in points
        ]
        self.client.upsert(collection_name=collection_name, points=qdrant_points)

    def query(
        self,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
        item_type: Optional[str] = None,
        course_code: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        from qdrant_client.models import FieldCondition, Filter, MatchValue

        filter_conditions = []
        if item_type:
            filter_conditions.append(FieldCondition(key="type", match=MatchValue(value=item_type)))
        if course_code:
            filter_conditions.append(
                FieldCondition(key="course_code", match=MatchValue(value=course_code))
            )

        qdrant_filter = Filter(must=filter_conditions) if filter_conditions else None  # type: ignore[arg-type]

        results = self.client.query_points(
            collection_name=collection_name,
            query=query_vector,
            query_filter=qdrant_filter,
            limit=limit,
        )

        formatted = []
        for point in results.points:
            payload = point.payload or {}
            formatted.append(
                {
                    "score": point.score,
                    "payload": payload,
                    "text": payload.get("text", ""),
                }
            )
        return formatted

    def is_available(self) -> bool:
        try:
            self.client.get_collections()
            return True
        except Exception as e:
            logger.warning(f"Qdrant availability check failed: {e}")
            return False


class FastEmbedProvider(BaseEmbeddingProvider):
    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        from fastembed import TextEmbedding

        logger.info(f"Initializing FastEmbed model ({model_name})...")
        self.model = TextEmbedding(model_name=model_name)
        self._vector_size = 384

    def embed(self, texts: List[str]) -> List[List[float]]:
        embeddings_iter = self.model.embed(texts)
        return [e.tolist() for e in embeddings_iter]

    @property
    def vector_size(self) -> int:
        return self._vector_size


class GroqLLMProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.client = None
        if self.api_key:
            from groq import Groq

            self.client = Groq(api_key=self.api_key)

    @property
    def name(self) -> str:
        return "groq"

    def is_available(self) -> bool:
        return self.client is not None

    def generate(self, system_prompt: str, user_prompt: str, model: Optional[str] = None) -> str:
        if not self.client:
            raise ValueError("Groq API key is missing or invalid.")
        model_name = model or "llama3-70b-8192"
        completion = self.client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model=model_name,
            temperature=0.2,
            max_tokens=2048,
        )
        return completion.choices[0].message.content or ""


class MistralLLMProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        self.client = None
        if self.api_key:
            try:
                from mistralai import Mistral  # type: ignore[attr-defined]

                self.client = Mistral(api_key=self.api_key)
            except ImportError:
                from mistralai.client import Mistral  # type: ignore[attr-defined,no-redef]

                self.client = Mistral(api_key=self.api_key)

    @property
    def name(self) -> str:
        return "mistral"

    def is_available(self) -> bool:
        return self.client is not None

    def generate(self, system_prompt: str, user_prompt: str, model: Optional[str] = None) -> str:
        if not self.client:
            raise ValueError("Mistral API key is missing or invalid.")
        model_name = model or "codestral-2508"
        completion = self.client.chat.complete(
            messages=[  # type: ignore[arg-type]
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model=model_name,
            temperature=0.2,
            max_tokens=2048,
        )
        return str(completion.choices[0].message.content or "")


# --- Testing / Mock Implementations ---


class FakeVectorStore(BaseVectorStore):
    def __init__(self):
        self.collections: Dict[str, List[Dict[str, Any]]] = {}

    def collection_exists(self, collection_name: str) -> bool:
        return collection_name in self.collections

    def create_collection(self, collection_name: str, vector_size: int) -> None:
        self.collections[collection_name] = []

    def delete_collection(self, collection_name: str) -> None:
        self.collections.pop(collection_name, None)

    def upsert_points(self, collection_name: str, points: List[Dict[str, Any]]) -> None:
        if collection_name not in self.collections:
            self.collections[collection_name] = []
        self.collections[collection_name].extend(points)

    def query(
        self,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
        item_type: Optional[str] = None,
        course_code: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        points = self.collections.get(collection_name, [])
        filtered = []
        for p in points:
            payload = p.get("payload", {})
            if item_type and payload.get("type") != item_type:
                continue
            if course_code and payload.get("course_code", "").lower() != course_code.lower():
                continue
            filtered.append({"score": 0.95, "payload": payload, "text": payload.get("text", "")})
        return filtered[:limit]

    def is_available(self) -> bool:
        return True


class FakeEmbeddingProvider(BaseEmbeddingProvider):
    def __init__(self, size: int = 384):
        self._size = size

    def embed(self, texts: List[str]) -> List[List[float]]:
        # Return deterministic dummy float vectors
        return [[0.1] * self._size for _ in texts]

    @property
    def vector_size(self) -> int:
        return self._size


class FakeLLMProvider(BaseLLMProvider):
    def __init__(
        self, provider_name: str = "fake_llm", response_text: str = "This is a mock LLM response."
    ):
        self._name = provider_name
        self.response_text = response_text

    @property
    def name(self) -> str:
        return self._name

    def is_available(self) -> bool:
        return True

    def generate(self, system_prompt: str, user_prompt: str, model: Optional[str] = None) -> str:
        return self.response_text
