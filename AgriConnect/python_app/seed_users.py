import mysql.connector
from database import get_connection, get_cursor
from utils import hash_password

def seed_users():
    try:
        conn = get_connection()
        cursor = get_cursor(conn)
        
        default_pass = "pass123"
        hashed_pass = hash_password(default_pass)
        
        farmers = [
            ("farmer_john", "John Doe", "john@farm.com", "9876543210"),
            ("farmer_jane", "Jane Smith", "jane@farm.com", "9876543211"),
            ("farmer_bob", "Bob Brown", "bob@farm.com", "9876543212"),
            ("farmer_alice", "Alice Green", "alice@farm.com", "9876543213"),
            ("farmer_mike", "Mike White", "mike@farm.com", "9876543214")
        ]
        
        customers = [
            ("cust_tom", "Tom User", "tom@mail.com", "9123456780"),
            ("cust_jerry", "Jerry User", "jerry@mail.com", "9123456781"),
            ("cust_sarah", "Sarah User", "sarah@mail.com", "9123456782")
        ]
        
        print(f"\n--- Seeding Farmers ---\nDefault Password: {default_pass}\n")
        
        for f in farmers:
            try:
                cursor.execute("SELECT * FROM farmers WHERE username=%s", (f[0],))
                if cursor.fetchone():
                    print(f"Farmer {f[0]} already exists.")
                else:
                    cursor.execute(
                        "INSERT INTO farmers (username, password, name, email, mobile) VALUES (%s, %s, %s, %s, %s)",
                        (f[0], hashed_pass, f[1], f[2], f[3])
                    )
                    print(f"Added Farmer: {f[0]}")
            except mysql.connector.Error as err:
                print(f"Error adding {f[0]}: {err}")

        print("\n--- Seeding Customers ---\n")
        for c in customers:
            try:
                cursor.execute("SELECT * FROM customers WHERE username=%s", (c[0],))
                if cursor.fetchone():
                    print(f"Customer {c[0]} already exists.")
                else:
                    cursor.execute(
                        "INSERT INTO customers (username, password, name, email, mobile) VALUES (%s, %s, %s, %s, %s)",
                        (c[0], hashed_pass, c[1], c[2], c[3])
                    )
                    print(f"Added Customer: {c[0]}")
            except mysql.connector.Error as err:
                print(f"Error adding {c[0]}: {err}")

        conn.commit()
    except Exception as e:
        print(f"Critical Error: {e}")
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()

if __name__ == "__main__":
    seed_users()
