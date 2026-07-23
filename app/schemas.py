from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Request model for the /chat endpoint.
    """

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User's message to the AI chatbot"
    )


class ChatResponse(BaseModel):
    """
    Response model for the /chat endpoint.
    """

    reply: str