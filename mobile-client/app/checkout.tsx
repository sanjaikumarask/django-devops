import { useState, useEffect } from "react";
import {
  View,
  Text,
  TextInput,
  Pressable,
  Alert,
  ActivityIndicator,
  ScrollView,
} from "react-native";
import { useRouter } from "expo-router";
import AsyncStorage from "@react-native-async-storage/async-storage";
import RazorpayCheckout from "react-native-razorpay";

import api from "../src/api/client";
import { getGuestId } from "../src/utils/guest";
import {
  createPaymentOrder,
  verifyPayment,
} from "../src/api/payments";

const Field = ({
  label,
  value,
  onChangeText,
  placeholder,
  keyboardType = "default",
}: any) => (
  <View style={{ marginBottom: 12 }}>
    <Text style={{ marginBottom: 6, color: "#555", fontSize: 13 }}>
      {label}
    </Text>
    <TextInput
      value={value}
      onChangeText={onChangeText}
      placeholder={placeholder}
      keyboardType={keyboardType}
      autoCapitalize="none"
      style={{
        borderWidth: 1,
        borderColor: "#ddd",
        borderRadius: 6,
        padding: 12,
        backgroundColor: "#fff",
      }}
    />
  </View>
);

export default function CheckoutScreen() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [addressLine, setAddressLine] = useState("");
  const [city, setCity] = useState("");
  const [state, setState] = useState("");
  const [pincode, setPincode] = useState("");

  // 🔐 Auth guard + load email
  useEffect(() => {
    (async () => {
      const token = await AsyncStorage.getItem("access_token");
      if (!token) {
        Alert.alert("Login required");
        router.replace("/login");
        return;
      }

      const savedEmail = await AsyncStorage.getItem("user_email");
      if (savedEmail) setEmail(savedEmail);
    })();
  }, []);

  const validate = () => {
    if (
      !firstName ||
      !lastName ||
      !email ||
      !phone ||
      !addressLine ||
      !city ||
      !state ||
      !pincode
    ) {
      Alert.alert("Error", "Please fill all delivery details");
      return false;
    }

    if (!email.includes("@")) {
      Alert.alert("Error", "Enter valid email");
      return false;
    }

    if (phone.length < 10) {
      Alert.alert("Error", "Enter valid phone number");
      return false;
    }

    return true;
  };

  const placeOrder = async () => {
    if (loading) return;
    if (!validate()) return;

    try {
      setLoading(true);

      const guest_id = await getGuestId();
      console.log("CHECKOUT guest_id →", guest_id);

      const orderRes = await api.post("orders/create/", {
        guest_id,
        customer_info: {
          first_name: firstName,
          last_name: lastName,
          email,
          phone,
          address_line1: addressLine,
          city,
          state,
          pincode,
        },
      });

      const order = orderRes.data;
      console.log("ORDER CREATED →", order);

      const payment = await createPaymentOrder(order.id);

      const options = {
        key: payment.razorpay_key,
        amount: Math.round(payment.amount * 100),
        currency: "INR",
        name: "My Store",
        description: `Order #${order.id}`,
        order_id: payment.razorpay_order_id,
        prefill: {
          name: `${firstName} ${lastName}`,
          email,
          contact: phone,
        },
        theme: { color: "#2874F0" },
      };

      const response = await RazorpayCheckout.open(options);
      console.log("PAYMENT RESPONSE →", response);

      await verifyPayment({
        order_id: order.id,
        razorpay_payment_id: response.razorpay_payment_id,
        razorpay_signature: response.razorpay_signature,
      });

      router.replace({
        pathname: "/orders/success",
        params: {
          orderId: String(order.id),
          total: String(order.total_amount),
        },
      } as any);
    } catch (err: any) {
      let message = "Something went wrong";

      if (err?.response?.data) {
        console.error("CHECKOUT API ERROR →", err.response.data);
        message =
          err.response.data.detail ||
          err.response.data.message ||
          JSON.stringify(err.response.data);
      } else if (err?.message) {
        console.error("CHECKOUT ERROR →", err.message);
        message = err.message;
      } else {
        console.error("CHECKOUT UNKNOWN ERROR →", err);
      }

      Alert.alert("Checkout failed", message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={{ flex: 1, backgroundColor: "#f5f5f5" }}>
      <View style={{ padding: 16, backgroundColor: "#2874F0" }}>
        <Text style={{ color: "#fff", fontSize: 20, fontWeight: "600" }}>
          Checkout
        </Text>
      </View>

      <ScrollView contentContainerStyle={{ padding: 16 }}>
        <View
          style={{
            backgroundColor: "#fff",
            borderRadius: 8,
            padding: 16,
          }}
        >
          <Text
            style={{
              fontSize: 16,
              fontWeight: "600",
              marginBottom: 12,
            }}
          >
            Delivery Address
          </Text>

          <Field label="First name" value={firstName} onChangeText={setFirstName} placeholder="Enter first name" />
          <Field label="Last name" value={lastName} onChangeText={setLastName} placeholder="Enter last name" />
          <Field label="Email" value={email} onChangeText={setEmail} placeholder="Enter email" keyboardType="email-address" />
          <Field label="Phone number" value={phone} onChangeText={setPhone} placeholder="10-digit mobile number" keyboardType="phone-pad" />
          <Field label="Address" value={addressLine} onChangeText={setAddressLine} placeholder="House no, street, area" />
          <Field label="City" value={city} onChangeText={setCity} placeholder="City" />
          <Field label="State" value={state} onChangeText={setState} placeholder="State" />
          <Field label="Pincode" value={pincode} onChangeText={setPincode} placeholder="Pincode" keyboardType="number-pad" />
        </View>
      </ScrollView>

      <View
        style={{
          padding: 16,
          borderTopWidth: 1,
          borderColor: "#eee",
          backgroundColor: "#fff",
        }}
      >
        <Pressable
          onPress={placeOrder}
          disabled={loading}
          style={{
            backgroundColor: "#fb641b",
            padding: 16,
            borderRadius: 8,
            alignItems: "center",
            opacity: loading ? 0.6 : 1,
          }}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text
              style={{
                color: "#fff",
                fontSize: 16,
                fontWeight: "600",
              }}
            >
              Pay & Place Order
            </Text>
          )}
        </Pressable>
      </View>
    </View>
  );
}
