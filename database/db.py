import mysql.connector
import psycopg2
from psycopg2.extras import RealDictCursor
from config import Config


def get_db_connection():

    # Use Neon PostgreSQL when DATABASE_URL is configured
    if Config.DATABASE_URL:
        connection = psycopg2.connect(
            Config.DATABASE_URL,
            cursor_factory=RealDictCursor
        )
        return connection

    # Otherwise, use local MySQL
    connection = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE
    )

    return connection