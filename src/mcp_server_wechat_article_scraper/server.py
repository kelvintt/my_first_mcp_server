import os
import asyncio
from fastmcp import FastMCP, Context
from pydantic import BaseModel, Field

from .tools.add_official_account import add_official_account
from .tools.list_official_accounts import list_official_accounts
from .tools.scrape_official_account_articles import scrape_official_account_articles
from .tools.get_scraped_articles import get_scraped_articles
from .utils.database import initialize_db

class ServerConfig(BaseModel):
    browser_path: str = Field(default_factory=lambda: os.getenv("WECHAT_SCRAPER_BROWSER_PATH", ""))
    data_dir: str = Field(default_factory=lambda: os.getenv("WECHAT_SCRAPER_DATA_DIR", "./data"))

async def main():
    config = ServerConfig()
    print(f"Starting MCP Server with config: {config.model_dump_json(indent=2)}")

    initialize_db(config.data_dir)

    server = FastMCP(
        name="wechat-article-scraper-mcp-server",
        version="0.1.0",
        description="MCP Server for WeChat Article Scraper",
        tools=[
            add_official_account,
            list_official_accounts,
            scrape_official_account_articles,
            get_scraped_articles,
        ],
    )

    await server.run()

if __name__ == "__main__":
    asyncio.run(main())