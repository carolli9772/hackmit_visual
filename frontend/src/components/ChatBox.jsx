import React, { useState, useEffect } from "react";
import API from "../utils/api";

export default function ChatBox({ friend }) {
  const [messages, setMessages] = useState([]);
  const [content, setContent] = useState("");

  useEffect(() => {
    if (friend) {
      API.get(`/api/social/messages/${friend.id}`).then((res) =>
        setMessages(res.data)
      );
    }
  }, [friend]);

  async function sendMessage() {
    if (!content) return;
    const res = await API.post(`/api/social/messages/${friend.id}`, null, {
      params: { content },
    });
    setMessages([...messages, res.data]);
    setContent("");
  }

  if (!friend) return <div className="flex-1 p-4">Select a friend to chat</div>;

  return (
    <div className="flex-1 p-4 flex flex-col">
      <h3 className="font-bold mb-2">
        Chat with {friend.name || friend.email}
      </h3>
      <div className="flex-1 border p-2 overflow-y-auto">
        {messages.map((m) => (
          <div key={m.id} className="mb-2">
            <span className="font-bold">
              {m.sender_id === friend.id ? friend.name : "You"}:
            </span>{" "}
            {m.content}
          </div>
        ))}
      </div>
      <div className="mt-2 flex">
        <input
          className="border p-2 flex-1"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Type a message..."
        />
        <button
          onClick={sendMessage}
          className="ml-2 bg-blue-500 text-white px-4 py-2 rounded"
        >
          Send
        </button>
      </div>
    </div>
  );
}
