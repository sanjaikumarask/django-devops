// src/utils/guest.js
function generateId() {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `${Date.now()}_${Math.random().toString(36).slice(2, 12)}`;
}

export function getGuestId() {
  let guestId = localStorage.getItem("guest_id");

  // If it exists but is malformed, DO NOT overwrite silently
  if (guestId && !guestId.startsWith("guest_")) {
    console.warn("Invalid guest_id in storage, clearing:", guestId);
    localStorage.removeItem("guest_id");
    guestId = null;
  }

  if (!guestId) {
    guestId = "guest_" + generateId();
    localStorage.setItem("guest_id", guestId);
    console.log("Generated new guest_id:", guestId);
  }

  return guestId;
}
