import random
import time
import hashlib
import re
import logging

# ===== LOGGING SETUP =====
logging.basicConfig(
    filename='app.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# ===== INPUT HELPERS =====
def get_int_input(prompt, min_val=None, max_val=None):
    """Safely get an integer input from the user."""
    while True:
        try:
            val = int(input(prompt))
            if min_val is not None and val < min_val:
                print(f"Please enter a value >= {min_val}.")
                continue
            if max_val is not None and val > max_val:
                print(f"Please enter a value <= {max_val}.")
                continue
            return val
        except ValueError:
            print("Invalid input. Please enter a number.")

def get_float_input(prompt, min_val=None):
    """Safely get a float input."""
    while True:
        try:
            val = float(input(prompt))
            if min_val is not None and val < min_val:
                print(f"Please enter a value >= {min_val}.")
                continue
            return val
        except ValueError:
            print("Invalid input. Please enter a number.")

def get_selection(prompt, options):
    """Get a selection from a list of options (1-indexed)."""
    while True:
        try:
            val = get_int_input(prompt, 1, len(options))
            return options[val-1]
        except ValueError:
            print("Invalid input.")

# ===== SECURITY & VALIDATION =====
def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email):
    """Validate email format."""
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def validate_mobile(mobile):
    """Validate 10-digit mobile number."""
    return re.match(r"^\d{10}$", mobile)

def print_table(headers, rows):
    """
    Print a simple ASCII table.
    headers: list of strings
    rows: list of lists/tuples
    """
    if not rows:
        print("No data available.")
        return

    # Calculate column widths
    try:
        col_widths = [len(str(h)) for h in headers]
        for row in rows:
            for i, val in enumerate(row):
                val_str = str(val) if val is not None else ""
                col_widths[i] = max(col_widths[i], len(val_str))

        # Create format string
        fmt = " | ".join([f"{{:<{w}}}" for w in col_widths])
        separator = "-+-".join(["-" * w for w in col_widths])

        print("\n" + fmt.format(*headers))
        print(separator)
        for row in rows:
            row_str = [str(v) if v is not None else "" for v in row]
            print(fmt.format(*row_str))
        print()
    except Exception as e:
        logging.error(f"Error printing table: {e}")
        print("Error displaying data.")

# ===== OTP GENERATION =====
def generate_otp():
    return random.randint(100000, 999999)

# ===== CARD VALIDATION LOGIC (LUHN ALGORITHM) =====
def validate_card(card_num):
    card_num = card_num.replace(" ", "")
    if not card_num.isdigit() or len(card_num) != 16:
        return False
    
    digits = [int(d) for d in card_num]
    checksum = digits[-1]
    payload = digits[:-1]
    payload.reverse()
    
    total_sum = checksum
    for i, digit in enumerate(payload):
        if i % 2 == 0:
            doubled = digit * 2
            if doubled > 9: doubled -= 9
            total_sum += doubled
        else:
            total_sum += digit
            
    return total_sum % 10 == 0

# ===== PAYMENT GATEWAY SIMULATION =====
def process_payment(amount):
    print("\n" + "="*40)
    print(f"{'AGRI-PAY SECURE GATEWAY':^40}")
    print("="*40)
    print(f"Total Payable: ₹{amount}")
    print("-" * 40)
    print("1. UPI (GPay/PhonePe/Paytm)\n2. Debit/Credit Card\n3. Net Banking")
    
    pay_choice = input("\nSelect Payment Method: ")
    
    if pay_choice == "1":
        upi = input("Enter UPI ID (e.g., name@okaxis): ")
        print(f"Requesting ₹{amount} from {upi}...")
    elif pay_choice == "2":
        while True:
            card_no = input("Enter 16-digit Card Number: ")
            if validate_card(card_no):
                break
            print("[✘] Invalid Card Number! Please try again.")
        input("Enter Expiry (MM/YY): ")
        input("Enter CVV: ")
    
    print("\n[System] Connecting to Bank...")
    time.sleep(1.5) 
    
    pin = input("Enter 4-digit Secure PIN to authorize: ")
    
    if len(pin) == 4 and pin.isdigit():
        print("\n[✔] Payment Verified Successfully!")
        print(f"Transaction ID: AGRI{random.randint(1000000, 9999999)}")
        return True
    else:
        print("\n[✘] Payment Failed: Invalid PIN.")
        return False
