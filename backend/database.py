import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    try:
        db_config = {
            "host": os.getenv("DB_HOST"),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD"),
            "database": os.getenv("DB_NAME"),
            "port": int(os.getenv("DB_PORT", "3306"))
        }

        # Enable secure SSL connection when configured
        ssl_ca = os.getenv("DB_SSL_CA")

        if ssl_ca:
            db_config.update({
                "ssl_ca": ssl_ca,
                "ssl_verify_cert": True,
                "ssl_verify_identity": True
            })

        connection = mysql.connector.connect(**db_config)

        if connection.is_connected():
            return connection

    except Error as e:
        print("Database connection error:", e)

    return None