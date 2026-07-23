# 🤖 Basic AI Chatbot

A beginner-friendly AI chatbot built using FastAPI and the Gemini API.

---

## Features

- FastAPI backend
- Gemini  API integration
- Simple HTML/CSS/JavaScript frontend
- Responsive chat interface
- Loading indicator
- Error handling

---

## Project Structure

```
basic-ai-chatbot/

├── app/
│   ├── main.py
│   ├── ai.py
│   ├── config.py
│   ├── schemas.py
│   └── __init__.py
│
├── static/
│   ├── style.css
│   └── script.js
│
├── templates/
│   └── index.html
│
├── .env
├── .gitignore
├── requirements.txt
├── README.md
└── run.py
```

---

## Installation

### Clone the repository

```bash
git clone <repository_url>
```

### Enter the project

```bash
cd basic-ai-chatbot
```

### Create a virtual environment

Windows

```bash
python -m venv venv

venv\Scripts\activate
```

Mac/Linux

```bash
python3 -m venv venv

source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create a `.env` file.

```text
GEMINI_API_KEY=your_api_key
MODEL_NAME=gemini-flash-latest
```

---

## Run the project

```bash
python run.py
```

Open

```
http://127.0.0.1:8001
```

---

## API Endpoints

### Home

```
GET /
```

### Health Check

```
GET /health
```

### Chat

```
POST /chat
```

Request

```json
{
  "message": "Hello"
}
```

Response

```json
{
  "reply": "Hello! How can I help you today?"
}
```

---

## Technologies Used

- Python
- FastAPI
- Gemini API
- HTML
- CSS
- JavaScript

---

## Future Improvements

- Chat history
- User authentication
- Database integration
- Docker support
- Streaming responses
- File upload
- RAG (Retrieval-Augmented Generation)
