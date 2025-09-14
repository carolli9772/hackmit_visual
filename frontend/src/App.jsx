import React, { useState, useEffect } from "react";
import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import Home from "./components/Home";
import Profile from "./components/Profile";
import MusicBackground from "./components/MusicBackground";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import LoginModal from "./components/LoginModal";
import API, { setAuth } from "./utils/api";

export default function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem("token") || null);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Fetch user profile when token exists
  useEffect(() => {
    if (token) {
      setAuth(token);
      API.get("/api/profile")
        .then((r) => {
          setUser(r.data.user);
        })
        .catch(() => {
          // token expired or invalid
          setUser(null);
          localStorage.removeItem("token");
          setToken(null);
        });
    }
  }, [token]);

  // Called after login (email/pw or Google)
  function onLogin(tok, userData) {
    localStorage.setItem("token", tok);
    setAuth(tok);
    setToken(tok);
    setUser(userData);
  }

  function handleLogout() {
    localStorage.removeItem("token");
    setUser(null);
    setToken(null);
    setSidebarOpen(false);
    // optional redirect
    window.location.href = "/";
  }

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-white relative">
        <MusicBackground />
        <div className="relative z-10">
          <Navbar
            user={user}
            onMenuClick={() => setSidebarOpen(true)}
            onLogout={handleLogout}
          />
          <Sidebar
            open={sidebarOpen}
            onClose={() => setSidebarOpen(false)}
            onLogout={handleLogout}
          />
          <div className="p-6">
            <Routes>
              {/* pass setUser so Profile edits update global user */}
              <Route
                path="/"
                element={<Home user={user} onLogin={onLogin} />}
              />
              <Route
                path="/profile"
                element={<Profile user={user} setUser={setUser} />}
              />
            </Routes>
          </div>
        </div>
        <LoginModal onLogin={onLogin} />
      </div>
    </BrowserRouter>
  );
}
