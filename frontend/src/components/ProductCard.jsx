export default function ProductCard({ item, onSearch }) {
  const { product, score, explanation } = item;
  const stars = Math.round(product.rating || 0);

  return (
    <div className="product-card">
      {/* Header */}
      <div className="pc-header">
        <span className="pc-category">{product.category}</span>
        <span className="pc-score">
          {Math.round(score * 100)}% match
        </span>
      </div>

      {/* Title & Price */}
      <div className="pc-title-row">
        <h4 className="pc-title">{product.title}</h4>
        <span className="pc-price">
          {product.price > 0 ? `$${product.price.toFixed(2)}` : "N/A"}
        </span>
      </div>

      {/* Rating */}
      {product.rating > 0 && (
        <div className="pc-rating">
          <span className="pc-stars">
            {"★".repeat(stars)}{"☆".repeat(5 - stars)}
          </span>
          <span className="pc-reviews">
            {product.review_count?.toLocaleString()} reviews
          </span>
        </div>
      )}

      {/* AI Explanation */}
      {explanation && (
        <p className="pc-explanation">💡 {explanation}</p>
      )}

      {/* Relevance bar */}
      <div className="pc-bar">
        <div
          className="pc-bar-fill"
          style={{ width: `${Math.min(score * 100, 100)}%` }}
        />
      </div>
    </div>
  );
}