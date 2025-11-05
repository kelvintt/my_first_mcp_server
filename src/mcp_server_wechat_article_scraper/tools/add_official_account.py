from pydantic import BaseModel, Field
from fastmcp.tool import Tool
from fastmcp.context import ToolContext
from fastmcp.model import ToolResponse
from datetime import datetime

from ..utils.database import get_db_session, OfficialAccount
from ..utils.errors import create_error_response, ERROR_CODES
from ..utils.formatters import create_success_response, OfficialAccountOutput

class AddOfficialAccountInput(BaseModel):
    biz_id: str = Field(..., description="The unique identifier of the WeChat Official Account.")
    name: str = Field(..., description="The name of the WeChat Official Account.")
    initial_scrape: bool = Field(False, description="Whether to trigger an immediate historical article scrape after adding.")

async def add_official_account(context: ToolContext, input: AddOfficialAccountInput) -> ToolResponse:
    """Adds a WeChat Official Account to the monitoring list."""
    session = get_db_session()
    try:
        existing_account = session.query(OfficialAccount).filter_by(biz_id=input.biz_id).first()
        if existing_account:
            return create_error_response(
                code=ERROR_CODES["ALREADY_EXISTS"],
                message=f"Official account with biz_id {input.biz_id} already exists."
            )

        new_account = OfficialAccount(
            biz_id=input.biz_id,
            name=input.name,
            last_scraped=None, # Initially no scrape has occurred
            article_count=0
        )
        session.add(new_account)
        session.commit()
        session.refresh(new_account)

        # TODO: If initial_scrape is True, trigger scraping task (will be implemented later)
        if input.initial_scrape:
            # For now, just log that it would be scraped
            print(f"[INFO] Initial scrape requested for {input.name} ({input.biz_id}).")

        return create_success_response(
            data=OfficialAccountOutput(
                biz_id=new_account.biz_id,
                name=new_account.name,
                last_scraped=new_account.last_scraped.isoformat() if new_account.last_scraped else None,
                article_count=new_account.article_count
            ),
            message=f"Official account {input.name} added successfully."
        )
    except Exception as e:
        session.rollback()
        return create_error_response(
            code=ERROR_CODES["INTERNAL_SERVER_ERROR"],
            message=f"Failed to add official account: {str(e)}"
        )
    finally:
        session.close()