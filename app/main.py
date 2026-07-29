from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request, HTTPException
from app.db import (
    init_db,
    create_conversation,
    get_conversation,
    save_message,
    get_messages,
    build_context,
    list_conversations,
    delete_conversation,
)

from app.schemas import ChatRequest, ChatResponse
from app.ai import get_ai_response
from app.exceptions import GeminiAPIError


app = FastAPI(
    title="Basic AI Chatbot",
    version="1.0.0",
    description="A simple AI chatbot built using FastAPI and Gemini AI."
)

init_db()

# Serve static files (CSS, JavaScript)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Configure HTML templates
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Render the chatbot homepage.
    """
    return templates.TemplateResponse(
        request=request,
        name="index.html",
    )


@app.get("/health")
async def health_check():
    """
    Simple health check endpoint.
    """
    return {
        "status": "success",
        "message": "AI Chatbot is running."
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(chat_request: ChatRequest):
    """
    Receive a user message and return an AI-generated response.
    """

    user_message = chat_request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    conversation_id = chat_request.conversation_id

    if conversation_id is None:
        title = user_message[:40]
        conversation_id = create_conversation(title)

    elif get_conversation(conversation_id) is None:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    save_message(
        conversation_id,
        "user",
        user_message
    )

    history = build_context(conversation_id)    

    try:

        reply = get_ai_response(history)

        save_message(
            conversation_id,
            "assistant",
            reply
        )

        return ChatResponse(
            reply=reply,
            conversation_id=conversation_id
        )

    except GeminiAPIError as e:

        save_message(
            conversation_id,
            "assistant",
            "Unable to generate response.",
            status="failed"
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/conversations")
async def conversations():
    rows = list_conversations()
    return [dict(row) for row in rows]


@app.get("/conversations/{conversation_id}/messages")
async def conversation_messages(conversation_id: str):
    if get_conversation(conversation_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )
    rows = get_messages(conversation_id)
    return [dict(row) for row in rows]

@app.delete("/conversations/{conversation_id}")
async def delete_chat(conversation_id: str):

    if get_conversation(conversation_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    delete_conversation(conversation_id)

    return {
        "message": "Conversation deleted."
    }