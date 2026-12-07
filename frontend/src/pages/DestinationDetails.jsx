import React, { useEffect, useRef, useState } from "react";

import { useLocation, useNavigate } from "react-router-dom";

function DestinationDetails() {
  const location = useLocation();
  const navigate = useNavigate();

  const destination = location.state?.destination;
  const tripData = location.state?.tripData;

  const totalDays = Number(tripData?.days) || 3;

  const [hotels, setHotels] = useState([]);
  const [places, setPlaces] = useState([]);
  const [restaurants, setRestaurants] = useState([]);
  const [localFoods, setLocalFoods] = useState([]);

  const [destinationImage, setDestinationImage] = useState(
    "/images/destinations/default.jpg"
  );

  const [hotelImages, setHotelImages] = useState({});
  const [loadedHotelImages, setLoadedHotelImages] = useState({});
  const hotelImageRequestedRef = useRef(new Set());
  const [placeImages, setPlaceImages] = useState({});
  const [restaurantImages, setRestaurantImages] = useState({});
  const [loadingHotels, setLoadingHotels] = useState(true);
  const [loadingPlaces, setLoadingPlaces] = useState(true);

  const [hotelError, setHotelError] = useState("");
  const [placeError, setPlaceError] = useState("");
  const preference =
  (tripData?.preference || "").trim().toLowerCase();
  const loadHotelImage = async (hotel) => {
  if (
    !hotel?.name ||
    hotelImageRequestedRef.current.has(hotel.name)
  ) {
    return;
  }

  hotelImageRequestedRef.current.add(hotel.name);

  if (loadedHotelImages[hotel.name]) {
    return;
  }

  setLoadedHotelImages((prev) => ({
    ...prev,
    [hotel.name]: true,
  }));

  try {
    const response = await fetch(
      `https://travexoai.onrender.com/api/hotel-image/${encodeURIComponent(
        hotel.name
      )}?destination=${encodeURIComponent(
        destination?.name || ""
      )}`
    );

    if (!response.ok) {
      return;
    }

    const data = await response.json();

    if (data.image) {
      setHotelImages((prev) => ({
        ...prev,
        [hotel.name]: data.image,
      }));
    }
  } catch (error) {
    console.error(
      `Hotel image error for ${hotel.name}:`,
      error
    );
  }
};
const getSafetyTips = () => {

  if (preference === "beach") {
    return [
      "🌊 Swim only in designated and safe swimming areas.",
      "🌦️ Check weather and sea conditions before going to the beach.",
      "🧴 Use sunscreen and stay hydrated, especially during daytime.",
      "📱 Keep phones, wallets and other valuables secure near the beach.",
      "🚩 Follow lifeguard instructions and avoid entering the sea when warning flags are displayed."
    ];
  }

  if (preference === "hill station") {
    return [
      "🌫️ Drive carefully in foggy and low-visibility mountain roads.",
      "🥾 Wear proper footwear while walking on hilly or slippery paths.",
      "🌧️ Check weather conditions before visiting waterfalls and viewpoints.",
      "🚗 Avoid speeding on sharp curves and steep roads.",
      "🧥 Carry warm clothing because temperatures can change quickly in hill areas."
    ];
  }

  if (preference === "forest") {
    return [
      "🌧️ Check rainfall and weather conditions before entering forest areas.",
      "🥾 Stay on marked trails and avoid walking into unknown areas.",
      "🦌 Do not approach or feed wild animals.",
      "💧 Carry sufficient drinking water during nature walks.",
      "📵 Avoid travelling alone in remote forest areas and follow local guidelines."
    ];
  }

  if (preference === "historical places") {
    return [
      "🎒 Keep your belongings secure in crowded monuments and tourist areas.",
      "☀️ Carry water and stay hydrated during long outdoor visits.",
      "👟 Wear comfortable footwear because historical sites may require extensive walking.",
      "🚧 Do not enter restricted or protected areas of monuments.",
      "📸 Follow photography rules and instructions provided at historical sites."
    ];
  }

  return [
    "📱 Keep your phone charged and carry a power bank.",
    "🪪 Carry a valid ID proof and keep important documents safely.",
    "💰 Keep valuables secure while travelling.",
    "🌦️ Check local weather conditions before outdoor activities.",
    "🚨 Keep important emergency contact numbers available."
  ];
};

const safetyTips = getSafetyTips();
  
  const fetchedDestinationRef = useRef("");

  // --------------------------------------------------
  // FETCH ONLINE HOTELS AND PLACES
  // --------------------------------------------------

  useEffect(() => {
    if (!destination?.name) {
      setLoadingHotels(false);
      setLoadingPlaces(false);
      return;
    } 
    const fetchKey = `${destination.name}|${tripData?.preference || ""}`;

if (fetchedDestinationRef.current === fetchKey) {
  return;
}

fetchedDestinationRef.current = fetchKey;
    const fetchOnlineTravelData = async () => {
      console.log(
  ">>> FETCH ONLINE TRAVEL:",
  destination.name,
  "| preference:",
  tripData?.preference
);
      try {
        setLoadingHotels(true);
        setLoadingPlaces(true);

        setHotelError("");
        setPlaceError("");

        const response = await fetch(
  `https://travexoai.onrender.com/api/online-travel/${encodeURIComponent(
    destination.name
  )}?preference=${encodeURIComponent(
    tripData?.preference || ""
  )}`
);

        if (!response.ok) {
          throw new Error(
            "Failed to fetch online travel data"
          );
        }

        const data = await response.json();
        console.log(">>> ONLINE TRAVEL RESPONSE:", data);
        setHotels(data.hotels || []);
        setRestaurants(data.restaurants || []);
        setPlaces(data.places || []);
        setLocalFoods(data.local_foods || []);
        console.log(
  ">>> SETTING PLACES:",
  data.places?.length
);
      } catch (error) {
        console.error(
          "Online travel data error:",
          error
        );

        setHotelError(
          "Unable to load online hotels."
        );

        setPlaceError(
          "Unable to load online visiting places."
        );
      } finally {
        console.log(">>> ONLINE TRAVEL FINISHED");
        setLoadingHotels(false);
        setLoadingPlaces(false);
      }
    };

    fetchOnlineTravelData();
  }, [destination]);

  // --------------------------------------------------
  // FETCH DESTINATION IMAGE
  // --------------------------------------------------

  useEffect(() => {
    if (!destination?.name) {
      return;
    }

    const fetchDestinationImage = async () => {
      try {
        const response = await fetch(
          `https://travexoai.onrender.com/api/image/${encodeURIComponent(
            destination.name
          )}`
        );

        if (!response.ok) {
          return;
        }

        const data = await response.json();

        if (data.image) {
          setDestinationImage(data.image);
        }
      } catch (error) {
        console.error(
          "Destination image error:",
          error
        );
      }
    };

    fetchDestinationImage();
  }, [destination]);

  // --------------------------------------------------
  // FETCH HOTEL IMAGES
  // --------------------------------------------------

// ==================================================
// FETCH RESTAURANT IMAGES
// ==================================================
useEffect(() => {
  if (
    restaurants.length === 0 ||
    !destination?.name
  ) {
    return;
  }

  const fetchRestaurantImages = async () => {
    const imageResults = {};

    // Load only 3 restaurant images at a time
    for (let i = 0; i < restaurants.length; i += 3) {
      const batch = restaurants.slice(i, i + 3);

      await Promise.all(
        batch.map(async (restaurant) => {
          try {
            const response = await fetch(
              `https://travexoai.onrender.com/api/restaurant-image/${encodeURIComponent(
                restaurant.name
              )}?destination=${encodeURIComponent(
                destination.name
              )}`
            );

            if (!response.ok) {
              return;
            }

            const data = await response.json();

            if (data.image) {
              imageResults[restaurant.name] = data.image;
            }
          } catch (error) {
            console.error(
              `Restaurant image error for ${restaurant.name}:`,
              error
            );
          }
        })
      );

      // Update UI after every 3 images
      setRestaurantImages({
        ...imageResults
      });
    }
  };

  fetchRestaurantImages();
}, [restaurants, destination]);
  // --------------------------------------------------
  // FETCH PLACE IMAGES
  // --------------------------------------------------

  useEffect(() => {
    if (
      places.length === 0 ||
      !destination?.name
    ) {
      return;
    }

    const fetchPlaceImages = async () => {
      const imageResults = {};

      await Promise.all(
        places.map(async (place) => {
          try {
            const response = await fetch(
              `https://travexoai.onrender.com/api/place-image/${encodeURIComponent(
                place.name
              )}?destination=${encodeURIComponent(
                destination.name
              )}`
            );

            if (!response.ok) {
              return;
            }

            const data = await response.json();

            if (data.image) {
              imageResults[place.name] =
                data.image;
            }
          } catch (error) {
            console.error(
              `Place image error for ${place.name}:`,
              error
            );
          }
        })
      );

      setPlaceImages(imageResults);
    };


    fetchPlaceImages();
  }, [places, destination]);

  // --------------------------------------------------
  // DESTINATION NOT FOUND
  // --------------------------------------------------

  if (!destination) {
    return (
      <div className="details-page">
         <div className="page-watermark">
    Travexo AI
  </div>
        <div className="details-container">

          <h1>Destination Not Found</h1>

          <p>
            Please go back and select a destination.
          </p>

          <button
            className="back-button"
            onClick={() =>
              navigate("/recommendations")
            }
          >
            ← Back to Recommendations
          </button>

        </div>
      </div>
    );
  }

  // --------------------------------------------------
  // MAIN PAGE
  // --------------------------------------------------

  return (
    <div className="details-page">
      <div className="page-watermark">
      Travexo AI
    </div>
      <div className="details-container">

        {/* BACK BUTTON */}

        <button
          className="back-button"
          onClick={() =>
            navigate("/recommendations")
          }
        >
          ← Back to Recommendations
        </button>

        {/* DESTINATION HEADER */}

        <div className="details-header">

          <h1>
            {destination.name}
          </h1>

          <p>
            {destination.state}
          </p>

        </div>

        {/* DESTINATION IMAGE */}

        <div className="details-image">

          <img
            src={destinationImage}
            alt={destination.name}
            onError={(e) => {
              e.target.src =
                "/images/destinations/default.jpg";
            }}
          />

        </div>

        {/* DETAILS CONTENT */}

        <div className="details-content">

          {/* ABOUT */}

          <h2>
            About {destination.name}
          </h2>

          <p>
            {destination.description}
          </p>
          {/* TRIP INFORMATION */}

<div className="trip-info">

  <span>
    🧳 {tripData?.tripType || destination.trip_type}
  </span>

  <span>
    🌿 {tripData?.preference || destination.preference}
  </span>

  <span>
    ☀️ {tripData?.season || destination.best_season}
  </span>

</div>
        

          {/* USER TRIP */}

          {tripData && (
            <div className="selected-trip">

              <h2>Your Trip</h2>

              <p>
                💰 Budget: ₹{tripData.budget}
              </p>

              <p>
                👥 Members: {tripData.members}
              </p>

              <p>
                🧳 Trip Type: {tripData.tripType}
              </p>

              <p>
                🌿 Preference: {tripData.preference}
              </p>

              <p>
                ☀️ Season: {tripData.season}
              </p>

            </div>
          )}
           <div className="budget-breakdown">

  <h2>💰 Budget Breakdown</h2>

  <p>
    🏨 Accommodation: ₹{Math.round(
      Number(tripData?.budget || 0) * 0.40
    )}
  </p>

  <p>
    🍽️ Food: ₹{Math.round(
      Number(tripData?.budget || 0) * 0.20
    )}
  </p>

  <p>
    🚗 Transportation: ₹{Math.round(
      Number(tripData?.budget || 0) * 0.20
    )}
  </p>

  <p>
    🎟️ Activities & Sightseeing: ₹{Math.round(
      Number(tripData?.budget || 0) * 0.15
    )}
  </p>

  <p>
    🛍️ Miscellaneous: ₹{Math.round(
      Number(tripData?.budget || 0) * 0.05
    )}
  </p>

  <h3>
    Total Estimated Cost: ₹{Number(
      tripData?.budget || 0
    )}
  </h3>

</div>
{/* ==================================================
    HOTELS
================================================== */}

<div className="hotels-section">

  <h2>
    🏨 Hotels Near {destination.name}
  </h2>

  {loadingHotels ? (

    <p>
      Finding hotels near {destination.name}...
    </p>

  ) : hotelError ? (

    <p>
      {hotelError}
    </p>

  ) : hotels.length === 0 ? (

    <p>
      No nearby hotels found online.
    </p>

  ) : (

    <div className="hotels-grid">

      {hotels.map((hotel, index) => (

        <div
          className="hotel-card"
          key={
            hotel.name ||
            `hotel-${index}`
          }
        >

          <div className="hotel-image">
  <img
    src={
      hotelImages[hotel.name] ||
      "/images/destinations/default.jpg"
    }
    alt={hotel.name}
    loading="lazy"
    ref={(img) => {
      if (!img || loadedHotelImages[hotel.name]) return;

      const observer = new IntersectionObserver(
        (entries) => {
          if (entries[0].isIntersecting) {
            loadHotelImage(hotel);
            observer.disconnect();
          }
        },
        {
          rootMargin: "200px",
        }
      );

      observer.observe(img);
    }}
    onError={(e) => {
      e.target.src =
        "/images/destinations/default.jpg";
    }}
  />
</div>
          <div className="hotel-content">

            <h3>
              {hotel.name}
            </h3>

            {hotel.distance !== undefined && (
              <p>
                📍 {hotel.distance} km away
              </p>
            )}

            {hotel.address && (
              <p>
                📌 {hotel.address}
              </p>
            )}

            {hotel.website && (
              <p>
                🌐{" "}
                <a
                  href={hotel.website}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Official Website
                </a>
              </p>
            )}

            <button
              className="hotel-button"
              onClick={() => {

                const mapQuery =
                  `${hotel.name}, ${destination.name}, India`;

                const mapUrl =
                  `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
                    mapQuery
                  )}`;

                window.open(
                  mapUrl,
                  "_blank"
                );

              }}
            >
              View on Map
            </button>

          </div>

        </div>

      ))}

    </div>

  )}

</div>    
 {/* ==================================================
    RESTAURANTS
================================================== */}

<div className="restaurants-section">

  <h2>
    🍽️ Restaurants Near {destination.name}
  </h2>

  {restaurants.length === 0 ? (
    <p>
      No nearby restaurants found online.
    </p>
  ) : (
    <div className="restaurants-grid">

      {restaurants.map((restaurant, index) => (

        <div
          className="restaurant-card"
          key={
            restaurant.name ||
            `restaurant-${index}`
          }
        >
          <div className="restaurant-image">

  <img
    src={
      restaurantImages[restaurant.name] ||
      "/images/destinations/default.jpg"
    }
    alt={restaurant.name}
    onError={(e) => {
      e.target.src =
        "/images/destinations/default.jpg";
    }}
  />

</div>
          <div className="restaurant-content">

            <h3>
              {restaurant.name}
            </h3>

            {restaurant.distance !== undefined && (
              <p>
                📍 {restaurant.distance} km away
              </p>
            )}

            {restaurant.address && (
              <p>
                📌 {restaurant.address}
              </p>
            )}

            {restaurant.website && (
              <p>
                🌐{" "}
                <a
                  href={restaurant.website}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Official Website
                </a>
              </p>
            )}

            <button
              className="restaurant-button"
              onClick={() => {

                const mapQuery =
                  `${restaurant.name}, ${destination.name}, India`;

                const mapUrl =
                  `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
                    mapQuery
                  )}`;

                window.open(
                  mapUrl,
                  "_blank"
                );
              }}
            >
              View on Map
            </button>

          </div>

        </div>

      ))}

    </div>
  )}

</div>

{/* ==================================================
    LOCAL FOODS
================================================== */}

<div className="local-foods-section">

  <h2>
    🍲 Local Foods of {destination.name}
  </h2>

  {localFoods.length === 0 ? (
    <p>
      No local food information available.
    </p>
  ) : (
    <div className="local-foods-grid">

      {localFoods.map((food, index) => (

        <div
          className="local-food-card"
          key={
            food.food_id ||
            `food-${index}`
          }
        >

          <div className="local-food-content">

            <h3>
              {food.food_name}
            </h3>

            {food.description && (
              <p>
                {food.description}
              </p>
            )}

          </div>

        </div>

      ))}

    </div>
  )}

</div>
{/* ==================================================
    DAY-WISE ITINERARY
================================================== */}

<div className="itinerary-section">

  <h2>
    🗓️ {totalDays}-Day Itinerary
  </h2>

  {places.length === 0 ? (

    <p>
      No visiting places available for itinerary.
    </p>

  ) : (

    <>
      {Array.from(
        { length: totalDays },
        (_, dayIndex) => {

          const place = places[dayIndex];

          const isFirstDay = dayIndex === 0;
          const isLastDay = dayIndex === totalDays - 1;

const preference =
  (tripData?.preference || "")
    .trim()
    .toLowerCase();

let activities = [];

if (preference === "forest") {

  activities = [
    {
      title: "Arrival & Nature Walk",
      text: place
        ? `Arrive at ${destination.name}, check in to your hotel and take a relaxing nature walk around ${place.name}.`
        : `Arrive at ${destination.name}, check in to your hotel and explore the surrounding natural areas.`
    },
    {
      title: "Waterfalls & Scenic Views",
      text: place
        ? `Visit ${place.name} and enjoy the waterfalls, greenery and beautiful natural scenery.`
        : `Explore the famous waterfalls and scenic viewpoints around ${destination.name}.`
    },
    {
      title: "Caves & Nature Exploration",
      text: place
        ? `Explore ${place.name} and enjoy a memorable cave and nature exploration experience.`
        : `Discover the caves and natural attractions around ${destination.name}.`
    },
    {
      title: "Photography & Viewpoints",
      text: place
        ? `Visit ${place.name} and capture beautiful photographs of the surrounding forests, hills and landscapes.`
        : `Explore scenic viewpoints and capture photographs of the natural beauty around ${destination.name}.`
    },
    {
      title: "Local Culture & Nature",
      text: place
        ? `Visit ${place.name} and experience the local surroundings, natural beauty and culture of the region.`
        : `Spend the day experiencing the local culture and natural surroundings of ${destination.name}.`
    },
    {
      title: "Relaxed Nature Day",
      text: place
        ? `Visit ${place.name} and enjoy a peaceful day surrounded by greenery, waterfalls and fresh mountain air.`
        : `Enjoy a relaxed day exploring the peaceful natural surroundings of ${destination.name}.`
    },
    {
      title: "Hidden Natural Spots",
      text: place
        ? `Explore ${place.name} and discover the lesser-known natural beauty around ${destination.name}.`
        : `Discover lesser-known forests, viewpoints and natural attractions around ${destination.name}.`
    },
    {
      title: "Adventure & Exploration",
      text: place
        ? `Explore ${place.name} and enjoy an adventurous experience surrounded by nature.`
        : `Spend the day exploring adventurous nature trails and scenic locations.`
    },
    {
      title: "Final Nature Sightseeing",
      text: place
        ? `Visit ${place.name} and enjoy one final memorable experience in the natural beauty of ${destination.name}.`
        : `Enjoy one final sightseeing experience among the natural attractions of ${destination.name}.`
    },
    {
      title: "Departure",
      text: `Complete your final sightseeing, check out from the hotel and begin your return journey.`
    }
  ];

} else if (preference === "beach") {

  activities = [
    {
      title: "Arrival & Beach Walk",
      text: place
        ? `Arrive at ${destination.name}, check in and enjoy a relaxing visit to ${place.name}.`
        : `Arrive at ${destination.name}, check in and explore the nearby beach area.`
    },
    {
      title: "Beach Exploration",
      text: place
        ? `Visit ${place.name} and enjoy the beach, sea views and surrounding coastal scenery.`
        : `Explore the popular beaches and coastal attractions around ${destination.name}.`
    },
    {
      title: "Water Activities",
      text: place
        ? `Visit ${place.name} and enjoy suitable beach activities and beautiful coastal views.`
        : `Spend the day enjoying the beach and available water activities.`
    },
    {
      title: "Sunset & Photography",
      text: place
        ? `Visit ${place.name} and capture beautiful photographs of the coastline and sunset views.`
        : `Enjoy the sunset and capture memorable photographs along the coast.`
    },
    {
      title: "Local Life & Seafood",
      text: place
        ? `Explore ${place.name} and experience the local coastal culture, food and surroundings.`
        : `Explore local markets and enjoy the coastal food and culture of ${destination.name}.`
    },
    {
      title: "Relaxed Beach Day",
      text: place
        ? `Spend a relaxing day at ${place.name} and enjoy the sea breeze and coastal scenery.`
        : `Enjoy a peaceful day at the beach and relax by the sea.`
    },
    {
      title: "Hidden Coastal Spots",
      text: place
        ? `Explore ${place.name} and discover beautiful lesser-known coastal locations.`
        : `Discover quieter beaches and scenic coastal spots around ${destination.name}.`
    },
    {
      title: "Coastal Exploration",
      text: place
        ? `Visit ${place.name} and explore the surrounding coastline and local attractions.`
        : `Explore the coastline and nearby attractions at your own pace.`
    },
    {
      title: "Final Beach Sightseeing",
      text: place
        ? `Visit ${place.name} and enjoy one final memorable beach experience.`
        : `Enjoy one final relaxing experience along the coast.`
    },
    {
      title: "Departure",
      text: `Complete your final sightseeing, check out from the hotel and begin your return journey.`
    }
  ];

} else if (preference === "hill station") {

  activities = [
    {
      title: "Arrival & Local Exploration",
      text: `Arrive at ${destination.name}, check in to your hotel and explore the nearby hill areas.`
    },
    {
      title: "Scenic Hills & Viewpoints",
      text: place
        ? `Visit ${place.name} and enjoy the beautiful mountain scenery and panoramic views.`
        : `Explore scenic viewpoints around ${destination.name}.`
    },
    {
      title: "Waterfalls & Nature",
      text: place
        ? `Visit ${place.name} and enjoy the waterfalls, greenery and peaceful mountain surroundings.`
        : `Explore waterfalls and natural attractions around ${destination.name}.`
    },
    {
      title: "Photography & Sightseeing",
      text: place
        ? `Visit ${place.name} and capture memorable photographs of the hills and surrounding landscapes.`
        : `Explore scenic locations and capture beautiful photographs.`
    },
    {
      title: "Local Culture & Markets",
      text: place
        ? `Explore ${place.name} and experience the local culture, markets and mountain lifestyle.`
        : `Explore local markets and experience the culture of ${destination.name}.`
    },
    {
      title: "Relaxed Mountain Day",
      text: place
        ? `Visit ${place.name} and enjoy a peaceful day surrounded by hills and greenery.`
        : `Enjoy a relaxed day in the scenic mountain surroundings.`
    },
    {
      title: "Hidden Scenic Spots",
      text: place
        ? `Explore ${place.name} and discover lesser-known scenic locations around ${destination.name}.`
        : `Discover hidden scenic spots around ${destination.name}.`
    },
    {
      title: "Adventure & Exploration",
      text: place
        ? `Explore ${place.name} and enjoy an adventurous experience in the hills.`
        : `Spend the day exploring nature trails and adventure locations.`
    },
    {
      title: "Final Mountain Sightseeing",
      text: place
        ? `Visit ${place.name} and enjoy one final memorable mountain experience.`
        : `Enjoy one final sightseeing experience around ${destination.name}.`
    },
    {
      title: "Departure",
      text: `Complete your final sightseeing, check out from the hotel and begin your return journey.`
    }
  ];

} else {

  activities = [
    {
      title: "Arrival & Local Exploration",
      text: `Arrive at ${destination.name}, check in to your hotel and explore the nearby local area.`
    },
    {
      title: "Sightseeing & Exploration",
      text: place
        ? `Visit ${place.name} and explore the destination's popular attractions.`
        : `Explore the popular attractions around ${destination.name}.`
    },
    {
      title: "Local Culture & Heritage",
      text: place
        ? `Discover ${place.name} and experience the local culture and heritage.`
        : `Explore the cultural attractions of ${destination.name}.`
    },
    {
      title: "Photography & Sightseeing",
      text: place
        ? `Visit ${place.name} and capture memorable photographs.`
        : `Explore scenic locations around ${destination.name}.`
    },
    {
      title: "Local Life & Markets",
      text: place
        ? `Explore ${place.name} and experience the surrounding local life and markets.`
        : `Explore local markets and traditional areas.`
    },
    {
      title: "Relaxed Sightseeing",
      text: place
        ? `Visit ${place.name} and enjoy a relaxed sightseeing experience.`
        : `Enjoy relaxed sightseeing around ${destination.name}.`
    },
    {
      title: "Hidden Attractions",
      text: place
        ? `Explore ${place.name} and discover lesser-known attractions.`
        : `Discover lesser-known attractions around ${destination.name}.`
    },
    {
      title: "City Exploration",
      text: place
        ? `Visit ${place.name} and explore the surrounding area.`
        : `Explore the city at your own pace.`
    },
    {
      title: "Final Sightseeing",
      text: place
        ? `Visit ${place.name} and enjoy one more memorable sightseeing experience.`
        : `Enjoy one final sightseeing experience.`
    },
    {
      title: "Departure",
      text: `Complete your final sightseeing, check out from the hotel and begin your return journey.`
    }
  ];
}

const activity =
  activities[
    dayIndex % activities.length
  ];
  let foodText = "";
let eveningText = "";

if (preference === "forest") {

  const forestFood = [
    "🍛 Try traditional Khasi food and enjoy the local flavours.",
    "🍲 Enjoy a warm local meal after exploring the natural attractions.",
    "🥘 Taste local Meghalaya dishes and experience the regional cuisine.",
    "🍵 Relax with local snacks and refreshments after sightseeing.",
    "🍛 Enjoy a traditional dinner and experience the local food culture."
  ];

  const forestEvening = [
    "🌿 Enjoy a peaceful evening surrounded by greenery.",
    "🌧️ Relax and enjoy the cool monsoon atmosphere of Cherrapunji.",
    "🌄 Spend the evening enjoying the scenic mountain surroundings.",
    "📸 Take an evening walk and capture the beautiful natural scenery.",
    "🌙 Relax at the hotel and prepare for the next day's adventure."
  ];

  foodText = forestFood[
    dayIndex % forestFood.length
  ];

  eveningText = forestEvening[
    dayIndex % forestEvening.length
  ];

} else if (preference === "beach") {

  const beachFood = [
    "🍛 Enjoy fresh local coastal food near the beach.",
    "🦐 Taste local seafood and experience the coastal cuisine.",
    "🥥 Enjoy refreshing coconut drinks and local snacks.",
    "🍽️ Try popular local dishes after your beach activities.",
    "🍛 Enjoy a relaxed dinner with beautiful coastal surroundings."
  ];

  const beachEvening = [
    "🌅 Enjoy a beautiful sunset by the beach.",
    "🌊 Take a relaxing evening walk along the coastline.",
    "📸 Capture memorable sunset and beach photographs.",
    "🏖️ Relax by the shore and enjoy the sea breeze.",
    "🌙 Spend a peaceful evening near the beach."
  ];

  foodText = beachFood[
    dayIndex % beachFood.length
  ];

  eveningText = beachEvening[
    dayIndex % beachEvening.length
  ];

} else if (preference === "hill station") {

  const hillFood = [
    "🍛 Enjoy local mountain cuisine at a nearby restaurant.",
    "☕ Have some hot local snacks and tea after sightseeing.",
    "🥘 Taste traditional food and enjoy the cool hill climate.",
    "🍲 Enjoy a warm dinner after exploring the hills.",
    "🍛 Try local specialities and relax after a scenic day."
  ];

  const hillEvening = [
    "🌄 Enjoy the sunset from a scenic hill viewpoint.",
    "☕ Relax with a hot drink while enjoying the cool mountain air.",
    "📸 Take an evening walk and capture the hill scenery.",
    "🌲 Enjoy a peaceful evening surrounded by hills and greenery.",
    "🌙 Relax at the hotel and enjoy the calm mountain atmosphere."
  ];

  foodText = hillFood[
    dayIndex % hillFood.length
  ];

  eveningText = hillEvening[
    dayIndex % hillEvening.length
  ];

} else {

  const generalFood = [
    "🍛 Try popular local dishes and enjoy the regional cuisine.",
    "🥘 Enjoy a traditional local meal after sightseeing.",
    "🍽️ Explore local food and experience the destination's cuisine.",
    "☕ Enjoy local snacks and refreshments during the evening.",
    "🍛 Have a relaxed dinner and enjoy the local flavours."
  ];

  const generalEvening = [
    "🌆 Explore the nearby area during the evening.",
    "📸 Take an evening walk and capture memorable photographs.",
    "🛍️ Explore local streets and nearby attractions.",
    "☕ Relax at a local café and enjoy the evening.",
    "🌙 Spend a peaceful evening exploring the destination."
  ];

  foodText = generalFood[
    dayIndex % generalFood.length
  ];

  eveningText = generalEvening[
    dayIndex % generalEvening.length
  ];
}
          return (
            <div
              className="itinerary-card"
              key={dayIndex}
            >

              <h3>
                Day {dayIndex + 1} – {activity.title}
              </h3>

              {isFirstDay && (
                <p>
                  🏨 Check in to your hotel and settle in comfortably.
                </p>
              )}

              <p>
                📍 {activity.text}
              </p>

              <p>
                {foodText}
              </p>

              {!isLastDay && (
                <p>
                  {eveningText}
                </p>
              )}

              {isLastDay && (
                <p>
                  🚗 Check out from the hotel and start your return journey.
                </p>
              )}

            </div>
          );
        }
      )}
    </>

  )}

</div>
           {/* ==================================================
              SAFETY TIPS
          ================================================== */}

          <div className="safety-tips">

            <h2>
              🛡️ Safety Tips for {destination.name}
            </h2>

            <ul>
              {safetyTips.map((tip, index) => (
                <li key={index}>
                  {tip}
                </li>
              ))}
            </ul>

          </div>
          {/* ==================================================
              VISITING PLACES
          ================================================== */}

          <div className="places-section">

            <h2>
              📍 Visiting Places Near{" "}
              {destination.name}
            </h2>

            {loadingPlaces ? (

              <p>
                Finding real visiting places online...
              </p>

            ) : placeError ? (

              <p>
                {placeError}
              </p>

            ) : places.length === 0 ? (

              <p>
                No nearby visiting places found online.
              </p>

            ) : (

              <div className="places-grid">

                {places.map((place, index) => (

                  <div
                    className="place-card"
                    key={
                      place.osm_id ||
                      `${place.name}-${index}`
                    }
                  >

                    {/* PLACE IMAGE */}

                    <div className="place-image">

                      <img
                        src={
                          placeImages[place.name] ||
                          "/images/destinations/default.jpg"
                        }
                        alt={place.name}
                        onError={(e) => {
                          e.target.src =
                            "/images/destinations/default.jpg";
                        }}
                      />

                    </div>

                    {/* PLACE CONTENT */}

                    <div className="place-content">

                      <h3>
                        {place.name}
                      </h3>

                      <p>
                        📍 {place.distance} km away
                        
                      </p>

                      <p>
                        📌 {place.address}
                      </p>

                      {place.website && (
                        <p>
                          🌐{" "}

                          <a
                            href={place.website}
                            target="_blank"
                            rel="noopener noreferrer"
                          >
                            Official Website
                          </a>
                        </p>
                      )}

                      {/* PLACE MAP */}

                      <button
                        className="hotel-button"
                        onClick={() => {

                          const mapQuery =
                            `${place.name}, ${destination.name}, India`;

                          const mapUrl =
                            `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
                              mapQuery
                            )}`;

                          window.open(
                            mapUrl,
                            "_blank"
                          );

                        }}
                      >
                        View on Map
                      </button>

                    </div>

                  </div>

                ))}

              </div>

            )}

          </div>

        </div>

      </div>

    </div>
  );
}

export default DestinationDetails;

