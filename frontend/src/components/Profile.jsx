import React, { useEffect, useState } from "react";
import API from "../utils/api";
import { Pencil } from "lucide-react"; // ✅ install with: npm install lucide-react

export default function Profile() {
  const [user, setUser] = useState(null);
  const [projects, setProjects] = useState([]);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState({ name: "", email: "", bio: "" });

  useEffect(() => {
    async function fetchProfile() {
      try {
        const res = await API.get("/api/profile");
        setUser(res.data.user);
        setProjects(res.data.projects || []);
        setForm(res.data.user); // initialize form with user data
      } catch (err) {
        console.error("Failed to fetch profile:", err);
      }
    }
    fetchProfile();
  }, []);

  async function saveProfile() {
    try {
      const res = await API.put("/api/profile", form); // ✅ make sure backend has PUT /api/profile
      setUser(res.data.user);
      setEditing(false);
    } catch (err) {
      console.error("Failed to update profile:", err);
      alert("Failed to update profile");
    }
  }

  if (!user) return <p>Loading profile...</p>;

  return (
    <div className="p-12 max-w-5xl mx-auto">
      {/* User Info Card */}
      <div className="bg-white rounded-xl p-8 mb-12 border border-sage/20 relative" style={{boxShadow: '0 0 30px rgba(184, 216, 186, 0.4), 0 0 60px rgba(217, 219, 188, 0.3), 0 0 90px rgba(252, 221, 188, 0.2)'}}>
        {/* Pencil Icon */}
        <button
          onClick={() => setEditing(!editing)}
          className="absolute top-4 right-4 text-gray-500 hover:text-gray-800"
        >
          <Pencil size={20} />
        </button>

        <h2 className="text-3xl font-bold text-gray-800 mb-6">Profile</h2>

        {!editing ? (
          // Display mode
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            <div>
              <p className="text-sm text-gray-500 uppercase tracking-wide">
                Name
              </p>
              <p className="text-lg font-medium text-gray-800">{user.name}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500 uppercase tracking-wide">
                Email
              </p>
              <p className="text-lg font-medium text-gray-800">{user.email}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500 uppercase tracking-wide">
                Music Taste
              </p>
              <p className="text-lg font-medium text-gray-800">
                {user.bio || "Not specified"}
              </p>
            </div>
          </div>
        ) : (
          // Edit mode
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            <div>
              <label className="text-sm text-gray-500 uppercase">Name</label>
              <input
                type="text"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full border rounded px-3 py-2 mt-1"
              />
            </div>
            <div>
              <label className="text-sm text-gray-500 uppercase">Email</label>
              <input
                type="email"
                value={form.email}
                readOnly
                className="w-full bg-transparent border-none p-0 text-gray-700 cursor-default focus:ring-0"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="text-sm text-gray-500 uppercase">
                Music Taste
              </label>
              <textarea
                value={form.bio}
                onChange={(e) => setForm({ ...form, bio: e.target.value })}
                className="w-full border rounded px-3 py-2 mt-1"
                rows="3"
              />
            </div>
            <div className="sm:col-span-2 flex gap-4 mt-4">
              <button
                onClick={saveProfile}
                className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
              >
                Save
              </button>
              <button
                onClick={() => setEditing(false)}
                className="bg-gray-300 px-4 py-2 rounded hover:bg-gray-400"
              >
                Cancel
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Projects Section */}
      <h3 className="text-2xl font-semibold text-gray-800 mb-4">Past Art</h3>

      {projects.length === 0 && (
        <p className="text-gray-500">No projects yet. Go create some art!</p>
      )}

      <div className="grid gap-8 sm:grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
        {projects.map((p) => (
          <div
            key={p.id}
            className="bg-white border rounded-lg shadow-sm p-4 text-center"
          >
            <h4 className="font-medium text-gray-700 mb-2">
              {p.title || "Untitled Project"}
            </h4>
            {p.video_url ? (
              <video
                src={p.video_url}
                controls
                loop
                className="rounded-md shadow-md mx-auto mb-3"
                style={{ maxWidth: "100%", width: "300px" }}
              />
            ) : (
              <p className="text-sm text-gray-400">Video not generated yet</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
