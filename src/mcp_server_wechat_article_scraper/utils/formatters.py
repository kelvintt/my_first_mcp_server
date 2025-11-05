import html2text
from fastmcp.model import ToolResponse
from pydantic import BaseModel

class ArticleOutput(BaseModel):
    title: str
    author: str
    publish_date: str
    url: str
    content: str
    biz_id: str
    article_id: str

class OfficialAccountOutput(BaseModel):
    biz_id: str
    name: str
    last_scraped: str | None = None
    article_count: int = 0

def format_article_to_markdown(html_content: str) -> str:
    """Converts HTML content to Markdown format."""
    h = html2text.HTML2Text()
    h.ignore_links = False
    h.ignore_images = False
    return h.handle(html_content)

def create_success_response(data: BaseModel | list[BaseModel], message: str = "Success") -> ToolResponse:
    """Helper to create a standardized success ToolResponse."""
    if isinstance(data, list):
        content = [item.model_dump() for item in data]
    else:
        content = data.model_dump()
    return ToolResponse(
        status="success",
        content={
            "message": message,
            "data": content
        }
    )