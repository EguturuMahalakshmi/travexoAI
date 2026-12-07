import React, { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

function Recommendation() {
  const navigate = useNavigate();
  const location = useLocation();

  const tripData = location.state || {};

  const [destinations, setDestinations] = useState([]);
  const [destinationImages, setDestinationImages] = useState({});
  const [loading, setLoading] = useState(true);
  const [loadingImages, setLoadingImages] = useState(true);
  const [error, setError] = useState("");

  // Fetch recommendations from Flask backend
  useEffect(() => {
    const fetchRecommendations = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await fetch(
          "https://travexoai.onrender.com/api/recommend",
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              budget: Number(tripData.budget) || 0,
              members: Number(tripData.members) || 1,
              male_count: Number(tripData.maleCount) || 0,
              female_count: Number(tripData.femaleCount) || 0,
              trip_type: tripData.tripType || "",
              preference: tripData.preference || "",
              season: tripData.season || "",
            }),
          }
        );

        if (!response.ok) {
          throw new Error("Failed to fetch recommendations");
        }

        const data = await response.json();

        setDestinations(data.recommendations || []);
      } catch (error) {
        console.error("Recommendation error:", error);
        setError("Unable to load recommendations.");
      } finally {
        setLoading(false);
      }
    };

    fetchRecommendations();
  }, [tripData]);

  // Fetch Pexels images for recommended destinations
  useEffect(() => {
    const fetchImages = async () => {
      if (destinations.length === 0) {
        setLoadingImages(false);
        return;
      }

      setLoadingImages(true);

      try {
        const imageResults = await Promise.all(
          destinations.map(async (destination) => {
            try {
              const response = await fetch(
                `https://travexoai.onrender.com/api/image/${encodeURIComponent(
                  destination.name
                )}`
              );

              const data = await response.json();

              return {
                name: destination.name,
                image: data.image,
              };
            } catch (error) {
              console.error(
                `Failed to load image for ${destination.name}`,
                error
              );

              return {
                name: destination.name,
                image: null,
              };
            }
          })
        );

        const images = {};

        imageResults.forEach((result) => {
          images[result.name] = result.image;
        });

        setDestinationImages(images);
      } finally {
        setLoadingImages(false);
      }
    };

    fetchImages();
  }, [destinations]);

  const handleViewDetails = (destination) => {
    navigate("/destination-details", {
      state: {
        destination,
        tripData,
      },
    });
  };

  return (
    <div className="recommendation-page">
      <div className="page-watermark">
    Travexo AI
  </div>

      <div className="recommendation-header">
        <h1>Recommended Destinations</h1>

        <p>
          Based on your trip preferences, here are some destinations you may
          enjoy.
        </p>

        {tripData.budget && (
          <div className="trip-summary">
            <span>💰 Budget: ₹{tripData.budget}</span>
            <span>👥 Members: {tripData.members}</span>
            <span>🧳 Trip: {tripData.tripType}</span>
            <span>🌿 Preference: {tripData.preference}</span>
            <span>☀️ Season: {tripData.season}</span>
          </div>
        )}
      </div>

      {loading && (
        <div className="image-loading">
          Finding the best destinations for you...
        </div>
      )}
      {error && destinations.length === 0 && (
  <div className="image-loading">
    {error}
  </div>
)}
      

      {!loading && !error && destinations.length === 0 && (
        <div className="image-loading">
          No matching destinations found. Try different trip preferences.
        </div>
      )}

      {!loading && destinations.length > 0 && (
        <div className="destination-grid">
          {destinations.map((destination) => (
            <div
              className="recommendation-card"
              key={destination.destination_id}
            >
              <div className="destination-image">
                {loadingImages ? (
                  <div className="image-loading">
                    Loading image...
                  </div>
                ) : destinationImages[destination.name] ? (
                  <img
                    src={destinationImages[destination.name]}
                    alt={destination.name}
                  />
                ) : (
                  <div className="image-loading">
                    Image unavailable
                  </div>
                )}
              </div>

              <div className="destination-content">
                <div className="destination-title-row">
                  <h2>{destination.name}</h2>
                  <span className="rating">⭐ 4.8</span>
                </div>

                <p>{destination.description}</p>

                <div className="destination-cost">
                  <span>State</span>
                  <strong>{destination.state}</strong>
                </div>

                <button
                  className="details-button"
                  onClick={() => handleViewDetails(destination)}
                >
                  View Details
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      <button
        className="back-button"
        onClick={() => navigate("/planning")}
      >
        ← Back to Planning
      </button>
    </div>
  );
}

export default Recommendation;
