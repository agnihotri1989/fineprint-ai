import pymupdf4llm  # NEW
from pydantic import BaseModel


class ParsedPage(BaseModel):
    page_number: int
    markdown: str


def parse_pdf(file_path: str) -> list[ParsedPage]:  # NEW
    raw_pages = pymupdf4llm.to_markdown(file_path, page_chunks=True)  # NEW
    return [  # NEW
        ParsedPage(page_number=p["metadata"]["page_number"], markdown=p["text"].strip())  # NEW
        for p in raw_pages if p["text"].strip()  # NEW
    ]