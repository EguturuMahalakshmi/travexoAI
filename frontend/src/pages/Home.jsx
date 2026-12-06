import React from "react";
import { useNavigate } from "react-router-dom";

function Home() {
  const navigate = useNavigate();

  return (
    <div className="home-page">
    
      <div className="home-watermark">
        Travexo AI
      </div>

      <nav className="home-navbar">
        <div className="home-logo">
          ✈️ Travexo AI
        </div>

        
      </nav>

      <main className="home-content">

        <section className="home-hero">

          <div className="home-hero-text">

            <span className="home-badge">
              ✨ AI Powered Travel Planning
            </span>

            <h1>
              Discover Your
              <span> Perfect Journey</span>
            </h1>

            <p>
              Let Travexo AI create personalized travel recommendations
              based on your budget, preferences, season and trip type.
            </p>

            <button
              className="home-start-button"
              onClick={() => navigate("/planning")}
            >
              Start Planning
              <span>→</span>
            </button>

          </div>

          <div className="home-hero-card">

            <div className="home-card-icon">
              🌍
            </div>

            <h2>
              Your Journey,
              <br />
              Your Way
            </h2>

            <p>
              Smart destinations, places to visit, hotels, restaurants,
              local foods and day-wise itineraries — all in one place.
            </p>

          </div>

        </section>

        <section className="home-features">

          <div className="home-feature-card">
            <div>🤖</div>
            <h3>AI Recommendations</h3>
            <p>
              Get destinations personalized to your travel preferences.
            </p>
          </div>

          <div className="home-feature-card">
            <div>💰</div>
            <h3>Budget Friendly</h3>
            <p>
              Plan your trip according to your available budget.
            </p>
          </div>

          <div className="home-feature-card">
            <div>🗺️</div>
            <h3>Complete Trip Plan</h3>
            <p>
              Explore places, hotels, restaurants, foods and itinerary.
            </p>
          </div>

        </section>

      </main>

    </div>
  );
}

export default Home;