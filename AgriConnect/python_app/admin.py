from database import get_connection, get_cursor
from utils import print_table, get_selection
import logging

# ===== ADMIN SECTION =====
def admin_dashboard():
    while True:
        print("\n--- Admin Dashboard ---")
        print("1. View Farmers")
        print("2. View Customers")
        print("3. View Crops")
        print("4. Platform Statistics")
        print("5. Delete User")
        print("6. Logout")
        
        options = ["1", "2", "3", "4", "5", "6"]
        ch = get_selection("Choice: ", options)
        
        conn = get_connection()
        cursor = get_cursor(conn)
        try:
            if ch=="1": 
                cursor.execute("SELECT username, name, email, mobile FROM farmers")
                rows = cursor.fetchall()
                if rows:
                    print_table(["Username", "Name", "Email", "Mobile"], [[r['username'], r['name'], r['email'], r['mobile']] for r in rows])
                else: print("No farmers found.")
                
            elif ch=="2": 
                cursor.execute("SELECT username, name, email, mobile FROM customers")
                rows = cursor.fetchall()
                if rows:
                     print_table(["Username", "Name", "Email", "Mobile"], [[r['username'], r['name'], r['email'], r['mobile']] for r in rows])
                else: print("No customers found.")
                
            elif ch=="3": 
                cursor.execute("SELECT id, name, category, price, qty, farmer FROM crops")
                rows = cursor.fetchall()
                if rows:
                    print_table(["ID", "Name", "Category", "Price", "Qty", "Farmer"], 
                                [[r['id'], r['name'], r['category'], r['price'], r['qty'], r['farmer']] for r in rows])
                else: print("No crops found.")
                
            elif ch=="4":
                view_platform_stats(cursor)
                
            elif ch=="5":
                delete_user(conn, cursor)
                
            elif ch=="6": break
        except Exception as e:
            logging.error(f"Admin error: {e}")
            print("System error.")
        finally:
            cursor.close()
            conn.close()

def view_platform_stats(cursor):
    print("\n--- Platform Statistics ---")
    cursor.execute("SELECT COUNT(*) as count FROM farmers")
    farmers_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM customers")
    customers_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM orders")
    orders_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT SUM(total_price) as total FROM orders")
    total_rev = cursor.fetchone()['total']
    total_rev = total_rev if total_rev else 0
    
    stats = [
        ["Total Farmers", farmers_count],
        ["Total Customers", customers_count],
        ["Total Orders", orders_count],
        ["Total Revenue", f"₹{total_rev}"]
    ]
    print_table(["Metric", "Value"], stats)

def delete_user(conn, cursor):
    print("\n1. Delete Farmer")
    print("2. Delete Customer")
    choice = input("Select user type: ")
    
    username = input("Enter username to delete: ")
    table = "farmers" if choice == "1" else "customers" if choice == "2" else None
    
    if not table:
        print("Invalid choice.")
        return
        
    cursor.execute(f"SELECT * FROM {table} WHERE username=%s", (username,))
    if not cursor.fetchone():
        print("User not found.")
        return
        
    confirm = input(f"Are you sure you want to delete {username} from {table}? (yes/no): ")
    if confirm.lower() == "yes":
        cursor.execute(f"DELETE FROM {table} WHERE username=%s", (username,))
        conn.commit()
        print(f"User {username} deleted.")
        logging.info(f"User deleted by admin: {username}")
    else:
        print("Deletion cancelled.")
