import React, { useEffect, useState } from "react";
import API from "../utils/api";

export default function FriendsList({ onSelectFriend }) {
  const [friends, setFriends] = useState([]);

  useEffect(() => {
    API.get("/api/social/friends").then((res) => setFriends(res.data));
  }, []);

  return (
    <div className="p-4 border-r w-64">
      <h3 className="font-bold mb-2">Friends</h3>
      <ul>
        {friends.map((f) => (
          <li
            key={f.id}
            className="p-2 hover:bg-gray-100 cursor-pointer"
            onClick={() => onSelectFriend(f)}
          >
            {f.name || f.email}
          </li>
        ))}
      </ul>
    </div>
  );
}
