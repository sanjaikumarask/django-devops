import { Stack } from "expo-router";

export default function Layout() {
  return (
    <Stack screenOptions={{ headerShown: false }}>
      {/* Tabs root */}
      <Stack.Screen name="(tabs)" options={{ headerShown: false }} />

      {/* Main flows */}
      <Stack.Screen name="product/[id]" />
      <Stack.Screen name="checkout" />
      <Stack.Screen name="add-review" />

      {/* Support module */}
      <Stack.Screen name="support/index" />
      <Stack.Screen name="support/create" />
      <Stack.Screen name="support/[id]" />

      {/* Auth */}
      <Stack.Screen name="login" />
    </Stack>
  );
}
