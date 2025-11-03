from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import requests
import os

app = FastAPI(title="Mini MechaMind API")

# CORS pour autoriser le front
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dossier contenant notre HTML
app.mount("/static", StaticFiles(directory="static"), name="static")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "anthropic/claude-3-haiku"

@app.get("/")
def root():
    return FileResponse("static/index.html")

@app.get("/api/name")
def get_name(letter: str):
    if not OPENROUTER_API_KEY:
        raise HTTPException(status_code=500, detail="Clé API manquante sur le serveur Render")

    if not letter or len(letter.strip()) == 0:
        raise HTTPException(status_code=400, detail="Lettre manquante")

    letter = letter.strip().upper()
    prompt = f"Donne un prénom simple qui commence par la lettre {letter}. Réponds uniquement par le prénom."

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 10
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "X-Title": "MechaMind-mini"
    }

    try:
        r = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=15)
        r.raise_for_status()
        response = r.json()
        name = response["choices"][0]["message"]["content"].strip()
        return {"letter": letter, "name": name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur OpenRouter : {e}")
