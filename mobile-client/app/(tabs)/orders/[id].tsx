import {
  View,
  Text,
  ActivityIndicator,
  Pressable,
  ScrollView,
  Alert,
  RefreshControl,
  Linking,
} from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState, useCallback } from "react";
import api from "../../../src/api/client";
import { getGuestId } from "../../../src/utils/guest";

// 🧪 Mock events until KYC + real tracking works
const MOCK_EVENTS = [
  { event_code: "ORDER_PLACED", event_message: "Order placed", event_time: "2025-12-22T10:00:00Z" },
  { event_code: "PACKED", event_message: "Order packed", event_time: "2025-12-22T14:00:00Z" },
  { event_code: "PICKED_UP", event_message: "Picked up by courier", event_time: "2025-12-23T09:00:00Z" },
  { event_code: "IN_TRANSIT", event_message: "Shipment in transit", event_time: "2025-12-23T18:00:00Z" },
];

type ShipmentEvent = {
  event_code: string;
  event_message: string;
  event_time: string;
};

// 🎨 Status colors
const STATUS_COLOR: Record<string, string> = {
  ORDER_PLACED: "#2874F0",
  PACKED: "#ff9800",
  PICKED_UP: "#9c27b0",
  IN_TRANSIT: "#03a9f4",
  OUT_FOR_DELIVERY: "#673ab7",
  DELIVERED: "#4caf50",
  FAILED: "#f44336",
};

function ShipmentTimeline({ events }: { events: ShipmentEvent[] }) {
  if (!events?.length) {
    return <Text style={{ color: "#666" }}>No tracking updates yet.</Text>;
  }

  return (
    <View style={{ marginTop: 12 }}>
      {events.map((e, idx) => {
        const color = STATUS_COLOR[e.event_code] || "#2874F0";
        return (
          <View key={idx} style={{ flexDirection: "row", marginBottom: 16 }}>
            <View style={{ alignItems: "center", width: 20 }}>
              <View
                style={{
                  width: 10,
                  height: 10,
                  borderRadius: 5,
                  backgroundColor: color,
                }}
              />
              {idx !== events.length - 1 && (
                <View style={{ width: 2, flex: 1, backgroundColor: color }} />
              )}
            </View>

            <View style={{ marginLeft: 12, flex: 1 }}>
              <Text style={{ fontWeight: "600" }}>{e.event_message}</Text>
              <Text style={{ color: "#666", fontSize: 12 }}>
                {new Date(e.event_time).toLocaleString()}
              </Text>
            </View>
          </View>
        );
      })}
    </View>
  );
}

export default function OrderDetail() {
  const router = useRouter();
  const params = useLocalSearchParams<{ id?: string }>();
  const orderId =
    params.id && typeof params.id === "string" && /^\d+$/.test(params.id)
      ? params.id
      : null;

  const [order, setOrder] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadOrder = useCallback(async () => {
    if (!orderId) return;

    try {
      const guestId = await getGuestId();
      const res = await api.get(`/orders/guest/${orderId}/`, {
        params: { guest_id: guestId },
      });
      if (!res.data?.id) throw new Error("Empty order response");
      setOrder(res.data);
      setError(null);
    } catch (err) {
      console.error("❌ ORDER FETCH ERROR →", err);
      setError("Failed to load order");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, [orderId]);

  useEffect(() => {
    if (!orderId) {
      setError("Invalid order id");
      setLoading(false);
      return;
    }
    loadOrder();
  }, [orderId, loadOrder]);

  if (loading) return <ActivityIndicator style={{ marginTop: 40 }} />;
  if (error) return <Text style={{ padding: 20, color: "red" }}>{error}</Text>;

  const shipment = order.shipment;
  const isRealShipment =
    shipment && shipment.status !== "FAILED" && shipment.awb_code;

  const timelineEvents =
    isRealShipment && shipment.events?.length
      ? shipment.events
      : MOCK_EVENTS;

  return (
    <ScrollView
      style={{ padding: 20 }}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={() => {
          setRefreshing(true);
          loadOrder();
        }} />
      }
    >
      <Text style={{ fontSize: 18, fontWeight: "600" }}>
        Order #{order.id}
      </Text>

      <Text>Status: {order.payment_status}</Text>

      <Text
        style={{
          color: order.payment_status === "PAID" ? "green" : "orange",
          marginTop: 6,
        }}
      >
        {order.payment_status === "PAID"
          ? "Payment Successful ✅"
          : "Payment Pending ⏳"}
      </Text>

      {/* 📦 TRACKING */}
      <View style={{ marginTop: 20 }}>
        <Text style={{ fontSize: 16, fontWeight: "600" }}>📦 Tracking</Text>

        {isRealShipment ? (
          <>
            <Text>Status: {shipment.status}</Text>
            <Text>AWB: {shipment.awb_code}</Text>
            <Text>Courier: {shipment.courier_name}</Text>

            {shipment.tracking_url && (
              <Pressable
                onPress={() => Linking.openURL(shipment.tracking_url)}
                style={{
                  marginTop: 8,
                  backgroundColor: "#000",
                  padding: 10,
                  borderRadius: 6,
                }}
              >
                <Text style={{ color: "#fff", textAlign: "center" }}>
                  Track on courier site ↗
                </Text>
              </Pressable>
            )}

            <ShipmentTimeline events={timelineEvents} />
          </>
        ) : (
          <>
            <Text style={{ color: "#666" }}>
              Shipment not created yet.
            </Text>
            <ShipmentTimeline events={MOCK_EVENTS} />
          </>
        )}
      </View>

      {/* 🧾 ITEMS */}
      <View style={{ marginTop: 30 }}>
        <Text style={{ fontSize: 16, fontWeight: "600" }}>Items</Text>

        {order.items?.map((item: any) => (
          <View
            key={item.id}
            style={{
              marginTop: 10,
              padding: 12,
              borderWidth: 1,
              borderColor: "#ddd",
              borderRadius: 6,
            }}
          >
            <Text style={{ fontWeight: "600" }}>{item.name}</Text>
            <Text>Qty: {item.qty}</Text>

            <Pressable
              onPress={() =>
                router.push({
                  pathname: "/add-review",
                  params: {
                    productId: String(item.product),
                    orderId: String(order.id),
                  },
                })
              }
              style={{
                marginTop: 8,
                backgroundColor: "#2874F0",
                padding: 10,
                borderRadius: 6,
              }}
            >
              <Text style={{ color: "#fff", textAlign: "center" }}>
                Write Review
              </Text>
            </Pressable>
          </View>
        ))}
      </View>
    </ScrollView>
  );
}
