from google.genai import types
from app.services.chunker import DocumentChunk
from app.services.llm import FAST_MODEL, client, generate_answer  # NEW


async def rewrite_query(query: str, history: list[dict[str, str]]) -> str:  # NEW
    if not history:  # NEW
        return query  # NEW
    recent = "\n".join(f"{m['role']}: {m['content']}" for m in history[-4:])  # NEW
    prompt = f"Rewrite the follow-up into a standalone search query using history. Return ONLY the query.\n\nHistory:\n{recent}\n\nFollow-up: {query}"  # NEW
    return (await generate_answer(prompt, model=FAST_MODEL)).strip()  # NEW


def contextualize_chunks(chunks: list[DocumentChunk]) -> list[DocumentChunk]:  # NEW
    return [  # NEW
        c.model_copy(update={"text": f"[{c.doc_name} | Page {c.page_number} | {c.section}]\n{c.text}"})  # NEW
        for c in chunks
    ]

def pack_context(chunks: list[DocumentChunk], max_tokens: int = 3000) -> str:  # NEW
    seen, parts, used = set(), [], 0  # NEW
    for c in chunks:  # NEW
        key = (c.doc_name, c.page_number, c.section)  # NEW
        tokens = len(c.parent_text) // 4  # NEW
        if key not in seen and used + tokens <= max_tokens:  # NEW
            seen.add(key)
            parts.append(f"[Page {c.page_number} | {c.section}]\n{c.parent_text}")
            used += tokens
    return "\n\n".join(parts)  # NEW


async def compact_history(history: list[dict[str, str]], keep_recent: int = 4) -> list[dict[str, str]]:  # NEW
    if len(history) <= keep_recent:  # NEW
        return history
    older = "\n".join(f"{m['role']}: {m['content']}" for m in history[:-keep_recent])  # NEW
    summary = await generate_answer(f"Summarize this conversation in 2 brief sentences:\n{older}", model=FAST_MODEL)  # NEW
    return [{"role": "system", "content": f"Earlier summary: {summary}"}] + history[-keep_recent:]  # NEW

async def create_doc_cache(full_text: str, system_prompt: str, ttl: str = "600s") -> str | None:  # NEW
    if len(full_text) // 4 < 2048:  # NEW
        return None
    cache = await client.aio.caches.create(  # NEW
        model=FAST_MODEL,
        config=types.CreateCachedContentConfig(contents=[full_text], system_instruction=system_prompt, ttl=ttl),
    )
    return cache.name  # NEW