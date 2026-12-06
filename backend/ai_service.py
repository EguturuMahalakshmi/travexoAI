from database import get_db_connection


def recommend_destinations(
    budget,
    members,
    male_count,
    female_count,
    trip_type,
    preference,
    season
):
    connection = get_db_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor(dictionary=True)

        # Get all destinations from database
        query = """
            SELECT
                destination_id,
                name,
                state,
                description,
                trip_type,
                preference,
                best_season,
                image_url
            FROM destinations
        """

        cursor.execute(query)
        destinations = cursor.fetchall()

        # Convert user inputs to lowercase for easy comparison
        user_preference = preference.strip().lower()
        user_season = season.strip().lower()
        user_trip_type = trip_type.strip().lower()

        scored_destinations = []

        for destination in destinations:

            destination_preference = (
                destination["preference"] or ""
            ).strip().lower()

            destination_season = (
                destination["best_season"] or ""
            ).strip().lower()

            destination_trip_type = (
                destination["trip_type"] or ""
            ).strip().lower()

            score = 0

            # Preference is the most important factor
            if destination_preference == user_preference:
                score += 50

            # Season matching
            if destination_season == user_season:
                score += 25

            # Trip type matching
            if destination_trip_type == user_trip_type:
                score += 20

            # Small bonus for related trip types
            if user_trip_type == "friends trip":
                if destination_trip_type in [
                    "friends trip",
                    "couple trip"
                ]:
                    score += 5

            elif user_trip_type == "couple trip":
                if destination_trip_type in [
                    "couple trip",
                    "friends trip"
                ]:
                    score += 5

            elif user_trip_type == "family trip":
                if destination_trip_type == "family trip":
                    score += 5

            elif user_trip_type == "solo trip":
                if destination_trip_type in [
                    "friends trip",
                    "couple trip"
                ]:
                    score += 5

            # Only destinations matching the main preference
            # are recommended.
            if destination_preference == user_preference:
                scored_destinations.append(
                    (score, destination)
                )

        # Sort by highest score
        scored_destinations.sort(
            key=lambda item: item[0],
            reverse=True
        )

        # Return top 6 destinations
        recommendations = [
            destination
            for score, destination in scored_destinations[:6]
        ]

        return recommendations

    except Exception as e:
        print("Recommendation error:", e)
        return []

    finally:
        cursor.close()
        connection.close()