import React, {
  createContext,
  useContext,
  useReducer,
  useEffect,
  useCallback,
  useRef,
  useState,
} from "react";

import {
  getCart,
  addToCart,
  updateCartItem,
  removeFromCart,
  clearCart,
} from "../services/api";

const CartContext = createContext(null);

const reducer = (state, action) => {
  switch (action.type) {
    case "SET":
      return {
        items: action.items,
        total: action.total,
      };
    case "RESET":
      return { items: [], total: 0 };
    default:
      return state;
  }
};

export const CartProvider = ({ children }) => {
  const [state, dispatch] = useReducer(reducer, {
    items: [],
    total: 0,
  });

  const [loaded, setLoaded] = useState(false);
  const guestIdRef = useRef(null);

  if (!guestIdRef.current) {
    let gid = localStorage.getItem("guest_id");
    if (!gid) {
      const uuid =
        typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
          ? crypto.randomUUID()
          : `${Date.now()}_${Math.random().toString(36).slice(2, 12)}`;
      gid = `guest_${uuid}`;
      localStorage.setItem("guest_id", gid);
    }
    guestIdRef.current = gid;
  }

  const loadCart = useCallback(async () => {
    try {
      const data = await getCart({
        guest_id: guestIdRef.current,
      });

      const raw = Array.isArray(data?.items) ? data.items : [];

      const items = raw
        .map((item) => {
          const id = Number(item.product?.id ?? item.product_id);
          if (!Number.isFinite(id)) return null;

          const quantity = Math.max(
            1,
            Number(item.qty ?? item.quantity ?? 1)
          );

          const price = Math.max(
            0,
            Number(item.product?.price ?? item.price ?? 0)
          );

          return {
            id,
            name: item.product?.name ?? item.name ?? "Item",
            price,
            quantity,
            image:
              item.product?.image_url ??
              item.image_url ??
              null,
            subtotal: price * quantity,
          };
        })
        .filter(Boolean);

      const total = items.reduce(
        (sum, i) => sum + i.subtotal,
        0
      );

      dispatch({ type: "SET", items, total });
    } catch (err) {
      console.error("[Cart] load failed:", err);
      dispatch({ type: "RESET" });
    } finally {
      setLoaded(true);
    }
  }, []);

  useEffect(() => {
    loadCart();
  }, [loadCart]);

  const addItem = async (productId, qty = 1) => {
    await addToCart({
      guest_id: guestIdRef.current,
      product_id: productId,
      qty: Math.max(1, qty),
    });
    await loadCart();
  };

  const updateItem = async (productId, qty) => {
    if (qty <= 0) {
      await removeFromCart({
        guest_id: guestIdRef.current,
        product_id: productId,
      });
    } else {
      await updateCartItem({
        guest_id: guestIdRef.current,
        product_id: productId,
        qty,
      });
    }
    await loadCart();
  };

  const removeItem = async (productId) => {
    await removeFromCart({
      guest_id: guestIdRef.current,
      product_id: productId,
    });
    await loadCart();
  };

  const wipeCart = async () => {
    await clearCart({ guest_id: guestIdRef.current });
    dispatch({ type: "RESET" });
  };

  return (
    <CartContext.Provider
      value={{
        cartItems: state.items,
        cartTotal: state.total,
        cartCount: state.items.reduce(
          (s, i) => s + i.quantity,
          0
        ),
        cartLoaded: loaded,
        guestId: guestIdRef.current,
        addToCart: addItem,
        updateItem,
        removeItem,
        clearCart: wipeCart,
        reloadCart: loadCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
};

export const useCart = () => {
  const ctx = useContext(CartContext);
  if (!ctx) {
    throw new Error("useCart must be used inside CartProvider");
  }
  return ctx;
};
