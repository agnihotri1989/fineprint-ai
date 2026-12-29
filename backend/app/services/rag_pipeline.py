from collections.abc import AsyncIterator
from google.genai import types
from pydantic import BaseModel  # NEW
from app.services.context_engine import compact_history, pack_context, rewrite_query  # NEW
from app.services.hybrid_search import hybrid_search  # NEW
from app.services.llm import client
from app.services.reranker import rerank_chunks  # NEW

GROUNDED_SYSTEM_PROMPT = (  # NEW
    "You are FinePrint AI. Answer ONLY from the provided [Page X | Section] context. "
    "Cite every claim inline like [Page 1]. If the answer is not in the context, say: "
    "'Not found in the uploaded document.'"
)


class Citation(BaseModel):  # NEW
    page_number: int  # NEW
    section: str  # NEW
    snippet: str  # NEW


async def retrieve_evidence(query: str, history: list[dict[str, str]], doc_name: str | None = None) -> tuple[str, list[Citation]]:  # NEW
    standalone = await rewrite_query(query, history)  # NEW
    candidates = await hybrid_search(standalone, doc_name=doc_name, limit=12)  # NEW
    top_chunks = await rerank_chunks(standalone, candidates, top_n=4)  # NEW
    citations = [Citation(page_number=c.page_number, section=c.section, snippet=c.text[:180]) for c in top_chunks]  # NEW
    return pack_context(top_chunks), citations  # NEW

async def stream_grounded_answer(query: str, context: str, history: list[dict[str, str]], model: str) -> AsyncIterator[str]:  # NEW
    compact = await compact_history(history)  # NEW
    hist_text = "\n".join(f"{m['role']}: {m['content']}" for m in compact)  # NEW
    prompt = f"Context:\n{context}\n\nChat History:\n{hist_text}\n\nQuestion: {query}"  # NEW
    stream = await client.aio.models.generate_content_stream(model=model, contents=prompt, config=types.GenerateContentConfig(system_instruction=GROUNDED_SYSTEM_PROMPT))  # NEW
    async for chunk in stream:  # NEW
        if chunk.text:  # NEW
            yield chunk.text  # NEW