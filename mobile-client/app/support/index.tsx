import {
  View,
  Text,
  FlatList,
  Pressable,
  ActivityIndicator,
  Alert,
  StyleSheet,
  StatusBar,
} from "react-native";
import { useEffect, useState } from "react";
import { useRouter } from "expo-router";
import { getTickets } from "../../src/api/support";

export default function SupportList() {
  const [tickets, setTickets] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  const load = async () => {
    try {
      setLoading(true);
      const data = await getTickets();
      setTickets(data || []);
    } catch (err: any) {
      console.error("SUPPORT LIST ERROR →", err?.response?.data || err.message);
      Alert.alert("Error", "Failed to load tickets");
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
      <StatusBar backgroundColor="#2874F0" barStyle="light-content" />

      {/* 🔵 Flipkart Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Help Center</Text>
        <Pressable
          style={styles.headerBtn}
          onPress={() => router.push("/support/create")}
        >
          <Text style={styles.headerBtnText}>＋ Ticket</Text>
        </Pressable>
      </View>

      <FlatList
        data={tickets}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={{ padding: 12 }}
        ListEmptyComponent={
          <Text style={styles.empty}>No support tickets yet</Text>
        }
        renderItem={({ item }) => {
          const statusColor =
            item.status === "OPEN"
              ? "#2ecc71"
              : item.status === "PENDING"
              ? "#f1c40f"
              : "#e74c3c";

          return (
            <Pressable
              style={styles.card}
              onPress={() => router.push(`/support/${item.id}`)}
            >
              <View style={{ flex: 1 }}>
                <Text style={styles.subject} numberOfLines={1}>
                  {item.subject}
                </Text>
                <Text style={styles.preview} numberOfLines={1}>
                  {item.message || "No description"}
                </Text>
              </View>

              <View
                style={[
                  styles.statusChip,
                  { backgroundColor: statusColor },
                ]}
              >
                <Text style={styles.statusText}>
                  {item.status}
                </Text>
              </View>
            </Pressable>
          );
        }}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#f1f3f6",
  },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#fff",
  },
  header: {
    backgroundColor: "#2874F0",
    paddingHorizontal: 16,
    paddingVertical: 14,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    elevation: 4,
  },
  headerTitle: {
    color: "#fff",
    fontSize: 20,
    fontWeight: "700",
  },
  headerBtn: {
    backgroundColor: "#fff",
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 4,
  },
  headerBtnText: {
    color: "#2874F0",
    fontWeight: "700",
    fontSize: 13,
  },
  empty: {
    textAlign: "center",
    marginTop: 40,
    color: "#666",
  },
  card: {
    flexDirection: "row",
    backgroundColor: "#fff",
    padding: 14,
    borderRadius: 4,
    marginBottom: 10,
    alignItems: "center",
    elevation: 2,
  },
  subject: {
    fontSize: 15,
    fontWeight: "700",
    marginBottom: 4,
    color: "#212121",
  },
  preview: {
    fontSize: 13,
    color: "#757575",
  },
  statusChip: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 4,
    marginLeft: 8,
  },
  statusText: {
    color: "#fff",
    fontSize: 11,
    fontWeight: "700",
  },
});
