from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
import uuid


class QueryRequest(BaseModel):
    """Request model for query processing"""

    content: str = Field(..., description="User's prompt to be processed")
    context: Optional[str] = Field(
        ..., description="Additional context for the question"
    )
    user_id: Optional[str] = Field(None, description="User identifier for tracking")
    session_id: Optional[str] = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Session identifier for tracking",
    )
    consent: Optional[bool] = Field(
        False,
        description="Consent for the chatbot to use the profile data and save chat history",
    )


class QueryResponse(BaseModel):
    """Complete response for query processing"""

    message_id: str = Field(..., description="Message identifier for tracking")
    session_id: str = Field(..., description="Session identifier for tracking")
    user_id: str = Field(..., description="User identifier for tracking")
    content: str = Field(..., description="Final answer to the user's prompt")
    intent: str = Field(..., description="Intent of the user's prompt")
    services: List[str] = Field(
        ..., description="Services used to generate the response"
    )
    usage_metadata: Dict[str, Any] = Field(
        ..., description="Usage metadata for the response"
    )
