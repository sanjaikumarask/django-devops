export default function OrderSummary({ kpis }) {
  const items = [
    { label: "Action Pending", value: kpis?.seller_action_pending ?? kpis?.pending_orders ?? 0 },
    { label: "Ready to Ship", value: kpis?.ready_to_ship ?? 0 },
    { label: "In Transit", value: kpis?.in_transit_orders ?? kpis?.shipped_orders ?? 0 },
    { label: "Delivered Orders", value: kpis?.delivered_orders ?? 0 },
  ];

  return (
    <div className="grid grid-cols-2 gap-4">
      {items.map((item) => (
        <div
          key={item.label}
          className="rounded-lg border border-gray-100 p-4"
        >
          <p className="text-xs text-gray-500">{item.label}</p>
          <p className="mt-1 text-xl font-semibold text-gray-900">
            {item.value}
          </p>
        </div>
      ))}
    </div>
  );
}
