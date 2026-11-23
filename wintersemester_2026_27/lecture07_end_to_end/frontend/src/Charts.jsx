// Three charts with the recharts library. syncId="stock": hovering one chart moves the cursor in all three.
import {
  Area, Bar, CartesianGrid, Cell, ComposedChart, Legend, Line, LineChart,
  ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

const axis = { tick: { fontSize: 11 }, stroke: "#999" };

export function PriceChart({ rows }) {
  return (
    <section>
      <h2>Price, moving averages, Bollinger band</h2>
      <ResponsiveContainer width="100%" height={280}>
        <ComposedChart data={rows} syncId="stock">
          <CartesianGrid stroke="#eee" />
          <XAxis dataKey="date" minTickGap={40} {...axis} />
          <YAxis domain={["auto", "auto"]} width={50} {...axis} />
          <Tooltip />
          <Legend />
          {/* an Area with two values per day [low, up] is drawn as a band */}
          <Area dataKey={(r) => [r.bb_low, r.bb_up]} name="Bollinger band" fill="#1d5fd6" fillOpacity={0.12} stroke="none" />
          <Line dataKey="close" stroke="#16181d" dot={false} strokeWidth={2} />
          <Line dataKey="sma20" name="SMA20" stroke="#ff7a45" dot={false} />
          <Line dataKey="sma50" name="SMA50" stroke="#2f855a" dot={false} />
        </ComposedChart>
      </ResponsiveContainer>
    </section>
  );
}

export function RsiChart({ rows }) {
  return (
    <section>
      <h2>RSI 14 (above 70 overbought, below 30 oversold)</h2>
      <ResponsiveContainer width="100%" height={130}>
        <LineChart data={rows} syncId="stock">
          <CartesianGrid stroke="#eee" />
          <XAxis dataKey="date" hide />
          <YAxis domain={[0, 100]} ticks={[30, 70]} width={50} {...axis} />
          <Tooltip />
          <ReferenceLine y={70} stroke="#c2410c" strokeDasharray="4 4" />
          <ReferenceLine y={30} stroke="#2f855a" strokeDasharray="4 4" />
          <Line dataKey="rsi14" name="RSI14" stroke="#1d5fd6" dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </section>
  );
}

export function MacdChart({ rows }) {
  return (
    <section>
      <h2>MACD (histogram above 0 = momentum rising)</h2>
      <ResponsiveContainer width="100%" height={150}>
        <ComposedChart data={rows} syncId="stock">
          <CartesianGrid stroke="#eee" />
          <XAxis dataKey="date" hide />
          <YAxis width={50} {...axis} />
          <Tooltip />
          <Bar dataKey="macd_hist" name="histogram">
            {rows.map((r) => <Cell key={r.date} fill={r.macd_hist > 0 ? "#2f855a" : "#c2410c"} />)}
          </Bar>
          <Line dataKey="macd" name="MACD" stroke="#1d5fd6" dot={false} />
          <Line dataKey="macd_signal" name="signal" stroke="#ff7a45" dot={false} />
        </ComposedChart>
      </ResponsiveContainer>
    </section>
  );
}
