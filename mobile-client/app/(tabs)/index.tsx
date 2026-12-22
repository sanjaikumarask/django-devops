import { useEffect, useState } from "react";
import {
  View,
  Text,
  FlatList,
  Image,
  Pressable,
  ActivityIndicator,
  StyleSheet,
  Alert,
} from "react-native";
import { useRouter } from "expo-router";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { Ionicons } from "@expo/vector-icons";

import { getProducts } from "../../src/api/products";
import { addToCart } from "../../src/api/cart";
import { clearTokens } from "../../src/api/client";

export default function Home() {
  const [products, setProducts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingId, setLoadingId] = useState<number | null>(null);
  const router = useRouter();

  // 🔐 Auth guard
  useEffect(() => {
    (async () => {
      const token = await AsyncStorage.getItem("access_token");
      if (!token) router.replace("/login");
    })();
  }, []);

  useEffect(() => {
    getProducts()
      .then(setProducts)
      .catch(() => Alert.alert("Error", "Failed to load products"))
      .finally(() => setLoading(false));
  }, []);

  const handleAddToCart = async (id: number) => {
    try {
      setLoadingId(id);
      await addToCart(id, 1);
      Alert.alert("Added to cart");
    } catch {
      Alert.alert("Error", "Failed to add to cart");
    } finally {
      setLoadingId(null);
    }
  };

  const logout = async () => {
    await clearTokens();
    router.replace("/login");
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#2874F0" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* 🔵 Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Products</Text>

        <View style={styles.headerActions}>
          <Pressable
            onPress={() => router.push("/support")}
            style={styles.iconBtn}
          >
            <Ionicons name="headset-outline" size={22} color="#2874F0" />
          </Pressable>

          <Pressable
            onPress={() => router.push("/cart")}
            style={styles.iconBtn}
          >
            <Ionicons name="cart-outline" size={22} color="#2874F0" />
          </Pressable>

          <Pressable onPress={logout} style={styles.logoutBtn}>
            <Text style={styles.logoutText}>Logout</Text>
          </Pressable>
        </View>
      </View>

      {/* 🛍 Products Grid */}
      <FlatList
        data={products}
        keyExtractor={(item) => String(item.id)}
        numColumns={2}
        columnWrapperStyle={{ justifyContent: "space-between" }}
        contentContainerStyle={{ padding: 10 }}
        renderItem={({ item }) => (
          <Pressable
            style={styles.card}
            onPress={() => router.push(`/product/${item.id}`)}
          >
            <View style={styles.imageWrap}>
              <Image
                source={{ uri: item.image_url }}
                style={styles.image}
                resizeMode="contain"
              />
            </View>

            <Text numberOfLines={2} style={styles.name}>
              {item.name}
            </Text>
            <Text style={styles.price}>₹{item.price}</Text>

            <Pressable
              onPress={() => handleAddToCart(item.id)}
              disabled={loadingId === item.id}
              style={[
                styles.button,
                loadingId === item.id && { opacity: 0.6 },
              ]}
            >
              <Text style={styles.buttonText}>
                {loadingId === item.id ? "Adding..." : "Add"}
              </Text>
            </Pressable>
          </Pressable>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#f1f3f6" },
  center: { flex: 1, justifyContent: "center", alignItems: "center" },

  header: {
    backgroundColor: "#2874F0",
    padding: 14,
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    elevation: 4,
  },
  headerTitle: {
    color: "#fff",
    fontSize: 18,
    fontWeight: "700",
  },
  headerActions: {
    flexDirection: "row",
    alignItems: "center",
  },
  iconBtn: {
    backgroundColor: "#fff",
    padding: 6,
    borderRadius: 20,
    marginRight: 10,
  },
  logoutBtn: {
    backgroundColor: "#fff",
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 4,
  },
  logoutText: {
    color: "#2874F0",
    fontWeight: "700",
  },

  card: {
    backgroundColor: "#fff",
    width: "48%",
    borderRadius: 8,
    padding: 8,
    marginBottom: 12,
    elevation: 2,
  },
  imageWrap: {
    width: "100%",
    aspectRatio: 1,
    backgroundColor: "#fafafa",
    borderRadius: 6,
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 6,
  },
  image: {
    width: "90%",
    height: "90%",
  },
  name: {
    fontSize: 13,
    fontWeight: "600",
    color: "#212121",
    marginBottom: 2,
  },
  price: {
    fontSize: 15,
    fontWeight: "700",
    color: "#2874F0",
    marginBottom: 6,
  },
  button: {
    backgroundColor: "#fb641b",
    paddingVertical: 6,
    borderRadius: 4,
  },
  buttonText: {
    color: "#fff",
    textAlign: "center",
    fontWeight: "700",
    fontSize: 13,
  },
});
