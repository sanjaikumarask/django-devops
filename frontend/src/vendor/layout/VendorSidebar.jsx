import { NavLink } from "react-router-dom";
import {
  LayoutGrid,
  Box,
  ShoppingBag,
  Wallet,
} from "lucide-react";

const navItems = [
  { label: "Overview", path: "/vendor/dashboard", icon: LayoutGrid },
  { label: "Products", path: "/vendor/products", icon: Box },
  { label: "Orders", path: "/vendor/orders", icon: ShoppingBag },
  { label: "Earnings", path: "/vendor/earnings", icon: Wallet },
];

export default function VendorSidebar() {
  return (
    <aside className="w-64 shrink-0 bg-white border-r border-gray-100 px-5 py-6 flex flex-col">
      {/* LOGO */}
      <h1 className="text-lg font-bold text-gray-900 mb-8">
        Novanest
      </h1>

      {/* NAV */}
      <nav className="flex-1 space-y-1">
        {navItems.map(({ label, path, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition
               ${
                 isActive
                   ? "bg-purple-50 text-purple-700"
                   : "text-gray-700 hover:bg-gray-50"
               }`
            }
          >
            <Icon
              size={18}
              className="shrink-0 opacity-80"
            />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
