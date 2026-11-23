"""PRESENTATION LAYER: the REST API for the React frontend.
Start:  python -m uvicorn app:app --port 8000     API docs: http://127.0.0.1:8000/docs"""
import ollama
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import agent
import logic

app = FastAPI(title="Stock App · backend")


@app.get("/api/prices/{symbol}")
def prices(symbol: str, days: int = 180):
    """Daily closes with indicators, for the charts."""
    try:
        return logic.prices_with_indicators(symbol, days)
    except logic.UnknownSymbol:
        raise HTTPException(404, f"unknown symbol {symbol}")
    except requests.RequestException as e:
        raise HTTPException(502, f"FMP did not answer: {e}")


@app.post("/api/predict/{symbol}")
def predict(symbol: str):
    try:
        return logic.predict_next_day(symbol)
    except logic.UnknownSymbol:
        raise HTTPException(404, f"unknown symbol {symbol}")
    except logic.ModelMissing as e:
        raise HTTPException(503, str(e))


@app.get("/api/predictions/{symbol}")
def predictions(symbol: str):
    return logic.history(symbol)


class Chat(BaseModel):
    messages: list[dict]                       # [{"role": "user", "content": "..."}, ...]


@app.post("/api/chat")
def chat(body: Chat):
    try:
        return agent.run(body.messages)
    except (ConnectionError, ollama.ResponseError) as e:
        raise HTTPException(503, f"Ollama not reachable: {e}. Start it with 'ollama serve'.")
