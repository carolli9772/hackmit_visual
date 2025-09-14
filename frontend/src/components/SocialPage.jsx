import React, { useState, useEffect } from "react";
import FriendsList from "./FriendsList";
import API from "../utils/api";

export default function SocialPage() {
  const [friends, setFriends] = useState([]);
  const [projects, setProjects] = useState([]);

  useEffect(() => {
    // TODO: Replace with backend friends endpoint
    setFriends([
      { id: 1, name: "Alice" },
      { id: 2, name: "Bob" },
      { id: 3, name: "Charlie" },
    ]);

    // Fetch recent art
    API.get("/api/social/explore")
      .then((res) => setProjects(res.data))
      .catch((err) => console.error("Failed to fetch explore art:", err));
  }, []);

  return (
    <div className="flex h-full">
      {/* Friends List - left column */}
      <div className="w-1/3 border-r p-4 bg-gray-50">
        <h2 className="text-lg font-bold mb-4">Friends</h2>
        <ul className="space-y-2">
          {friends.map((f) => (
            <li
              key={f.id}
              className="p-2 rounded-md bg-white shadow-sm hover:bg-gray-100 cursor-pointer"
            >
              {f.name}
            </li>
          ))}
        </ul>
      </div>

      {/* Explore Art - right column */}
      <div className="w-2/3 p-6">
        <h2 className="text-lg font-bold mb-4">Explore Art</h2>
        {projects.length === 0 ? (
          <p className="text-gray-500">No art yet. Be the first to upload!</p>
        ) : (
          <div className="grid grid-cols-2 gap-6">
            {projects.map((p) => (
              <div
                key={p.id}
                className="bg-white rounded-lg shadow p-4 hover:shadow-md transition"
              >
                <video
                  src={p.video_path}
                  controls
                  loop
                  className="w-full rounded-md mb-2"
                />
                <p className="text-sm text-gray-700">by User {p.user_id}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
