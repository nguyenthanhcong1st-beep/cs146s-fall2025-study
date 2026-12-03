import asyncio
import logging
import os
import re
from typing import Annotated

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field, ValidationError

BASE_URL = "https://openlibrary.org"
WORK_KEY = r"OL[0-9]+W"
logger = logging.getLogger(__name__)
mcp = MCPServer("open-library", log_level="WARNING")
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True)


class BookMatch(BaseModel):
    work_id: str
    title: str
    authors: list[str]
    first_publish_year: int | None


class SearchResult(BaseModel):
    total: int
    books: list[BookMatch]


class WorkDetails(BaseModel):
    work_id: str
    title: str
    first_publish_date: str | None
    description: str | None
    subjects: list[str]
    url: str


class SearchDocument(BaseModel):
    key: str
    title: str
    author_name: list[str] | None = None
    first_publish_year: int | None = None


class SearchPage(BaseModel):
    numFound: int
    docs: list[SearchDocument]


class Description(BaseModel):
    value: str


class WorkDocument(BaseModel):
    title: str
    first_publish_date: str | None = None
    description: str | Description | None = None
    subjects: list[str] | None = None


async def fetch(path: str, params: dict[str, str | int] | None = None) -> dict:
    headers = {
        "Accept": "application/json",
        "User-Agent": os.getenv("OPEN_LIBRARY_USER_AGENT") or "CS146S-OpenLibrary-Study/1.0",
    }
    try:
        async with httpx2.AsyncClient(base_url=BASE_URL, headers=headers, timeout=12) as client:
            try:
                response = await client.get(path, params=params)
            except httpx2.RequestError:
                # Both upstream operations are reads. Retry a transport failure once.
                await asyncio.sleep(1.1)
                response = await client.get(path, params=params)
            response.raise_for_status()
    except httpx2.TimeoutException as exc:
        logger.warning("Open Library request timed out")
        raise ToolError("Open Library timed out. Try again later.") from exc
    except httpx2.RequestError as exc:
        logger.warning("Open Library connection failed (%s)", type(exc).__name__)
        raise ToolError("Could not reach Open Library. Check your internet connection.") from exc
    except httpx2.HTTPStatusError as exc:
        status = exc.response.status_code
        logger.warning("Open Library returned HTTP %d", status)
        if status == 429:
            retry_after = exc.response.headers.get("Retry-After", "")
            if retry_after.isascii() and retry_after.isdecimal():
                raise ToolError(f"Open Library rate limit reached. Retry after {retry_after} seconds.") from exc
            raise ToolError("Open Library rate limit reached. Try again later.") from exc
        if status == 404:
            raise ToolError("Open Library could not find that work.") from exc
        raise ToolError(f"Open Library returned HTTP {status}. Try again later.") from exc

    try:
        result = response.json()
    except ValueError as exc:
        raise ToolError("Open Library returned invalid JSON.") from exc
    if not isinstance(result, dict):
        raise ToolError("Open Library returned an unexpected response.")
    return result


@mcp.tool(annotations=READ_ONLY)
async def search_books(
    query: Annotated[str, Field(min_length=1, max_length=120)],
    limit: Annotated[int, Field(ge=1, le=10)] = 5,
) -> SearchResult:
    """Find Open Library works by title, author, or keyword. Use work_id for a detail lookup."""
    query = query.strip()
    if not query:
        raise ToolError("Enter a nonblank title, author, or keyword.")
    data = await fetch(
        "/search.json",
        {"q": query, "fields": "key,title,author_name,first_publish_year", "limit": limit},
    )
    try:
        page = SearchPage.model_validate(data)
    except ValidationError as exc:
        raise ToolError("Open Library returned an unexpected search response.") from exc
    books = [
        BookMatch(
            work_id=doc.key.rsplit("/", 1)[-1],
            title=doc.title,
            authors=doc.author_name or [],
            first_publish_year=doc.first_publish_year,
        )
        for doc in page.docs[:limit]
        if re.fullmatch(WORK_KEY, doc.key.rsplit("/", 1)[-1])
    ]
    return SearchResult(total=page.numFound, books=books)


@mcp.tool(annotations=READ_ONLY)
async def get_book_details(
    work_id: Annotated[str, Field(pattern=f"^{WORK_KEY}$", max_length=24)],
) -> WorkDetails:
    """Get the title, description, and subjects for an Open Library work ID from search_books."""
    path = f"/works/{work_id}"
    data = await fetch(path + ".json")
    try:
        work = WorkDocument.model_validate(data)
    except ValidationError as exc:
        raise ToolError("Open Library returned an unexpected work record.") from exc
    description = work.description.value if isinstance(work.description, Description) else work.description
    if description and len(description) > 600:
        description = description[:599].rstrip() + "…"
    return WorkDetails(
        work_id=work_id,
        title=work.title,
        first_publish_date=work.first_publish_date,
        description=description,
        subjects=(work.subjects or [])[:8],
        url=BASE_URL + path,
    )


if __name__ == "__main__":
    # The SDK reserves stdout for MCP messages and sends diagnostics to stderr.
    mcp.run(transport="stdio")
