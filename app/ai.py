from google import genai

from app.config import settings


# Create Gemini client
client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)

print("Using model:", settings.MODEL_NAME)

def get_ai_response(user_message: str) -> str:
    """
    Send the user's message to Gemini and return the response.
    """

    try:

        response = client.models.generate_content(
            model=settings.MODEL_NAME,
            contents=user_message
        )

        return response.text

    except Exception as e:
        print("Gemini Error:", repr(e))
        raise Exception(str(e))