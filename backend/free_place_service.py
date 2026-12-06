
import requests
import time
import math


# ============================================================
# CONFIGURATION
# ============================================================

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": "TravexoAI/1.0 (travel recommendation project)"
}


# ============================================================
# CACHE
# ============================================================

destination_cache = {}

last_request_time = 0


# ============================================================
# RATE LIMIT
# ============================================================

def wait_before_request():
    global last_request_time

    current_time = time.time()

    elapsed = current_time - last_request_time

    if elapsed < 1:
        time.sleep(1 - elapsed)

    last_request_time = time.time()


# ============================================================
# DISTANCE CALCULATION
# ============================================================

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two coordinates
    using the Haversine formula.

    Returns distance in kilometres.
    """

    try:
        lat1 = float(lat1)
        lon1 = float(lon1)
        lat2 = float(lat2)
        lon2 = float(lon2)
    except (TypeError, ValueError):
        return 999999

    earth_radius = 6371

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)

    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad)
        * math.cos(lat2_rad)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius * c


# ============================================================
# NOMINATIM SEARCH
# ============================================================
def search_nominatim(query, limit=40):

    wait_before_request()

    params = {
        "q": query,
        "format": "jsonv2",
        "limit": limit,
        "countrycodes": "in",
        "addressdetails": 1,
        "extratags": 1
    }

    try:

        response = requests.get(
            NOMINATIM_URL,
            params=params,
            headers=HEADERS,
            timeout=8
        )

        if response.status_code == 429:

            print("Nominatim rate limit reached.")

            time.sleep(2)

            return []

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            return []

        return data

    except requests.RequestException as e:

        print(
            "Nominatim request error:",
            e
        )

    except Exception as e:

        print(
            "Nominatim processing error:",
            e
        )

    return []

# ============================================================
# GET DESTINATION LOCATION
# ============================================================
def get_destination_location(destination):

    queries = [
        f"{destination}, India",
        f"{destination} India"
    ]

    for query in queries:

        data = search_nominatim(
            query,
            limit=3
        )

        if not data:
            continue

        for item in data:

            try:

                lat = float(item.get("lat"))
                lon = float(item.get("lon"))

                return {
                    "lat": lat,
                    "lon": lon
                }

            except (TypeError, ValueError):

                continue

    return None
# ============================================================
# HOTEL DETECTION
# ============================================================

def is_hotel(item):

    name = (
        item.get("display_name")
        or item.get("name")
        or ""
    ).lower()

    hotel_words = [
        "hotel",
        "resort",
        "guest house",
        "guesthouse",
        "homestay",
        "hostel",
        "lodge",
        "inn",
        "motel",
        "villa",
        "camp",
        "cottage",
        "retreat",
        "bungalow"
    ]

    for word in hotel_words:

        if word in name:
            return True

    place_type = (
        item.get("type")
        or ""
    ).lower()

    hotel_types = [
        "hotel",
        "guest_house",
        "hostel",
        "motel",
        "alpine_hut"
    ]

    if place_type in hotel_types:
        return True

    return False


# ============================================================
# TOURIST PLACE VALIDATION
# ============================================================

def is_valid_tourist_place(item, preference=""):

    name = (
        item.get("name")
        or item.get("display_name")
        or ""
    ).strip()

    if not name:
        return False

    name_lower = name.lower()

    # ========================================================
    # Definitely unwanted names
    # ========================================================

    unwanted_words = [

        # Banks / finance
        "bank",
        "sbi",
        "state bank",
        "atm",
        "hdfc",
        "icici",
        "axis bank",
        "canara bank",
        "union bank",
        "indian bank",
        "pnb",

        # Shops / businesses
        "shop",
        "store",
        "market",
        "mall",
        "showroom",
        "boutique",

        # Food
        "restaurant",
        "cafe",
        "coffee",
        "bakery",
        "bar",
        "pub",
        "food court",

        # Medical
        "hospital",
        "clinic",
        "pharmacy",
        "medical",

        # Education
        "school",
        "college",
        "university",
        "institute",
        "academy",

        # Offices / companies
        "office",
        "company",
        "corporation",
        "factory",
        "industries",
        "industrial",
        "inspectorate",

        # Fitness / business
        "fitness",
        "gym",
        "studio",
        "salon",
        "spa",
        "service center",
        "workshop",

        # Transport
        "airport",
        "railway station",
        "train station",
        "bus station",
        "parking",
        "petrol",
        "fuel station",

        # Roads
        "highway",
        "road",
        "street",
        "junction",
        "crossing",
        "lane",
        "footpath",
        "walking path",

        # Residential
        "apartment",
        "residency",
        "residential",
        "housing",

        # Accommodation
        "hotel",
        "resort",
        "guest house",
        "guesthouse",
        "hostel",
        "lodge",
        "motel",
        "homestay",
        "villa",
        "cottage",
        "retreat",
        "inn",
        "pousada"
    ]

    for word in unwanted_words:

        if word in name_lower:
            return False

    # ========================================================
    # Hotel check
    # ========================================================

    if is_hotel(item):
        return False
        # ========================================================
    # Reject generic/local objects that are not actual
    # tourist attractions
    # ========================================================

    item_class = (
        item.get("class")
        or ""
    ).lower().strip()

    place_type = (
        item.get("type")
        or ""
    ).lower().strip()

    tags = (
        item.get("extratags")
        or {}
    )

    generic_types = [
        "bridge",
        "farm",
        "fishing",
        "shelter",
        "parking",
        "residential",
        "street",
        "road",
        "junction"
    ]

    if place_type in generic_types:
        return False
    # ========================================================
    # Historical Places quality filter
    # Apply ONLY for Historical Places preference
    # ========================================================

    preference = (
        preference
        or ""
    ).lower().strip()

    if preference == "historical places":

        place_class = (
            item.get("class")
            or ""
        ).lower().strip()

        place_type = (
            item.get("type")
            or ""
        ).lower().strip()

        tags = (
            item.get("extratags")
            or {}
        )

        tourism_type = (
            tags.get("tourism")
            or ""
        ).lower().strip()

        historic_type = (
            tags.get("historic")
            or ""
        ).lower().strip()

        wikipedia = (
            tags.get("wikipedia")
            or ""
        )

        wikidata = (
            tags.get("wikidata")
            or ""
        )

        historical_keywords = [
            "fort",
            "fortress",
            "castle",
            "palace",
            "mahal",
            "haveli",
            "museum",
            "monument",
            "ruins",
            "archaeological",
            "heritage",
            "cenotaph",
            "stepwell",
            "baori",
            "tomb",
            "gateway"
        ]

        religious_keywords = [
            "temple",
            "mosque",
            "church",
            "cathedral",
            "monastery",
            "shrine"
        ]

        historical_types = [
            "fort",
            "castle",
            "palace",
            "ruins",
            "archaeological_site",
            "monument",
            "memorial",
            "museum"
        ]

        strong_historical_type = (
            place_type in historical_types
            or historic_type in historical_types
        )

        tourism_attraction = (
            tourism_type in [
                "attraction",
                "museum",
                "gallery"
            ]
        )

        has_historical_name = any(
            word in name_lower
            for word in historical_keywords
        )

        has_religious_name = any(
            word in name_lower
            for word in religious_keywords
        )

        has_public_reference = bool(
            wikipedia
            or wikidata
        )

        # ----------------------------------------------------
        # Reject military / administrative objects
        # ----------------------------------------------------

        blocked_historical_words = [
            "corps",
            "military",
            "army",
            "barracks",
            "camp",
            "base",
            "headquarters",
            "office"
        ]

        for word in blocked_historical_words:

            if word in name_lower:
                return False

        # ----------------------------------------------------
        # Strong historical attractions
        # ----------------------------------------------------

        if (
            strong_historical_type
            or tourism_attraction
            or has_historical_name
        ):
            return True

        # ----------------------------------------------------
        # Religious places
        # Allow only when there is additional evidence
        # ----------------------------------------------------

        if has_religious_name:

            if has_public_reference:
                return True

            if tourism_attraction:
                return True

            if historic_type:
                return True

            return False

        # ----------------------------------------------------
        # Ordinary/local objects
        # ----------------------------------------------------

        return False
        # ========================================================
    # Generic tourism=attraction filter
    #
    # tourism=attraction can be used for both major and
    # minor attractions. Accept generic attractions only
    # when there is additional evidence that the object
    # is a genuine place of interest.
    # ========================================================

    tags = (
        item.get("extratags")
        or {}
    )

    item_class_check = (
        item.get("class")
        or ""
    ).lower().strip()

    place_type_check = (
        item.get("type")
        or ""
    ).lower().strip()

    if (
        item_class_check == "tourism"
        and place_type_check == "attraction"
    ):

        supporting_tags = [
            "historic",
            "natural",
            "waterway",
            "man_made",
            "amenity",
            "leisure",
            "attraction",
            "heritage",
            "wikipedia",
            "wikidata"
        ]

        has_supporting_tag = any(
            tags.get(tag)
            for tag in supporting_tags
        )

        tourist_name_keywords = [
            "beach",
            "fort",
            "palace",
            "museum",
            "monument",
            "waterfall",
            "falls",
            "lake",
            "island",
            "cave",
            "cliff",
            "hill",
            "mountain",
            "peak",
            "valley",
            "sanctuary",
            "wildlife",
            "national park",
            "heritage",
            "temple",
            "church",
            "cathedral",
            "mosque",
            "monastery",
            "viewpoint",
            "view point"
        ]

        has_tourist_name = any(
            keyword in name_lower
            for keyword in tourist_name_keywords
        )

        if (
            not has_supporting_tag
            and not has_tourist_name
        ):
            return False
    # ========================================================
    # OSM class/type
    # ========================================================

    item_class = (
        item.get("class")
        or ""
    ).lower()

    place_type = (
        item.get("type")
        or ""
    ).lower()

    # ========================================================
    # Unwanted OSM classes
    # ========================================================

    unwanted_classes = [
        "shop",
        "office",
        "highway"
    ]

    if item_class in unwanted_classes:
        return False

    # ========================================================
    # Strong tourist keywords
    # ========================================================

    tourist_keywords = [

        "beach",
        "fort",
        "palace",
        "museum",
        "monument",
        "temple",
        "church",
        "mosque",
        "cathedral",
        "waterfall",
        "falls",
        "lake",
        "dam",
        "island",
        "cave",
        "park",
        "national park",
        "wildlife",
        "sanctuary",
        "reserve",
        "viewpoint",
        "view point",
        "garden",
        "zoo",
        "hill",
        "hilltop",
        "mountain",
        "peak",
        "valley",
        "lagoon",
        "backwater",
        "heritage",
        "historic",
        "historical",
        "fortress",
        "memorial",
        "monastery",
        "spring",
        "waterbody"
    ]

    has_tourist_keyword = any(
        keyword in name_lower
        for keyword in tourist_keywords
    )

    # ========================================================
    # Allowed OSM classes
    # ========================================================

    allowed_classes = [
        "tourism",
        "historic",
        "natural",
        "waterway",
        "leisure"
    ]

    if item_class in allowed_classes:

        # Strong tourist name
        if has_tourist_keyword:
            return True

        # Tourism / historic / natural data is useful
        if item_class in [
            "tourism",
            "historic",
            "natural"
        ]:
            return True

        # Leisure needs stronger evidence
        if item_class == "leisure":

            return has_tourist_keyword

    # ========================================================
    # Unknown class
    # ========================================================

    if has_tourist_keyword:
        return True

    return False


# ============================================================
# TOURIST PLACE SCORING
# ============================================================


def calculate_place_score(place, preference=""):
    """
    Give higher scores to genuine tourist attractions
    and lower scores to ordinary/local places.
    """

    score = 0

    name = (
        place.get("name")
        or ""
    ).lower().strip()

    place_type = (
        place.get("type")
        or ""
    ).lower().strip()

    item_class = (
        place.get("class")
        or ""
    ).lower().strip()

    preference = (
        preference
        or ""
    ).lower().strip()

    tags = (
        place.get("extratags")
        or {}
    )

    # ========================================================
    # 1. Strong tourist categories
    # ========================================================

    high_priority_types = {
        "attraction": 80,
        "museum": 75,
        "gallery": 65,
        "castle": 75,
        "fort": 85,
        "palace": 85,
        "monument": 55,
        "memorial": 35,
        "archaeological_site": 80,
        "ruins": 80,
        "viewpoint": 55,
        "theme_park": 75,
        "zoo": 75,
        "aquarium": 75
    }

    score += high_priority_types.get(
        place_type,
        20
    )

    # ========================================================
    # 2. Natural attractions
    # ========================================================

    natural_types = {
        "beach": 90,
        "waterfall": 95,
        "cave_entrance": 80,
        "peak": 75,
        "cliff": 75,
        "spring": 70,
        "island": 80,
        "bay": 65,
        "lake": 75,
        "volcano": 90
    }

    if item_class == "natural":

        score += natural_types.get(
            place_type,
            45
        )

    # ========================================================
    # 3. Historic places
    # ========================================================

    historic_types = {
        "fort": 90,
        "castle": 90,
        "palace": 90,
        "ruins": 85,
        "archaeological_site": 85,
        "monument": 60,
        "memorial": 30,
        "church": 75,
        "temple": 75,
        "mosque": 70,
        "shrine": 65
    }

    if item_class == "historic":

        score += historic_types.get(
            place_type,
            40
        )

    # ========================================================
    # 4. Famous tourist keywords
    # ========================================================

    famous_keywords = [
        "fort",
        "palace",
        "waterfall",
        "beach",
        "national park",
        "wildlife",
        "sanctuary",
        "lake",
        "museum",
        "temple",
        "church",
        "cathedral",
        "basilica",
        "monastery",
        "monument",
        "heritage",
        "cave",
        "dam",
        "island",
        "view point",
        "viewpoint",
        "sunset point",
        "tourist",
        "falls"
    ]

    for keyword in famous_keywords:

        if keyword in name:

            score += 25

    # ========================================================
    # 5. Very strong famous-place words
    # ========================================================

    very_strong_keywords = [
        "fort aguada",
        "basilica of bom jesus",
        "dudhsagar",
        "baga beach",
        "calangute beach",
        "anjuna beach",
        "palolem beach",
        "colva beach",
        "chapora fort",
        "old goa",
        "se cathedral"
    ]

    for keyword in very_strong_keywords:

        if keyword in name:

            score += 60

    # ========================================================
    # 6. Tourism tags
    # ========================================================

    tourism_tag = (
        tags.get("tourism")
        or ""
    ).lower()

    if tourism_tag == "attraction":
        score += 30

    elif tourism_tag == "museum":
        score += 25

    elif tourism_tag == "viewpoint":
        score += 10

    # ========================================================
    # 7. Website / tourism information
    # ========================================================

    website = (
        tags.get("website")
        or tags.get("contact:website")
        or ""
    )

    if website:
        score += 10

    # ========================================================
    # 8. Wikipedia / Wikidata presence
    #
    # Usually indicates that the place has some
    # established public information.
    # ========================================================

    if tags.get("wikipedia"):
        score += 20

    if tags.get("wikidata"):
        score += 15

    # ========================================================
    # 9. Lower priority for ordinary viewpoints
    # ========================================================

    if place_type == "viewpoint":

        score -= 25

    # ========================================================
    # 10. Lower priority for memorials
    # ========================================================

    if place_type == "memorial":

        score -= 35

    # ========================================================
    # 11. Remove clearly local / ordinary names
    # ========================================================

    low_value_keywords = [
    "garden",
    "fitness",
    "gym",
    "studio",
    "restaurant",
    "cafe",
    "hotel",
    "resort",
    "school",
    "college",
    "hospital",
    "office",
    "bank",
    "store",
    "shop",
    "market",
    "station",
    "parking",
    "residential",
    "apartment",
    "bridge",
    "farm",
    "fishing",
    "shelter"
]

    for keyword in low_value_keywords:

        if keyword in name:

            score -= 40

    # ========================================================
    # 12. Distance bonus
    #
    # Nearby attractions get a small advantage.
    # ========================================================

    distance = place.get(
        "distance",
        999
    )

    try:
        distance = float(distance)
    except (TypeError, ValueError):
        distance = 999

    if distance <= 5:
        score += 15

    elif distance <= 10:
        score += 10

    elif distance <= 20:
        score += 5

    # ========================================================
    # 13. Preference-based relevance
    # ========================================================

    preference_keywords = {
        "beach": [
            "beach",
            "coast",
            "coastal",
            "shore",
            "sea",
            "bay",
            "lagoon",
            "island"
        ],

        "hill station": [
            "hill",
            "hilltop",
            "mountain",
            "peak",
            "valley",
            "viewpoint",
            "view point",
            "waterfall",
            "falls",
            "lake",
            "cave"
        ],

        "forest": [
            "forest",
            "wildlife",
            "sanctuary",
            "national park",
            "reserve",
            "waterfall",
            "falls",
            "cave",
            "lake",
            "hill",
            "mountain",
            "valley",
            "nature"
        ],

        "historical places": [
            "fort",
            "fortress",
            "castle",
            "palace",
            "museum",
            "monument",
            "memorial",
            "heritage",
            "historic",
            "historical",
            "ruins",
            "archaeological",
            "temple",
            "church",
            "cathedral",
            "mosque",
            "monastery"
        ]
    }

    if preference in preference_keywords:

        matched_preference_keyword = any(
            keyword in name
            for keyword in preference_keywords[preference]
        )

        if matched_preference_keyword:
            score += 80

        if preference == "beach" and (
            place_type == "beach"
            or tags.get("natural") == "beach"
        ):
            score += 50

        elif preference == "hill station" and (
            place_type in [
                "peak",
                "cliff",
                "waterfall",
                "cave_entrance"
            ]
            or item_class == "natural"
        ):
            score += 45

        elif preference == "forest" and (
            place_type in [
                "forest",
                "wood",
                "nature_reserve",
                "national_park",
                "protected_area",
                "waterfall",
                "cave_entrance"
            ]
            or item_class == "natural"
        ):
            score += 45

        elif preference == "historical places" and (
            item_class == "historic"
            or place_type in [
                "fort",
                "castle",
                "palace",
                "ruins",
                "archaeological_site",
                "monument",
                "memorial"
            ]
        ):
            score += 50

    # ========================================================
    # 14. Final score
    # ========================================================

    return max(
        0,
        score
    )


# ============================================================
# FIND HOTELS
# ============================================================
def find_hotels(
    destination,
    destination_lat,
    destination_lon
):

    hotels = []

    seen_hotels = set()

    # One combined query instead of 5 separate
    # Nominatim requests.
    query = f"hotels in {destination}, India"

    data = search_nominatim(
        query,
        limit=30
    )

    for item in data:

        try:

            lat = float(item.get("lat"))
            lon = float(item.get("lon"))

        except (TypeError, ValueError):

            continue

        distance = calculate_distance(
            destination_lat,
            destination_lon,
            lat,
            lon
        )

        if distance > 50:
            continue

        name = (
            item.get("name")
            or item.get("display_name")
            or ""
        ).strip()

        if not name:
            continue

        name_key = name.lower()

        if name_key in seen_hotels:
            continue

        if not is_hotel(item):
            continue

        seen_hotels.add(name_key)

        address = (
            item.get("display_name")
            or ""
        )

        extratags = (
            item.get("extratags")
            or {}
        )

        website = (
            extratags.get("website")
            or extratags.get("contact:website")
            or ""
        )

        hotels.append({

            "name": name,

            "address": address,

            "lat": lat,

            "lon": lon,

            "distance": round(
                distance,
                2
            ),

            "website": website
        })

    hotels.sort(
        key=lambda hotel: hotel["distance"]
    )

    return hotels[:20]

# ============================================================
# FIND TOURIST PLACES USING OVERPASS
# ============================================================

def find_places(
    destination,
    destination_lat,
    destination_lon,
    preference=""
):
    print(
        ">>> FIND_PLACES CALLED:",
        destination,
        "| preference:",
        preference
    )

    places = []

    seen_places = set()

    # ========================================================
    # Smaller radius to avoid Overpass timeout
    # ========================================================

    radius = 20000

    preference = (preference or "").strip().lower()
    # ========================================================
    # Multiple smaller queries
    #
    # Instead of requesting tourism + historic + natural +
    # leisure in one huge query, we request important
    # categories separately.
    # ========================================================
    queries = []

    # ========================================================
    # Preference-based Overpass query
    # ========================================================

    if preference == "beach":

        queries.append(
            f"""
            [out:json][timeout:20];
            (
                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["tourism"="attraction"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["natural"="beach"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["tourism"="viewpoint"];
            );
            out center tags;
            """
        )

    elif preference == "hill station":

        queries.append(
            f"""
            [out:json][timeout:8];
            (
                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["tourism"="attraction"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["natural"="peak"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["natural"="waterfall"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["natural"="cave_entrance"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["natural"="lake"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["tourism"="viewpoint"];
            );
            out center tags;
            """
        )

    elif preference == "forest":

        queries.append(
        f"""
        [out:json][timeout:8];
        (
            nwr(
                around:{radius},
                {destination_lat},
                {destination_lon}
            )["tourism"="attraction"];

            nwr(
                around:{radius},
                {destination_lat},
                {destination_lon}
            )["natural"="waterfall"];

            nwr(
                around:{radius},
                {destination_lat},
                {destination_lon}
            )["natural"="cave_entrance"];

            nwr(
                around:{radius},
                {destination_lat},
                {destination_lon}
            )["tourism"="viewpoint"];
        );
        out center tags;
        """
    )

    elif preference == "historical places":

        queries.append(
            f"""
            [out:json][timeout:8];
            (
                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["historic"~"fort|castle|palace|ruins|archaeological_site|monument|memorial"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["tourism"~"museum|gallery|attraction"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["amenity"="place_of_worship"];
            );
            out center tags;
            """
        )

    else:

        queries.append(
            f"""
            [out:json][timeout:8];
            (
                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["tourism"="attraction"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["tourism"="museum"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["natural"="waterfall"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["natural"="beach"];

                nwr(
                    around:{radius},
                    {destination_lat},
                    {destination_lon}
                )["historic"~"fort|castle|palace|ruins|monument"];
            );
            out center tags;
            """
        )

    # ========================================================
    # Preference is applied during scoring.
    # Keeping all categories allows us to collect a larger,
    # more diverse set of real places before ranking.
    # ========================================================

    # ========================================================
    # Try different Overpass servers if one fails
    # ========================================================

    overpass_servers = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter"
]
    # ========================================================
    # Process each smaller query
    # ========================================================

    for query_number, overpass_query in enumerate(
        queries,
        start=1
    ):

        print(
            f"Searching tourist category {query_number}/{len(queries)}..."
        )

        query_success = False

        # ----------------------------------------------------
        # Try available Overpass servers
        # ----------------------------------------------------

        for server_url in overpass_servers:

            try:

                response = requests.post(
                    server_url,
                    data=overpass_query,
                    headers=HEADERS,
                    timeout=20
                )

                response.raise_for_status()

                data = response.json()

                query_success = True

                print(
                    "Overpass server successful:",
                    server_url
                )

                break

            except requests.RequestException as e:

                print(
                    "Overpass server failed:",
                    server_url,
                    "|",
                    e
                )

            except Exception as e:

                print(
                    "Overpass processing error:",
                    e
                )

        # ----------------------------------------------------
        # If all servers failed, continue with next category
        # ----------------------------------------------------

        if not query_success:

            print(
                f"Category {query_number} skipped."
            )

            continue

        elements = (
            data.get("elements")
            or []
        )
        print(
            f"Overpass returned {len(elements)} elements"
        )
        for debug_item in elements:
            print(
        "DEBUG PLACE TAGS:",
        debug_item.get("tags", {})
    )

        print(
            "Preference:",
            preference,
            "| Destination:",
            destination
        )
        # ====================================================
        # Process returned elements
        # ====================================================

        for item in elements:

            tags = (
                item.get("tags")
                or {}
            )

            # ------------------------------------------------
            # Name
            # ------------------------------------------------

            name = (
                tags.get("name")
                or tags.get("name:en")
                or ""
            ).strip()

            if not name:
                continue

            # ------------------------------------------------
            # Coordinates
            # ------------------------------------------------

            if item.get("type") == "node":

                lat = item.get("lat")
                lon = item.get("lon")

            else:

                center = (
                    item.get("center")
                    or {}
                )

                lat = center.get("lat")
                lon = center.get("lon")

            try:

                lat = float(lat)
                lon = float(lon)

            except (TypeError, ValueError):

                continue

            # ------------------------------------------------
            # Distance
            # ------------------------------------------------

            distance = calculate_distance(
                destination_lat,
                destination_lon,
                lat,
                lon
            )

            if distance > 30:
                continue

            # ------------------------------------------------
            # Determine OSM class and type
            # ------------------------------------------------

            if tags.get("tourism"):

                item_class = "tourism"
                place_type = tags.get("tourism")

            elif tags.get("historic"):

                item_class = "historic"
                place_type = tags.get("historic")

            elif tags.get("natural"):

                item_class = "natural"
                place_type = tags.get("natural")

            elif tags.get("leisure"):

                item_class = "leisure"
                place_type = tags.get("leisure")

            elif tags.get("amenity") == "place_of_worship":

                item_class = "amenity"
                place_type = "place_of_worship"

            else:

                continue

            # ------------------------------------------------
            # Build validation object
            # ------------------------------------------------

            osm_item = {

                "name": name,

                "display_name": name,

                "lat": lat,

                "lon": lon,

                "class": item_class,

                "type": place_type,

                "extratags": tags
            }

            # ------------------------------------------------
            # Existing validation
            # ------------------------------------------------
            print(
                "CHECKING PLACE:",
                name,
                "| class:",  item_class,
                "| type:", place_type
            )

            if not is_valid_tourist_place(
                osm_item,
                preference
            ):
                print(
                    "REJECTED BY VALIDATION:",
                    name
                )
                continue
            

            # ------------------------------------------------
            # Duplicate check
            # ------------------------------------------------

            name_key = (
                name.lower()
                .strip()
            )

            if name_key in seen_places:
                continue

            seen_places.add(
                name_key
            )

            # ------------------------------------------------
            # Address
            # ------------------------------------------------

            address_parts = []

            for key in [
                "addr:street",
                "addr:city",
                "addr:state",
                "addr:postcode"
            ]:

                value = tags.get(key)

                if value:

                    address_parts.append(
                        value
                    )

            address = ", ".join(
                address_parts
            )

            if not address:

                address = (
                    f"{destination}, India"
                )

            # ------------------------------------------------
            # Website
            # ------------------------------------------------

            website = (
                tags.get("website")
                or tags.get("contact:website")
                or ""
            )

            # ------------------------------------------------
            # Create place
            # ------------------------------------------------

            place = {

                "name": name,

                "address": address,

                "lat": lat,

                "lon": lon,

                "distance": round(
                    distance,
                    2
                ),

                "website": website,

                "class": item_class,

                "type": place_type,

                "extratags": tags
            }

            # ------------------------------------------------
            # Calculate tourist score
            # ------------------------------------------------

            place["score"] = (
                calculate_place_score(
                    place,
                    preference
                )
            )

            places.append(
                place
            )

    # ========================================================
    # Remove low-quality results
    # ========================================================

    places = [
        place
        for place in places
        if place["score"] >= 80
    ]

    # ========================================================
    # Sort by tourist relevance first
    # ========================================================

    places.sort(
        key=lambda place: (
            -place["score"],
            place["distance"]
        )
    )

    # ========================================================
    # Return best 30
    # ========================================================

    return places[:30]
# ============================================================
# FIND RESTAURANTS USING NOMINATIM
# ============================================================
# ============================================================

def find_restaurants(
    destination,
    destination_lat,
    destination_lon
):
    restaurants = []
    seen_restaurants = set()

    queries = [
        f"restaurants in {destination}, India",
        f"restaurant {destination} India"
    ]

    for query in queries:

        data = search_nominatim(
            query,
            limit=30
        )

        for item in data:

            name = (
                item.get("name")
                or ""
            ).strip()

            if not name:
                continue

            lat = item.get("lat")
            lon = item.get("lon")

            try:
                lat = float(lat)
                lon = float(lon)
            except (TypeError, ValueError):
                continue

            distance = calculate_distance(
                destination_lat,
                destination_lon,
                lat,
                lon
            )

            if distance > 20:
                continue

            name_key = name.lower().strip()

            if name_key in seen_restaurants:
                continue

            seen_restaurants.add(name_key)

            address = (
                item.get("display_name")
                or f"{destination}, India"
            )

            extratags = (
                item.get("extratags")
                or {}
            )

            website = (
                extratags.get("website")
                or extratags.get("contact:website")
                or ""
            )

            restaurants.append({
                "name": name,
                "address": address,
                "lat": lat,
                "lon": lon,
                "distance": round(distance, 2),
                "website": website
            })

    restaurants.sort(
        key=lambda restaurant: restaurant["distance"]
    )

    return restaurants[:20]



def search_local_foods(destination):

    destination = (
        destination
        or ""
    ).strip()

    if not destination:
        return []

    print(
        ">>> SEARCH_LOCAL_FOODS CALLED:",
        destination
    )

    food_data = {

        # Kerala
        "Munnar": [
            ("Appam with Stew", "Soft rice pancakes served with a creamy vegetable or chicken stew."),
            ("Puttu and Kadala Curry", "Steamed rice cake served with spicy black chickpea curry."),
            ("Idiyappam", "Thin steamed rice noodles commonly served with coconut-based curry.")
        ],

        "Varkala": [
            ("Appam with Stew", "Soft rice pancakes served with a flavorful Kerala-style stew."),
            ("Kerala Fish Curry", "Fish cooked in a spicy coconut and tamarind-based Kerala curry."),
            ("Puttu and Kadala Curry", "Steamed rice cake served with black chickpea curry.")
        ],

        "Kovalam": [
            ("Kerala Fish Curry", "Traditional Kerala fish curry prepared with spices and tamarind."),
            ("Appam with Stew", "Soft rice pancakes served with a rich coconut-based stew."),
            ("Puttu and Kadala Curry", "Steamed rice cake paired with spicy chickpea curry.")
        ],

        "Alleppey": [
            ("Karimeen Pollichathu", "Pearl spot fish marinated with spices and traditionally cooked in banana leaves."),
            ("Appam with Stew", "Soft rice pancakes served with Kerala-style stew."),
            ("Puttu and Kadala Curry", "Steamed rice cake served with black chickpea curry.")
        ],

        "Wayanad": [
            ("Puttu and Kadala Curry", "Steamed rice cake served with black chickpea curry."),
            ("Malabar Parotta", "Layered flatbread commonly served with Kerala curries."),
            ("Kerala Fish Curry", "Spicy fish curry prepared with traditional Kerala spices.")
        ],

        "Thekkady": [
            ("Appam with Stew", "Soft rice pancakes served with a flavorful Kerala stew."),
            ("Puttu and Kadala Curry", "Steamed rice cake paired with black chickpea curry."),
            ("Kerala Fish Curry", "Traditional spicy fish curry prepared with tamarind and spices.")
        ],

        "Silent Valley": [
            ("Puttu and Kadala Curry", "A traditional Kerala breakfast combination."),
            ("Appam with Stew", "Soft fermented rice pancakes served with stew."),
            ("Idiyappam", "Steamed rice noodles served with coconut-based accompaniments.")
        ],

        # Tamil Nadu
        "Ooty": [
            ("Ooty Varkey", "A famous crispy baked snack associated with Ooty."),
            ("Nilgiri Tea", "A fragrant tea produced in the Nilgiri hills."),
            ("Homemade Chocolates", "Popular handmade chocolates sold throughout Ooty.")
        ],

        "Kodaikanal": [
            ("Homemade Chocolates", "Handmade chocolates are a popular treat in Kodaikanal."),
            ("Pineapple Jam", "Fruit-based jam commonly available in the hill station."),
            ("Filter Coffee", "Traditional South Indian coffee prepared using a filter.")
        ],

        "Kanyakumari": [
            ("Nanjil Nadu Fish Curry", "Traditional coastal fish curry from the southern Tamil region."),
            ("Parotta and Salna", "Layered flatbread served with flavorful gravy."),
            ("Banana Chips", "Crispy banana slices commonly enjoyed as a snack.")
        ],

        "Pondicherry": [
            ("French Crepes", "Thin French-style pancakes reflecting Pondicherry's French culinary influence."),
            ("Seafood Curry", "Coastal seafood prepared with South Indian spices."),
            ("Pondicherry Fish Curry", "Spicy fish preparation influenced by local coastal cuisine.")
        ],

        "Valparai": [
            ("South Indian Filter Coffee", "Traditional South Indian coffee enjoyed in the hill region."),
            ("Idli and Sambar", "Steamed rice cakes served with lentil-based vegetable stew."),
            ("Parotta and Curry", "Layered flatbread served with spicy curry.")
        ],

        "Mahabalipuram": [
            ("Fish Curry", "Fresh coastal fish cooked with South Indian spices."),
            ("Prawn Masala", "Prawns cooked with aromatic spices and masala."),
            ("Idli and Sambar", "Traditional South Indian steamed rice cakes with sambar.")
        ],

        # Karnataka
        "Coorg": [
            ("Pandi Curry", "Traditional Coorg-style pork curry prepared with local spices."),
            ("Kadambuttu", "Steamed rice balls commonly served with Coorg curries."),
            ("Noolputtu", "Coorg-style rice noodles served with curry.")
        ],

        "Gokarna": [
            ("Neer Dosa", "Thin rice crepes commonly enjoyed in coastal Karnataka."),
            ("Mangalorean Fish Curry", "Coastal fish curry prepared with coconut and spices."),
            ("Kori Rotti", "Chicken curry served with crispy rice wafers.")
        ],

        "Kabini": [
            ("Bisi Bele Bath", "Rice and lentil dish cooked with vegetables and spices."),
            ("Mysore Pak", "Traditional Karnataka sweet made primarily with gram flour and ghee."),
            ("Ragi Mudde", "Nutritious finger-millet balls traditionally served with curry.")
        ],

        "Chikmagalur": [
            ("Akki Roti", "Rice-based flatbread popular in Karnataka."),
            ("Bisi Bele Bath", "Spiced rice and lentil preparation with vegetables."),
            ("Filter Coffee", "South Indian coffee strongly associated with Karnataka.")
        ],

        "Bandipur": [
            ("Ragi Mudde", "Traditional finger-millet preparation served with curry."),
            ("Bisi Bele Bath", "Spiced rice and lentil dish with vegetables."),
            ("Mysore Pak", "Popular Karnataka sweet made with gram flour and ghee.")
        ],

        "Nagarhole": [
            ("Ragi Mudde", "Traditional Karnataka finger-millet dish."),
            ("Akki Roti", "Rice flour flatbread commonly eaten in Karnataka."),
            ("Mysore Pak", "Famous Karnataka sweet made with gram flour and ghee.")
        ],

        "Sakleshpur": [
            ("Akki Roti", "Traditional Karnataka rice flour flatbread."),
            ("Neer Dosa", "Thin rice crepes popular in Karnataka."),
            ("Filter Coffee", "Freshly brewed South Indian filter coffee.")
        ],

        "Agumbe": [
            ("Neer Dosa", "Thin soft rice crepes popular in Karnataka."),
            ("Akki Roti", "Rice-based traditional Karnataka flatbread."),
            ("Bisi Bele Bath", "Spiced rice and lentil dish with vegetables.")
        ],

        "Hampi": [
            ("Bisi Bele Bath", "Traditional Karnataka rice and lentil preparation."),
            ("Dosa", "South Indian fermented rice and lentil crepe."),
            ("Mysore Pak", "Classic Karnataka sweet prepared with gram flour and ghee.")
        ],

        "Mysore": [
            ("Mysore Pak", "Famous Mysore sweet made with gram flour, sugar and ghee."),
            ("Mysore Masala Dosa", "Crispy dosa served with spicy potato filling."),
            ("Bisi Bele Bath", "Spiced rice and lentil dish with vegetables.")
        ],

        # Himachal Pradesh
        "Manali": [
            ("Siddu", "Steamed wheat bread traditionally served in Himachali cuisine."),
            ("Dham", "Traditional Himachali meal featuring several vegetarian dishes."),
            ("Thukpa", "Warm noodle soup popular in Himalayan regions.")
        ],

        "Shimla": [
            ("Chana Madra", "Chickpeas cooked in a rich yogurt-based Himachali gravy."),
            ("Dham", "Traditional Himachali festive meal."),
            ("Siddu", "Steamed wheat bread served with ghee or curry.")
        ],

        "Spiti Valley": [
            ("Thukpa", "Warm Tibetan-style noodle soup popular in the Himalayan region."),
            ("Momos", "Steamed or fried dumplings filled with vegetables or meat."),
            ("Tingmo", "Soft steamed Tibetan-style bread commonly served with curry.")
        ],

        # West Bengal
        "Darjeeling": [
            ("Momos", "Steamed dumplings commonly enjoyed throughout Darjeeling."),
            ("Thukpa", "Warm Tibetan-style noodle soup."),
            ("Darjeeling Tea", "World-famous tea cultivated in the Darjeeling hills.")
        ],

        "Digha": [
            ("Fish Fry", "Crispy fried fresh fish popular in this coastal region."),
            ("Prawn Malai Curry", "Prawns cooked in a creamy coconut-based Bengali curry."),
            ("Macher Jhol", "Light Bengali fish curry prepared with spices and vegetables.")
        ],

        "Sundarbans": [
            ("Macher Jhol", "Traditional Bengali fish curry."),
            ("Prawn Malai Curry", "Prawns cooked in coconut-based Bengali gravy."),
            ("Mishti Doi", "Sweetened fermented yogurt popular in Bengal.")
        ],

        # Uttarakhand
        "Mussoorie": [
            ("Aloo Ke Gutke", "Spiced potato preparation popular in Uttarakhand."),
            ("Kafuli", "Traditional Uttarakhand dish made with leafy greens."),
            ("Bal Mithai", "Popular Kumaoni sweet made from khoya and sugar-coated grains.")
        ],

        "Nainital": [
            ("Aloo Ke Gutke", "Spiced potatoes prepared with local Himalayan spices."),
            ("Bhatt Ki Churkani", "Traditional Kumaoni dish made using black soybeans."),
            ("Bal Mithai", "Traditional Kumaoni sweet.")
        ],

        "Jim Corbett": [
            ("Aloo Ke Gutke", "Traditional Uttarakhand-style spiced potatoes."),
            ("Kafuli", "Traditional green leafy vegetable preparation."),
            ("Bhatt Ki Churkani", "Kumaoni black soybean curry.")
        ],

        "Rishikesh": [
            ("Aloo Ke Gutke", "Spiced potato dish from Uttarakhand."),
            ("Kafuli", "Traditional Uttarakhand leafy-green dish."),
            ("Kumaoni Raita", "Yogurt preparation flavored with local spices.")
        ],

        # Rajasthan
        "Mount Abu": [
            ("Dal Baati Churma", "Classic Rajasthani combination of lentils, baked wheat balls and sweetened crushed baati."),
            ("Gatte Ki Sabzi", "Gram-flour dumplings cooked in spiced yogurt gravy."),
            ("Ker Sangri", "Traditional Rajasthani preparation made with desert beans and berries.")
        ],

        "Jaipur": [
            ("Dal Baati Churma", "Famous Rajasthani combination of dal, baati and churma."),
            ("Ghevar", "Traditional Rajasthani disc-shaped sweet."),
            ("Pyaaz Kachori", "Crispy pastry filled with spiced onion mixture.")
        ],

        "Udaipur": [
            ("Dal Baati Churma", "Traditional Rajasthani meal."),
            ("Gatte Ki Sabzi", "Gram-flour dumplings cooked in yogurt gravy."),
            ("Mawa Kachori", "Sweet kachori filled with a rich milk-based mixture.")
        ],

        "Jodhpur": [
            ("Makhaniya Lassi", "Rich yogurt-based drink associated with Jodhpur."),
            ("Pyaaz Kachori", "Crispy pastry filled with spiced onions."),
            ("Mirchi Bada", "Large green chilli stuffed and deep-fried in gram-flour batter.")
        ],

        # Maharashtra
        "Lonavala": [
            ("Chikki", "Traditional brittle sweet made with jaggery and nuts."),
            ("Vada Pav", "Popular Maharashtra street food consisting of a spiced potato fritter in a bun."),
            ("Misal Pav", "Spicy sprouted-legume curry served with bread.")
        ],

        "Mahabaleshwar": [
            ("Strawberry with Cream", "Popular dessert featuring locally grown strawberries."),
            ("Corn", "Roasted or boiled corn is a popular hill-station snack."),
            ("Puran Poli", "Sweet flatbread filled with jaggery and lentils.")
        ],

        "Tarkarli": [
            ("Malvani Fish Curry", "Spicy coastal fish curry prepared with coconut and Malvani spices."),
            ("Sol Kadhi", "Refreshing coconut and kokum drink from the Konkan region."),
            ("Prawn Masala", "Spicy coastal preparation of prawns.")
        ],

        "Ajanta Caves": [
            ("Vada Pav", "Popular Maharashtra potato fritter served in a bun."),
            ("Misal Pav", "Spicy sprout curry served with bread."),
            ("Puran Poli", "Sweet Maharashtrian flatbread filled with lentils and jaggery.")
        ],

        "Ellora Caves": [
            ("Vada Pav", "Popular Maharashtra street food."),
            ("Misal Pav", "Spicy Maharashtrian sprout curry served with bread."),
            ("Puran Poli", "Traditional sweet flatbread.")
        ],

        # Goa
        "Goa": [
            ("Goan Fish Curry", "Coconut-based fish curry prepared with Goan spices."),
            ("Prawn Balchão", "Spicy and tangy Goan prawn preparation."),
            ("Bebinca", "Traditional layered Goan dessert.")
        ],

        # Odisha
        "Puri": [
            ("Mahaprasad", "Traditional food offerings associated with the Jagannath Temple."),
            ("Dalma", "Lentils cooked with vegetables and traditional Odisha spices."),
            ("Khaja", "Crispy layered sweet associated with Puri.")
        ],

        "Konark": [
            ("Dalma", "Traditional Odia lentil and vegetable preparation."),
            ("Pakhala Bhata", "Fermented rice dish popular in Odisha."),
            ("Chhena Poda", "Caramelized baked cottage-cheese dessert from Odisha.")
        ],

        # Andhra Pradesh
        "Vizag": [
            ("Andhra Fish Curry", "Spicy fish curry prepared with Andhra-style spices."),
            ("Bamboo Chicken", "Chicken cooked inside bamboo, popular in Andhra tribal regions."),
            ("Pulihora", "Tangy tamarind rice seasoned with spices.")
        ],

        "Araku Valley": [
            ("Bamboo Chicken", "Chicken cooked inside bamboo using local spices."),
            ("Ragi Sangati", "Traditional millet preparation served with curry."),
            ("Andhra Chicken Curry", "Spicy chicken curry prepared in Andhra style.")
        ],

        "Vijayawada": [
            ("Andhra Meals", "Traditional Andhra meal featuring rice, curries, dal and spicy accompaniments."),
            ("Gongura Pachadi", "Tangy chutney made from gongura leaves."),
            ("Pulihora", "Tamarind-flavored rice preparation.")
        ],

        # Telangana
        "Hyderabad": [
            ("Hyderabadi Biryani", "Aromatic rice and meat dish strongly associated with Hyderabad."),
            ("Haleem", "Slow-cooked preparation of meat, lentils and wheat."),
            ("Qubani Ka Meetha", "Traditional Hyderabadi dessert made with dried apricots.")
        ],

        "Warangal": [
            ("Sarva Pindi", "Traditional Telangana savory rice-flour pancake."),
            ("Sakinalu", "Crispy rice-flour snack traditionally prepared in Telangana."),
            ("Jonna Rotte", "Traditional Telangana flatbread made with sorghum flour.")
        ],

        # Uttar Pradesh
        "Agra": [
            ("Agra Petha", "Famous translucent sweet made from ash gourd and associated with Agra."),
            ("Bedai", "Spiced deep-fried bread commonly served with potato curry in the Agra region."),
            ("Mughlai Cuisine", "Rich North Indian cuisine associated with the Mughal culinary tradition of Agra.")
        ],

        # Delhi
        "Delhi": [
            ("Chole Bhature", "Spiced chickpeas served with deep-fried bhature."),
            ("Butter Chicken", "Rich tomato-based chicken dish associated with Delhi's Punjabi cuisine."),
            ("Paratha", "Stuffed or plain layered Indian flatbread widely enjoyed in Delhi.")
        ],

        # Punjab
        "Amritsar": [
            ("Amritsari Kulcha", "Crispy stuffed Punjabi flatbread traditionally served with chickpea curry."),
            ("Amritsari Fish", "Spiced and battered fish preparation associated with Amritsar."),
            ("Lassi", "Traditional thick yogurt-based Punjabi drink.")
        ],

        # Madhya Pradesh
        "Khajuraho": [
            ("Poha", "Flattened rice cooked with onions, spices and herbs."),
            ("Dal Bafla", "Wheat dumplings served with dal and ghee."),
            ("Jalebi", "Crispy spiral-shaped sweet soaked in sugar syrup.")
        ],

        # Arunachal Pradesh
        "Tawang": [
            ("Momos", "Steamed dumplings popular throughout the Himalayan region."),
            ("Thukpa", "Warm noodle soup popular in Arunachal Pradesh."),
            ("Zan", "Traditional porridge-like dish made with millet or other grains.")
        ],

        # Meghalaya
        "Shillong": [
            ("Jadoh", "Traditional Khasi rice and meat preparation."),
            ("Dohneiihong", "Pork cooked with black sesame seeds."),
            ("Tungrymbai", "Fermented soybean preparation from Meghalaya.")
        ],

        "Cherrapunji": [
            ("Jadoh", "Traditional Khasi rice and meat dish."),
            ("Dohneiihong", "Pork preparation cooked with black sesame."),
            ("Tungrymbai", "Traditional fermented soybean dish.")
        ],

        # Mizoram
        "Aizawl": [
            ("Bai", "Traditional Mizo dish made with vegetables and herbs."),
            ("Sawhchiar", "Rice and meat preparation popular in Mizoram."),
            ("Mizo Bamboo Shoot Curry", "Traditional dish using bamboo shoots and local ingredients.")
        ],

        # Nagaland
        "Kohima": [
            ("Smoked Pork with Bamboo Shoot", "Traditional Naga pork preparation with bamboo shoots."),
            ("Axone", "Fermented soybean ingredient widely used in Naga cuisine."),
            ("Naga Chutney", "Spicy chutney prepared with local chillies and ingredients.")
        ],

        # Assam
        "Kaziranga": [
            ("Assamese Thali", "Traditional Assamese meal featuring rice, dal, vegetables and regional preparations."),
            ("Masor Tenga", "Light and tangy Assamese fish curry."),
            ("Pitha", "Traditional Assamese rice-based snack or sweet.")
        ],

        # Andaman
        "Andaman": [
            ("Seafood Curry", "Fresh seafood prepared with coastal spices."),
            ("Grilled Fish", "Fresh local fish grilled with herbs and spices."),
            ("Coconut Prawn Curry", "Prawns cooked in a coconut-based curry.")
        ],

        # Chhattisgarh-style / central fallback
        "Leh": [
            ("Thukpa", "Warm Tibetan-style noodle soup popular in Ladakh."),
            ("Momos", "Steamed dumplings commonly enjoyed in Ladakh."),
            ("Skyu", "Traditional Ladakhi pasta-like dish cooked with vegetables and meat.")
        ],

        # Arunachal / Northeast
        "Tawang": [
            ("Momos", "Steamed dumplings popular in the Himalayan region."),
            ("Thukpa", "Warm noodle soup commonly enjoyed in Arunachal Pradesh."),
            ("Zan", "Traditional porridge-like dish made from grains.")
        ]
    }

    foods = food_data.get(destination)

    if not foods:
        print(
            "No curated local food data for:",
            destination
        )
        return []

    result = []

    for food_name, description in foods[:3]:
        result.append({
            "food_name": food_name,
            "description": description
        })

    print(
        "Curated local foods found:",
        result
    )

    return result
# ============================================================
# MAIN SEARCH FUNCTION
# ============================================================
def search_places(destination, preference=""):

    destination = (
        destination
        or ""
    ).strip()

    if not destination:

        return {
            "destination": "",
            "hotels": [],
            "places": []
        }

    preference = (
        preference
        or ""
    ).strip().lower()

    cache_key = (
        destination.lower()
        + "|"
        + preference
    )
    destination_cache.clear()
    print(
    ">>> SEARCH_PLACES CALLED:",
    destination,
    "| preference:",
    preference
)
    # ========================================================
    # Cache check
    # ========================================================

    if cache_key in destination_cache:

        print(
            f"Using cached travel data for {destination}"
        )

        return destination_cache[
            cache_key
        ]

    # ========================================================
    # Get destination coordinates
    # ========================================================

    location = get_destination_location(
        destination
    )

    if not location:

        print(
            f"Could not find location for {destination}"
        )

        result = {

            "destination": destination,

            "hotels": [],

            "places": []
        }

        destination_cache[
            cache_key
        ] = result

        return result

    destination_lat = location["lat"]
    destination_lon = location["lon"]

    print(
        f"{destination} coordinates:",
        destination_lat,
        destination_lon
    )

    # ========================================================
    # Find hotels
    # ========================================================

    hotels = find_hotels(
        destination,
        destination_lat,
        destination_lon
    )
    # ========================================================
    # Find restaurants
    # ========================================================

    restaurants = find_restaurants(
        destination,
        destination_lat,
        destination_lon
)
    # ========================================================
    # Find tourist places
    # ========================================================

    places = find_places(
    destination,
    destination_lat,
    destination_lon,
    preference
)
    local_foods = search_local_foods(
    destination
)
    # ========================================================
    # Final result
    # ========================================================

    result = {

        "destination": destination,

        "hotels": hotels,
        "restaurants": restaurants,
        "places": places,
        "local_foods": local_foods
    }

    destination_cache[
        cache_key
    ] = result

    return result
