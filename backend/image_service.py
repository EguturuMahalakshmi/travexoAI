
import os
import re
import requests
from difflib import SequenceMatcher

from dotenv import load_dotenv

load_dotenv()


# ==================================================
# API SETTINGS
# ==================================================

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")

PEXELS_URL = "https://api.pexels.com/v1/search"

WIKIMEDIA_URL = (
    "https://commons.wikimedia.org/w/api.php"
)

HEADERS = {
    "User-Agent": (
        "TravexoAI/1.0 "
        "(travel recommendation project)"
    )
}


# ==================================================
# IMAGE CACHE
# ==================================================

image_cache = {}

used_image_urls = set()

pexels_rate_limited = False
wikimedia_rate_limited = False




# ==================================================
# TEXT NORMALIZATION
# ==================================================

def normalize_text(text):
    if not text:
        return ""

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==================================================
# TEXT MATCH SCORE
# ==================================================

def calculate_match_score(
    search_text,
    result_text
):
    search_text = normalize_text(
        search_text
    )

    result_text = normalize_text(
        result_text
    )

    if not search_text or not result_text:
        return 0

    # Generic words should not decide
    # whether an image belongs to a place.
    stop_words = {
        "india",
        "indian",
        "tourism",
        "tourist",
        "travel",
        "famous",
        "place",
        "places",
        "view",
        "scenic",
        "destination",
        "the",
        "and",
        "of",
        "in"
    }

    search_words = [
        word
        for word in search_text.split()
        if word not in stop_words
        and len(word) >= 3
    ]

    result_words = set(
        word
        for word in result_text.split()
        if word not in stop_words
        and len(word) >= 3
    )

    if not search_words:
        return 0

    matching_words = [
        word
        for word in search_words
        if word in result_words
    ]

    match_count = len(
        matching_words
    )

    # If no meaningful place-name word
    # matches, reject the image completely.
    if match_count == 0:
        return 0

    score = (
        match_count * 35
    )

    similarity = SequenceMatcher(
        None,
        search_text,
        result_text
    ).ratio()

    score += similarity * 20

    # Strong bonus only when the meaningful
    # search phrase appears in the result.
    meaningful_search = " ".join(
        search_words
    )

    if meaningful_search in result_text:
        score += 40

    return score


# ==================================================
# CHECK GENERIC / BAD IMAGE RESULT
# ==================================================

def is_generic_image_title(title):
    if not title:
        return True

    text = normalize_text(title)

    generic_words = [
        "india",
        "travel",
        "tourism",
        "tourist",
        "landscape",
        "nature",
        "mountain",
        "forest",
        "beach",
        "hotel",
        "resort",
        "building",
        "city",
        "street",
        "view",
        "vacation",
        "trip"
    ]

    # A title consisting only of generic
    # words is not useful for exact matching.
    words = set(text.split())

    if words and words.issubset(
        set(generic_words)
    ):
        return True

    return False


# ==================================================
# WIKIMEDIA SEARCH
# ==================================================

def search_wikimedia_images(
    query,
    max_results=15
):
    global wikimedia_rate_limited

    if wikimedia_rate_limited:
        return []

    
    """
    Return multiple Wikimedia image results
    instead of blindly returning the first one.
    """

    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": max_results,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "iiurlwidth": 1200,
        "format": "json",
        "origin": "*"
    }

    try:
        response = requests.get(
             WIKIMEDIA_URL,
             params=params,
             headers=HEADERS,
             timeout=15
        )

# Wikimedia rate limit
        if response.status_code == 429:

            wikimedia_rate_limited = True
  
            print(
                "Wikimedia rate limit reached. "
                "Stopping further Wikimedia requests."
            )

            return []

        response.raise_for_status()

        data = response.json()

        pages = (
            data
            .get("query", {})
            .get("pages", {})
        )

        results = []

        for page in pages.values():

            title = page.get(
                "title",
                ""
            )

            if is_generic_image_title(
                title
            ):
                continue

            imageinfo = page.get(
                "imageinfo",
                []
            )

            if not imageinfo:
                continue

            info = imageinfo[0]

            image_url = info.get(
                "thumburl"
            )

            if not image_url:
                image_url = info.get(
                    "url"
                )

            if not image_url:
                continue

            metadata = info.get(
                "extmetadata",
                {}
            )

            description = (
                metadata
                .get("ImageDescription", {})
                .get("value", "")
            )

            results.append({
                "title": title,
                "description": description,
                "url": image_url
            })

        return results

    except requests.RequestException as e:
        print(
            "Wikimedia error:",
            e
        )

    except Exception as e:
        print(
            "Wikimedia processing error:",
            e
        )

    return []
