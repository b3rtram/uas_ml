// Symbol input and time range. The symbol is only taken over on Enter or "Load", not on every key.
import { useState } from "react";

const RANGES = [["3M", 90], ["6M", 180], ["1Y", 365], ["2Y", 730]];

export default function SymbolBar({ symbol, days, onSymbol, onDays }) {
  const [text, setText] = useState(symbol);      // what is typed right now

  function submit(event) {
    event.preventDefault();                      // a form would reload the page; we don't want that
    onSymbol(text.trim().toUpperCase());
  }

  return (
    <form className="bar" onSubmit={submit}>
      <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Symbol, e.g. MSFT" />
      <button type="submit">Load</button>
      {RANGES.map(([label, d]) => (
        <button type="button" key={label} className={d === days ? "active" : ""} onClick={() => onDays(d)}>
          {label}
        </button>
      ))}
    </form>
  );
}
