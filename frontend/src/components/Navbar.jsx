import React from "react";
import { Link } from "react-router-dom";

export default function Navbar({ user, onMenuClick, onLogout }){
  return (
    <div className="w-full bg-slate-900 text-white p-3 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <button onClick={onMenuClick} className="p-2 rounded hover:bg-slate-700" aria-label="Open menu">☰</button>
        <Link to="/" className="text-xl font-bold">SynestheSite</Link>
      </div>
      <div>
        {user ? (
          <div className="flex items-center gap-4">
            <Link to="/profile" className="hover:underline">{user.name || user.email}</Link>
            <button onClick={onLogout} className="bg-red-500 px-3 py-1 rounded">Logout</button>
          </div>
        ) : (
          <div className="text-sm">
            <button id="openLogin" className="bg-blue-500 px-3 py-1 rounded">Login / Sign up</button>
          </div>
        )}
      </div>
    </div>
  )
}

