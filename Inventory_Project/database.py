import mysql.connector
from mysql.connector import Error

def create_connection():
    """
    Creates and returns a connection to the MySQL database.
    """
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='inventory_db',
            user='root',
            password='Vineet_07!' # <-- Change this to your root password!
        )
        if connection.is_connected():
            print("Successfully connected to the database!")
            return connection
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None

if __name__ == "__main__":
    conn = create_connection()
    if conn:
        conn.close()
        print("Connection closed.")