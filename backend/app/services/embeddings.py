from google.genai import types  # NEW

from app.services.llm import client  # NEW

EMBED_MODEL = "gemini-embedding-001"  # NEW
EMBED_DIM = 768  # NEW


async def embed_texts(texts: list[str]) -> list[list[float]]:  # NEW
    res = await client.aio.models.embed_content(  # NEW
        model=EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(output_dimensionality=EMBED_DIM),
    )
    return [e.values for e in res.embeddings]  # NEW