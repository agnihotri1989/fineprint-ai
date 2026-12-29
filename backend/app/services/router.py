from typing import Literal  
from google.genai import types
from pydantic import BaseModel  
from app.services.llm import FAST_MODEL, REASONING_MODEL,  client



class RouteDecision(BaseModel):  
    complexity: Literal["simple", "complex"]  
    reason: str  

async def classify_query(query: str) -> RouteDecision:  
    prompt = f"Classify as 'simple' (single fact) or 'complex' (comparison/math): {query}"  
    response = await client.aio.models.generate_content(  
        model=FAST_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",  
            response_schema=RouteDecision,  
        ),
    )
    return RouteDecision.model_validate_json(response.text)  

async def pick_model(query: str) -> tuple[str, RouteDecision]:  
    decision = await classify_query(query)  
    model = REASONING_MODEL if decision.complexity == "complex" else FAST_MODEL  
    return model, decision  



