
from database.db import get_db_connection
from config import Config

try:
    conn = get_db_connection()

    if Config.DATABASE_URL:
        print("Neon PostgreSQL Connected Successfully!")
    else:
        print("MySQL Database Connected Successfully!")

    conn.close()

except Exception as e:
    print("Database connection failed:", e)
