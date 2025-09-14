import React, { useState } from "react";
import API, { setAuth } from "../utils/api";

export default function ProjectCreator(){
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [project, setProject] = useState(null);
  const [videoUrl, setVideoUrl] = useState(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [progress, setProgress] = useState(0);
  const [websocket, setWebsocket] = useState(null);

  async function upload(){
    if(!file) return alert("Choose a file");
    setStatus("Uploading audio...");
    setIsGenerating(false);
    setProgress(0);
    setVideoUrl(null);
    const form = new FormData();
    form.append("file", file);
    try {
      const token = localStorage.getItem("token");
      if(token) setAuth(token);
      const res = await API.post("/api/projects/upload", form, { headers: {'Content-Type':'multipart/form-data'} });
      setProject(res.data);
      setStatus("Uploaded, generating art...");
      setIsGenerating(true);
      setProgress(0);

      // Connect to WebSocket for progress updates
      const ws = new WebSocket(`ws://localhost:8000/ws/progress/${res.data.project_id}`);
      setWebsocket(ws);

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'progress') {
          setProgress(data.progress);
        } else if (data.type === 'error') {
          setStatus(`Error: ${data.message}`);
          setIsGenerating(false);
        }
      };

      ws.onerror = () => {
        setStatus("Connection error");
        setIsGenerating(false);
      };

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
      setIsGenerating(false);
      setProgress(100);

      // Close WebSocket
      if (ws) {
        ws.close();
        setWebsocket(null);
      }
    } catch(err){
      console.error(err);
      setStatus("Error: " + (err?.response?.data?.detail || err.message));
      setIsGenerating(false);
      setProgress(0);

      // Close WebSocket on error
      if (websocket) {
        websocket.close();
        setWebsocket(null);
      }
    }
  }

  return (
    <div className="mt-8 bg-white border border-sage/20 p-8 rounded-2xl" style={{boxShadow: '0 0 30px rgba(184, 216, 186, 0.4), 0 0 60px rgba(217, 219, 188, 0.3), 0 0 90px rgba(252, 221, 188, 0.2)'}}>
      <div className="text-center">
        <label className="block text-plum font-medium mb-6 tracking-wide">Upload a music file.</label>
        <div className="flex flex-col gap-4">
          <div>
            <input
              type="file"
              accept="audio/*"
              onChange={e=> setFile(e.target.files[0])}
              id="file-input"
              className="hidden"
            />
            <label
              htmlFor="file-input"
              className="block w-full text-center bg-gradient-to-r from-[#B8D8BA] to-[#D9DBBC] text-plum px-8 py-3 rounded-full hover:from-[#B8D8BA]/90 hover:to-[#D9DBBC]/90 transition-all font-medium tracking-wide cursor-pointer shadow-md"
            >
              {file ? file.name : "Choose File"}
            </label>
          </div>
          <div>
            <button
              onClick={upload}
              className="w-full bg-gradient-to-r from-[#D9DBBC] to-[#FCDDBC] text-plum px-8 py-3 rounded-full hover:from-[#D9DBBC]/90 hover:to-[#FCDDBC]/90 hover:shadow-lg hover:scale-105 transition-all font-medium tracking-wide disabled:opacity-50 disabled:cursor-not-allowed shadow-md"
              disabled={!file}
            >
              Generate Art
            </button>
          </div>
        </div>
      </div>
      {status && <p className="mt-4 text-sm text-plum font-medium text-center">{status}</p>}

      {/* Progress bar */}
      {isGenerating && (
        <div className="mt-4">
          <div className="flex justify-between text-xs text-plum mb-1">
            <span>Generating...</span>
            <span>{Math.round(progress)}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-sage via-cream to-peach rounded-full transition-all duration-300 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}

      {videoUrl && (
        <div className="mt-8 text-center">
          <video src={videoUrl} controls loop className="rounded-xl shadow-md mx-auto" style={{maxWidth: '100%', width: '400px'}} />
          <div className="mt-4 flex gap-3 justify-center">
            <a className="bg-[#B8D8BA] text-plum px-6 py-2 rounded-full hover:bg-[#B8D8BA]/90 transition-all font-medium shadow-sm" href={videoUrl} download>Download</a>
            <button className="bg-[#FCDDBC] text-plum px-6 py-2 rounded-full hover:bg-[#FCDDBC]/90 transition-all font-medium shadow-sm">Share</button>
          </div>
        </div>
      )}
    </div>
  )
}
