import React, { useState } from "react";
import API from "../utils/api";
import ProjectCreator from "./ProjectCreator";

export default function Home({ user }) {
  const name = user?.name || "Guest";
  const [videoUrl, setVideoUrl] = useState(null);
  const [loading, setLoading] = useState(false);

  // Called after ProjectCreator finishes making a project
  async function handleProjectGenerated(projectId) {
    try {
      setLoading(true);

      // Call backend to generate video for this project
      await API.post(`/api/projects/generate/${projectId}`);

      // Fetch the generated video as a blob
      const res = await API.get(`/api/projects/${projectId}/video`, {
        responseType: "blob",
      });

      // Create a URL that <video> can play
      const url = URL.createObjectURL(res.data);
      setVideoUrl(url);
    } catch (err) {
      console.error("Error fetching video:", err.response?.data || err.message);
      alert("Failed to generate video");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center py-20">
        <h1 className="text-5xl font-light text-plum mb-6">Welcome, {name}</h1>
        <p className="text-lg text-plum font-medium tracking-wide mb-2">Hear the harmony, see the hues. What do your favorite songs look like?</p>
        <div className="w-16 h-0.5 bg-gradient-to-r from-sage via-peach to-rose mx-auto"></div>
        <div className="mt-6">
          <ProjectCreator onGenerated={handleProjectGenerated} />
        </div>

        {/* Show video if available */}
        {loading && <p className="mt-4 text-blue-600">Generating art...</p>}
        {videoUrl && (
          <div className="mt-6">
            <video
              src={videoUrl}
              controls
              width="600"
              className="rounded shadow"
            />
          </div>
        )}
      </div>
    </div>
  );
}