# ==================================================
# GET BEST WIKIMEDIA IMAGE
# ==================================================

def get_best_wikimedia_image(
    search_text,
    queries
):
    candidates = []

    for query in queries:

        results = search_wikimedia_images(
            query
        )

        for result in results:

            if result["url"] in used_image_urls:
                continue

            title = (
                result.get("title")
                or ""
            ).strip()

            description = (
                result.get("description")
                or ""
            ).strip()

            # ------------------------------------------
            # REJECT DOCUMENTS / PDF FILES
            # ------------------------------------------

            title_lower = title.lower()

            blocked_extensions = [
                ".pdf",
                ".doc",
                ".docx",
                ".txt",
                ".ppt",
                ".pptx",
                ".xls",
                ".xlsx"
            ]

            if any(
                title_lower.endswith(extension)
                for extension in blocked_extensions
            ):
                continue

            blocked_words = [
                "pdf",
                "document",
                "newspaper",
                "daily times",
                "gazette",
                "report"
            ]

            if any(
                word in title_lower
                for word in blocked_words
            ):
                continue

            # ------------------------------------------
            # CALCULATE MATCH SCORE
            # ------------------------------------------

            combined_text = (
                title
                + " "
                + description
            )

            score = calculate_match_score(
                search_text,
                combined_text
            )

            candidates.append({
                "url": result["url"],
                "title": title,
                "score": score
            })

    if not candidates:
        return None

    candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    best = candidates[0]

    # ------------------------------------------
    # REJECT WEAK WIKIMEDIA MATCHES
    # ------------------------------------------

    if best["score"] < 25:
        return None

    used_image_urls.add(
        best["url"]
    )

    print(
        "Wikimedia image selected:",
        best["title"],
        "| score:",
        round(best["score"], 2)
    )

    return best["url"]

# ==================================================
# PEXELS SEARCH
# ==================================================
def search_pexels_images(
    query,
    max_results=3
):
    global pexels_rate_limited

    if pexels_rate_limited:
        return []

    if not PEXELS_API_KEY:
        return []

    # Cache Pexels search results
    cache_key = (
        "pexels_search:"
        + normalize_text(query)
        + ":"
        + str(max_results)
    )

    if cache_key in image_cache:
        return image_cache[cache_key]

    headers = {
        "Authorization": PEXELS_API_KEY
    }

    params = {
        "query": query,
        "orientation": "landscape",
        "size": "large",
        "per_page": max_results
    }

    try:
        response = requests.get(
            PEXELS_URL,
            headers=headers,
            params=params,
            timeout=15
        )

        # Pexels rate limit
        if response.status_code == 429:
            pexels_rate_limited = True

            print(
                "Pexels rate limit reached. "
                "Stopping further Pexels requests."
            )

            return []

        response.raise_for_status()

        data = response.json()

        photos = data.get(
            "photos"
        ) or []

        results = []

        for photo in photos:

            src = photo.get(
                "src"
            ) or {}

            image_url = src.get(
                "landscape"
            )

            if not image_url:
                continue

            alt = photo.get(
                "alt"
            ) or ""

            results.append({
                "url": image_url,
                "title": alt
            })

        # Save successful result in cache
        image_cache[cache_key] = results

        return results

    except requests.RequestException as e:
        print(
            "Pexels error:",
            e
        )

    except Exception as e:
        print(
            "Pexels processing error:",
            e
        )

    return []

# ==================================================
# GET BEST PEXELS IMAGE
# ==================================================

def get_best_pexels_image(
    search_text,
    queries
):

    for query in queries:

        results = search_pexels_images(
            query
        )

        if not results:
            continue

        candidates = []

        for result in results:

            if result["url"] in used_image_urls:
                continue

            score = calculate_match_score(
                search_text,
                result["title"]
            )

            candidates.append({
                "url": result["url"],
                "title": result["title"],
                "score": score
            })

        if not candidates:
            continue

        candidates.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        best = candidates[0]

        # --------------------------------------------------
        # Reject weak Pexels matches.
        # --------------------------------------------------

        if best["score"] < 25:
            continue

        used_image_urls.add(
            best["url"]
        )

        print(
            "Pexels image selected:",
            best["title"],
            "| score:",
            round(best["score"], 2),
            "| query:",
            query
        )

        return best["url"]

    return None
