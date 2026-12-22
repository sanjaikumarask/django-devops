import { Link } from "react-router-dom";
import dayjs from "dayjs";

export default function RecentOrders({ orders }) {
  if (!Array.isArray(orders) || orders.length === 0) {
    return (
      <div className="py-8 text-center text-sm text-gray-500">
        No recent orders yet
      </div>
    );
  }

  return (
    <div className="divide-y">
      {orders.map((o) => {
        const dispatchBy = o.dispatch_by ? dayjs(o.dispatch_by) : null;
        const hoursLeft = dispatchBy
          ? dispatchBy.diff(dayjs(), "hour")
          : null;

        let badgeStyle = "bg-green-50 text-green-700";
        let badgeText = "On track";

        if (o.sla_breached) {
          badgeStyle = "bg-red-50 text-red-700";
          badgeText = "SLA breached";
        } else if (hoursLeft !== null && hoursLeft <= 6) {
          badgeStyle = "bg-yellow-50 text-yellow-700";
          badgeText = `Dispatch in ${hoursLeft}h`;
        }

        return (
          <div
            key={o.order_id}
            className="p-4 flex items-center justify-between hover:bg-gray-50 transition"
          >
            {/* LEFT */}
            <div>
              <p className="font-medium text-gray-900">
                Order #{o.order_id}
              </p>
              <p className="text-xs text-gray-500">{o.customer}</p>

              <span
                className={`inline-block mt-2 text-xs px-2 py-1 rounded-full ${badgeStyle}`}
              >
                {badgeText}
              </span>
            </div>

            {/* RIGHT */}
            <div className="text-right">
              <p className="font-semibold text-gray-900">
                ₹{o.earning}
              </p>
              <p className="text-xs text-gray-500 mt-1">
                Status: {o.status}
              </p>

              <Link
                to="/vendor/orders"
                className="inline-block mt-2 text-sm px-3 py-1 rounded bg-purple-600 text-white hover:bg-purple-700"
              >
                View
              </Link>
            </div>
          </div>
        );
      })}
    </div>
  );
}
