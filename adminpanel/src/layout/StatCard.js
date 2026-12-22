import React from "react";

const StatCard = ({ label, value, delta, accent = "blue" }) => {
  return (
    <div className={`stat-card stat-${accent}`}>
      <div className="stat-card-label">{label}</div>

      <div className="stat-card-value">{value}</div>

      {delta !== undefined && delta !== null && (
        <div
          className={`stat-card-delta ${delta >= 0 ? "positive" : "negative"}`}
        >
          {delta >= 0 ? "▲" : "▼"} {Math.abs(delta)}%
        </div>
      )}
    </div>
  );
};

export default StatCard;
