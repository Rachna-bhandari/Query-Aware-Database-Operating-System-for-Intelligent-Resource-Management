import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",            # XAMPP default is empty
    "database": "query_os_db",
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)
