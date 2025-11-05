from fastmcp.model import ToolResponse
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    code: str
    message: str
    details: dict | None = None

def create_error_response(code: str, message: str, details: dict | None = None) -> ToolResponse:
    """Helper to create a standardized error ToolResponse."""
    return ToolResponse(
        status="error",
        content=ErrorResponse(code=code, message=message, details=details).model_dump()
    )

# Specific Error Codes
ERROR_CODES = {
    "INVALID_INPUT": "The provided input is invalid.",
    "NOT_FOUND": "The requested resource was not found.",
    "SCRAPING_FAILED": "Article scraping failed.",
    "ALREADY_EXISTS": "The resource already exists.",
    "INTERNAL_SERVER_ERROR": "An unexpected internal server error occurred.",
    "BROWSER_ERROR": "Browser automation error.",
    "UNAUTHORIZED": "Unauthorized access.",
    "RATE_LIMIT_EXCEEDED": "Rate limit exceeded. Please try again later.",
    "TIMEOUT": "The operation timed out.",
    "SERVICE_UNAVAILABLE": "The external service is currently unavailable.",
}