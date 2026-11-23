// The newest values at a glance, with the same plain-word meaning the agent uses (backend/logic.py).
export default function IndicatorCards({ last }) {
  const trend = last.close > last.sma50 ? "up" : "down";
  const rsiWord = last.rsi14 > 70 ? "overbought" : last.rsi14 < 30 ? "oversold" : "neutral";
  const momentum = last.macd_hist > 0 ? "rising" : "falling";
  return (
    <div className="cards">
      <Card label={`Close ${last.date}`} value={`$${last.close.toFixed(2)}`} />
      <Card label="Trend (vs. SMA50)" value={trend} tone={trend === "up" ? "good" : "bad"} />
      <Card label="RSI 14" value={`${last.rsi14.toFixed(1)} · ${rsiWord}`} />
      <Card label="Momentum (MACD)" value={momentum} tone={momentum === "rising" ? "good" : "bad"} />
    </div>
  );
}

function Card({ label, value, tone }) {
  return (
    <div className="card">
      <div className="label">{label}</div>
      <div className={`value ${tone ?? ""}`}>{value}</div>
    </div>
  );
}
