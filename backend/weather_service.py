def get_weather(destination):
    weather_data = {
        "Munnar": {
            "temperature": "18°C",
            "condition": "Cool and pleasant",
            "best_time": "October to May"
        },
        "Goa": {
            "temperature": "28°C",
            "condition": "Warm and sunny",
            "best_time": "November to February"
        },
        "Wayanad": {
            "temperature": "22°C",
            "condition": "Pleasant with greenery",
            "best_time": "October to May"
        },
        "Ooty": {
            "temperature": "16°C",
            "condition": "Cool and cloudy",
            "best_time": "October to June"
        },
        "Gokarna": {
            "temperature": "27°C",
            "condition": "Warm and coastal",
            "best_time": "October to March"
        }
    }

    return weather_data.get(
        destination,
        {
            "temperature": "Not available",
            "condition": "Weather information unavailable",
            "best_time": "Check before travelling"
        }
    )