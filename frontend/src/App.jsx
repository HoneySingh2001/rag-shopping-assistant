import { useState, useRef, useEffect } from "react";
import { v4 as uuidv4 } from "uuid";
import axios from "axios";
import ChatMessage from "./components/ChatMessage";
import TypingIndicator from "./components/TypingIndicator";
import "./styles.css";

const SESSION_ID = uuidv4();
const API_URL = "http://localhost:8000/api/chat/";

const SUGGESTIONS = [
  "Noise canceling headphones under $300",
  "Best laptop for programming students",
  "Gaming setup under $1000",
  "Smartwatch for fitness tracking",
];

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "👋 Hi! I'm your AI shopping assistant powered by RAG. Tell me what you're looking for and I'll find the best products with explanations!",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState(null);
  const bottomRef = useRef(null);

  // Fetch product stats on load
  useEffect(() => {
    axios.get("http://localhost:8000/api/products/stats")
      .then(res => setStats(res.data))
      .catch(() => {});
  }, []);

  // Auto scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async (text) => {
    const userText = (text || input).trim();
    if (!userText || loading) return;

    setInput("");
    setMessages(prev => [...prev, { role: "user", content: userText }]);
    setLoading(true);

    try {
      const { data } = await axios.post(API_URL, {
        session_id: SESSION_ID,
        message: userText,
      });

      setMessages(prev => [...prev, {
        role: "assistant",
        content: data.answer,
        products: data.products || [],
        followUps: data.follow_up_questions || [],
        queryRewrite: data.query_rewrite,
      }]);
    } catch (err) {
      setMessages(prev => [...prev, {
        role: "assistant",
        content: "⚠️ Something went wrong. Make sure the backend is running at localhost:8000.",
      }]);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = async () => {
    await axios.delete(`http://localhost:8000/api/chat/${SESSION_ID}`);
    setMessages([{
      role: "assistant",
      content: "Chat cleared! What are you looking for?",
    }]);
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-left">
          <span className="logo">🛒</span>
          <div>
            <h1 className="header-title">Shopping Assistant</h1>
            <p className="header-sub">Powered by RAG · Mistral · FAISS</p>
          </div>
        </div>
        <div className="header-right">
          {stats && (
            <span className="stats-badge">
              {stats.total_products?.toLocaleString()} products indexed
            </span>
          )}
          <button className="clear-btn" onClick={clearChat}>
            Clear chat
          </button>
        </div>
      </header>

      {/* Suggestions bar */}
      {messages.length === 1 && (
        <div className="suggestions">
          <span className="suggestions-label">Try:</span>
          {SUGGESTIONS.map((s, i) => (
            <button
              key={i}
              className="suggestion-chip"
              onClick={() => sendMessage(s)}
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Chat window */}
      <main className="chat-window">
        {messages.map((msg, i) => (
          <ChatMessage
            key={i}
            msg={msg}
            onFollowUp={sendMessage}
          />
        ))}
        {loading && <TypingIndicator />}
        <div ref={bottomRef} />
      </main>

      {/* Input bar */}
      <footer className="input-bar">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && sendMessage()}
          placeholder="Ask me anything... e.g. wireless headphones under $200"
          disabled={loading}
          autoFocus
        />
        <button
          onClick={() => sendMessage()}
          disabled={loading || !input.trim()}
          className="send-btn"
        >
          {loading ? "..." : "Send"}
        </button>
      </footer>
    </div>
  );
}