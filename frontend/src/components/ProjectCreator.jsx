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

      // ✅ Fetch video blob with Authorization header
      const vidRes = await API.get(
        `/api/projects/${res.data.project_id}/video`,
        {
          responseType: "blob",
        }
      );
      const url = URL.createObjectURL(vidRes.data);
      setVideoUrl(url);
    } catch(err){
      console.error(err);
      setStatus("Error: " + (err?.response?.data?.detail || err.message));
    }
  }

  return (
    <div className="mt-8 bg-white border border-sage/20 shadow-sm p-8 rounded-2xl">
      <div className="text-center">
        <label className="block text-gray-700 font-medium mb-3 tracking-wide">Choose an audio file to create visual art</label>
        <input
          type="file"
          accept="audio/*"
          onChange={e=> setFile(e.target.files[0])}
          className="block w-full text-sm text-gray-600 file:mr-4 file:py-3 file:px-6 file:rounded-full file:border-0 file:text-sm file:font-medium file:bg-gradient-to-r file:from-[#B8D8BA] file:to-[#D9DBBC] file:text-gray-800 hover:file:from-[#B8D8BA]/90 hover:file:to-[#D9DBBC]/90 file:transition-all file:shadow-md"
        />
      </div>
      <div className="mt-4">
        <button onClick={upload} className="bg-gradient-to-r from-[#D9DBBC] to-[#FCDDBC] text-gray-800 px-8 py-3 rounded-full hover:from-[#D9DBBC]/90 hover:to-[#FCDDBC]/90 hover:shadow-lg hover:scale-105 transition-all font-medium tracking-wide disabled:opacity-50 disabled:cursor-not-allowed shadow-md" disabled={!file}>Generate Art</button>
      </div>
      {status && <p className="mt-4 text-sm text-gray-600 font-medium text-center">{status}</p>}

      {videoUrl && (
        <div className="mt-8 text-center">
          <video src={videoUrl} controls loop className="rounded-xl shadow-md mx-auto" style={{maxWidth: '100%', width: '400px'}} />
          <div className="mt-4 flex gap-3 justify-center">
            <a className="bg-[#B8D8BA] text-gray-800 px-6 py-2 rounded-full hover:bg-[#B8D8BA]/90 transition-all font-medium shadow-sm" href={videoUrl} download>Download</a>
            <button className="bg-[#FCDDBC] text-gray-800 px-6 py-2 rounded-full hover:bg-[#FCDDBC]/90 transition-all font-medium shadow-sm">Share</button>
          </div>
        </div>
      )}
    </div>
  )
}
