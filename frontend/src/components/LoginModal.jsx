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
      const res = await API.post("/api/auth/google", { id_token });
      const { access_token, user } = res.data;

      // Save token persistently
      localStorage.setItem("token", access_token);
      setAuth(access_token);

      onLogin(access_token, user);
      setVisible(false);
    } catch (err) {
      console.error("Google login failed", err.response?.data || err.message);
      alert(
        "Google login failed: " + (err.response?.data?.detail || err.message)
      );
    }
  }

  if (!visible) return null;

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="bg-white p-6 rounded w-96">
        <h3 className="text-xl mb-4">Sign in / Sign up</h3>

        {/* Email/password form */}
        <input
          className="border p-2 w-full mb-2"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="email"
        />
        <input
          type="password"
          className="border p-2 w-full mb-2"
          value={pw}
          onChange={(e) => setPw(e.target.value)}
          placeholder="password"
        />
        <input
          className="border p-2 w-full mb-2"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="name (register only)"
        />

        <div className="flex justify-between">
          <button
            onClick={login}
            className="bg-blue-600 text-white px-3 py-1 rounded"
          >
            Login
          </button>
          <button
            onClick={register}
            className="bg-green-600 text-white px-3 py-1 rounded"
          >
            Register
          </button>
          <button onClick={() => setVisible(false)} className="px-3 py-1">
            Cancel
          </button>
        </div>

        {/* Google login */}
        <div className="mt-4 flex justify-center">
          <GoogleLogin
            onSuccess={handleGoogleLogin}
            onError={() => {
              console.log("Google login error");
              alert("Google login error");
            }}
          />
        </div>
      </div>
    </div>
  );
}
