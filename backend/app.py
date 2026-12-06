
from flask import Flask, jsonify, request
from flask_cors import CORS

from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection
from ai_service import recommend_destinations
from travel_service import get_destinations, get_hotels, get_places
from weather_service import get_weather
from image_service import (
    get_destination_image,
    get_hotel_image,
    get_restaurant_image,
    get_place_image
)
from map_service import get_location
from free_place_service import search_places


app = Flask(__name__)
CORS(app)


# ==================================================
# HOME / BACKEND TEST
# ==================================================
@app.route("/api/signup", methods=["POST"])
def signup():
    try:
        data = request.get_json()

        name = (data.get("name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not name or not email or not password:
            return jsonify({
                "success": False,
                "message": "All fields are required."
            }), 400

        connection = get_db_connection()

        if connection is None:
            return jsonify({
                "success": False,
                "message": "Database connection failed."
            }), 500

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            connection.close()

            return jsonify({
                "success": False,
                "message": "An account with this email already exists."
            }), 409

        hashed_password = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (%s, %s, %s)
            """,
            (name, email, hashed_password)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "message": "Account created successfully."
        }), 201

    except Exception as e:
        print("Signup error:", e)

        return jsonify({
            "success": False,
            "message": "Unable to create account."
        }), 500


@app.route("/api/login", methods=["POST"])
def login():
    try:
        data = request.get_json()

        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not email or not password:
            return jsonify({
                "success": False,
                "message": "Email and password are required."
            }), 400

        connection = get_db_connection()

        if connection is None:
            return jsonify({
                "success": False,
                "message": "Database connection failed."
            }), 500

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT user_id, name, email, password
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user is None:
            return jsonify({
                "success": False,
                "message": "Account not found. Please sign up first."
            }), 401

        if not check_password_hash(user["password"], password):
            return jsonify({
                "success": False,
                "message": "Invalid email or password."
            }), 401

        return jsonify({
            "success": True,
            "message": "Login successful.",
            "user": {
                "user_id": user["user_id"],
                "name": user["name"],
                "email": user["email"]
            }
        }), 200

    except Exception as e:
        print("Login error:", e)

        return jsonify({
            "success": False,
            "message": "Unable to login."
        }), 500


    
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Travexo AI",
        "status": "Backend is running successfully"
    })


# ==================================================
# API TEST
# ==================================================

@app.route("/api/test")
def test_api():
    return jsonify({
        "message": "Travexo AI API is working"
    })


# ==================================================
# GET ALL DESTINATIONS
# ==================================================

@app.route("/api/destinations", methods=["GET"])
def destinations():
    return jsonify(get_destinations())


# ==================================================
# GET HOTELS FROM DATABASE
# ==================================================

@app.route("/api/hotels/<int:destination_id>", methods=["GET"])
def hotels(destination_id):
    return jsonify(get_hotels(destination_id))


# ==================================================
# GET VISITING PLACES FROM DATABASE
# ==================================================

@app.route("/api/places/<int:destination_id>", methods=["GET"])
def places(destination_id):
    return jsonify(get_places(destination_id))


# ==================================================
# AI DESTINATION RECOMMENDATIONS
# ==================================================

@app.route("/api/recommend", methods=["POST"])
def recommend():

    data = request.get_json()

    budget = data.get("budget", 0)
    members = data.get("members", 1)
    male_count = data.get("male_count", 0)
    female_count = data.get("female_count", 0)
    trip_type = data.get("trip_type", "")
    preference = data.get("preference", "")
    season = data.get("season", "")

    recommendations = recommend_destinations(
        budget,
        members,
        male_count,
        female_count,
        trip_type,
        preference,
        season
    )

    return jsonify({
        "recommendations": recommendations
    })


# ==================================================
# WEATHER INFORMATION
# ==================================================

@app.route("/api/weather/<destination>", methods=["GET"])
def weather(destination):
    return jsonify(get_weather(destination))


# ==================================================
# DESTINATION IMAGE
# ==================================================

@app.route("/api/image/<destination>", methods=["GET"])
def destination_image(destination):
    return jsonify({
        "image": get_destination_image(destination)
    })
@app.route("/api/hotel-image/<hotel_name>", methods=["GET"])
def hotel_image(hotel_name):
    destination = request.args.get("destination")

    return jsonify({
        "image": get_hotel_image(
            hotel_name,
            destination
        )
    })
@app.route("/api/restaurant-image/<restaurant_name>", methods=["GET"])
def restaurant_image(restaurant_name):

    try:

        destination = request.args.get(
            "destination",
            ""
        )

        image = get_restaurant_image(
            restaurant_name,
            destination
        )

        return jsonify({
            "restaurant": restaurant_name,
            "image": image
        })

    except Exception as e:

        print(
            "Restaurant image error:",
            e
        )

        return jsonify({
            "restaurant": restaurant_name,
            "image": "/images/destinations/default.jpg"
        })

@app.route("/api/place-image/<place_name>", methods=["GET"])
def place_image(place_name):
    destination = request.args.get("destination")

    return jsonify({
        "image": get_place_image(
            place_name,
            destination
        )
    })

# ==================================================
# DESTINATION LOCATION
# ==================================================

@app.route("/api/location/<destination>", methods=["GET"])
def location(destination):
    return jsonify(get_location(destination))


# ==================================================
# ONLINE HOTELS + VISITING PLACES
# ==================================================
#
# This API automatically searches OpenStreetMap /
# Nominatim for nearby hotels and visiting places.
#
# It works for ANY destination name.
#
# Example:
# /api/online-travel/Thekkady
# /api/online-travel/Munnar
# /api/online-travel/Goa
# /api/online-travel/Ooty
#
@app.route("/api/online-travel/<destination>", methods=["GET"])
def online_travel(destination):

    try:
        print(
            ">>> ONLINE_TRAVEL CALLED:",
            destination,
            "| preference:",
            request.args.get("preference", "")
        )

        data = search_places(
            destination,
            request.args.get("preference", "")
        )

     

        return jsonify({
            "destination": destination,
            "hotels": data.get("hotels", []),
            "restaurants": data.get("restaurants", []),
            "places": data.get("places", []),
            "local_foods": data.get("local_foods", [])
        })

    except Exception as e:

        print(
            f"Online travel data error for {destination}:",
            e
        )

        return jsonify({
            "destination": destination,
            "hotels": [],
            "restaurants": [],
            "places": [],
            "local_foods": [],
            "error": "Unable to fetch online travel data"
        }), 500
# ==================================================
# START FLASK SERVER
# ==================================================

if __name__ == "__main__":
    app.run(debug=False)