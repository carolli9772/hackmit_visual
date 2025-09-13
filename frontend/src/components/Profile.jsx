import React, { useEffect, useState } from "react";
import API, { setAuth } from "../utils/api";

export default function Profile({ user }){
  const [projects, setProjects] = useState([]);
  useEffect(()=> {
    const token = localStorage.getItem("token");
    if(token) setAuth(token);
    API.get("/api/profile").then(r=> {
      setProjects(r.data.projects || []);
    }).catch(()=> {});
  }, []);
  const base = API.defaults.baseURL || "http://localhost:8000";

  return (
    <div>
      <h2 className="text-2xl font-bold mb-4">Profile</h2>
      <p>{user?.name}</p>
      <p>{user?.bio}</p>

      <h3 className="mt-6">Past art</h3>
      <div className="grid grid-cols-3 gap-4 mt-4">
        {projects.map(p => {
          const videoUrl = `${base}/api/projects/${p.id}/video`;
          return (
            <div key={p.id} className="relative border rounded overflow-hidden">
              <video
                src={videoUrl}
                muted
                width="100%"
                onMouseEnter={e=> e.target.play()}
                onMouseLeave={e=> { e.target.pause(); e.target.currentTime = 0; }}
              />
            </div>
          )
        })}
      </div>
    </div>
  )
}