# ==================================================
# DESTINATION IMAGE
# ==================================================

def get_destination_image(
    destination
):

    cache_key = (
        "destination:"
        + normalize_text(destination)
    )

    if cache_key in image_cache:
        return image_cache[cache_key]
    if destination.strip().lower() == "goa":
        queries = [
            "Goa beach India",
            "Palolem Beach Goa India",
            "Baga Beach Goa India",
            "Calangute Beach Goa India",
            "Vagator Beach Goa India"
        ]
    else:
        queries = [
            f"{destination} tourism India",
            f"{destination} travel India",
            f"{destination} famous places India",
            f"{destination} scenic view India"
        ]

    # Wikimedia first
    image = get_best_wikimedia_image(
    destination,
    queries
    )

# Pexels fallback
    if not image:

        image = get_best_pexels_image(
            destination,
            queries
    )

    # Local fallback
    if not image:

        local_images = {

            "Goa":
                "/images/destinations/Goa.jpg",

            "Gokarna":
                "/images/destinations/Gokarna.jpg",

            "Manali":
                "/images/destinations/Manali.jpg",

            "Munnar":
                "/images/destinations/Munnar.jpg",

            "Ooty":
                "/images/destinations/Ooty.jpg",

            "Pondicherry":
                "/images/destinations/Pondicherry.jpg"
        }

        image = local_images.get(
            destination,
            "/images/destinations/default.jpg"
        )

    image_cache[cache_key] = image

    return image
# ==================================================
# HOTEL IMAGE
# ==================================================

def get_hotel_image(
    hotel_name,
    destination=None
):

    hotel_name = (
        hotel_name or ""
    ).strip()

    if not hotel_name:
        return "/images/destinations/default.jpg"

    # ------------------------------------------
    # Search using hotel name only for scoring
    # ------------------------------------------

    search_text = hotel_name

    if destination:

        queries = [
            f"{hotel_name} {destination} India",
            f"{hotel_name} hotel {destination}",
            f"{hotel_name} {destination}"
        ]

    else:

        queries = [
            f"{hotel_name} India",
            f"{hotel_name} hotel India"
        ]

    cache_key = (
        "hotel:"
        + normalize_text(hotel_name)
    )

    if cache_key in image_cache:
        return image_cache[cache_key]
    print(
        "Hotel image request:",
        hotel_name
    )

    # ------------------------------------------
    # 1. WIKIMEDIA
    # ------------------------------------------

    image = get_best_wikimedia_image(
        search_text,
        queries
    )

    # ------------------------------------------
    # 2. PEXELS
    # ------------------------------------------

    if not image:

        image = get_best_pexels_image(
            search_text,
            queries
        )
    # ------------------------------------------
    # 3. SAFE GENERIC HOTEL FALLBACK
    # ------------------------------------------

    global generic_hotel_image_cache

    if not image:

        

            hotel_fallback_queries = [
                "hotel room India",
                "luxury hotel room India",
                "hotel interior India",
                "hotel resort India"
            ]

            blocked_words = [
                "mountain",
                "mountains",
                "hill",
                "hills",
                "beach",
                "lake",
                "valley",
                "forest",
                "waterfall",
                "landscape",
                "scenic",
                "nature",
                "travel",
                "tourism"
            ]

            for query in hotel_fallback_queries:

                results = search_pexels_images(
                    query,
                    max_results=5
                )

                for result in results:

                    if result["url"] in used_image_urls:
                        continue

                    title = (
                        result.get("title")
                        or ""
                    ).lower()

                    if any(
                        word in title
                        for word in blocked_words
                    ):
                        continue

                    used_image_urls.add(
                        result["url"]
                    )

                    print(
                        "Generic hotel image selected:",
                        result["title"],
                        "| query:",
                        query
                    )

                    image = result["url"]

                    # Save successful generic image
                    generic_hotel_image_cache = image

                    break

                if image:
                    break
    # ------------------------------------------
    # 4. FINAL TRAVEXO FALLBACK
    # ------------------------------------------

    if not image:

        image = (
            "/images/destinations/default.jpg"
        )

    image_cache[cache_key] = image

    return image
# ==================================================
# RESTAURANT IMAGE
# ==================================================
# ==================================================
# RESTAURANT IMAGE
# ==================================================

