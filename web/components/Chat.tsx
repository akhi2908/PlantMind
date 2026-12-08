"use client";
// Chat with the plant agent. History is kept in the browser per session and sent with each question; the agent
// sees the plant as of this session's clock.
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { useSession } from "@/lib/session";
import { fmtTime } from "@/lib/format";

type Msg = { role: "user" | "assistant"; content: string; time?: string; tools?: number; error?: boolean };

const ChatContext = createContext<{ open: boolean; setOpen: (b: boolean) => void; ask: (q: string) => void } | null>(null);

export function useChat() {
  const c = useContext(ChatContext);
  if (!c) throw new Error("ChatProvider missing");
  return c;
}

export function ChatProvider({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const [draft, setDraft] = useState<string | null>(null);
  const ask = useCallback((q: string) => {
    setDraft(q);
    setOpen(true);
  }, []);
  return (
    <ChatContext.Provider value={{ open, setOpen, ask }}>
      {children}
      {open && <ChatPanel draft={draft} clearDraft={() => setDraft(null)} onClose={() => setOpen(false)} />}
    </ChatContext.Provider>
  );
}

function ChatPanel({ draft, clearDraft, onClose }: { draft: string | null; clearDraft: () => void; onClose: () => void }) {
  const { sid, api, clock } = useSession();
  const key = `plantmind.chat.${sid}`;
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (sid) setMsgs(JSON.parse(localStorage.getItem(key) ?? "[]"));
  }, [sid, key]);
  useEffect(() => {
    if (sid) localStorage.setItem(key, JSON.stringify(msgs));
    end.current?.scrollIntoView({ behavior: "smooth" });
  }, [msgs, sid, key]);
  useEffect(() => {
    if (draft) {
      setInput(draft);
      clearDraft();
    }
  }, [draft, clearDraft]);

  const send = async () => {
    const q = input.trim();
    if (!q || busy) return;
    const history = msgs.filter((m) => !m.error).map((m) => ({ role: m.role, content: m.content }));
    setMsgs((m) => [...m, { role: "user", content: q, time: clock?.now }]);
    setInput("");
    setBusy(true);
    try {
      const r = await api<{ answer: string; tool_calls: unknown[] }>("/chat", {
        method: "POST",
        body: JSON.stringify({ question: q, history }),
      });
      setMsgs((m) => [...m, { role: "assistant", content: r.answer, tools: r.tool_calls?.length ?? 0 }]);
    } catch (e) {
      setMsgs((m) => [...m, { role: "assistant", content: e instanceof Error ? e.message : String(e), error: true }]);
    } finally {
      setBusy(false);
    }
  };

  return (
    <aside className="chat">
      <header>
        <strong>Ask the plant agent</strong>
        <span className="muted small">sees the plant as of your clock</span>
        <span className="grow" />
        <button className="ghost" onClick={() => setMsgs([])} title="Clear this conversation">Clear</button>
        <button className="ghost" onClick={onClose} title="Close">✕</button>
      </header>
      <div className="chat-log">
        {msgs.length === 0 && (
          <div className="muted pad">
            Ask what is wrong with a piece of equipment, why an alert fired, or what a case means. The agent cites the
            trends and records it used.
          </div>
        )}
        {msgs.map((m, i) => (
          <div key={i} className={`msg msg-${m.role}${m.error ? " msg-error" : ""}`}>
            {m.role === "user" && m.time && <div className="muted small">at {fmtTime(m.time)}</div>}
            <div className="msg-body">{m.content}</div>
            {m.tools ? <div className="muted small">{m.tools} tool calls</div> : null}
          </div>
        ))}
        {busy && <div className="msg msg-assistant muted">Investigating…</div>}
        <div ref={end} />
      </div>
      <form
        className="chat-input"
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              send();
            }
          }}
          placeholder="Ask a question…"
          rows={3}
        />
        <button className="primary" disabled={busy || !input.trim()}>Send</button>
      </form>
    </aside>
  );
}
