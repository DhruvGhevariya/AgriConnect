from database import get_connection, get_cursor
from utils import generate_otp, process_payment, hash_password, validate_email, validate_mobile, print_table, get_int_input, get_selection
import logging

# ===== CUSTOMER SECTION =====
def customer_dashboard(customer):
    while True:
        print(f"\n--- Customer Dashboard ({customer}) ---")
        print("1.View All Crops\n2.Filter by Category\n3.Search Crop\n4.Buy Crop\n5.View Orders\n6.Rate Orders\n7.Logout")
        
        options = ["1", "2", "3", "4", "5", "6", "7"]
        ch = get_selection("Choice: ", options)
        
        if ch=="1": view_all_crops()
        elif ch=="2": filter_by_category()
        elif ch=="3": search_crops()
        elif ch=="4": buy_crop(customer)
        elif ch=="5": view_customer_orders(customer)
        elif ch=="6": rate_orders(customer)
        elif ch=="7": break

def rate_orders(customer):
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT id, crop, farmer, order_date FROM orders WHERE customer=%s AND rating IS NULL", (customer,))
        orders = cursor.fetchall()
        
        if not orders:
            print("No unrated orders found.")
            return

        print("\n--- Pending Ratings ---")
        headers = ["ID", "Crop", "Farmer", "Date"]
        data = [[o['id'], o['crop'], o['farmer'], o['order_date']] for o in orders]
        print_table(headers, data)
        
        order_id_in = input("Enter Order ID to rate (or 'c' to cancel): ")
        if order_id_in.lower() == 'c': return
        
        if not any(str(o['id']) == order_id_in for o in orders):
            print("Invalid Order ID.")
            return
            
        rating = get_int_input("Enter Rating (1-5): ", 1, 5)
        
        cursor.execute("UPDATE orders SET rating=%s WHERE id=%s", (rating, order_id_in))
        conn.commit()
        print("Rating submitted! Thank you.")
        logging.info(f"Order {order_id_in} rated {rating} by {customer}")
            
    except Exception as e:
        logging.error(f"Rating error: {e}")
    finally:
        cursor.close()
        conn.close()

def view_all_crops():
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT * FROM crops WHERE qty>0 ORDER BY name,price")
        crops = cursor.fetchall()
        print("\n--- Available Crops ---")
        if crops:
            headers = ["ID", "Name", "Category", "Price", "Qty", "Farmer"]
            data = [[c['id'], c['name'], c['category'], c['price'], c['qty'], c['farmer']] for c in crops]
            print_table(headers, data)
        else:
            print("No crops available.")
    finally:
        cursor.close()
        conn.close()

def filter_by_category():
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT DISTINCT category FROM crops WHERE qty > 0")
        categories = cursor.fetchall()
        if not categories: print("\n[!] No crops available."); return
        print("\n--- Available Categories ---")
        cat_list = [c['category'] for c in categories]
        for i, cat in enumerate(cat_list, 1):
            print(f"{i}. {cat}")
            
        choice_idx = get_int_input("Select Category: ", 1, len(cat_list))
        choice = cat_list[choice_idx-1]
        
        cursor.execute("SELECT * FROM crops WHERE category = %s AND qty > 0", (choice,))
        results = cursor.fetchall()
        if results:
            headers = ["ID", "Name", "Category", "Price", "Qty", "Farmer"]
            data = [[c['id'], c['name'], c['category'], c['price'], c['qty'], c['farmer']] for c in results]
            print_table(headers, data)
        else: print(f"\n[!] No crops found in '{choice}'.")
    finally:
        cursor.close()
        conn.close()

def search_crops():
    key=input("Keyword: ").lower()
    
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT * FROM crops WHERE name LIKE %s",(f"%{key}%",))
        results = cursor.fetchall()
        print("\n--- Search Results ---")
        if results:
            headers = ["ID", "Name", "Category", "Price", "Qty", "Farmer"]
            data = [[c['id'], c['name'], c['category'], c['price'], c['qty'], c['farmer']] for c in results]
            print_table(headers, data)
        else:
            print("No matches found.")
    finally:
        cursor.close()
        conn.close()


