import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function Signup() {
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const handleSignup = async (e) => {
    e.preventDefault();

    if (password !== confirmPassword) {
      alert("Passwords do not match.");
      return;
    }

    try {
      const response = await fetch(
        "https://travexoai.onrender.com/api/signup",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            name,
            email,
            password,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        alert(data.message || "Unable to create account.");
        return;
      }

      alert("Account created successfully!");

      navigate("/login");

    } catch (error) {
      console.error("Signup error:", error);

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

        <h1>Create Your Account</h1>

        <p className="login-subtitle">
          Start your journey with Travexo AI.
        </p>

        <form onSubmit={handleSignup}>

          <div className="login-field">
            <label>Name</label>

            <input
              type="text"
              placeholder="Enter your name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          </div>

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
              placeholder="Create a password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength="6"
            />
          </div>

          <div className="login-field">
            <label>Confirm Password</label>

            <input
              type="password"
              placeholder="Confirm your password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
              minLength="6"
            />
          </div>

          <button
            type="submit"
            className="login-button"
          >
            Create Account
          </button>

        </form>

        <div className="login-signup">

          <p>
            Already have an account?
          </p>

          <button
            type="button"
            className="signup-link"
            onClick={() => navigate("/login")}
          >
            Login
          </button>

        </div>

        <p className="login-footer">
          Your intelligent travel companion 🌍
        </p>

      </div>

    </div>
  );
}

export default Signup;
