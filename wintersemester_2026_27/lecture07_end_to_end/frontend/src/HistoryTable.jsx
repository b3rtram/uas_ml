// Saved predictions from SQLite. Reloads when the symbol changes or a new prediction was saved.
import { useEffect, useState } from "react";
import { getPredictions } from "./api.js";

export default function HistoryTable({ symbol, reload }) {
  const [rows, setRows] = useState([]);

  useEffect(() => {
    getPredictions(symbol).then(setRows).catch(() => setRows([]));
  }, [symbol, reload]);

  return (
    <section>
      <h2>Saved predictions ({symbol})</h2>
      {rows.length === 0 ? <p className="note">None yet.</p> : (
        <table>
          <thead><tr><th>as of</th><th>close</th><th>predicted</th><th>%</th><th>saved (UTC)</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.as_of}>
                <td>{r.as_of}</td><td>{r.close.toFixed(2)}</td><td>{r.close_next.toFixed(2)}</td>
                <td>{r.return_pct}</td><td>{r.created_at}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
