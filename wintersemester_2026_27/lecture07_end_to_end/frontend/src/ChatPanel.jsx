// Chat with the Ollama agent in the backend. It shows which tools the agent called for each answer.
import { useState } from "react";
import { chat } from "./api.js";

export default function ChatPanel() {
  const [messages, setMessages] = useState([]);  // [{role, content, tool_calls?}]
  const [text, setText] = useState("");
  const [waiting, setWaiting] = useState(false);

  async function send(event) {
    event.preventDefault();
    if (!text.trim()) return;
    const next = [...messages, { role: "user", content: text }];      // a new array: never change state in place
    setMessages(next);
    setText("");
    setWaiting(true);
    try {
      const answer = await chat(next.map(({ role, content }) => ({ role, content })));
      setMessages([...next, { role: "assistant", content: answer.reply, tool_calls: answer.tool_calls }]);
    } catch (e) {
      setMessages([...next, { role: "assistant", content: `Error: ${e.message}` }]);
    } finally {
      setWaiting(false);
    }
  }

  return (
    <section>
      <h2>Ask the agent (Ollama, local)</h2>
      <div className="chat">
        {messages.length === 0 && <p className="note">Try: "How does NVDA look technically, and what does the model predict?"</p>}
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            {m.tool_calls?.map((c, j) => (
              <span key={j} className="tool" title={c.result}>🔧 {c.tool}({Object.values(c.args).join(", ")})</span>
            ))}
            <div>{m.content}</div>
          </div>
        ))}
        {waiting && <p className="note">Thinking ... (a local LLM takes 10-30 s)</p>}
      </div>
      <form className="bar" onSubmit={send}>
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Your question" disabled={waiting} />
        <button type="submit" disabled={waiting}>Send</button>
      </form>
    </section>
  );
}
