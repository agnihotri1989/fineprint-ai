"use client"; // NEW

import { useRef, useState } from "react"; // NEW

const API = "http://localhost:8000"; // NEW
type Citation = { page_number: number; section: string; snippet: string }; // NEW
type Message = { role: "user" | "assistant"; content: string; model?: string; citations?: Citation[] }; // NEW

export default function Home() { // NEW
  const [docName, setDocName] = useState<string>(""); // NEW
  const [messages, setMessages] = useState<Message[]>([]); // NEW
  const [input, setInput] = useState(""); // NEW
  const [streaming, setStreaming] = useState(false); // NEW
  const [error, setError] = useState(""); // NEW
  const abortRef = useRef<AbortController | null>(null); // NEW

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) { // NEW
    const file = e.target.files?.[0]; // NEW
    if (!file) return;
    setError(""); // NEW
    const fd = new FormData(); // NEW
    fd.append("file", file); // NEW
    const res = await fetch(`${API}/upload`, { method: "POST", body: fd }); // NEW
    const data = await res.json(); // NEW
    if (!res.ok) return setError(data.detail || "Upload failed"); // NEW
    setDocName(data.doc_name); // NEW
  }

  async function handleSend(e: React.FormEvent) { // NEW
    e.preventDefault();
    if (!input.trim() || streaming) return;
    const query = input.trim();
    const history = messages.map(({ role, content }) => ({ role, content }));
    setMessages((m) => [...m, { role: "user", content: query }, { role: "assistant", content: "" }]);
    setInput(""); setError(""); setStreaming(true);
    const ctrl = new AbortController(); abortRef.current = ctrl; // NEW
    try {
      const res = await fetch(`${API}/chat/stream`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query, doc_name: docName || null, history }), signal: ctrl.signal }); // NEW
      const reader = res.body!.getReader(); const dec = new TextDecoder(); let buf = ""; // NEW
      while (true) {
        const { value, done } = await reader.read(); if (done) break;
        buf += dec.decode(value, { stream: true });
        const lines = buf.split("\n\n"); buf = lines.pop() || ""; // NEW
        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const ev = JSON.parse(line.slice(6)); // NEW
          if (ev.type === "meta") setMessages((m) => m.map((msg, i) => i === m.length - 1 ? { ...msg, model: ev.model, citations: ev.citations } : msg));
          if (ev.type === "token") setMessages((m) => m.map((msg, i) => i === m.length - 1 ? { ...msg, content: msg.content + ev.text } : msg));
          if (ev.type === "error") setError(ev.message);
        }
      }
    } catch (err: unknown) { if ((err as Error).name !== "AbortError") setError("Stream connection failed."); }
    finally { setStreaming(false); abortRef.current = null; }
  }

  return ( // NEW
    <main className="max-w-3xl mx-auto p-6 space-y-4">
      <h1 className="text-2xl font-bold">FinePrint AI</h1>
      <p className="text-sm text-gray-500">Upload a policy PDF and ask citation-grounded questions.</p>
      <div className="flex items-center gap-3 p-3 border rounded-lg"> {/* NEW */}
        <input type="file" accept=".pdf" onChange={handleUpload} className="text-sm" /> {/* NEW */}
        {docName && <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">Indexed: {docName}</span>} {/* NEW */}
      </div>
      {error && <p className="text-sm text-red-600 bg-red-50 p-2 rounded">{error}</p>} {/* NEW */}

      <div className="space-y-3 min-h-[320px] border rounded-lg p-4"> {/* NEW */}
        {messages.map((m, i) => (
          <div key={i} className={`p-3 rounded-lg ${m.role === "user" ? "bg-blue-50 ml-10" : "bg-gray-50 mr-10"}`}>
            {m.model && <span className="text-[11px] font-mono bg-purple-100 text-purple-800 px-2 py-0.5 rounded">{m.model}</span>}
            <p className="mt-1 whitespace-pre-wrap text-sm">{m.content || (streaming ? "..." : "")}</p>
            {m.citations && m.citations.length > 0 && (
              <div className="mt-2 space-y-1">
                {m.citations.map((c, j) => (
                  <details key={j} className="text-xs bg-white border rounded p-2">
                    <summary className="cursor-pointer font-medium">Page {c.page_number} · {c.section}</summary>
                    <p className="mt-1 text-gray-600">{c.snippet}</p>
                  </details>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      <form onSubmit={handleSend} className="flex gap-2"> {/* NEW */}
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about your policy..." className="flex-1 border rounded-lg px-3 py-2 text-sm" />
        {streaming ? (
          <button type="button" onClick={() => abortRef.current?.abort()} className="bg-red-600 text-white px-4 py-2 rounded-lg text-sm">Stop</button>
        ) : (
          <button type="submit" className="bg-black text-white px-4 py-2 rounded-lg text-sm">Send</button>
        )}
      </form>
    </main>
  );
}