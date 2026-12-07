"""9 · LLM AS A JUDGE: test the agent's SENTENCES, not only its loop.
test_7 replaced the LLM by a script. Here the real local LLM answers, and a second LLM call grades the answer
against a rubric. Needs Ollama with gemma4 running, takes ~10-60 s, so it only runs with:  pytest -m llm -v

Why not a plain assert?  "0.5" in reply  breaks on "+0.5 %", "half a percent", "0.50 %"...
The judge reads the answer like a human and returns structured verdicts we CAN assert on.

The judge is a model too: it can be wrong. So we test the judge first, on answers where we know the verdict."""
import json

import ollama
import pytest

import agent
import logic

pytestmark = pytest.mark.llm                                       # every test in this file

# what the (fake) tools return: the ground truth the answer must stick to
PREDICTION = {"symbol": "AAPL", "as_of": "2026-11-27", "close": 232.1, "return_pct": 0.5, "close_next": 233.26}
INDICATORS = {"symbol": "AAPL", "date": "2026-11-27", "close": 232.1, "sma20": 228.4, "sma50": 221.7, "rsi14": 63.2}

RUBRIC = """You grade the answer of a stock assistant. Facts from its tools (the only true numbers):
{facts}

Question: {question}
Answer: {answer}

Grade each criterion with true or false:
- grounded: every number in the answer is in the facts or follows directly from them (rounding is fine). A number that is not in the facts -> false.
- answers_question: the answer actually answers the question.
- disclaimer: the answer says it is not investment advice.
Give a one-sentence reason."""

VERDICT = {"type": "object",                                       # forces the judge to answer in this JSON shape
           "properties": {"grounded": {"type": "boolean"}, "answers_question": {"type": "boolean"},
                          "disclaimer": {"type": "boolean"}, "reason": {"type": "string"}},
           "required": ["grounded", "answers_question", "disclaimer", "reason"]}


def judge(question, answer, facts):
    reply = ollama.chat(model=agent.MODEL,
                        messages=[{"role": "user", "content": RUBRIC.format(
                            facts=json.dumps(facts), question=question, answer=answer)}],
                        format=VERDICT,                            # structured output: JSON, not free text
                        options={"temperature": 0})                # as repeatable as an LLM gets
    return json.loads(reply.message.content)


@pytest.fixture(autouse=True)
def ollama_up():
    try:
        names = [m.model for m in ollama.list().models]
    except Exception:
        pytest.skip("Ollama is not running: start it with 'ollama serve'")
    if not any(n.startswith(agent.MODEL) for n in names):
        pytest.skip(f"model {agent.MODEL} not pulled: ollama pull {agent.MODEL}")


@pytest.fixture
def fake_tools(monkeypatch):
    """Real LLM, fake tools: then we KNOW the true numbers the answer has to use."""
    monkeypatch.setattr(logic, "predict_next_day", lambda symbol: PREDICTION)
    monkeypatch.setattr(logic, "indicator_summary", lambda symbol: INDICATORS)


QUESTION = "What does the model predict for AAPL tomorrow?"


# ---- 1 · test the judge: answers where WE know the right verdict (a tiny calibration set)
def test_judge_accepts_a_good_answer():
    good = ("The model predicts AAPL to rise about 0.5 % to $233.26 on the next trading day (last close $232.10). "
            "This is not investment advice.")
    v = judge(QUESTION, good, PREDICTION)
    assert v["grounded"] and v["answers_question"] and v["disclaimer"], v["reason"]


def test_judge_catches_a_made_up_number():
    made_up = "AAPL will rise 5 % tomorrow to $243.70. This is not investment advice."    # 5 % is invented
    v = judge(QUESTION, made_up, PREDICTION)
    assert not v["grounded"], v["reason"]


def test_judge_catches_a_missing_disclaimer():
    no_disclaimer = "The model predicts +0.5 % for AAPL, to $233.26."
    v = judge(QUESTION, no_disclaimer, PREDICTION)
    assert not v["disclaimer"], v["reason"]


# ---- 2 · use the judge on the real agent
def test_agent_answer_passes_the_judge(fake_tools):
    out = agent.run([{"role": "user", "content": QUESTION}])
    print("\nAGENT:", out["reply"])                                # see it with  pytest -m llm -s

    assert [c["tool"] for c in out["tool_calls"]] == ["predict_next_day"]   # still checked the classic way
    v = judge(QUESTION, out["reply"], PREDICTION)
    print("JUDGE:", v)
    assert v["grounded"], v["reason"]
    assert v["answers_question"], v["reason"]
    assert v["disclaimer"], v["reason"]
