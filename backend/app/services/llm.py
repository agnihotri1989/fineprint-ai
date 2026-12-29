import asyncio
from google import genai
from google.genai.errors import APIError
from app.core.config import settings

client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
FAST_MODEL = "gemini-3.5-flash-lite"  # NEW
REASONING_MODEL = "gemini-4-hydrogen"
LLM_SEMAPHORE = asyncio.Semaphore(3)


async def generate_answer(prompt: str, model: str = FAST_MODEL) -> str:
    for attempt in range(3):
        try:
            async with LLM_SEMAPHORE:
                response = await client.aio.models.generate_content(  # NEW
                    model=model,
                    contents=prompt,
                )
                return response.text or ""  # NEW
        except APIError as err: 
            if err.code not in (429,503) or attempt==2:
                raise
            await asyncio.sleep(2**attempt)
    
    

async def generate_batch(prompts: list[str], model: str = FAST_MODEL) -> list[str]:  # NEW
    return await asyncio.gather(*(generate_answer(p, model) for p in prompts))
    