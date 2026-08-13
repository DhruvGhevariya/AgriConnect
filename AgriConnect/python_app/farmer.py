import matplotlib.pyplot as plt
import csv
import logging
from database import get_connection, get_cursor
from utils import generate_otp, hash_password, validate_email, validate_mobile, print_table, get_int_input, get_selection

# ===== FARMER SECTION =====
def farmer_register():
    print("\n--- Farmer Registration ---")
    u = input("Username: ")
    p = input("Password: ")
    name = input("Name: ")
    
    while True:
        email = input("Email: ")
        if validate_email(email): break
        print("[!] Invalid email format.")
        
    while True:
        mobile = input("Mobile (10 digits): ")
        if validate_mobile(mobile): break
        print("[!] Invalid mobile format.")

    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT * FROM farmers WHERE username=%s", (u,))
        if cursor.fetchone(): 
            print("Farmer exists")
            return
            
        hashed_pw = hash_password(p)
        cursor.execute("INSERT INTO farmers VALUES (%s,%s,%s,%s,%s)", (u, hashed_pw, name, email, mobile))
        conn.commit()
        print("Farmer registered successfully!")
        logging.info(f"New farmer registered: {u}")
    except Exception as e:
        logging.error(f"Error registering farmer {u}: {e}")
        print("Error during registration.")
    finally:
        cursor.close()
        conn.close()

def farmer_login():
    u = input("Username: ")
    p = input("Password: ")
    hashed_pw = hash_password(p)
    
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        # Try hashed password first
        cursor.execute("SELECT * FROM farmers WHERE username=%s AND password=%s", (u, hashed_pw))
        farmer = cursor.fetchone()
        
        # Fallback for legacy plain text passwords
        if not farmer:
            cursor.execute("SELECT * FROM farmers WHERE username=%s AND password=%s", (u, p))
            farmer = cursor.fetchone()
            if farmer:
                print("[System] Migrating password to secure hash...")
                cursor.execute("UPDATE farmers SET password=%s WHERE username=%s", (hashed_pw, u))
                conn.commit()

        if farmer:
            otp = generate_otp()
            print(f"\n[SMS Simulation] OTP sent to registered mobile: {otp}")
            if input("Enter 6-digit OTP: ") == str(otp): 
                logging.info(f"Farmer login successful: {u}")
                check_low_stock(u)
                farmer_dashboard(u)
            else: 
                print("OTP failed")
                logging.warning(f"Failed OTP login for farmer: {u}")
        else: 
            print("Invalid login credentials")
            logging.warning(f"Failed login attempt for farmer: {u}")
    except Exception as e:
        logging.error(f"Login error for {u}: {e}")
    finally:
        cursor.close()
        conn.close()

def check_low_stock(farmer):
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT name, qty FROM crops WHERE farmer=%s AND qty < 10", (farmer,))
        low_stock = cursor.fetchall()
        if low_stock:
            print("\n" + "!"*40)
            print("ALERT: LOW STOCK WARNING")
            print("!"*40)
            for crop in low_stock:
                print(f"- {crop['name']}: Only {crop['qty']}kg remaining")
            print("-" * 40)
    finally:
        cursor.close()
        conn.close()

