def get_location(destination):
    locations = {
        "Munnar": {
            "state": "Kerala",
            "country": "India",
            "latitude": 10.0889,
            "longitude": 77.0595
        },
        "Goa": {
            "state": "Goa",
            "country": "India",
            "latitude": 15.2993,
            "longitude": 74.1240
        },
        "Wayanad": {
            "state": "Kerala",
            "country": "India",
            "latitude": 11.6854,
            "longitude": 76.1320
        },
        "Ooty": {
            "state": "Tamil Nadu",
            "country": "India",
            "latitude": 11.4102,
            "longitude": 76.6950
        },
        "Gokarna": {
            "state": "Karnataka",
            "country": "India",
            "latitude": 14.5479,
            "longitude": 74.3188
        }
    }

    return locations.get(destination)