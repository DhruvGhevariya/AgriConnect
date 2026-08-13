import mysql.connector
from mysql.connector import pooling
import json
import os

# ===== DATABASE CONNECTION POOLING =====

CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'config.json')

def load_config():
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {CONFIG_FILE} not found. Please create it.")
        exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {CONFIG_FILE}.")
        exit(1)

db_config = load_config()

try:
    # Create a connection pool
    cnx_pool = mysql.connector.pooling.MySQLConnectionPool(
        pool_name="agri_pool",
        pool_size=5,
        pool_reset_session=True,
        **db_config
    )
except mysql.connector.Error as err:
    print(f"Error creating connection pool: {err}")
    exit(1)

def get_connection():
    """Get a connection from the pool."""
    try:
        conn = cnx_pool.get_connection()
        return conn
    except mysql.connector.Error as err:
        print(f"Error getting connection from pool: {err}")
        raise

def get_cursor(conn):
    """Get a dictionary cursor."""
    return conn.cursor(dictionary=True)

def init_db():
    """
    Initialize database schema updates and default data.
    """
    conn = get_connection()
    cursor = get_cursor(conn)
    
    try:
        # Check and add 'status' column to orders if not exists
        cursor.execute("DESCRIBE orders")
        columns = [row['Field'] for row in cursor.fetchall()]
        
        if 'status' not in columns:
            print("Migrating: Adding 'status' column to orders table...")
            cursor.execute("ALTER TABLE orders ADD COLUMN status VARCHAR(20) DEFAULT 'Pending'")
            
        if 'rating' not in columns:
            print("Migrating: Adding 'rating' column to orders table...")
            cursor.execute("ALTER TABLE orders ADD COLUMN rating INT DEFAULT NULL")
            
        if 'bill_id' not in columns:
            print("Migrating: Adding 'bill_id' column to orders table...")
            cursor.execute("ALTER TABLE orders ADD COLUMN bill_id INT DEFAULT NULL")

        # Create bills table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                id INT AUTO_INCREMENT PRIMARY KEY,
                customer VARCHAR(50) NOT NULL,
                bill_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                total_amount DECIMAL(10, 2) NOT NULL,
                pdf_data LONGBLOB
            )
        """)

        # Create categories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50) UNIQUE NOT NULL
            )
        """)
        
        # Insert default categories
        default_cats = ["Vegetables", "Fruits", "Grains", "Pulses", "Spices"]
        cursor.execute("SELECT COUNT(*) as count FROM categories")
        if cursor.fetchone()['count'] == 0:
            print("Initializing default categories...")
            for cat in default_cats:
                try:
                    cursor.execute("INSERT INTO categories (name) VALUES (%s)", (cat,))
                except mysql.connector.Error:
                    pass # Ignore duplicate errors
        
        conn.commit()
            
    except mysql.connector.Error as err:
        print(f"Database initialization error: {err}")
    finally:
        cursor.close()
        conn.close()

# Auto-run initialization on import
init_db()
