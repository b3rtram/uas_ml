# Session 7 · The whole Stock App, end to end

Everything from Sessions 2-6 in one app: **notebook → model → backend → database → frontend → agent**.

```
                         ┌──────────────────────── backend/ (Python, port 8000) ───────────────────────┐
browser                  │ app.py        presentation  REST endpoints                                  │
frontend/ (React, 5173)  │ agent.py      agent         Ollama LLM, calls logic.py as tools ──▶ Ollama   │
  charts, prediction, ───┼▶ logic.py     business      indicators, model, prediction                  │
  history, chat    REST  │ indicators.py               SMA, EMA, RSI, MACD, Bollinger, features       │
                         │ data.py       data          FMP API ──▶ financialmodelingprep.com           │
                         │                             SQLite  ──▶ stock.db (prices, predictions)      │
                         └─────────────────────────────────────────────────────────────────────────────┘
notebook/ (Jupyter): FMP → indicators.py → train → backend/models/stock_model.joblib
```

`indicators.py` is used by the notebook **and** the backend: training and prediction compute the features
with the same code. If they were two copies, one small difference would silently break the model.

## Start, in this order

Needs `FMP_API_KEY=...` in the `.env` file in the repo root, Python packages from `backend/requirements.txt`,
Node.js ≥ 20, and for the chat [Ollama](https://ollama.com) with `ollama pull gemma4`.

```bash
# 1 · train the model (once): run all cells, writes backend/models/stock_model.joblib
jupyter notebook notebook/Session07_Train_Model.ipynb

# 2 · backend (terminal 1)
cd backend
python -m uvicorn app:app --port 8000          # API docs: http://127.0.0.1:8000/docs

# 3 · frontend (terminal 2)
cd frontend
npm install                                    # once
npm run dev                                    # http://localhost:5173

# 4 · for the chat (terminal 3, if Ollama is not already running as an app)
ollama serve
```

Without the model, `Predict` answers 503 "run the notebook first". Without Ollama, the chat answers 503.
Everything else still works.

## REST endpoints (`backend/app.py`)

| method | path | does | frontend |
|---|---|---|---|
| GET | `/api/prices/{symbol}?days=180` | FMP → SQLite → indicators | charts, indicator cards |
| POST | `/api/predict/{symbol}` | features → model → SQLite | prediction card |
| GET | `/api/predictions/{symbol}` | read SQLite | history table |
| POST | `/api/chat` | Ollama agent with 2 tools | chat |

## What happens on one click on "Predict AAPL"

1. `PredictionCard.jsx` → `api.js` → `POST /api/predict/AAPL` (Vite passes it on to port 8000)
2. `app.py` → `logic.predict_next_day("AAPL")`
3. `logic.py` → `data.fetch_prices` (FMP) → `data.save_prices` (SQLite)
4. `logic.py` → `indicators.make_features` → `model.predict` → return in %
5. `logic.py` → `data.save_prediction` (SQLite) → JSON back to the browser
6. `App.jsx` reloads the history table: `GET /api/predictions/AAPL`

Watch it live: browser DevTools → Network; backend terminal; `sqlite3 backend/stock.db "SELECT * FROM predictions"`.

## The agent

`agent.py` gives the local LLM two tools: `get_indicators(symbol)` and `predict_next_day(symbol)`.
The LLM decides which to call, our Python code computes the numbers, the LLM writes the sentence.
The chat shows the called tools as blue labels (hover for the raw result).
Each tool has **one** parameter: the local gemma4 calls tools with one parameter reliably, with two it often stops.

## Exercises

1. **Required:** follow one click on "Predict" through all files (list above). Where are the prices stored, where the prediction?
2. **Recommended:** add a third tool `get_history(symbol)` to the agent that returns the saved predictions. Which files change? (Answer: only `agent.py`.)
3. **Bonus:** add a new indicator (e.g. SMA200 distance) to `indicators.FEATURES`, retrain in the notebook, restart the backend. Why must you retrain?
