from functools import lru_cache

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    HnswAlgorithmConfiguration,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SearchableField,
    SimpleField,
    VectorSearch,
    VectorSearchProfile,
)
from azure.search.documents.models import VectorizedQuery

from app.core.config import get_settings
from app.core.azure_credentials import get_token_credential


def _credential() -> AzureKeyCredential:
    key = get_settings().azure_search_api_key
    if not key:
        if get_settings().azure_search_use_managed_identity:
            return get_token_credential()
        raise RuntimeError("Azure AI Search is not configured. Set AZURE_SEARCH_API_KEY.")
    return AzureKeyCredential(key)


@lru_cache
def get_index_client() -> SearchIndexClient:
    endpoint = get_settings().azure_search_endpoint
    if not endpoint:
        raise RuntimeError("Azure AI Search is not configured. Set AZURE_SEARCH_ENDPOINT.")
    return SearchIndexClient(endpoint=endpoint, credential=_credential())


@lru_cache
def get_search_client() -> SearchClient:
    settings = get_settings()
    if not settings.azure_search_endpoint or not settings.azure_search_api_key:
        raise RuntimeError("Azure AI Search is not configured. Set AZURE_SEARCH_ENDPOINT and AZURE_SEARCH_API_KEY.")
    return SearchClient(endpoint=settings.azure_search_endpoint, index_name=settings.azure_search_index, credential=_credential())


def ensure_index() -> None:
    settings = get_settings()
    fields = [
        SimpleField(name="chunk_id", type=SearchFieldDataType.String, key=True, filterable=True),
        SimpleField(name="document_id", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="owner_oid", type=SearchFieldDataType.String, filterable=True),
        SearchableField(name="content", type=SearchFieldDataType.String),
        SearchableField(name="filename", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="chunk_index", type=SearchFieldDataType.Int32, filterable=True),
        SearchField(name="embedding", type=SearchFieldDataType.Collection(SearchFieldDataType.Single), searchable=True, vector_search_dimensions=settings.azure_openai_embedding_dimensions, vector_search_profile_name="default-vector-profile"),
    ]
    vector_search = VectorSearch(algorithms=[HnswAlgorithmConfiguration(name="default-hnsw")], profiles=[VectorSearchProfile(name="default-vector-profile", algorithm_configuration_name="default-hnsw")])
    get_index_client().create_or_update_index(SearchIndex(name=settings.azure_search_index, fields=fields, vector_search=vector_search))


def upload_chunks(documents: list[dict[str, object]]) -> None:
    get_search_client().upload_documents(documents=documents)


def delete_document_chunks(document_id: str) -> None:
    client = get_search_client()
    matches = client.search(search_text="*", filter=f"document_id eq '{document_id}'", select=["chunk_id"])
    chunk_ids = [{"chunk_id": item["chunk_id"]} for item in matches]
    if chunk_ids:
        client.delete_documents(documents=chunk_ids)


def search_chunks(query: str, embedding: list[float], top_k: int, mode: str, semantic_ranking: bool, owner_oid: str | None = None) -> list[dict[str, object]]:
    settings = get_settings()
    client = get_search_client()
    vector_query = VectorizedQuery(vector=embedding, k_nearest_neighbors=top_k, fields="embedding")
    search_kwargs: dict[str, object] = {
        "search_text": query if mode in {"keyword", "hybrid"} else None,
        "vector_queries": [vector_query] if mode in {"vector", "hybrid"} else None,
        "top": top_k,
        "select": ["chunk_id", "document_id", "content", "filename", "chunk_index"],
    }
    if owner_oid:
        search_kwargs["filter"] = f"owner_oid eq '{owner_oid.replace(chr(39), chr(39) * 2)}'"
    if semantic_ranking and settings.rag_semantic_configuration:
        search_kwargs["query_type"] = "semantic"
        search_kwargs["semantic_configuration_name"] = settings.rag_semantic_configuration
    results = client.search(**search_kwargs)
    chunks: list[dict[str, object]] = []
    for result in results:
        score = result.get("@search.score")
        if settings.rag_minimum_score and (score is None or float(score) < settings.rag_minimum_score):
            continue
        chunks.append({"chunk_id": result["chunk_id"], "document_id": result["document_id"], "filename": result.get("filename", "Unknown source"), "chunk_index": result.get("chunk_index", 0), "content": result.get("content", ""), "score": score, "reranker_score": result.get("@search.reranker_score")})
    return chunks
