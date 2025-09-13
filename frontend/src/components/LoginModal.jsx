import React, { useState, useEffect } from "react";
import API from "../utils/api";

export default function LoginModal({ onLogin }){
  const [visible, setVisible] = useState(false);
  useEffect(()=> {
    const btn = document.getElementById("openLogin");
    if(btn) btn.onclick = () => setVisible(true);
  }, []);
  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [name, setName] = useState("");

  async function register(){
    try {
      const res = await API.post("/api/auth/register", null, { params: { email, password: pw, name }});
      localStorage.setItem("token", res.data.access_token);
      onLogin(res.data.access_token, res.data.user);
      setVisible(false);
    } catch(e){
      alert("Register error: " + (e?.response?.data?.detail || e.message));
    }
  }
  async function login(){
    try {
      const res = await API.post("/api/auth/login", null, { params: { email, password: pw }});
      localStorage.setItem("token", res.data.access_token);
      onLogin(res.data.access_token, res.data.user);
      setVisible(false);
    } catch(e){ alert("Login error: " + (e?.response?.data?.detail || e.message)) }
  }

  if(!visible) return null;
  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center">
      <div className="bg-white p-6 rounded w-96">
        <h3 className="text-xl mb-4">Sign in / Sign up</h3>
        <input className="border p-2 w-full mb-2" value={email} onChange={e=>setEmail(e.target.value)} placeholder="email" />
        <input type="password" className="border p-2 w-full mb-2" value={pw} onChange={e=>setPw(e.target.value)} placeholder="password" />
        <input className="border p-2 w-full mb-2" value={name} onChange={e=>setName(e.target.value)} placeholder="name (register only)" />
        <div className="flex justify-between">
          <button onClick={login} className="bg-blue-600 text-white px-3 py-1 rounded">Login</button>
          <button onClick={register} className="bg-green-600 text-white px-3 py-1 rounded">Register</button>
          <button onClick={()=> setVisible(false)} className="px-3 py-1">Cancel</button>
        </div>
        <div className="mt-3 text-sm">
          <button disabled className="text-gray-500">Sign in with Google (placeholder)</button>
        </div>
      </div>
    </div>
  )
}
