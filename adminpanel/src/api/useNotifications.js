// src/api/useNotifications.js
import { useEffect, useRef } from "react";

export function useNotifications(onMessage) {
  const socketRef = useRef(null);
  const handlerRef = useRef(onMessage);
  const reconnectTimerRef = useRef(null);

  useEffect(() => {
    handlerRef.current = onMessage;
  }, [onMessage]);

  useEffect(() => {
    let closed = false;

    function connect() {
      if (closed) return;

      const protocol = window.location.protocol === "https:" ? "wss" : "ws";
      const host = window.location.host;
      const WS_URL = `${protocol}://${host}/ws/admin/`;

      const ws = new WebSocket(WS_URL);
      socketRef.current = ws;

      ws.onopen = () => console.log("WS connected:", WS_URL);

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (handlerRef.current) handlerRef.current(data);
        } catch (err) {
          console.error("WS JSON parse error", err);
        }
      };

      ws.onerror = (err) => {
        console.error("WS ERROR:", err);
        ws.close();
      };

      ws.onclose = () => {
        if (!closed) {
          console.warn("WS closed, reconnecting in 3s...");
          reconnectTimerRef.current = setTimeout(connect, 3000);
        }
      };
    }

    connect();

    return () => {
      closed = true;
      if (reconnectTimerRef.current) {
        clearTimeout(reconnectTimerRef.current);
      }
      if (socketRef.current) socketRef.current.close();
    };
  }, []);
}
