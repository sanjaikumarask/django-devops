import AsyncStorage from "@react-native-async-storage/async-storage";

const GUEST_KEY = "guest_id";

/**
 * Always returns a stable guest_id string.
 * Works on Android, iOS, and Web.
 */
export async function getGuestId(): Promise<string> {
  let guestId = await AsyncStorage.getItem(GUEST_KEY);

  if (!guestId) {
    guestId = "guest_" + Math.random().toString(36).slice(2, 10);
    await AsyncStorage.setItem(GUEST_KEY, guestId);
  }

  return guestId;
}
