"""7 · AGENT TESTS: the LLM answers differently every time, so we don't test its sentences.
We test OUR loop around it: replace ollama.chat by a script of fixed answers and check
that the right tool runs, its result goes back to the LLM, and errors don't crash the loop."""
from types import SimpleNamespace as NS

import pytest

import agent
import logic


def llm_says(text):
    return NS(message=NS(content=text, tool_calls=None))


def llm_calls(tool, **args):
    return NS(message=NS(content="", tool_calls=[NS(function=NS(name=tool, arguments=args))]))


@pytest.fixture
def fake_llm(monkeypatch):
    """Usage: fake_llm([answer1, answer2, ...]). Returns the list of message lists the LLM received."""
    seen = []

    def install(script):
        answers = iter(script)

        def chat(model, messages, tools):
            seen.append(list(messages))
            return next(answers)
        monkeypatch.setattr(agent.ollama, "chat", chat)
        return seen
    return install


def test_answer_without_tool(fake_llm):
    fake_llm([llm_says("Hello!")])
    out = agent.run([{"role": "user", "content": "hi"}])
    assert out == {"reply": "Hello!", "tool_calls": []}


def test_tool_is_called_and_result_goes_back(fake_llm, monkeypatch):
    monkeypatch.setattr(logic, "predict_next_day", lambda s: {"symbol": s, "return_pct": 0.5})
    seen = fake_llm([llm_calls("predict_next_day", symbol="AAPL"), llm_says("AAPL: +0.5 %")])

    out = agent.run([{"role": "user", "content": "AAPL tomorrow?"}])

    assert out["reply"] == "AAPL: +0.5 %"
    assert out["tool_calls"][0]["tool"] == "predict_next_day"
    assert out["tool_calls"][0]["args"] == {"symbol": "AAPL"}
    tool_msg = seen[1][-1]                                         # the last message of the 2nd LLM call
    assert tool_msg["role"] == "tool" and '"return_pct": 0.5' in tool_msg["content"]


def test_system_prompt_comes_first(fake_llm):
    seen = fake_llm([llm_says("ok")])
    agent.run([{"role": "user", "content": "hi"}])
    assert seen[0][0]["role"] == "system"


def test_tool_error_goes_to_the_llm_not_to_the_user(fake_llm, monkeypatch):
    def broken(symbol):
        raise logic.UnknownSymbol(symbol)
    monkeypatch.setattr(logic, "predict_next_day", broken)
    fake_llm([llm_calls("predict_next_day", symbol="XYZ"), llm_says("I don't know XYZ.")])

    out = agent.run([{"role": "user", "content": "XYZ?"}])

    assert out["reply"] == "I don't know XYZ."                     # no crash
    assert out["tool_calls"][0]["result"].startswith("error:")


def test_unknown_tool_does_not_crash(fake_llm):
    fake_llm([llm_calls("buy_stock", symbol="AAPL"), llm_says("I can't buy stocks.")])
    out = agent.run([{"role": "user", "content": "buy AAPL"}])
    assert out["tool_calls"][0]["result"].startswith("error:")


def test_endless_tool_calls_stop(fake_llm, monkeypatch):
    monkeypatch.setattr(logic, "indicator_summary", lambda s: {"rsi14": 50})
    fake_llm([llm_calls("get_indicators", symbol="AAPL")] * 10)   # the LLM never stops asking
    out = agent.run([{"role": "user", "content": "?"}], max_steps=3)
    assert len(out["tool_calls"]) == 3
    assert "too many steps" in out["reply"]
