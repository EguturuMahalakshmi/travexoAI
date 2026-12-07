import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function Login() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = async (e) => {
    e.preventDefault();

    try {
      const response = await fetch(
        "https://travexoai.onrender.com/api/login",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email,
            password,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        alert(data.message || "Login failed.");
        return;
      }

      alert("Login successful!");

      navigate("/home");

    } catch (error) {
      console.error("Login error:", error);

      alert(
        "Unable to connect to the server. Please make sure the backend is running."
      );
    }
  };

  return (
    <div className="login-page">

      <div className="login-watermark">
        Travexo AI
      </div>

      <div className="login-card">

        <div className="login-logo">
          ✈️
        </div>

        <h1>Welcome to Travexo AI</h1>

        <p className="login-subtitle">
          Plan smarter. Travel better.
        </p>

        <form onSubmit={handleLogin}>

          <div className="login-field">
            <label>Email</label>

            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="login-field">
            <label>Password</label>

            <input
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            className="login-button"
          >
            Login
          </button>

        </form>

        <div className="login-signup">

          <p>
            Don't have an account?
          </p>

          <button
            type="button"
            className="signup-link"
            onClick={() => navigate("/signup")}
          >
            Create an account
          </button>

        </div>

        <p className="login-footer">
          Your intelligent travel companion 🌍
        </p>

      </div>

    </div>
  );
}

export default Login;
