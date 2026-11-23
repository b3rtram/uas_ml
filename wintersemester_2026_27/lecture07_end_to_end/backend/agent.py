"""AGENT: a local LLM (Ollama) that answers questions and calls our functions as tools.
Same loop as in Session04_AI4_Agent_Ollama. The LLM never computes numbers itself: it asks the tools."""
import json
import os

import ollama

import logic

MODEL = os.getenv("OLLAMA_MODEL", "gemma4")
SYSTEM = ("You are the assistant of a stock app. For numbers ALWAYS call a tool, never guess. "
          "get_indicators gives RSI, moving averages and MACD; predict_next_day gives the model's "
          "forecast for the next trading day. Answer in 2-4 short sentences and say once that this "
          "is not investment advice.")


# Tools with ONE parameter each: the local gemma4 calls those reliably (with two it often stops).
def get_indicators(symbol: str) -> str:
    """Get the newest technical indicators of a stock: close, SMA20, SMA50, RSI14, MACD, with their meaning.

    Args:
      symbol: ticker symbol, e.g. AAPL, MSFT, NVDA
    """
    return json.dumps(logic.indicator_summary(symbol))


def predict_next_day(symbol: str) -> str:
    """Predict the close of a stock for the next trading day with the trained machine learning model.

    Args:
      symbol: ticker symbol, e.g. AAPL, MSFT, NVDA
    """
    return json.dumps(logic.predict_next_day(symbol))


TOOLS = {"get_indicators": get_indicators, "predict_next_day": predict_next_day}


def run(messages, max_steps=5):
    """messages = the chat so far [{'role': 'user'|'assistant', 'content': ...}].
    Returns the answer and the list of tool calls, so the page can show what the agent did."""
    messages = [{"role": "system", "content": SYSTEM}] + messages
    calls = []
    for _ in range(max_steps):
        reply = ollama.chat(model=MODEL, messages=messages, tools=list(TOOLS.values()))
        messages.append(reply.message)
        if not reply.message.tool_calls:                       # no tool wanted -> final answer
            return {"reply": reply.message.content, "tool_calls": calls}
        for call in reply.message.tool_calls:                  # run each requested tool
            name, args = call.function.name, dict(call.function.arguments)
            try:
                result = TOOLS[name](**args)
            except Exception as e:                             # e.g. unknown symbol: tell the LLM, don't crash
                result = f"error: {e!r}"
            calls.append({"tool": name, "args": args, "result": result})
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return {"reply": "Sorry, I needed too many steps.", "tool_calls": calls}
