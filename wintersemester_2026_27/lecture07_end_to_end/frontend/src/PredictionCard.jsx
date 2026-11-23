// Ask the backend for a prediction. The backend fetches prices, computes features, runs the model, saves to SQLite.
import { useEffect, useState } from "react";
import { predict } from "./api.js";

export default function PredictionCard({ symbol, onSaved }) {
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => { setResult(null); setError(null); }, [symbol]);   // new symbol: clear the old result

  async function run() {
    setLoading(true);
    setError(null);
    try {
      setResult(await predict(symbol));
      onSaved();                                 // tell App: the history table should reload
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <h2>Prediction for the next trading day</h2>
      <button onClick={run} disabled={loading}>{loading ? "Predicting ..." : `Predict ${symbol}`}</button>
      {error && <p className="error">{error}</p>}
      {result && (
        <p className="prediction">
          ${result.close.toFixed(2)} on {result.as_of} → <strong>${result.close_next.toFixed(2)}</strong>{" "}
          <span className={result.return_pct >= 0 ? "good" : "bad"}>({result.return_pct > 0 ? "+" : ""}{result.return_pct} %)</span>
        </p>
      )}
      <p className="note">RandomForest from the notebook. On test data it was not better than "tomorrow = today".</p>
    </section>
  );
}
