import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function Planning() {
  const navigate = useNavigate();

  const [budget, setBudget] = useState("");
  const [days, setDays] = useState("");
  const [members, setMembers] = useState("");
  const [tripType, setTripType] = useState("");
  const [preference, setPreference] = useState("");
  const [season, setSeason] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();

    navigate("/recommendations", {
      state: {
        budget,
        days,
        members,
        tripType,
        preference,
        season,
      },
    });
  };

  return (
    <div className="planning-page">
      <div className="page-watermark">
  Travexo AI
</div>
      <div className="planning-container">

        <h1 className="planning-title">
          Plan Your Trip
        </h1>

        <p className="planning-subtitle">
          Tell us about your trip and let AI find the best destinations for you.
        </p>

        <form className="trip-form" onSubmit={handleSubmit}>

          {/* BUDGET */}

          <input
            className="trip-input"
            type="number"
            placeholder="Enter your budget"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
            required
          />

          {/* NUMBER OF DAYS */}

          <input
            className="trip-input"
            type="number"
            placeholder="Number of days"
            min="1"
            max="30"
            value={days}
            onChange={(e) => setDays(e.target.value)}
            required
          />

          {/* NUMBER OF MEMBERS */}

          <input
            className="trip-input"
            type="number"
            placeholder="Number of members"
            min="1"
            value={members}
            onChange={(e) => setMembers(e.target.value)}
            required
          />

          {/* TRIP TYPE */}

          <select
            className="trip-select"
            value={tripType}
            onChange={(e) => setTripType(e.target.value)}
            required
          >
            <option value="">Select Trip Type</option>
            <option value="Family Trip">Family Trip</option>
            <option value="Friends Trip">Friends Trip</option>
            <option value="Couple Trip">Couple Trip</option>
            <option value="Solo Trip">Solo Trip</option>
          </select>

          {/* PREFERENCE */}

          <select
            className="trip-select"
            value={preference}
            onChange={(e) => setPreference(e.target.value)}
            required
          >
            <option value="">Select Preference</option>
            <option value="Beach">Beach</option>
            <option value="Hill Station">Hill Station</option>
            <option value="Forest">Forest</option>
            <option value="Historical Places">Historical Places</option>
          </select>

          {/* SEASON */}

          <select
            className="trip-select"
            value={season}
            onChange={(e) => setSeason(e.target.value)}
            required
          >
            <option value="">Select Season</option>
            <option value="Summer">Summer</option>
            <option value="Winter">Winter</option>
            <option value="Monsoon">Monsoon</option>
          </select>

          {/* BUTTON */}

          <button className="find-button" type="submit">
            Find Destinations
          </button>

        </form>
      </div>
    </div>
  );
}

export default Planning;