def get_restaurant_image(
    restaurant_name,
    destination=None
):

    restaurant_name = (
        restaurant_name or ""
    ).strip()

    if not restaurant_name:
        return "/images/restaurants/default.jpg"

    # --------------------------------------------------
    # CACHE
    # --------------------------------------------------

    cache_key = (
        "restaurant:"
        + normalize_text(restaurant_name)
    )

    if cache_key in image_cache:
        return image_cache[cache_key]

    # --------------------------------------------------
    # SEARCH QUERIES
    # --------------------------------------------------

    if destination:

        queries = [
            f"{restaurant_name} {destination}",
            f"{restaurant_name} restaurant {destination}",
            f"{restaurant_name} cafe {destination}"
        ]

    else:

        queries = [
            f"{restaurant_name} restaurant",
            f"{restaurant_name} cafe"
        ]

    # --------------------------------------------------
    # IMPORTANT:
    # Score using restaurant name only
    # --------------------------------------------------

    search_text = restaurant_name

    print(
        "Restaurant image request:",
        restaurant_name,
        "| destination:",
        destination
    )

    # --------------------------------------------------
    # 1. WIKIMEDIA
    # --------------------------------------------------

    image = get_best_wikimedia_image(
        search_text,
        queries
    )

    if image:

        image_cache[cache_key] = image

        print(
            "Restaurant Wikimedia image selected:",
            restaurant_name
        )

        return image

    # --------------------------------------------------
    # 2. PEXELS
    # --------------------------------------------------

    image = get_best_pexels_image(
        search_text,
        queries
    )

    if image:

        image_cache[cache_key] = image

        print(
            "Restaurant Pexels image selected:",
            restaurant_name
        )

        return image

    # --------------------------------------------------
    # 3. GENERIC RESTAURANT IMAGE
    #
    # Only try this if Pexels is still available.
    # --------------------------------------------------

    if not pexels_rate_limited:

        generic_queries = [
            "Indian restaurant interior",
            "Indian restaurant dining",
            "South Indian restaurant",
            "restaurant dining India"
        ]

        blocked_words = [
            "mountain",
            "mountains",
            "hill",
            "hills",
            "beach",
            "lake",
            "valley",
            "forest",
            "waterfall",
            "landscape",
            "scenic",
            "nature",
            "travel",
            "tourism"
        ]

        for query in generic_queries:

            results = search_pexels_images(
                query,
                max_results=5
            )

            for result in results:

                image_url = result.get("url")

                if not image_url:
                    continue

                if image_url in used_image_urls:
                    continue

                title = (
                    result.get("title")
                    or ""
                ).lower()

                if any(
                    word in title
                    for word in blocked_words
                ):
                    continue

                used_image_urls.add(image_url)

                image = image_url

                print(
                    "Generic restaurant image selected:",
                    result.get("title"),
                    "| query:",
                    query
                )

                image_cache[cache_key] = image

                return image

    # --------------------------------------------------
    # 4. FINAL FALLBACK
    # --------------------------------------------------

    image = "/images/restaurants/default.jpg"

    image_cache[cache_key] = image

    print(
        "Restaurant default image used:",
        restaurant_name
    )

    return image
# ==================================================
# TOURIST PLACE IMAGE
# ==================================================

def get_place_image(
    place_name,
    destination=None
):

    place_name = (place_name or "").strip()

    if not place_name:
        return "/images/destinations/default.jpg"

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

    if destination:
        search_text = f"{place_name} {destination}"
        query = f"{place_name} {destination} India"
    else:
        search_text = place_name
        query = f"{place_name} India"

    # --------------------------------------------------
    # CACHE
    # --------------------------------------------------

    cache_key = (
        "place:"
        + normalize_text(search_text)
    )

    if cache_key in image_cache:
        return image_cache[cache_key]

    # --------------------------------------------------
    # ONE WIKIMEDIA SEARCH
    # --------------------------------------------------

    image = get_best_wikimedia_image(
        search_text,
        [query]
    )

    # --------------------------------------------------
    # ONE PEXELS SEARCH
    # --------------------------------------------------

    if not image:
        image = get_best_pexels_image(
            search_text,
            [query]
        )

    # --------------------------------------------------
    # DEFAULT ONLY IF BOTH FAIL
    # --------------------------------------------------

    if not image:
        image = "/images/destinations/default.jpg"

    # --------------------------------------------------
    # CACHE
    # --------------------------------------------------

    image_cache[cache_key] = image

    return image