import pymysql
from dotenv import load_dotenv
import os

load_dotenv()


def get_db_connection():

    try:
        print("DB_HOST:", repr(os.getenv("DB_HOST")))
        print("DB_PORT:", repr(os.getenv("DB_PORT")))
        print("DB_USER:", repr(os.getenv("DB_USER")))
        print("DB_PASSWORD_SET:", bool(os.getenv("DB_PASSWORD")))
        connection = pymysql.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=10,
            read_timeout=10,
            write_timeout=10,
            autocommit=False
        )

        return connection

    except pymysql.MySQLError as error:
        print("Database connection error:", error)
        raise