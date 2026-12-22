export default function StatCard({
  label,
  value,
  delta,
  trend, // "up" | "down"
}) {
  const isUp = trend === "up";

  return (
    <div className="bg-white rounded-xl p-5 shadow-sm border border-gray-100">
      {/* LABEL */}
      <p className="text-sm text-gray-500 mb-1">{label}</p>

      {/* VALUE */}
      <div className="flex items-end justify-between">
        <p className="text-2xl font-semibold text-gray-900">
          {value}
        </p>

        {/* TREND */}
        {delta && (
          <span
            className={`text-xs font-medium px-2 py-1 rounded-full ${
              isUp
                ? "bg-green-50 text-green-600"
                : "bg-red-50 text-red-600"
            }`}
          >
            {isUp ? "↑" : "↓"} {delta}
          </span>
        )}
      </div>
    </div>
  );
}
