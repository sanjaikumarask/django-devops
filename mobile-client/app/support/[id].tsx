import { View, Text, FlatList, TextInput, Pressable } from "react-native";
import { useEffect, useState } from "react";
import { useLocalSearchParams } from "expo-router";
import { getTicketDetail, replyTicket } from "@/src/api/support";

export default function TicketDetail() {
  const { id } = useLocalSearchParams();
  const [ticket, setTicket] = useState<any>(null);
  const [msg, setMsg] = useState("");

  const load = async () => {
    const data = await getTicketDetail(id as string);
    setTicket(data);
  };

  useEffect(() => {
    load();
  }, [id]);

  const send = async () => {
    if (!msg) return;
    await replyTicket(id as string, msg);
    setMsg("");
    load();
  };

  if (!ticket) return <Text>Loading...</Text>;

  return (
    <View style={{ flex: 1, padding: 16 }}>
      <Text>{ticket.subject}</Text>
      <Text>Status: {ticket.status}</Text>

      <FlatList
        data={ticket.messages}
        keyExtractor={(item) => String(item.id)}
        renderItem={({ item }) => (
          <View style={{ marginVertical: 6 }}>
            <Text>
              {item.sender}: {item.message}
            </Text>
          </View>
        )}
      />

      <TextInput
        value={msg}
        onChangeText={setMsg}
        placeholder="Reply..."
      />
      <Pressable onPress={send}>
        <Text style={{ color: "blue" }}>Send</Text>
      </Pressable>
    </View>
  );
}
