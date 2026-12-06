from database import get_db_connection


# Get all destinations
def get_destinations():
    connection = get_db_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor(dictionary=True)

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

        return destinations

    except Exception as e:
        print("Error fetching destinations:", e)
        return []

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


# Get hotels for a destination
def get_hotels(destination_id):
    connection = get_db_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                hotel_id,
                destination_id,
                name,
                price_per_night,
                rating,
                address,
                image_url
            FROM hotels
            WHERE destination_id = %s
            ORDER BY rating DESC
        """

        cursor.execute(query, (destination_id,))

        hotels = cursor.fetchall()

        return hotels

    except Exception as e:
        print("Error fetching hotels:", e)
        return []

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


# Get visiting places for a destination
def get_places(destination_id):
    connection = get_db_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                place_id,
                destination_id,
                name,
                description,
                entry_fee,
                image_url
            FROM places
            WHERE destination_id = %s
        """

        cursor.execute(query, (destination_id,))

        places = cursor.fetchall()

        return places

    except Exception as e:
        print("Error fetching places:", e)
        return []

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()