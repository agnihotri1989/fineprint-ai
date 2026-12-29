import re
import uuid
from pydantic import BaseModel  # NEW
from app.services.parser import ParsedPage

class DocumentChunk(BaseModel):  # NEW
    chunk_id: str  # NEW
    doc_name: str  # NEW
    page_number: int  # NEW
    section: str  # NEW
    text: str  # NEW
    parent_text: str  # NEW

def _split_sections(markdown: str) -> list[tuple[str, str]]:  # NEW
    blocks = [b.strip() for b in re.split(r"(?m)^(?=#{1,3}\s)", markdown.strip()) if b.strip()]  # NEW
    return [  # NEW
        (b.splitlines()[0].lstrip("#").strip() if b.startswith("#") else "General", b)  # NEW
        for b in blocks
    ]

def chunk_pages(pages: list[ParsedPage], doc_name: str) -> list[DocumentChunk]:  # NEW
    chunks: list[DocumentChunk] = []  # NEW
    for page in pages:  # NEW
        for section, parent in _split_sections(page.markdown):  # NEW
            for para in re.split(r"\n{2,}", parent):  # NEW
                if text := para.strip():  # NEW
                    chunks.append(DocumentChunk(chunk_id=str(uuid.uuid4()), doc_name=doc_name, page_number=page.page_number, section=section, text=text, parent_text=parent))  # NEW
    return chunks  # NEW

