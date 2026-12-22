import { useEffect, useRef, useState } from "react";

export default function useWebSocket(orderId) {
  const [connected, setConnected] = useState(false);
  const [messages, setMessages] = useState([]);
  const wsRef = useRef(null);
  const reconnectTimer = useRef(null);

  useEffect(() => {
    if (!orderId) return;

    // ✅ NEVER hardcode ports in production
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const host = window.location.host; // includes port automatically
    const url = `${protocol}://${host}/ws/orders/${orderId}/`;

    function connect() {
      console.log("🔌 Connecting WS:", url);

      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        setConnected(true);
        console.log("✅ WS connected");
      };

      ws.onmessage = (ev) => {
        try {
          const data = JSON.parse(ev.data);
          setMessages((prev) => [...prev, data]);
        } catch (e) {
          console.error("❌ Invalid WS message", e);
        }
      };

      ws.onerror = (e) => {
        console.error("❌ WS error", e);
      };

      ws.onclose = () => {
        console.warn("⚠️ WS closed. Reconnecting...");
        setConnected(false);

        // ✅ Auto-reconnect after 2s
        reconnectTimer.current = setTimeout(connect, 2000);
      };
    }

    connect();

    return () => {
      clearTimeout(reconnectTimer.current);

      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [orderId]);

  function send(payload) {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(payload));
    } else {
      console.warn("⚠️ WS not open, message dropped");
    }
  }

  return { connected, messages, send };
}
