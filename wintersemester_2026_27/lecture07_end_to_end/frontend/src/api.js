// The ONLY file that talks to the backend. Every component calls these functions instead of fetch().
// One function per REST endpoint of backend/app.py.
async function request(method, path, body) {
  const response = await fetch(path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const json = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(json.detail ?? `HTTP ${response.status}`);   // FastAPI puts errors in "detail"
  return json;
}

const s = (symbol) => encodeURIComponent(symbol);

export const getPrices = (symbol, days) => request("GET", `/api/prices/${s(symbol)}?days=${days}`);
export const predict = (symbol) => request("POST", `/api/predict/${s(symbol)}`);
export const getPredictions = (symbol) => request("GET", `/api/predictions/${s(symbol)}`);
export const chat = (messages) => request("POST", "/api/chat", { messages });
