from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request, HTTPException

from app.schemas import ChatRequest, ChatResponse
from app.ai import get_ai_response


app = FastAPI(
    title="Basic AI Chatbot",
    version="1.0.0",
    description="A simple AI chatbot built using FastAPI and Gemini AI."
)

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

    try:
        ai_reply = get_ai_response(user_message)

        return ChatResponse(
            reply=ai_reply
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))