def buy_crop(customer):
    cart = []
    total_bill_amount = 0
    
    while True:
        crop_id_input = input("\nEnter Crop ID to buy: ").strip()
        
        conn = get_connection()
        cursor = get_cursor(conn)
        try:
            cursor.execute("SELECT * FROM crops WHERE id=%s", (crop_id_input,))
            c = cursor.fetchone()
            
            if not c:
                print(f"[!] Crop ID '{crop_id_input}' not found.")
            else:
                print(f"Selected: {c['name']} (Price: ₹{c['price']}/kg, Available: {c['qty']}kg)")
                qty = get_int_input("Enter Quantity (kg): ", 1)
                
                if c['qty'] < qty:
                    print(f"[!] Insufficient stock. Only {c['qty']}kg available.")
                else:
                    item_total = c['price'] * qty
                    cart.append({
                        'id': c['id'],
                        'farmer': c['farmer'],
                        'name': c['name'],
                        'qty': qty,
                        'price': c['price'],
                        'total': item_total
                    })
                    total_bill_amount += item_total
                    print(f"[+] Added {qty}kg of {c['name']} to cart.")
        finally:
            cursor.close()
            conn.close()

        cont = input("\nDo you want to add another crop? (y/n): ").lower()
        if cont != 'y':
            break

    if not cart:
        print("Cart is empty. Returning to dashboard.")
        return

    # ===== PROPER BILL FORMAT =====
    print("\n" + "="*45)
    print(f"{'AGRI-MARKET INVOICE':^45}")
    print("="*45)
    
    headers = ["Item", "Qty", "Rate", "Total"]
    data = [[item['name'], item['qty'], item['price'], f"₹{item['total']}"] for item in cart]
    print_table(headers, data)
    
    print("-" * 45)
    print(f"{'GRAND TOTAL:':<35} ₹{total_bill_amount}")
    print("="*45)

    if process_payment(total_bill_amount):
        conn = get_connection()
        cursor = get_cursor(conn)
        try:
            for item in cart:
                # Update Database for each item in cart
                cursor.execute("UPDATE crops SET qty=qty-%s WHERE id=%s", (item['qty'], item['id']))
                # Insert with status='Pending'
                cursor.execute("INSERT INTO orders (customer, farmer, crop, quantity, total_price, order_date, status) VALUES (%s,%s,%s,%s,%s, NOW(), 'Pending')",
                               (customer, item['farmer'], item['name'], item['qty'], item['total']))
            conn.commit()
            print("\n[✔] Payment Successful! All orders have been placed.")
            logging.info(f"Order placed by {customer}: ₹{total_bill_amount}")
        except Exception as e:
            logging.error(f"Order error for {customer}: {e}")
            print("Transaction failed due to system error.")
        finally:
            cursor.close()
            conn.close()
    else:
        print("\n[!] Transaction Failed. Your cart has been cleared.")

def view_customer_orders(customer):
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        cursor.execute("SELECT crop, quantity, total_price, status, rating, order_date FROM orders WHERE customer=%s",(customer,))
        orders = cursor.fetchall()
        print("\n--- Your Purchase Orders ---")
        if orders:
            headers = ["Crop", "Qty", "Price", "Status", "Rating", "Date"]
            data = [[o['crop'], o['quantity'], o['total_price'], o['status'], o['rating'] if o['rating'] else "-", o['order_date']] for o in orders]
            print_table(headers, data)
        else:
            print("No orders found.")
    finally:
        cursor.close()
        conn.close()

def customer_register():
    print("\n--- Customer Registration ---")
    u=input("Username: ")
    p=input("Password: ")
    name=input("Name: ")
    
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
        cursor.execute("SELECT * FROM customers WHERE username=%s",(u,))
        if cursor.fetchone(): print("Customer exists"); return
        
        hashed_pw = hash_password(p)
        cursor.execute("INSERT INTO customers VALUES (%s,%s,%s,%s,%s)", (u, hashed_pw, name, email, mobile))
        conn.commit()
        print("Customer registered")
        logging.info(f"New customer registered: {u}")
    except Exception as e:
        logging.error(f"Reg error: {e}")
    finally:
        cursor.close()
        conn.close()

def customer_login():
    u=input("Username: "); p=input("Password: ")
    hashed_pw = hash_password(p)
    
    conn = get_connection()
    cursor = get_cursor(conn)
    try:
        # Try hashed password first
        cursor.execute("SELECT * FROM customers WHERE username=%s AND password=%s",(u, hashed_pw))
        cust=cursor.fetchone()
        
        # Fallback/Migration check
        if not cust:
            cursor.execute("SELECT * FROM customers WHERE username=%s AND password=%s",(u, p))
            cust=cursor.fetchone()
            if cust:
                 print("[System] Migrating password to secure hash...")
                 cursor.execute("UPDATE customers SET password=%s WHERE username=%s", (hashed_pw, u))
                 conn.commit()

        if cust:
            otp=generate_otp()
            print(f"\n[SMS Simulation] OTP sent: {otp}")
            if input("Enter 6-digit OTP: ") == str(otp):
                print("Login successful")
                logging.info(f"Customer login: {u}")
                customer_dashboard(u)
            else: 
                print("OTP failed")
        else: print("Invalid login")
    finally:
        cursor.close()
        conn.close()
