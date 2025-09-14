import React, { useState, useEffect } from "react";
import API, { setAuth } from "../utils/api";
import { GoogleLogin } from "@react-oauth/google";

export default function LoginModal({ onLogin }) {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const btn = document.getElementById("openLogin");
    if (btn) btn.onclick = () => setVisible(true);
  }, []);

  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [name, setName] = useState("");

  // ----------------------
  // Register
  // ----------------------
  async function register() {
    try {
      const res = await API.post("/api/auth/register", {
        email,
        password: pw,
        name,
      });
      const { access_token, user } = res.data;

      // Save token persistently
      localStorage.setItem("token", access_token);
      setAuth(access_token);

      onLogin(access_token, user);
      setVisible(false);
    } catch (e) {
      alert("Register error: " + (e?.response?.data?.detail || e.message));
    }
  }

  // ----------------------
  // Login
  // ----------------------
  async function login() {
    try {
      const res = await API.post("/api/auth/login", {
        email,
        password: pw,
      });
      const { access_token, user } = res.data;

      // Save token persistently
      localStorage.setItem("token", access_token);
      setAuth(access_token);

      onLogin(access_token, user);
      setVisible(false);
    } catch (e) {
      alert("Login error: " + (e?.response?.data?.detail || e.message));
    }
  }

  // ----------------------
  // Google login
  // ----------------------
  async function handleGoogleLogin(credentialResponse) {
    try {
      const id_token = credentialResponse.credential;
      console.log("Google credential received:", id_token?.slice(0, 20), "...");
      console.log("About to make POST request to /api/auth/google");

      const res = await API.post("/api/auth/google", { id_token });
      console.log("POST request successful, response:", res);

      const { access_token, user } = res.data;

      // Save token persistently
      localStorage.setItem("token", access_token);
      console.log("Google login successful:", { access_token: access_token?.slice(0, 20) + "...", user });
      setAuth(access_token);

      onLogin(access_token, user);
      setVisible(false);
    } catch (err) {
      console.error("Google login failed - Full error:", err);
      console.error("Error response:", err.response);
      console.error("Error message:", err.message);
      alert(
        "Google login failed: " + (err.response?.data?.detail || err.message)
      );
    }
  }

  if (!visible) return null;

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="bg-white/95 border border-sage/20 shadow-lg p-8 rounded-2xl w-96 max-w-md mx-4">
        <h3 className="text-2xl font-light text-plum mb-6 text-center tracking-wide">Sign in / Sign up</h3>
        <div className="w-12 h-0.5 bg-gradient-to-r from-sage via-peach to-rose mx-auto mb-6"></div>

        {/* Email/password form */}
        <input
          className="w-full p-3 mb-4 border border-sage/30 rounded-full text-plum placeholder-plum/70 focus:outline-none focus:border-sage focus:ring-2 focus:ring-sage/20 transition-all"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Email address"
        />
        <input
          type="password"
          className="w-full p-3 mb-4 border border-sage/30 rounded-full text-plum placeholder-plum/70 focus:outline-none focus:border-sage focus:ring-2 focus:ring-sage/20 transition-all"
          value={pw}
          onChange={(e) => setPw(e.target.value)}
          placeholder="Password"
        />
        <input
          className="w-full p-3 mb-6 border border-sage/30 rounded-full text-gray-700 placeholder-gray-500 focus:outline-none focus:border-sage focus:ring-2 focus:ring-sage/20 transition-all"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Full name (for registration only)"
        />

        <div className="flex flex-col gap-3 mb-6">
          <button
            onClick={login}
            className="w-full bg-gradient-to-r from-[#B8D8BA] to-[#D9DBBC] text-plum px-6 py-3 rounded-full hover:from-[#B8D8BA]/90 hover:to-[#D9DBBC]/90 transition-all font-medium shadow-sm"
          >
            Login
          </button>
          <button
            onClick={register}
            className="w-full bg-gradient-to-r from-[#D9DBBC] to-[#FCDDBC] text-plum px-6 py-3 rounded-full hover:from-[#D9DBBC]/90 hover:to-[#FCDDBC]/90 transition-all font-medium shadow-sm"
          >
            Register
          </button>
          <button
            onClick={() => setVisible(false)}
            className="w-full text-plum/70 hover:text-plum px-6 py-2 rounded-full transition-colors font-light"
          >
            Cancel
          </button>
        </div>

        {/* Divider */}
        <div className="flex items-center mb-4">
          <div className="flex-1 h-px bg-gray-300"></div>
          <span className="px-3 text-sm text-plum/70 font-light">or continue with</span>
          <div className="flex-1 h-px bg-gray-300"></div>
        </div>

        {/* Google login */}
        <div className="flex justify-center">
          <GoogleLogin
            onSuccess={handleGoogleLogin}
            onError={(error) => {
              console.error("Google login error:", error);
              alert("Google login error");
            }}
            type="standard"
            theme="outline"
            size="large"
            text="signin_with"
            shape="rectangular"
            logo_alignment="left"
            width="280"
            locale="en"
            click_listener={() => {}}
          />
        </div>
      </div>
    </div>
  );
}