def export_sales_report(farmer):
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT * FROM orders WHERE farmer=%s", (farmer,))
        orders = cursor.fetchall()
        if not orders:
            print("No sales to export.")
            return
            
        filename = f"sales_report_{farmer}.csv"
        with open(filename, 'w', newline='') as csvfile:
            fieldnames = orders[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for order in orders:
                writer.writerow(order)
        print(f"\n[✔] Sales report exported to '{filename}'")
        logging.info(f"Sales report exported for {farmer}")
    except Exception as e:
        print(f"Error exporting report: {e}")
        logging.error(f"Export error for {farmer}: {e}")
    finally:
        cursor.close()
        conn.close()

def view_selling_graph(farmer):
    # Mapping: { 'username': [OCT, NOV, DEC, JAN] }
    fixed_history_map={
        'farmer1': [14000, 9000, 13000, 7000],
        'farmer2': [25000, 17000, 14000, 16000],
        'farmer3': [9000, 12000, 18000, 15000],
        'farmer4': [8000, 14000, 13000, 19000],
        'farmer5': [9000, 7500, 10000, 8000]
    }
    
    historical_data = fixed_history_map.get(farmer, [0, 0, 0, 0])
    
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("""
            SELECT SUM(total_price) as feb_total 
            FROM orders 
            WHERE farmer=%s AND MONTH(order_date) = 2
        """, (farmer,))
        
        result = cursor.fetchone()
        feb_earnings = result['feb_total'] if result['feb_total'] else 0
    finally:
        cursor.close()
        conn.close()
    
    months = ['OCT', 'NOV', 'DEC', 'JAN', 'FEB']
    selling_data = historical_data + [feb_earnings] 
    
    try:
        plt.figure(figsize=(10, 6))
        plt.plot(months, selling_data, marker='o', color='green', linewidth=3, markersize=10, label='Revenue')
        
        for i, v in enumerate(selling_data):
            plt.text(i, v + 500, f"₹{v}", ha='center', fontweight='bold')
            
        plt.title(f"Performance Graph: {farmer}", fontsize=14)
        plt.xlabel("Month", fontsize=12)
        plt.ylabel("Selling Cost (₹)", fontsize=12)
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.ylim(0, max(selling_data) + 5000)
        plt.legend()
        plt.show()
    except Exception as e:
        print("Error displaying graph. Ensure matplotlib is installed.")
        logging.error(f"Graph error: {e}")

def farmer_dashboard(farmer):
    while True:
        print(f"\n--- Farmer Dashboard ({farmer}) ---")
        print("1.Add Crop\n2.View Crops\n3.Update Crop\n4.Delete Crop\n5.View Orders & Earnings\n6.View Sales Graph\n7.Export Sales Report\n8.Manage Orders\n9.Logout")
        
        options = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
        ch = get_selection("Choice: ", options)
        
        if ch=="1": add_crop(farmer)
        elif ch=="2": view_farmer_crops(farmer)
        elif ch=="3": update_crop(farmer)
        elif ch=="4": delete_crop(farmer)
        elif ch=="5": view_farmer_orders(farmer)
        elif ch=="6": view_selling_graph(farmer)
        elif ch=="7": export_sales_report(farmer)
        elif ch=="8": manage_orders(farmer)
        elif ch=="9": break

def manage_orders(farmer):
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        # Check for pending orders
        cursor.execute("SELECT id, crop, quantity, total_price, customer, order_date FROM orders WHERE farmer=%s AND status='Pending'", (farmer,))
        pending = cursor.fetchall()
        
        if not pending:
            print("\nNo pending orders to process.")
            return

        print("\n--- Pending Orders ---")
        headers = ["ID", "Crop", "Qty", "Total", "Customer", "Date"]
        data = [[p['id'], p['crop'], p['quantity'], p['total_price'], p['customer'], p['order_date']] for p in pending]
        print_table(headers, data)
        
        print("\nEnter Order ID to process (or 'c' to cancel):")
        choice = input("> ").strip().lower()
        
        if choice == 'c': return
        
        # Validate ID
        selected_order = next((p for p in pending if str(p['id']) == choice), None)
        
        if selected_order:
            print(f"\nSelected Order #{choice}: {selected_order['crop']} ({selected_order['quantity']}kg)")
            action = input("Action (A=Accept, R=Reject, C=Cancel): ").strip().upper()
            
            if action == 'A':
                cursor.execute("UPDATE orders SET status='Accepted' WHERE id=%s", (choice,))
                conn.commit()
                print(f"Order #{choice} ACCEPTED.")
                logging.info(f"Order {choice} accepted by {farmer}")
            elif action == 'R':
                cursor.execute("UPDATE orders SET status='Rejected' WHERE id=%s", (choice,))
                conn.commit()
                print(f"Order #{choice} REJECTED.")
                logging.info(f"Order {choice} rejected by {farmer}")
            elif action == 'C':
                print("Action cancelled.")
            else:
                print("Invalid action.")
        else:
            print("Invalid Order ID.")
            
    except Exception as e:
        print(f"Error managing orders: {e}")
        logging.error(f"Manage orders error: {e}")
    finally:
        cursor.close()
        conn.close()

def add_crop(farmer):
    name = input("Crop Name: ")
    
    # Select Category from DB
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT name FROM categories")
        cats = [row['name'] for row in cursor.fetchall()]
        
        if not cats:
            print("No categories found. Adding as 'Uncategorized'.")
            cat = "Uncategorized"
        else:
            print("\nSelect Category:")
            for i, c in enumerate(cats, 1):
                print(f"{i}. {c}")
            print(f"{len(cats)+1}. Other (Type new)")
            
            choice = get_int_input("Choice: ", 1, len(cats)+1)
            if choice == len(cats)+1:
                cat = input("Enter new Category: ")
            else:
                cat = cats[choice-1]
                
        price = get_int_input("Price per kg: ", 1)
        qty = get_int_input("Quantity (kg): ", 1)
        
        cursor.execute("INSERT INTO crops (farmer,name,category,price,qty) VALUES (%s,%s,%s,%s,%s)",(farmer,name,cat,price,qty))
        conn.commit()
        print("Crop added successfully")
        logging.info(f"Crop added: {name} by {farmer}")
    except Exception as e:
        print("Error adding crop.")
        logging.error(f"Add crop error: {e}")
    finally:
        cursor.close()
        conn.close()

def view_farmer_crops(farmer):
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT name, category, price, qty FROM crops WHERE farmer=%s", (farmer,))
        rows = cursor.fetchall()
        print("\n--- Your Registered Crops ---")
        if rows:
            headers = ["Name", "Category", "Price", "Qty"]
            data = [[r['name'], r['category'], r['price'], r['qty']] for r in rows]
            print_table(headers, data)
        else:
            print("No crops registered.")
    finally:
        cursor.close()
        conn.close()

def update_crop(farmer):
    crop = input("Crop name to update: ")
    
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT * FROM crops WHERE farmer=%s AND name=%s", (farmer, crop))
        c = cursor.fetchone()
        
        if not c:
            print("Crop not found")
            return
            
        print(f"Updating {crop} (Current Price: {c['price']}, Qty: {c['qty']})")
        print("Press Enter to keep current value.")
        
        price_in = input(f"New Price: ")
        new_price = int(price_in) if price_in.strip() else c['price']
        
        qty_in = input(f"New Qty: ")
        new_qty = int(qty_in) if qty_in.strip() else c['qty']
        
        cursor.execute("UPDATE crops SET price=%s, qty=%s WHERE id=%s", (new_price, new_qty, c['id']))
        conn.commit()
        print("Updated successfully")
        logging.info(f"Crop updated: {crop} by {farmer}")
    except ValueError:
        print("Invalid input. Update failed.")
    except Exception as e:
        logging.error(f"Update crop error: {e}")
    finally:
        cursor.close()
        conn.close()

def delete_crop(farmer):
    crop = input("Crop name to delete: ")
    
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("DELETE FROM crops WHERE farmer=%s AND name=%s", (farmer, crop))
        conn.commit()
        print("Deleted")
        logging.info(f"Crop deleted: {crop} by {farmer}")
    finally:
        cursor.close()
        conn.close()

def view_farmer_orders(farmer):
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT crop, quantity, total_price, status, rating FROM orders WHERE farmer=%s", (farmer,))
        orders = cursor.fetchall()
        
        print("\n--- Sales History ---")
        if orders:
            headers = ["Crop", "Qty", "Total", "Status", "Rating"]
            data = [[o['crop'], o['quantity'], o['total_price'], o['status'], o['rating'] if o['rating'] else "-"] for o in orders]
            print_table(headers, data)
            
            total = sum((o['total_price'] if o['total_price'] else 0) for o in orders)
            print(f"Total Selling Cost: ₹{total}")
        else:
            print("No orders yet.")
    finally:
        cursor.close()
        conn.close()
