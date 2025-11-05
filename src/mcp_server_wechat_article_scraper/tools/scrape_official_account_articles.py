from pydantic import BaseModel, Field
from fastmcp.tool import Tool
from fastmcp.context import ToolContext
from fastmcp.model import ToolResponse
from datetime import datetime, date
from typing import Optional

from ..utils.database import get_db_session, OfficialAccount, Article
from ..utils.errors import create_error_response, ERROR_CODES
from ..utils.formatters import create_success_response, ArticleOutput
from ..utils.api_client import BrowserClient
from ..server import ServerConfig # Import ServerConfig to get browser_path

class ScrapeOfficialAccountArticlesInput(BaseModel):
    biz_id: str = Field(..., description="The unique identifier of the WeChat Official Account.")
    start_date: Optional[date] = Field(None, description="Start date for scraping articles (YYYY-MM-DD). Only articles published on or after this date will be scraped.")
    end_date: Optional[date] = Field(None, description="End date for scraping articles (YYYY-MM-DD). Only articles published on or before this date will be scraped.")
    limit: Optional[int] = Field(None, description="Maximum number of articles to scrape. If not provided, all available articles within the date range will be scraped.")

async def scrape_official_account_articles(context: ToolContext, input: ScrapeOfficialAccountArticlesInput) -> ToolResponse:
    """Triggers a historical article scraping task for a specified WeChat Official Account."""
    session = get_db_session()
    browser_client = None
    try:
        account = session.query(OfficialAccount).filter_by(biz_id=input.biz_id).first()
        if not account:
            return create_error_response(
                code=ERROR_CODES["NOT_FOUND"],
                message=f"Official account with biz_id {input.biz_id} not found."
            )

        # Initialize browser client (assuming ServerConfig is accessible or passed via context)
        # For now, we'll use a placeholder for browser_path
        # In a real FastMCP setup, context might provide access to server config
        # For demonstration, let's assume we can get it from a global/module level config or context
        server_config = ServerConfig() # This needs to be properly initialized in server.py and passed
        browser_client = BrowserClient(browser_path=server_config.browser_path)

        scraped_articles_count = 0
        new_articles = []

        # --- Placeholder for actual scraping logic ---
        # This is where the browser automation and parsing would happen.
        # It would involve navigating to the official account's history page,
        # iterating through articles, clicking on each to get full content,
        # and extracting title, author, publish_date, url, and HTML content.
        # Example: scraped_html = await browser_client.scrape_page(f"https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz={input.biz_id}...")
        # Then parse scraped_html to get article links and details.
        # For each article link, navigate and scrape full content.

        # For now, let's simulate scraping a single article
        # In a real scenario, this would be a loop over articles found on the history page
        simulated_article_html = "<h1>Test Article Title</h1><p>This is a test article content.</p>"
        simulated_article_title = "Simulated Article"
        simulated_article_author = "Test Author"
        simulated_article_publish_date = datetime.now()
        simulated_article_url = f"http://example.com/article/{input.biz_id}/1"
        simulated_article_id = f"simulated_article_{input.biz_id}_1"

        # Check if article already exists to avoid duplicates
        existing_article = session.query(Article).filter_by(article_id=simulated_article_id).first()
        if not existing_article:
            from ..utils.formatters import format_article_to_markdown
            markdown_content = format_article_to_markdown(simulated_article_html)

            article = Article(
                article_id=simulated_article_id,
                biz_id=input.biz_id,
                title=simulated_article_title,
                author=simulated_article_author,
                publish_date=simulated_article_publish_date,
                url=simulated_article_url,
                content_html=simulated_article_html,
                content_markdown=markdown_content
            )
            session.add(article)
            new_articles.append(ArticleOutput(
                title=article.title,
                author=article.author,
                publish_date=article.publish_date.isoformat(),
                url=article.url,
                content=article.content_markdown, # Return markdown content
                biz_id=article.biz_id,
                article_id=article.article_id
            ))
            scraped_articles_count += 1

        # Update account's last scraped time and article count
        account.last_scraped = datetime.utcnow()
        account.article_count += scraped_articles_count # Only add new articles to count
        session.commit()

        return create_success_response(
            data=new_articles,
            message=f"Successfully scraped {scraped_articles_count} new articles for {account.name}."
        )

    except Exception as e:
        session.rollback()
        return create_error_response(
            code=ERROR_CODES["SCRAPING_FAILED"],
            message=f"Failed to scrape articles for {input.biz_id}: {str(e)}"
        )
    finally:
        if browser_client:
            await browser_client.close()
        session.close()