let ws = null;

export function initWebSocket() {
  const url = import.meta.env.VITE_WS_URL;

  if (!url) {
    console.error("❌ VITE_WS_URL is not defined");
    return null;
  }

  ws = new WebSocket(url);

  ws.onopen = () => console.log("✅ WS Connected");
  ws.onmessage = (e) => {
    try {
      console.log("📩 WS Message:", JSON.parse(e.data));
    } catch {
      console.log("📩 WS Message:", e.data);
    }
  };
  ws.onerror = (e) => console.error("❌ WS Error:", e);
  ws.onclose = () => console.log("⚠️ WS Closed");

  return ws;
}

export function getWebSocket() {
  return ws;
}
