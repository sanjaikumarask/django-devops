import { View, Text, Pressable } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";

export default function OrderSuccess() {
  const params = useLocalSearchParams<{
    orderId?: string;
    total?: string;
  }>();

  const orderId = params.orderId;
  const total = params.total;
  const router = useRouter();

  if (!orderId || !/^\d+$/.test(orderId)) {
    return (
      <View style={{ padding: 20 }}>
        <Text>Invalid order. Missing or bad order ID.</Text>
        <Pressable
          onPress={() => router.replace("/orders")}
          style={{
            marginTop: 16,
            backgroundColor: "#000",
            padding: 12,
            borderRadius: 6,
          }}
        >
          <Text style={{ color: "#fff", textAlign: "center" }}>
            Go to Orders
          </Text>
        </Pressable>
      </View>
    );
  }

  return (
    <View style={{ padding: 20 }}>
      <Text
        style={{
          fontSize: 22,
          fontWeight: "bold",
          marginBottom: 12,
        }}
      >
        Order Placed Successfully 🎉
      </Text>

      <Text>Order ID: {orderId}</Text>
      <Text>Total Paid: ₹{total}</Text>

      <Pressable
        onPress={() => router.replace(`/orders/${orderId}`)}
        style={{
          marginTop: 24,
          backgroundColor: "#000",
          padding: 14,
          borderRadius: 6,
        }}
      >
        <Text style={{ color: "#fff", textAlign: "center" }}>
          View Order
        </Text>
      </Pressable>
    </View>
  );
}
