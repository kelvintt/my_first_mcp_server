from pydantic import BaseModel
from fastmcp.tool import Tool
from fastmcp.context import ToolContext
from fastmcp.model import ToolResponse

from ..utils.database import get_db_session, OfficialAccount
from ..utils.errors import create_error_response, ERROR_CODES
from ..utils.formatters import create_success_response, OfficialAccountOutput

class ListOfficialAccountsInput(BaseModel):
    # No specific input parameters needed for listing all accounts
    pass

async def list_official_accounts(context: ToolContext, input: ListOfficialAccountsInput) -> ToolResponse:
    """Lists all WeChat Official Accounts currently being monitored."""
    session = get_db_session()
    try:
        accounts = session.query(OfficialAccount).all()
        output_accounts = [
            OfficialAccountOutput(
                biz_id=account.biz_id,
                name=account.name,
                last_scraped=account.last_scraped.isoformat() if account.last_scraped else None,
                article_count=account.article_count
            )
            for account in accounts
        ]
        return create_success_response(
            data=output_accounts,
            message="Successfully retrieved official accounts."
        )
    except Exception as e:
        return create_error_response(
            code=ERROR_CODES["INTERNAL_SERVER_ERROR"],
            message=f"Failed to list official accounts: {str(e)}"
        )
    finally:
        session.close()