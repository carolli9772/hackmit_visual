import React from "react";
import { Link } from "react-router-dom";

export default function Navbar({ user, onMenuClick, onLogout }){
  return (
    <div className="w-full bg-gradient-to-r from-[#B8D8BA] via-[#D9DBBC] to-[#FCDDBC] border-b border-sage/30 text-plum p-4 flex items-center justify-between shadow-sm">
      <div className="flex items-center gap-3">
        <button onClick={onMenuClick} className="p-2 rounded hover:bg-black/10 transition-colors text-plum" aria-label="Open menu">☰</button>
        <Link to="/" className="text-xl font-light text-plum tracking-wide">SynestheSite</Link>
      </div>
      <div>
        {user ? (
          <div className="flex items-center gap-4">
            <Link to="/profile" className="hover:text-[#EF959D] transition-colors font-light text-plum">{user.name || user.email}</Link>
            <button onClick={onLogout} className="bg-black/10 text-plum px-4 py-2 rounded-full hover:bg-[#EF959D] hover:text-white transition-all font-medium border border-black/20">Logout</button>
          </div>
        ) : (
          <div className="text-sm">
            <button id="openLogin" className="bg-[#69585F] text-white px-6 py-2 rounded-full hover:bg-[#69585F]/90 transition-all font-medium shadow-sm">Login / Sign up</button>
          </div>
        )}
      </div>
    </div>
  )
}

