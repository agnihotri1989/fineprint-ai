import cohere  # NEW

from app.core.config import settings  # NEW
from app.services.chunker import DocumentChunk  # NEW


async def rerank_chunks(query: str, chunks: list[DocumentChunk], top_n: int = 5) -> list[DocumentChunk]:  # NEW
    if not chunks or not settings.cohere_api_key:  # NEW
        return chunks[:top_n]  # NEW
    co = cohere.AsyncClientV2(api_key=settings.cohere_api_key.get_secret_value())  # NEW
    resp = await co.rerank(model="rerank-v3.5", query=query, documents=[c.text for c in chunks], top_n=top_n)  # NEW
    return [chunks[r.index] for r in resp.results]  # NEW

