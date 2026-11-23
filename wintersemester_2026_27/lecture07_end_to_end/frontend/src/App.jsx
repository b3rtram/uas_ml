// The page: loads the prices for the chosen symbol and hands them to the components.
import { useEffect, useState } from "react";
import { getPrices } from "./api.js";
import SymbolBar from "./SymbolBar.jsx";
import IndicatorCards from "./IndicatorCards.jsx";
import { PriceChart, RsiChart, MacdChart } from "./Charts.jsx";
import PredictionCard from "./PredictionCard.jsx";
import HistoryTable from "./HistoryTable.jsx";
import ChatPanel from "./ChatPanel.jsx";

export default function App() {
  const [symbol, setSymbol] = useState("AAPL");
  const [days, setDays] = useState(180);
  const [rows, setRows] = useState([]);          // one row per day: date, close, sma20, ..., macd_hist
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [saved, setSaved] = useState(0);         // +1 after each prediction -> the history table reloads

  useEffect(() => {                              // runs whenever symbol or days change
    setLoading(true);
    setError(null);
    getPrices(symbol, days)
      .then(setRows)
      .catch((e) => { setRows([]); setError(e.message); })
      .finally(() => setLoading(false));
  }, [symbol, days]);

  return (
    <main>
      <header>
        <h1>Stock App</h1>
        <SymbolBar symbol={symbol} days={days} onSymbol={setSymbol} onDays={setDays} />
      </header>

      {error && <p className="error">{error}</p>}
      {loading && <p className="note">Loading {symbol} from the backend ...</p>}

      <div className="grid">
        <div className="left">
          {rows.length > 0 && (
            <>
              <IndicatorCards last={rows[rows.length - 1]} />
              <PriceChart rows={rows} />
              <RsiChart rows={rows} />
              <MacdChart rows={rows} />
            </>
          )}
        </div>
        <div className="right">
          <PredictionCard symbol={symbol} onSaved={() => setSaved(saved + 1)} />
          <HistoryTable symbol={symbol} reload={saved} />
          <ChatPanel />
        </div>
      </div>
    </main>
  );
}
