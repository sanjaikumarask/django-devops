import {
  View,
  Text,
  TextInput,
  Pressable,
  Alert,
} from "react-native";
import { useState, useEffect } from "react";
import { useRouter } from "expo-router";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { createTicket } from "../../src/api/support";

export default function CreateTicket() {
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [priority, setPriority] = useState<"LOW" | "MEDIUM" | "HIGH">(
    "MEDIUM"
  );
  const [loading, setLoading] = useState(false);
  const router = useRouter();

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
    if (!subject.trim() || !message.trim()) {
      Alert.alert("Error", "Subject and message are required");
      return;
    }

    try {
      setLoading(true);

      await createTicket({
        subject: subject.trim(),
        message: message.trim(),
        priority, // ✅ REQUIRED by backend
      });

      Alert.alert("Success", "Ticket created successfully");
      router.replace("/support");
    } catch (e: any) {
      console.log(
        "CREATE TICKET ERROR →",
        e?.response?.data || e.message
      );
      Alert.alert(
        "Failed",
        JSON.stringify(e?.response?.data || "Request failed")
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={{ flex: 1, padding: 16 }}>
      <Text>Subject</Text>
      <TextInput
        value={subject}
        onChangeText={setSubject}
        placeholder="Enter subject"
        style={{ borderWidth: 1, marginBottom: 12, padding: 8 }}
      />

      <Text>Message</Text>
      <TextInput
        value={message}
        onChangeText={setMessage}
        multiline
        placeholder="Describe your issue"
        style={{
          borderWidth: 1,
          marginBottom: 12,
          padding: 8,
          height: 100,
          textAlignVertical: "top",
        }}
      />

      <Text>Priority</Text>
      <View
        style={{
          flexDirection: "row",
          marginBottom: 16,
          marginTop: 8,
        }}
      >
        {(["LOW", "MEDIUM", "HIGH"] as const).map((p) => (
          <Pressable
            key={p}
            onPress={() => setPriority(p)}
            style={{
              padding: 10,
              borderWidth: 1,
              borderColor: priority === p ? "#2874F0" : "#ccc",
              backgroundColor:
                priority === p ? "#2874F0" : "#fff",
              marginRight: 8,
              borderRadius: 6,
            }}
          >
            <Text
              style={{
                color: priority === p ? "#fff" : "#000",
                fontWeight: "600",
              }}
            >
              {p}
            </Text>
          </Pressable>
        ))}
      </View>

      <Pressable onPress={submit} disabled={loading}>
        <Text
          style={{
            color: loading ? "#999" : "blue",
            marginTop: 12,
          }}
        >
          {loading ? "Submitting..." : "Submit"}
        </Text>
      </Pressable>
    </View>
  );
}
