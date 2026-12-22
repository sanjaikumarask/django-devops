import { useEffect, useState } from "react";
import { View, Text, TextInput, Button, Alert } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { createReview } from "../src/api/reviews";

export default function AddReview() {
  const router = useRouter();
  const params = useLocalSearchParams();

  console.log("🧭 AddReview params →", params);

  const product = Number(params.productId);
  const order_id = Number(params.orderId);

  const [rating, setRating] = useState("5");
  const [comment, setComment] = useState("");
  const [loading, setLoading] = useState(false);

  // 🔐 Auth guard
  useEffect(() => {
    (async () => {
      const token = await AsyncStorage.getItem("access_token");
      if (!token) {
        Alert.alert("Login required");
        router.replace("/login");
      }
    })();
  }, []);

  const submit = async () => {
    if (
      !product ||
      !order_id ||
      Number.isNaN(product) ||
      Number.isNaN(order_id)
    ) {
      Alert.alert("Error", "Missing or invalid product/order id.");
      return;
    }

    try {
      setLoading(true);

      await createReview({
        product,
        order_id,
        rating: Number(rating),
        comment,
      });

      Alert.alert("Success", "Review submitted for approval");
      router.back();
    } catch (e: any) {
      console.log("CREATE REVIEW ERROR →", e?.response?.data || e);
      Alert.alert(
        "Error",
        e?.response?.data?.detail ||
          e?.response?.data?.non_field_errors?.[0] ||
          "Failed to submit review"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={{ padding: 16 }}>
      <Text>Rating (1–5)</Text>
      <TextInput
        value={rating}
        onChangeText={setRating}
        keyboardType="numeric"
        style={{ borderWidth: 1, marginBottom: 12, padding: 8 }}
      />

      <Text>Comment</Text>
      <TextInput
        value={comment}
        onChangeText={setComment}
        multiline
        style={{
          borderWidth: 1,
          marginBottom: 12,
          padding: 8,
          height: 80,
        }}
      />

      <Button
        title={loading ? "Submitting..." : "Submit Review"}
        onPress={submit}
        disabled={loading}
      />
    </View>
  );
}
