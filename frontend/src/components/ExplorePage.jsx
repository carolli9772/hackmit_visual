import React, { useEffect, useState } from "react";
import API from "../utils/api";

export default function ExplorePage() {
  const [projects, setProjects] = useState([]);

  useEffect(() => {
    async function fetchProjects() {
      try {
        const res = await API.get("/api/projects/explore");
        setProjects(res.data);
      } catch (err) {
        console.error("Failed to load explore projects", err);
      }
    }
    fetchProjects();
  }, []);

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">Explore Art</h2>
      {projects.length === 0 && (
        <p className="text-gray-500">No public projects yet.</p>
      )}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {projects.map((p) => (
          <div
            key={p.id}
            className="bg-white border rounded-lg shadow p-4 text-center"
          >
            {p.videoUrl ? (
              <video
                src={p.videoUrl}
                controls
                loop
                className="rounded-md shadow-md mx-auto mb-3"
                style={{ maxWidth: "100%", width: "300px" }}
              />
            ) : (
              <p className="text-sm text-gray-400">Video not generated yet</p>
            )}
            <h4 className="font-medium text-gray-700 mb-1">
              {p.title || "Untitled Project"}
            </h4>
            <p className="text-xs text-gray-500">by {p.user?.name || "User"}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
