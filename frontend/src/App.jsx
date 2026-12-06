import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import TravelBackground from "./components/TravelBackground";
import Login from "./pages/Login";
import Home from "./pages/Home";
import Signup from "./pages/Signup";
import Planning from "./pages/Planning";
import Recommendation from "./pages/Recommendation";
import DestinationDetails from "./pages/DestinationDetails";

function App() {
  return (
    <BrowserRouter>
       <TravelBackground />
      <Routes>

        <Route
          path="/"
          element={<Navigate to="/login" replace />}
        />

        <Route
          path="/login"
          element={<Login />}

        />
        <Route
  path="/signup"
  element={<Signup />}
/>

        <Route
          path="/home"
          element={<Home />}
        />
       
        <Route
          path="/planning"
          element={<Planning />}
        />

        <Route
          path="/recommendations"
          element={<Recommendation />}
        />

        <Route
          path="/destination-details"
          element={<DestinationDetails />}
        />

      </Routes>
    </BrowserRouter>
  );
}

export default App;