from qdrant_client import AsyncQdrantClient, models

from app.core.config import settings
from app.services.chunker import DocumentChunk
from app.services.embeddings import EMBED_DIM, embed_texts

COLLECTION = "fineprint_chunks"
qdrant = AsyncQdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key.get_secret_value())  # NEW

async def ensure_collection() -> None:  # NEW
    if not await qdrant.collection_exists(COLLECTION):  # NEW
        await qdrant.create_collection(COLLECTION, vectors_config=models.VectorParams(size=EMBED_DIM, distance=models.Distance.COSINE))  # NEW
        await qdrant.create_payload_index(COLLECTION, field_name="doc_name", field_schema=models.PayloadSchemaType.KEYWORD)  # NEW

async def upsert_chunks(chunks: list[DocumentChunk]) -> int:  # NEW
    await ensure_collection()  # NEW
    vectors = await embed_texts([c.text for c in chunks])  # NEW
    points = [models.PointStruct(id=c.chunk_id, vector=v, payload=c.model_dump()) for c, v in zip(chunks, vectors)]  # NEW
    await qdrant.upsert(collection_name=COLLECTION, points=points)  # NEW
    return len(points)  # NEW

async def dense_search(query: str, doc_name: str | None = None, limit: int = 10) -> list[DocumentChunk]:  # NEW
    q_vec = (await embed_texts([query]))[0]  # NEW
    q_filter = models.Filter(must=[models.FieldCondition(key="doc_name", match=models.MatchValue(value=doc_name))]) if doc_name else None  # NEW
    res = await qdrant.query_points(collection_name=COLLECTION, query=q_vec, query_filter=q_filter, limit=limit)  # NEW
    return [DocumentChunk(**p.payload) for p in res.points]  # NEW