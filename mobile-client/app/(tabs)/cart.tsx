import {
  View,
  Text,
  FlatList,
  ActivityIndicator,
  Image,
  StyleSheet,
  Pressable,
} from "react-native";
import { useState, useCallback } from "react";
import { useFocusEffect, useRouter } from "expo-router";
import {
  getCart,
  updateCartItem,
  removeFromCart,
} from "../../src/api/cart";

export default function CartScreen() {
  const [items, setItems] = useState<any[]>([]);
  const [total, setTotal] = useState<string>("0");
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const router = useRouter();

  const loadCart = async (initial = false) => {
    try {
      initial ? setLoading(true) : setRefreshing(true);
      const data = await getCart();
      setItems(data.items || []);
      setTotal(data.total_amount || "0");
    } catch (e: any) {
      console.log("CART ERROR →", e.response?.data || e.message);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useFocusEffect(
    useCallback(() => {
      loadCart(true);
    }, [])
  );

  const changeQty = async (sku: string, qty: number) => {
    try {
      if (qty <= 0) {
        await removeFromCart(sku);
      } else {
        await updateCartItem(sku, qty);
      }
      await loadCart();
    } catch (e: any) {
      console.log("UPDATE CART ERROR →", e.response?.data || e.message);
    }
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  if (!items.length) {
    return (
      <View style={styles.center}>
        <Text style={styles.empty}>Cart is empty</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>My Cart</Text>

      <FlatList
        data={items}
        keyExtractor={(item) => item.sku}
        refreshing={refreshing}
        onRefresh={() => loadCart(false)}
        contentContainerStyle={{ paddingBottom: 20 }}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Image
              source={{ uri: item.product.image_url }}
              style={styles.image}
            />

            <View style={styles.info}>
              <Text style={styles.name}>{item.product.name}</Text>
              <Text style={styles.price}>₹{item.line_total}</Text>

              <View style={styles.qtyRow}>
                <Pressable
                  onPress={() => changeQty(item.sku, item.qty - 1)}
                  style={styles.qtyBtn}
                >
                  <Text style={styles.qtyText}>−</Text>
                </Pressable>

                <Text style={styles.qty}>{item.qty}</Text>

                <Pressable
                  onPress={() => changeQty(item.sku, item.qty + 1)}
                  style={styles.qtyBtn}
                >
                  <Text style={styles.qtyText}>+</Text>
                </Pressable>

                <Pressable
                  onPress={() => changeQty(item.sku, 0)}
                  style={styles.removeBtn}
                >
                  <Text style={styles.removeText}>Remove</Text>
                </Pressable>
              </View>
            </View>
          </View>
        )}
      />

      {/* 🛒 Checkout footer */}
      <View style={styles.footer}>
        <Text style={styles.total}>Total: ₹{total}</Text>

        <Pressable
          style={styles.checkoutBtn}
          onPress={() => router.push("/checkout")}
        >
          <Text style={styles.checkoutText}>
            Proceed to Checkout
          </Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 16,
    backgroundColor: "#fff",
  },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  title: {
    fontSize: 22,
    fontWeight: "bold",
    marginBottom: 12,
  },
  empty: {
    fontSize: 16,
    color: "#444",
  },
  card: {
    flexDirection: "row",
    padding: 12,
    marginBottom: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: "#ddd",
    backgroundColor: "#fafafa",
  },
  image: {
    width: 60,
    height: 60,
    marginRight: 12,
    borderRadius: 6,
  },
  info: {
    flex: 1,
    justifyContent: "center",
  },
  name: {
    fontSize: 16,
    fontWeight: "bold",
  },
  price: {
    marginTop: 4,
    fontWeight: "bold",
  },
  qtyRow: {
    flexDirection: "row",
    alignItems: "center",
    marginTop: 8,
  },
  qtyBtn: {
    borderWidth: 1,
    borderColor: "#000",
    width: 28,
    height: 28,
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 4,
  },
  qtyText: {
    fontSize: 18,
    fontWeight: "bold",
  },
  qty: {
    marginHorizontal: 10,
    fontSize: 16,
  },
  removeBtn: {
    marginLeft: 12,
  },
  removeText: {
    color: "red",
    fontWeight: "600",
  },
  footer: {
    borderTopWidth: 1,
    borderColor: "#ddd",
    paddingTop: 12,
    marginTop: 12,
  },
  total: {
    fontSize: 18,
    fontWeight: "bold",
  },
  checkoutBtn: {
    backgroundColor: "#2874F0",
    padding: 14,
    borderRadius: 8,
    marginTop: 12,
    alignItems: "center",
  },
  checkoutText: {
    color: "#fff",
    fontSize: 16,
    fontWeight: "700",
  },
});
