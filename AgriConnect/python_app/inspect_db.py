
from database import get_connection, get_cursor

def inspect_table():
    conn = get_connection()
    cursor = get_cursor(conn)
    cursor.execute("DESCRIBE farmers")
    columns = cursor.fetchall()
    print("Farmers Table Columns:")
    for col in columns:
        print(f"- {col['Field']} ({col['Type']})")
    
    cursor.execute("DESCRIBE customers")
    columns = cursor.fetchall()
    print("\nCustomers Table Columns:")
    for col in columns:
        print(f"- {col['Field']} ({col['Type']})")

    conn.close()

if __name__ == "__main__":
    inspect_table()
