import ProductCard from "./ProductCard";

export default function ChatMessage({ msg, onFollowUp }) {
  const isUser = msg.role === "user";

  return (
    <div className={`message ${isUser ? "user" : "assistant"}`}>
      {/* Avatar */}
      <div className="avatar">
        {isUser ? "👤" : "🛒"}
      </div>

      <div className="msg-body">
        {/* Bubble */}
        <div className="bubble">
          <p>{msg.content}</p>

          {/* Query rewrite badge */}
          {msg.queryRewrite && msg.queryRewrite !== msg.content && (
            <div className="rewrite-badge">
              🔍 Searched for: <em>"{msg.queryRewrite}"</em>
            </div>
          )}
        </div>

        {/* Products grid */}
        {msg.products?.length > 0 && (
          <div className="products-grid">
            {msg.products.map((item, i) => (
              <ProductCard key={i} item={item} />
            ))}
          </div>
        )}

        {/* Follow-up questions */}
        {msg.followUps?.length > 0 && (
          <div className="follow-ups">
            <span className="follow-ups-label">Suggested:</span>
            <div className="chips">
              {msg.followUps.map((q, i) => (
                <button
                  key={i}
                  className="chip"
                  onClick={() => onFollowUp(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}