from pydantic import BaseModel, Field
from fastmcp.tool import Tool
from fastmcp.context import ToolContext
from fastmcp.model import ToolResponse
from datetime import date
from typing import Optional, Literal

from ..utils.database import get_db_session, Article, OfficialAccount
from ..utils.errors import create_error_response, ERROR_CODES
from ..utils.formatters import create_success_response, ArticleOutput
from sqlalchemy import desc

class GetScrapedArticlesInput(BaseModel):
    biz_id: Optional[str] = Field(None, description="Filter articles by the unique identifier of the WeChat Official Account.")
    keyword: Optional[str] = Field(None, description="Filter articles by keyword in title or content.")
    start_date: Optional[date] = Field(None, description="Filter articles published on or after this date (YYYY-MM-DD).")
    end_date: Optional[date] = Field(None, description="Filter articles published on or before this date (YYYY-MM-DD).")
    limit: int = Field(10, description="Maximum number of articles to return.", ge=1, le=100)
    output_format: Literal["markdown", "json"] = Field("markdown", description="Desired output format for article content.")

async def get_scraped_articles(context: ToolContext, input: GetScrapedArticlesInput) -> ToolResponse:
    """Retrieves previously scraped articles based on specified criteria."""
    session = get_db_session()
    try:
        query = session.query(Article)

        if input.biz_id:
            account = session.query(OfficialAccount).filter_by(biz_id=input.biz_id).first()
            if not account:
                return create_error_response(
                    code=ERROR_CODES["NOT_FOUND"],
                    message=f"Official account with biz_id {input.biz_id} not found."
                )
            query = query.filter(Article.biz_id == input.biz_id)

        if input.keyword:
            search_keyword = f"%{input.keyword}%"
            query = query.filter(
                (Article.title.ilike(search_keyword)) |
                (Article.content_markdown.ilike(search_keyword))
            )

        if input.start_date:
            query = query.filter(Article.publish_date >= input.start_date)

        if input.end_date:
            query = query.filter(Article.publish_date <= input.end_date)

        articles = query.order_by(desc(Article.publish_date)).limit(input.limit).all()

        output_articles = []
        for article in articles:
            content_to_return = article.content_markdown if input.output_format == "markdown" else article.content_html
            output_articles.append(ArticleOutput(
                title=article.title,
                author=article.author,
                publish_date=article.publish_date.isoformat(),
                url=article.url,
                content=content_to_return,
                biz_id=article.biz_id,
                article_id=article.article_id
            ))

        return create_success_response(
            data=output_articles,
            message=f"Successfully retrieved {len(output_articles)} articles."
        )

    except Exception as e:
        return create_error_response(
            code=ERROR_CODES["INTERNAL_SERVER_ERROR"],
            message=f"Failed to retrieve articles: {str(e)}"
        )
    finally:
        session.close()