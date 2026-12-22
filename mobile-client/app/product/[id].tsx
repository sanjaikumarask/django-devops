import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { View, Text, FlatList, Button } from "react-native";
import { getProductReviews } from "@/src/api/reviews";

export default function ProductDetail() {
  const params = useLocalSearchParams();
  const router = useRouter();

  const id = params?.id;
  const productId = Number(id);

  console.log("🧭 Route params →", params);

  const [reviews, setReviews] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!productId) {
      console.log("❌ Invalid route param id →", id);
      setLoading(false);
      return;
    }

    const load = async () => {
      try {
        const data = await getProductReviews(productId);
        setReviews(data);
      } catch (e) {
        console.log("REVIEWS LOAD ERROR →", e);
      } finally {
        setLoading(false);
      }
    };

    load();
  }, [productId]);

  if (!productId) {
    return (
      <View style={{ padding: 16 }}>
        <Text style={{ color: "red" }}>
          Invalid product id. Navigate using /product/1
        </Text>
      </View>
    );
  }

  return (
    <View style={{ padding: 16 }}>
      <Text style={{ fontSize: 20, marginBottom: 10 }}>
        Product #{productId}
      </Text>

      <Text style={{ fontSize: 16, fontWeight: "bold" }}>Reviews</Text>

      {loading ? (
        <Text>Loading reviews…</Text>
      ) : reviews.length === 0 ? (
        <Text>No reviews yet</Text>
      ) : (
        <FlatList
          data={reviews}
          keyExtractor={(item) => item.id.toString()}
          renderItem={({ item }) => (
            <View style={{ marginVertical: 6 }}>
              <Text>⭐ {item.rating}</Text>
              <Text>{item.comment}</Text>
              <Text>— {item.user}</Text>
            </View>
          )}
        />
      )}

      <Button
        title="Add Review"
        onPress={() =>
          router.push({
            pathname: "/add-review",
            params: {
              productId: productId.toString(),
              orderId: "123", // must be real delivered order id later
            },
          })
        }
      />
    </View>
  );
}
