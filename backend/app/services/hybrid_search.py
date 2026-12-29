from qdrant_client import models
from rank_bm25 import BM25Plus  # NEW (BM25Okapi ki jagah)

from app.services.chunker import DocumentChunk
from app.services.vector_store import COLLECTION, dense_search, qdrant


def bm25_search(query: str, chunks: list[DocumentChunk], limit: int = 10) -> list[DocumentChunk]:
    if not chunks:
        return []
    bm25 = BM25Plus([c.text.lower().split() for c in chunks])  # NEW (BM25Okapi ki jagah)
    scores = bm25.get_scores(query.lower().split())
    ranked = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)
    return [c for s, c in ranked[:limit] if s > 0]

def rrf_fuse(dense_hits: list[DocumentChunk], bm25_hits: list[DocumentChunk], k: int = 60) -> list[DocumentChunk]:  # NEW
    scores: dict[str, float] = {}  # NEW
    by_id: dict[str, DocumentChunk] = {}  # NEW
    for hits in (dense_hits, bm25_hits):  # NEW
        for rank, chunk in enumerate(hits, start=1):  # NEW
            scores[chunk.chunk_id] = scores.get(chunk.chunk_id, 0.0) + 1.0 / (k + rank)  # NEW
            by_id[chunk.chunk_id] = chunk  # NEW
    return [by_id[cid] for cid in sorted(scores, key=scores.get, reverse=True)]  # NEW

async def hybrid_search(query: str, doc_name: str | None = None, limit: int = 10) -> list[DocumentChunk]:  # NEW
    q_filter = models.Filter(must=[models.FieldCondition(key="doc_name", match=models.MatchValue(value=doc_name))]) if doc_name else None  # NEW
    dense_hits = await dense_search(query, doc_name=doc_name, limit=limit * 2)  # NEW
    points, _ = await qdrant.scroll(collection_name=COLLECTION, scroll_filter=q_filter, limit=200)  # NEW
    bm25_hits = bm25_search(query, [DocumentChunk(**p.payload) for p in points], limit=limit * 2)  # NEW
    return rrf_fuse(dense_hits, bm25_hits)[:limit]  # NEW