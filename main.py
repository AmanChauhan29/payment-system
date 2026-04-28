from fastapi import FastAPI
from app.config import APP_NAME, APP_ENV

app = FastAPI(
    title=APP_NAME,
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": f"Welcome to {APP_NAME}",
        "environment": APP_ENV
    }

@app.get("/health")
def health():
    return {
        "status": "ok"
    }