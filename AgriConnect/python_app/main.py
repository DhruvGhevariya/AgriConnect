from farmer import farmer_register, farmer_login
from customer import customer_register, customer_login
from admin import admin_dashboard
from utils import get_selection

def farmer_menu():
    while True:
        print("\n--- Farmer Menu ---")
        print("1. Register")
        print("2. Login")
        print("3. Back")
        
        ch = get_selection("Choice: ", ["1", "2", "3"])
        if ch=="1": farmer_register()
        elif ch=="2": farmer_login()
        elif ch=="3": break

def customer_menu():
    while True:
        print("\n--- Customer Menu ---")
        print("1. Register")
        print("2. Login")
        print("3. Back")
        
        ch = get_selection("Choice: ", ["1", "2", "3"])
        if ch=="1": customer_register()
        elif ch=="2": customer_login()
        elif ch=="3": break

def main_menu():
    while True:
        print("\n--- AgriConnect Direct Selling ---")
        print("1. Farmer")
        print("2. Customer")
        print("3. Admin")
        print("4. Exit")
        
        ch = get_selection("Choice: ", ["1", "2", "3", "4"])
        if ch=="1": farmer_menu()
        elif ch=="2": customer_menu()
        elif ch=="3": 
            if input("Admin user: ")=="admin" and input("Admin pass: ")=="admin": admin_dashboard()
            else: print("Invalid admin credentials")
        elif ch=="4": break

if __name__ == "__main__":
    main_menu()
