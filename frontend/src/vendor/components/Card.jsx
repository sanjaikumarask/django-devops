export default function Card({ title, action, children }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm">
      {(title || action) && (
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100">
          {title ? (
            <h3 className="text-sm font-semibold text-gray-900">
              {title}
            </h3>
          ) : (
            <span />
          )}
          {action && <div>{action}</div>}
        </div>
      )}

      <div className="p-6">{children}</div>
    </div>
  );
}
