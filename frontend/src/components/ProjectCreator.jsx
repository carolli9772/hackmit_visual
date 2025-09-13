import React, { useState } from "react";
import API, { setAuth } from "../utils/api";

export default function ProjectCreator(){
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [project, setProject] = useState(null);
  const [videoUrl, setVideoUrl] = useState(null);

  async function upload(){
    if(!file) return alert("Choose a file");
    setStatus("Uploading audio...");
    const form = new FormData();
    form.append("file", file);
    try {
      const token = localStorage.getItem("token");
      if(token) setAuth(token);
      const res = await API.post("/api/projects/upload", form, { headers: {'Content-Type':'multipart/form-data'} });
      setProject(res.data);
      setStatus("Uploaded, generating art...");
      // trigger generation
      await API.post(`/api/projects/generate/${res.data.project_id}`);
      setStatus("Generation complete");
      const base = API.defaults.baseURL || "http://localhost:8000";
      setVideoUrl(`${base}/api/projects/${res.data.project_id}/video`);
    } catch(err){
      console.error(err);
      setStatus("Error: " + (err?.response?.data?.detail || err.message));
    }
  }

  return (
    <div className="mt-6 bg-white shadow p-6 rounded">
      <div>
        <input type="file" accept="audio/*" onChange={e=> setFile(e.target.files[0])} />
      </div>
      <div className="mt-4">
        <button onClick={upload} className="bg-indigo-600 text-white px-4 py-2 rounded">Generate Art</button>
      </div>
      <p className="mt-3 text-sm">{status}</p>

      {videoUrl && (
        <div className="mt-6">
          <video src={videoUrl} controls loop width={360} />
          <div className="mt-2 flex gap-2">
            <a className="bg-green-500 px-3 py-1 rounded text-white" href={videoUrl} download>Download</a>
            <button className="bg-sky-500 px-3 py-1 rounded text-white">Share</button>
          </div>
        </div>
      )}
    </div>
  )
}
