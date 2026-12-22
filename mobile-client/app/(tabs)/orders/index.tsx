import {
  View,
  Text,
  FlatList,
  Pressable,
  ActivityIndicator,
  StyleSheet,
  Alert,
} from "react-native";
import { useEffect, useState } from "react";
import { useRouter } from "expo-router";
import { getOrders } from "../../../src/api/orders";

export default function OrdersIndex() {
  const [orders, setOrders] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  const load = async () => {
    try {
      setLoading(true);
      const data = await getOrders();
      setOrders(data || []);
    } catch (e: any) {
      console.log("ORDERS ERROR →", e?.response?.data || e.message);
      Alert.alert("Error", "Failed to load orders");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#2874F0" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>My Orders</Text>

      <FlatList
        data={orders}
        keyExtractor={(item) => String(item.id)}
        ListEmptyComponent={
          <Text style={styles.empty}>No orders yet</Text>
        }
        renderItem={({ item }) => (
          <Pressable
            style={styles.card}
            onPress={() => router.push(`/orders/${item.id}`)}
          >
            <View style={{ flex: 1 }}>
              <Text style={styles.orderId}>
                Order #{item.id}
              </Text>
              <Text style={styles.meta}>
                {item.created_at?.slice(0, 10)} •{" "}
                {item.order_status}
              </Text>
            </View>
            <Text style={styles.total}>
              ₹{item.total_amount}
            </Text>
          </Pressable>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#f1f3f6",
    padding: 16,
  },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  title: {
    fontSize: 20,
    fontWeight: "700",
    marginBottom: 12,
  },
  empty: {
    textAlign: "center",
    marginTop: 40,
    color: "#666",
  },
  card: {
    backgroundColor: "#fff",
    padding: 14,
    borderRadius: 6,
    marginBottom: 10,
    flexDirection: "row",
    alignItems: "center",
    elevation: 2,
  },
  orderId: {
    fontSize: 15,
    fontWeight: "700",
    marginBottom: 4,
  },
  meta: {
    fontSize: 12,
    color: "#666",
  },
  total: {
    fontSize: 15,
    fontWeight: "700",
    color: "#212121",
  },
});
