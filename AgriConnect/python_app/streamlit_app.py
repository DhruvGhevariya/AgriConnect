
import time
from typing import List, Dict, Any, Optional
import streamlit as st
import pandas as pd
import mysql.connector
from fpdf import FPDF
from database import get_connection, get_cursor
from utils import hash_password, validate_email, validate_mobile, generate_otp
def generate_invoice_pdf(bill):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Header
    pdf.set_font("Arial", 'B', 20)
    pdf.cell(200, 10, txt="AgriConnect Invoice", ln=True, align='C')
    pdf.set_font("Arial", size=10)
    pdf.cell(200, 10, txt="Direct Farm-to-Table Marketplace", ln=True, align='C')
    pdf.ln(10)
    
    # Bill Details
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(100, 10, f"Billed To: {st.session_state.user}", ln=False)
    pdf.cell(90, 10, f"Date: {bill['date']}", ln=True, align='R')
    
    pdf.set_font("Arial", size=11)
    pdf.cell(200, 8, f"{bill['address']}", ln=True)
    pdf.cell(200, 8, f"{bill['city']} - {bill['zip']}", ln=True)
    pdf.cell(200, 8, f"Payment Method: {bill['method']}", ln=True)
    pdf.ln(10)
    
    # Table Header
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(80, 10, "Item", 1, 0, 'L', 1)
    pdf.cell(40, 10, "Farmer", 1, 0, 'L', 1)
    pdf.cell(30, 10, "Qty (kg)", 1, 0, 'C', 1)
    pdf.cell(40, 10, "Price (INR)", 1, 1, 'R', 1)
    
    # Table Rows
    pdf.set_font("Arial", size=11)
    for item in bill['items']:
        pdf.cell(80, 10, str(item['name']), 1)
        pdf.cell(40, 10, str(item['farmer']), 1)
        pdf.cell(30, 10, str(item['qty']), 1, 0, 'C')
        pdf.cell(40, 10, f"{item['total']:.2f}", 1, 1, 'R')
        
    pdf.ln(5)
    
    # Totals
    pdf.cell(150, 10, "Subtotal:", 0, 0, 'R')
    pdf.cell(40, 10, f"{bill['subtotal']:.2f}", 0, 1, 'R')
    
    pdf.cell(150, 10, "Delivery Charges:", 0, 0, 'R')
    pdf.cell(40, 10, "40.00", 0, 1, 'R')
    
    pdf.cell(150, 10, "Tax (GST):", 0, 0, 'R')
    pdf.cell(40, 10, "15.00", 0, 1, 'R')
    
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(150, 15, "Grand Total:", 0, 0, 'R')
    pdf.cell(40, 15, f"{bill['grand_total']:.2f}", 0, 1, 'R')
    
    # Footer
    pdf.set_y(-30)
    pdf.set_font("Arial", 'I', 8)
    pdf.cell(0, 10, "Thank you for shopping with AgriConnect!", 0, 0, 'C')
    
    return pdf.output(dest='S').encode('latin-1')


# --- Page Config ---
st.set_page_config(
    page_title="AgriConnect | Direct Farm-to-Table",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Advanced Custom CSS & Theme ---
st.markdown("""
<style>
    /* Custom Header */
    .main-header {
        background: linear-gradient(135deg, #2E7D32 0%, #4CAF50 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(46, 125, 50, 0.2);
    }
    .main-header h1 {
        margin: 0;
        font-weight: 700;
        font-size: 2.5rem;
        color: white !important;
        letter-spacing: -0.5px;
    }
    .main-header p {
        margin: 0.5rem 0 0;
        font-size: 1.1rem;
        opacity: 0.9;
        color: #e8f5e9 !important;
    }

    /* Cards & Containers */
    .custom-card {
        background-color: white;
        padding: 24px;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        border: 1px solid #f0f0f0;
        margin-bottom: 1rem;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .custom-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
    }

    /* Dashboard Metric Cards */
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #2E7D32;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #2E7D32;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #2E7D32 0%, #43A047 100%);
        color: white;
        border: none;
        padding: 0.6rem 1.5rem;
        border-radius: 10px;
        font-weight: 600;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 15px rgba(46, 125, 50, 0.2);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(46, 125, 50, 0.3);
        color: white;
    }
    .stButton>button:focus {
        color: white;
        box-shadow: 0 0 0 3px rgba(46, 125, 50, 0.3);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #eee;
    }
    [data-testid="stSidebarUserContent"] {
        padding-top: 2rem;
    }
    
    /* Product Grid Item */
    .product-price {
        color: #2E7D32;
        font-size: 1.4rem;
        font-weight: 700;
    }
    
    /* Status Badge */
    .status-badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .status-pending { background: #fff3e0; color: #ef6c00; }
    .status-active { background: #e8f5e9; color: #2e7d32; }
    .status-rejected { background: #ffebee; color: #c62828; }

</style>
""", unsafe_allow_html=True)

# --- Session State Management ---
if 'user' not in st.session_state: st.session_state.user = None
if 'role' not in st.session_state: st.session_state.role = None
if 'cart' not in st.session_state: st.session_state.cart = []
if 'step' not in st.session_state: st.session_state.step = 'login'
if 'undo_stack' not in st.session_state: st.session_state.undo_stack = []

# --- DB Helper ---
def run_query(query: str, params: Optional[Any] = None, fetch: bool = False) -> Optional[List[Dict[str, Any]]]:
    conn = get_connection()
    cursor = get_cursor(conn)
    result = None
    try:
        cursor.execute(query, params)
        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
    except mysql.connector.Error as err:
        st.toast(f"Database Error: {err}", icon="❌")
    finally:
        cursor.close()
        conn.close()
    return result

# --- Reuse Logic Wrappers from previous step (no changes to logic, just UI) ---

def header(title, subtitle=None, icon="🌱", gradient="linear-gradient(135deg, #2E7D32 0%, #4CAF50 100%)"):
    st.markdown(f"""
    <div style="background: {gradient}; 
                border-radius: 12px; padding: 30px; color: white; margin-bottom: 25px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
        <div style="display: flex; align-items: center; justify-content: space-between;">
            <div>
                <h1 style="color: white; font-weight: 800; font-size: 2.2rem; margin: 0;">{title}</h1>
                <p style="font-size: 1rem; opacity: 0.9; margin-top: 5px;">{subtitle if subtitle else ''}</p>
            </div>
            <div style="font-size: 3rem;">{icon}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- Layouts ---

def login_register_page():
    # --- Custom Login Styles ---
    st.markdown("""
    <style>
        .login-header {
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 1rem;
            background: linear-gradient(120deg, #2E7D32, #4CAF50);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
        }
        .login-sub {
            text-align: center;
            color: #666;
            margin-bottom: 2rem;
            font-size: 1.1rem;
        }
        .feature-box {
            background: linear-gradient(135deg, #e8f5e9 0%, #ffffff 100%);
            padding: 2rem;
            border-radius: 20px;
            height: 100%;
            border-right: 5px solid #4CAF50;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }
        .feature-row {
            display: flex;
            align-items: center;
            margin-bottom: 25px;
            background: white;
            padding: 15px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.03);
            transition: transform 0.3s;
        }
        .feature-row:hover {
            transform: translateX(10px);
            background: #f1f8e9;
        }
        .f-icon {
            font-size: 1.8rem;
            margin-right: 20px;
            background: #e8f5e9;
            width: 50px;
            height: 50px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 50%;
            color: #2E7D32;
        }
        .auth-container {
            animation: slideIn 0.6s ease-out;
        }
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("<div class='login-header'>Welcome to AgriConnect 🌾</div>", unsafe_allow_html=True)
    st.markdown("<div class='login-sub'>Connecting local farmers directly to your doorstep. Fresh, Fair, Transparent.</div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.2, 1], gap="large")
    
    with col1:
        st.markdown("""
        <div class="feature-box">
            <h3 style="color: #1b5e20; margin-bottom: 30px;">Why Choose Us?</h3>
            <div class="feature-row">
                <div class="f-icon">🚜</div>
                <div>
                    <div style="font-weight: 700; font-size: 1.1rem; color: #2E7D32;">Direct from Farmers</div>
                    <div style="font-size: 0.9rem; color: #666;">Zero middlemen ensure you get the best price and farmers get fair pay.</div>
                </div>
            </div>
            <div class="feature-row">
                <div class="f-icon">🥬</div>
                <div>
                    <div style="font-weight: 700; font-size: 1.1rem; color: #2E7D32;">100% Organic & Fresh</div>
                    <div style="font-size: 0.9rem; color: #666;">Harvested on demand. Chemical-free produce guaranteed.</div>
                </div>
            </div>
            <div class="feature-row">
                <div class="f-icon">🚚</div>
                <div>
                    <div style="font-weight: 700; font-size: 1.1rem; color: #2E7D32;">Fast & Secure Delivery</div>
                    <div style="font-size: 0.9rem; color: #666;">Track your order in real-time. Delivery within 24 hours.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='auth-container'>", unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Create Account"])
        
        with tab1:
            with st.container(border=True):
                st.markdown("### 👋 Welcome Back")
                # role_choice removed
                username = st.text_input("Username", key="login_user", placeholder="Enter your username")
                password = st.text_input("Password", type="password", key="login_pass", placeholder="••••••••")
                
                if st.button("Sign In", use_container_width=True, type="primary"):
                    with st.spinner("Verifying credentials..."):
                        # 1. Check Admin
                        if username == "admin" and password == "admin":
                            st.session_state.user = "admin"
                            st.session_state.role = "admin"
                            st.session_state.step = 'dashboard'
                            st.rerun()
                        
                        else:
                            hashed_pw = hash_password(password)
                            found_user = None
                            role_found = None
                            
                            # 2. Check Farmer
                            farmer_data = run_query("SELECT * FROM farmers WHERE username=%s AND password=%s", (username, hashed_pw), fetch=True)
                            if not farmer_data:
                                 # Fallback plain text
                                 farmer_data = run_query("SELECT * FROM farmers WHERE username=%s AND password=%s", (username, password), fetch=True)
                                 if farmer_data:
                                     run_query("UPDATE farmers SET password=%s WHERE username=%s", (hashed_pw, username))
                            
                            if farmer_data:
                                found_user = farmer_data
                                role_found = "farmer"
                            
                            # 3. Check Customer (if not farmer)
                            if not found_user:
                                customer_data = run_query("SELECT * FROM customers WHERE username=%s AND password=%s", (username, hashed_pw), fetch=True)
                                if not customer_data:
                                     # Fallback plain text
                                     customer_data = run_query("SELECT * FROM customers WHERE username=%s AND password=%s", (username, password), fetch=True)
                                     if customer_data:
                                         run_query("UPDATE customers SET password=%s WHERE username=%s", (hashed_pw, username))
                                
                                if customer_data:
                                    found_user = customer_data
                                    role_found = "customer"

                            if found_user:
                                otp = generate_otp()
                                st.toast(f"OTP Sent: {otp}", icon="📩")
                                st.session_state.temp_user = username
                                st.session_state.temp_role = role_found
                                st.session_state.otp = otp
                                st.session_state.step = "otp"
                                st.rerun()
                            else:
                                st.error("Invalid Username or Password")

        with tab2:
            with st.container(border=True):
                st.markdown("### 🌱 Join the Community")
                reg_role = st.selectbox("Register As", ["Farmer", "Customer"], key="reg_role")
                new_user = st.text_input("Username", key="reg_user")
                new_pass = st.text_input("Password", type="password", key="reg_pass")
                full_name = st.text_input("Full Name")
                email = st.text_input("Email")
                mobile = st.text_input("Mobile Number")
                
                if st.button("Create Account", use_container_width=True, type="primary"):
                    if not (new_user and new_pass and full_name and email and mobile):
                        st.warning("All fields are required.")
                    elif not validate_email(email):
                        st.error("Invalid Email")
                    elif not validate_mobile(mobile):
                        st.error("Invalid Mobile")
                    else:
                        table = "farmers" if reg_role == "Farmer" else "customers"
                        existing = run_query(f"SELECT * FROM {table} WHERE username=%s", (new_user,), fetch=True)
                        if existing:
                            st.error("Username taken!")
                        else:
                            hashed = hash_password(new_pass)
                            run_query(f"INSERT INTO {table} (username, password, name, email, mobile) VALUES (%s, %s, %s, %s, %s)", 
                                      (new_user, hashed, full_name, email, mobile))
                            st.balloons()
                            st.success("Account created! Please Login.")
        st.markdown("</div>", unsafe_allow_html=True)

def otp_screen():
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            st.markdown("<h2 style='text-align: center; color: #2E7D32;'>🔐 Two-Factor Authentication</h2>", unsafe_allow_html=True)
            st.markdown(f"<p style='text-align: center;'>Enter the verification code sent to your mobile ending in ****</p>", unsafe_allow_html=True)
            
            st.info(f"DEMO OTP: **{st.session_state.otp}**")
            
            otp_in = st.text_input("Enter 6-Digit OTP", max_chars=6)
            
            if st.button("Verify Identity", use_container_width=True):
                if otp_in == str(st.session_state.otp):
                    st.success("Verified!")
                    time.sleep(0.5)
                    st.session_state.user = st.session_state.temp_user
                    st.session_state.role = st.session_state.temp_role
                    # Cleanup
                    for key in ['temp_user', 'temp_role', 'otp']:
                        del st.session_state[key]
                    st.session_state.step = 'dashboard'
                    st.rerun()
                else:
                    st.error("Incorrect Code")

def farmer_dashboard_view():
    # --- Top Navbar Style (Shared) ---
    st.markdown("""
    <style>
    div[data-testid="stRadio"] > div {
        flex-direction: row;
        justify-content: center;
        align-items: center;
        background-color: white;
        padding: 5px 25px; /* Increased padding */
        border-radius: 50px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08); /* Stronger shadow */
        gap: 15px; /* Reduced gap slightly to fit more items */
        width: 100%; /* Ensure full width usage */
        margin: auto;
        flex-wrap: nowrap; /* Force single line */
        overflow-x: auto; /* Allow scroll if screen represents extremely small */
    }
    div[data-testid="stRadio"] label {
        background: transparent !important;
        padding: 6px 12px !important; /* Slightly tighter padding */
        border-radius: 20px !important;
        transition: all 0.3s !important;
        cursor: pointer;
        font-weight: 500;
        font-size: 0.95rem; /* Slightly smaller font to fit */
        white-space: nowrap; /* Prevent wrapping text */
    }
    div[data-testid="stRadio"] label:hover {
        background: #f1f8e9 !important;
        color: #2e7d32 !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] > div[aria-checked="true"] label {
        background: #e8f5e9 !important;
        color: #2e7d32 !important;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

    # --- Header Layout ---
    # Adjusted ratios to give max space to navigation (middle column)
    nc1, nc2, nc3 = st.columns([1, 3.5, 0.5]) 
    
    with nc1:
        st.markdown(f"### 🌿 Farmer Portal")
        st.caption(f"Grower: {st.session_state.user}")
    
    with nc2:
        def nav_fmt_farm(opt):
            if opt == "Dashboard": return "📊 Dashboard"
            if opt == "Inventory": return "📦 My Inventory"
            if opt == "Orders": return "📝 Orders"
            if opt == "Financials": return "💰 Financials"
            return opt

        menu = st.radio("Navigation", 
            ["Dashboard", "Inventory", "Orders", "Financials"],
            horizontal=True,
            label_visibility="collapsed",
            format_func=nav_fmt_farm,
            key="farm_nav_radio"
        )

    with nc3:
        if st.button("🚪 Logout", key="logout_farm", use_container_width=True):
            st.session_state.user = None
            st.session_state.role = None
            st.session_state.step = 'login'
            st.rerun()

    st.markdown("---")

    # --- Dashboard Overview ---
    if menu == "Dashboard":
        # Welcome Header
        header(f"Hello, {st.session_state.user}!", "Here's what's happening on your farm today.", icon="👋", gradient="linear-gradient(135deg, #2E7D32 0%, #4CAF50 100%)")

        # 1. Key Metrics with Custom Cards
        orders = run_query("SELECT * FROM orders WHERE farmer=%s", (st.session_state.user,), fetch=True) or []
        crops = run_query("SELECT * FROM crops WHERE farmer=%s", (st.session_state.user,), fetch=True) or []
        
        total_sales = sum(o['total_price'] for o in orders)
        pending_orders = len([o for o in orders if o['status'] == 'Pending'])
        active_crops = len(crops)
        low_stock_count = len([c for c in crops if c['qty'] < 10])

        m1, m2, m3, m4 = st.columns(4)
        
        def metric_card(col, title, value, sub="", color="green"):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div style="color: #666; font-size: 0.85rem; text-transform: uppercase; font-weight: 600;">{title}</div>
                    <div style="font-size: 2rem; font-weight: 700; color: #333; margin: 5px 0;">{value}</div>
                    <div style="color: {color}; font-size: 0.8rem;">{sub}</div>
                </div>
                """, unsafe_allow_html=True)

        metric_card(m1, "Total Revenue", f"₹{total_sales:,.0f}", "Lifetime Earnings")
        metric_card(m2, "Total Orders", len(orders), f"+{len([o for o in orders if '2025' in str(o['order_date'])])} this month" if orders else "")
        metric_card(m3, "Pending Actions", pending_orders, "Requires Attention", "orange" if pending_orders > 0 else "green")
        metric_card(m4, "Active Listings", active_crops, f"{low_stock_count} Low Stock", "red" if low_stock_count > 0 else "green")

        st.markdown("<br>", unsafe_allow_html=True)

        # 2. Charts & Activity
        c1, c2 = st.columns([2, 1])
        
        with c1:
            with st.container(border=True):
                st.subheader("📈 Revenue Trends")
                dates = pd.date_range(end=pd.Timestamp.now(), periods=7).strftime("%b %d")
                chart_data = pd.DataFrame({
                    "Date": dates,
                    "Revenue (₹)": [1200, 1500, 900, 2100, 1800, 2500, 3000] # Placeholder
                })
                st.bar_chart(chart_data.set_index("Date"), color="#2E7D32", height=320)

        with c2:
            with st.container(border=True):
                st.subheader("Recent Activity")
                if not orders:
                    st.info("No activity yet.")
                else:
                    recent =sorted(orders, key=lambda x: x['order_date'], reverse=True)[:5]
                    for o in recent:
                        icon = "🛒"
                        color = "#e8f5e9"  # light green
                        if o['status'] == 'Pending': icon = "⏳"; color = "#fff3e0"
                        elif o['status'] == 'Rejected': icon = "❌"; color = "#ffebee"
                        
                        st.markdown(f"""
                        <div style="display: flex; align-items: center; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 1px solid #f0f0f0;">
                            <div style="background: {color}; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 15px; font-size: 1.2rem;">{icon}</div>
                            <div>
                                <div style="font-weight: 600; font-size: 0.95rem;">{o['crop']}</div>
                                <div style="font-size: 0.8rem; color: #666;">{o['customer']} • ₹{o['total_price']}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    if st.button("View All Orders", key="view_all_dash"):
                         st.info("Switch to 'Order Management' tab")

    # --- Inventory Management ---
    elif menu == "Inventory":
        header("Inventory Management", "Manage your product listings and stock levels", icon="📦", gradient="linear-gradient(135deg, #43A047 0%, #66BB6A 100%)")
        
        c1, c2 = st.columns([3, 1])
        with c2:
            add_btn = st.button("➕ Add New Product", type="primary", use_container_width=True)

        if add_btn:
            st.session_state.show_add_modal = True

        if st.session_state.get('show_add_modal', False):
            with st.container(border=True):
                st.markdown("### 🌱 Add New Listing")
                st.info("Fill in the details below to list a new product on the marketplace.")
                
                with st.form("new_crop_form"):
                    fc1, fc2 = st.columns(2)
                    name = fc1.text_input("Product Name", placeholder="e.g. Organic Tomatoes")
                    
                    category = fc2.selectbox("Category", ["Vegetables", "Fruits", "Grains", "Pulses", "Spices"])
                    
                    fc3, fc4 = st.columns(2)
                    price = fc3.number_input("Price per kg (₹)", min_value=1.0, step=0.5)
                    qty = fc4.number_input("Stock Available (kg)", min_value=1, step=1)
                    
                    submitted = st.form_submit_button("🚀 Publish Listing", type="primary")
                    
                    if submitted:
                        if name and price and qty:
                            run_query("INSERT INTO crops (farmer,name,category,price,qty) VALUES (%s,%s,%s,%s,%s)",
                                      (st.session_state.user, name, category, price, qty))
                            st.toast("Product Listed Successfully!", icon="✅")
                            st.session_state.show_add_modal = False
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error("Please fill all required fields.")
                
                if st.button("Cancel Operation"):
                     st.session_state.show_add_modal = False
                     st.rerun()

        # Inventory Grid
        my_crops = run_query("SELECT * FROM crops WHERE farmer=%s", (st.session_state.user,), fetch=True)
        
        if my_crops:
            search = st.text_input("🔍 Search Inventory", placeholder="Filter by crop name...", label_visibility="collapsed")
            if search:
                my_crops = [c for c in my_crops if search.lower() in c['name'].lower()]
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            cols = st.columns(3)
            for idx, item in enumerate(my_crops):
                with cols[idx % 3]:
                    with st.container(border=True):
                        st.markdown(f"""
                        <div style="display:flex; justify-content:space-between; align-items:start;">
                            <h3 style="margin:0; font-size:1.1rem;">{item['name']}</h3>
                            <span style="background:#e8f5e9; color:#2e7d32; padding:2px 8px; border-radius:12px; font-size:0.7rem; font-weight:600;">{item['category']}</span>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(f"""
                        <div style="margin: 15px 0;">
                            <div style="font-size:1.5rem; font-weight:700; color:#2E7D32;">₹{item['price']}<span style="font-size:0.8rem; color:#666; font-weight:400;">/kg</span></div>
                            <div style="margin-top:5px; color:#555; font-size:0.9rem;">
                                In Stock: <b>{item['qty']} kg</b>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        stock_pct = min(100, int((item['qty'] / 100) * 100))
                        color = "#4CAF50" if item['qty'] > 20 else "#ff9800" if item['qty'] > 5 else "#f44336"
                        st.markdown(f"""
                        <div style="background:#f0f0f0; height:6px; border-radius:3px; overflow:hidden; margin-bottom:15px;">
                            <div style="background:{color}; width:{stock_pct}%; height:100%;"></div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        b1, b2 = st.columns(2)
                        with b1:
                            if st.button("✏️ Edit", key=f"edit_{item['id']}", use_container_width=True):
                                st.session_state.edit_id = item['id']
                        with b2:
                            if st.button("🗑️ Delete", key=f"del_{item['id']}", use_container_width=True):
                                run_query("DELETE FROM crops WHERE id=%s", (item['id'],))
                                st.rerun()

                        if st.session_state.get('edit_id') == item['id']:
                            st.markdown("---")
                            with st.form(f"edit_form_{item['id']}"):
                                np = st.number_input("Price", value=float(item['price']))
                                nq = st.number_input("Qty", value=int(item['qty']))
                                if st.form_submit_button("💾 Save Changes"):
                                    run_query("UPDATE crops SET price=%s, qty=%s WHERE id=%s", (np, nq, item['id']))
                                    del st.session_state.edit_id
                                    st.rerun()
                            if st.button("Cancel", key=f"cncl_{item['id']}"):
                                 del st.session_state.edit_id
                                 st.rerun()
        else:
            st.info("No listings found. Add your first product!")

    # --- Order Management ---
    elif menu == "Orders":
        header("Order Management", "Manage customer orders", icon="📝", gradient="linear-gradient(135deg, #FB8C00 0%, #FFA726 100%)")
        
        orders = run_query("SELECT * FROM orders WHERE farmer=%s ORDER BY order_date DESC", (st.session_state.user,), fetch=True)
        
        col1, col2, col3 = st.columns(3)
        pending = [o for o in orders if o['status'] == 'Pending'] if orders else []
        accepted = [o for o in orders if o['status'] == 'Accepted'] if orders else []
        rejected = [o for o in orders if o['status'] == 'Rejected'] if orders else []
        
        col1.markdown(f"<div style='text-align:center; padding:10px; background:#fff3e0; border-radius:8px;'><b>{len(pending)}</b> Pending</div>", unsafe_allow_html=True)
        col2.markdown(f"<div style='text-align:center; padding:10px; background:#e8f5e9; border-radius:8px;'><b>{len(accepted)}</b> Completed</div>", unsafe_allow_html=True)
        col3.markdown(f"<div style='text-align:center; padding:10px; background:#ffebee; border-radius:8px;'><b>{len(rejected)}</b> Rejected</div>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)

        tab1, tab2, tab3 = st.tabs(["⏳ Pending Requests", "✅ Order History", "🚫 Rejected"])
        
        with tab1:
            if not pending:
                st.info("No pending orders. You're all caught up!")
            else:
                for p in pending:
                    with st.container(border=True):
                        c1, c2, c3 = st.columns([2, 1, 1])
                        
                        with c1:
                            st.markdown(f"#### {p['crop']}")
                            st.markdown(f"**Customer:** {p['customer']}  \n**Date:** {p['order_date']}")
                            
                        with c2:
                            st.markdown(f"### ₹{p['total_price']}")
                            st.caption(f"{p['quantity']} kg @ ₹{p['total_price']/p['quantity']:.1f}/kg")
                            
                        with c3:
                            st.button("✅ Accept", key=f"ok_{p['id']}", use_container_width=True, type="primary", 
                                      on_click=lambda id=p['id']: (run_query("UPDATE orders SET status='Accepted' WHERE id=%s", (id,)), st.toast("Order Accepted"), st.rerun()))
                            st.button("❌ Reject", key=f"no_{p['id']}", use_container_width=True, 
                                      on_click=lambda id=p['id']: (run_query("UPDATE orders SET status='Rejected' WHERE id=%s", (id,)), st.toast("Order Rejected"), st.rerun()))

        with tab2:
            if accepted:
                 st.dataframe(pd.DataFrame(accepted)[['id', 'crop', 'quantity', 'total_price', 'customer', 'order_date', 'rating']], use_container_width=True, hide_index=True)
            else:
                st.info("No active orders.")

        with tab3:
            if rejected:
                  st.dataframe(pd.DataFrame(rejected)[['id', 'crop', 'quantity', 'total_price', 'customer', 'order_date']], use_container_width=True, hide_index=True)

    # --- Financial Reports ---
    elif menu == "Financials":
        header("Financial Overview", "Track your farm's earnings and performance", icon="💰", gradient="linear-gradient(135deg, #1565C0 0%, #42A5F5 100%)")
        
        orders = run_query("SELECT * FROM orders WHERE farmer=%s AND status='Accepted'", (st.session_state.user,), fetch=True)
        
        if not orders:
            st.warning("No completed sales yet. Start selling to see your financial report!")
        else:
            df = pd.DataFrame(orders)
            df['order_date'] = pd.to_datetime(df['order_date'])
            
            f1, f2, f3 = st.columns(3)
            with f1:
                 st.metric("Total Earnings", f"₹{df['total_price'].sum():,.2f}")
            with f2:
                 st.metric("Total Orders", len(df))
            with f3:
                 st.metric("Avg. Order Value", f"₹{df['total_price'].mean():,.2f}")
                 
            st.divider()
            
            c1, c2 = st.columns(2)
            with c1:
                 st.subheader("Daily Revenue")
                 daily_sales = df.groupby(df['order_date'].dt.date)['total_price'].sum()
                 st.bar_chart(daily_sales, color="#2E7D32")
                 
            with c2:
                 st.subheader("Top Selling Products")
                 crop_sales = df.groupby('crop')['total_price'].sum().sort_values(ascending=False)
                 st.bar_chart(crop_sales, horizontal=True, color="#4CAF50")
            
            st.subheader("Transaction History")
            st.dataframe(
                df[['order_date', 'crop', 'customer', 'quantity', 'total_price']].sort_values('order_date', ascending=False),
                use_container_width=True,
                hide_index=True,
                column_config={
                    "order_date": "Date",
                    "crop": "Product",
                    "customer": "Buyer",
                    "quantity": st.column_config.NumberColumn("Qty (kg)", format="%.1f"),
                    "total_price": st.column_config.NumberColumn("Amount (₹)", format="%.2f")
                }
            )
            
            st.download_button("📥 Download Report", df.to_csv(index=False).encode('utf-8'), "financial_report.csv", "text/csv")

def customer_dashboard_view():
    # --- Top Navigation Bar ---
    st.markdown("""
    <style>
    div[data-testid="stRadio"] > div {
        flex-direction: row;
        justify-content: center;
        align-items: center;
        background-color: white;
        padding: 5px 15px;
        border-radius: 50px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        gap: 20px;
        width: fit-content;
        margin: auto;
    }
    div[data-testid="stRadio"] label {
        background: transparent !important;
        padding: 5px 15px !important;
        border-radius: 20px !important;
        transition: all 0.3s !important;
        cursor: pointer;
        font-weight: 500;
        font-size: 1rem;
    }
    div[data-testid="stRadio"] label:hover {
        background: #f1f8e9 !important;
        color: #2e7d32 !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] > div[aria-checked="true"] label {
        background: #e8f5e9 !important;
        color: #2e7d32 !important;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

    # Navbar Logic
    nc1, nc2, nc3 = st.columns([1, 2, 0.5])
    
    with nc1:
        st.markdown(f"### 🌾 AgriConnect")
        st.caption(f"Welcome, {st.session_state.user}")
    
    with nc2:
        def nav_fmt(opt):
            if opt == "Home": return "🏠 Home"
            if opt == "Cart": return f"🛒 Cart ({len(st.session_state.cart)})"
            if opt == "Orders": return "📦 Orders"
            if opt == "My Bills": return "🧾 My Bills"
            return opt

        # Default to Home if not set
        if 'cust_page' not in st.session_state:
            st.session_state.cust_page = "Home"

        menu = st.radio("Navigation", 
                        ["Home", "Cart", "Orders", "My Bills"], 
                        horizontal=True, 
                        label_visibility="collapsed",
                        format_func=nav_fmt,
                        key="cust_page")

                        
    with nc3:
        if st.button("🚪 Logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.session_state.step = 'login'
            st.rerun()

    st.markdown("---")

    if menu == "Home":
        # Reset checkout step if navigating away
        if 'checkout_step' in st.session_state: del st.session_state.checkout_step
        
        # Professional Hero Section
        header("Marketplace", "Premium quality produce, directly from the source.", icon="🚜", gradient="linear-gradient(135deg, #11998e 0%, #38ef7d 100%)")
        
        # Search & Sort
        c1, c2 = st.columns([3, 1])
        with c1:
            search_term = st.text_input("Search", label_visibility="collapsed", placeholder="🔍 Search vegetables, fruits...")
        with c2: 
            cat_res = run_query("SELECT DISTINCT category FROM crops WHERE qty > 0", fetch=True)
            cats = ["All"] + [c['category'] for c in cat_res] if cat_res else ["All"]
            cat_filter = st.selectbox("Category", cats, label_visibility="collapsed")

        st.markdown("---")

        # Logic
        q = "SELECT * FROM crops WHERE qty > 0"
        p = []
        if cat_filter != "All": q += " AND category=%s"; p.append(cat_filter)
        if search_term: q += " AND name LIKE %s"; p.append(f"%{search_term}%")
        
        crops = run_query(q, tuple(p) if p else None, fetch=True)
        
        if crops:
            # Modern Grid
            cols = st.columns(3)
            for idx, crop in enumerate(crops):
                with cols[idx % 3]:
                    # Using a unique key for session state to track quantity
                    qty_key = f"qty_{crop['id']}"
                    if qty_key not in st.session_state:
                        st.session_state[qty_key] = 1

                    # Dynamic Icon
                    icon = "🥬"
                    if "Fruit" in crop['category']: icon = "🍎"
                    elif "Grain" in crop['category']: icon = "🌾"
                    
                    with st.container(border=True):
                        st.markdown(f"""
                        <div style="display:flex; justify-content:space-between; align-items:start;">
                            <div>
                                <span style="background:#e8f5e9; color:#2e7d32; padding:2px 8px; border-radius:10px; font-size:0.75rem; font-weight:bold;">{crop['category']}</span>
                                <h3 style="margin: 5px 0 0 0; font-size: 1.2rem;">{crop['name']}</h3>
                                <p style="color:#666; font-size:0.85rem; margin:0;">by {crop['farmer']}</p>
                            </div>
                            <div style="font-size:2rem;">{icon}</div>
                        </div>
                        <div style="margin-top: 15px; display:flex; justify-content:space-between; align-items:center;">
                            <div style="font-weight:bold; font-size:1.1rem; color:#333;">₹{crop['price']}<span style="font-size:0.8rem; font-weight:normal; color:#666;">/kg</span></div>
                            <div style="font-size:0.85rem; color:#2e7d32;">{crop['qty']}kg in stock</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown("---")
                        
                        # --- Custom +/- Quantity Selector ---
                        c_minus, c_val, c_plus = st.columns([1, 1.5, 1])
                        
                        def update_qty(k, delta, max_limit):
                            new_val = st.session_state[k] + delta
                            if 1 <= new_val <= max_limit:
                                st.session_state[k] = new_val

                        with c_minus:
                             st.button("➖", key=f"minus_{crop['id']}", on_click=update_qty, args=(qty_key, -1, crop['qty']))
                        
                        with c_val:
                             st.markdown(f"<div style='text-align:center; padding: 8px 0; font-weight:bold; font-size:1.1rem; border:1px solid #ddd; border-radius:8px;'>{st.session_state[qty_key]} kg</div>", unsafe_allow_html=True)
                        
                        with c_plus:
                             st.button("➕", key=f"plus_{crop['id']}", on_click=update_qty, args=(qty_key, 1, crop['qty']))
                        
                        st.markdown("<div style='margin-bottom: 5px;'></div>", unsafe_allow_html=True)

                        if st.button("Add to Cart", key=f"btn_{crop['id']}", use_container_width=True, type="primary"):
                            qty_buy = st.session_state[qty_key]
                            st.session_state.cart.append({
                                'id': crop['id'], 'name': crop['name'], 'farmer': crop['farmer'],
                                'price': crop['price'], 'qty': qty_buy, 'total': crop['price']*qty_buy
                            })
                            st.toast(f"Added {qty_buy}kg {crop['name']}", icon="🛒")
                            # Reset qty
                            st.session_state[qty_key] = 1
                            time.sleep(0.5)
                            st.rerun()
        else:
            st.info("No items match your criteria.")

    elif menu == "Cart":
        # Checkout State Machine
        if 'checkout_step' not in st.session_state:
            st.session_state.checkout_step = 1 # 1: Cart View, 2: Payment, 3: Invoice
            
        if not st.session_state.cart and st.session_state.checkout_step != 3:
            st.empty()
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.image("https://cdni.iconscout.com/illustration/premium/thumb/empty-cart-2130356-1800917.png")
                st.markdown("<h3 style='text-align: center;'>Your Cart is Empty</h3>", unsafe_allow_html=True)
                if st.button("Browse Products", use_container_width=True):
                    # Redirect to Home logic (needs rerun)
                    st.toast("Please navigate to Home tab", icon="🏠")
            return

        total = sum(i['total'] for i in st.session_state.cart)

        # === STEP 1: REVIEW CART ===
        if st.session_state.checkout_step == 1:
            header("Shopping Cart", f"{len(st.session_state.cart)} items selected", icon="🛒", gradient="linear-gradient(135deg, #FF5722 0%, #FF8A65 100%)")
            
            c1, c2 = st.columns([2, 1])
            with c1:
                st.markdown("##### Item List")
                for idx, item in enumerate(st.session_state.cart):
                    with st.container(border=True):
                        cols = st.columns([2, 1.5, 1, 0.5])
                        cols[0].markdown(f"**{item['name']}**")
                        cols[0].caption(f"sold by {item['farmer']}")
                        
                        # Qty controls
                        with cols[1]:
                            qc1, qc2, qc3 = st.columns([1, 1, 1])
                            if qc1.button("➖", key=f"dec_{idx}"):
                                if item['qty'] > 1:
                                    item['qty'] -= 1
                                    item['total'] = item['price'] * item['qty']
                                    st.rerun()
                            qc2.markdown(f"<div style='text-align:center; padding-top:5px;'><b>{item['qty']}</b></div>", unsafe_allow_html=True)
                            if qc3.button("➕", key=f"inc_{idx}"):
                                # Optional: Check max stock if needed, for now just increment
                                item['qty'] += 1
                                item['total'] = item['price'] * item['qty']
                                st.rerun()

                        cols[2].write(f"₹{item['total']:.2f}")
                        if cols[3].button("✖", key=f"rem_{idx}"):
                             # DATA STRUCTURE: Using a STACK for Undo functionality
                             removed_item = st.session_state.cart.pop(idx)
                             st.session_state.undo_stack.append(removed_item)
                             st.toast("Item removed. You can undo this.", icon="🗑️")
                             st.rerun()

                # Undo Operation (Stack LIFO)
                if st.session_state.undo_stack:
                    if st.button("↩️ Undo Remove"):
                        item_to_restore = st.session_state.undo_stack.pop()
                        st.session_state.cart.append(item_to_restore)
                        st.rerun()
                             
                def go_home():
                    st.session_state.cust_page = "Home"
                
                if st.button("⬅ Continue Shopping", on_click=go_home):
                    pass

            with c2:
                with st.container(border=True):
                    st.markdown("##### Bill Details")
                    st.markdown(f"""
                    <div style="display:flex; justify-content:space-between;"><span>Subtotal</span><span>₹{total}</span></div>
                    <div style="display:flex; justify-content:space-between; color:#666;"><span>Delivery</span><span>₹40</span></div>
                    <div style="display:flex; justify-content:space-between; color:#666;"><span>Taxes</span><span>₹15</span></div>
                    <hr>
                    <div style="display:flex; justify-content:space-between; font-weight:bold; font-size:1.2rem;">
                        <span>Total</span><span>₹{total + 55}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Proceed to Checkout ➡️", type="primary", use_container_width=True):
                        st.session_state.checkout_step = 2
                        st.rerun()

        # === STEP 2: PAYMENT & ADDRESS ===
        elif st.session_state.checkout_step == 2:
            st.button("⬅ Back to Cart", on_click=lambda: st.session_state.update({'checkout_step': 1}))
            header("Checkout", "Complete your purchase", icon="💳", gradient="linear-gradient(135deg, #673AB7 0%, #9575CD 100%)")
            
            check_c1, check_c2 = st.columns([1.5, 1])
            
            with check_c1:
                with st.container(border=True):
                    st.markdown("#### 📍 Delivery Address")
                    street = st.text_input("Street Address", key="addr_street")
                    c_zip, c_city = st.columns(2)
                    zip_code = c_zip.text_input("Postal Code", key="addr_zip")
                    city = c_city.text_input("City", key="addr_city")
                
                with st.container(border=True):
                    st.markdown("#### 💳 Payment Method")
                    method = st.radio("Select Method", ["UPI", "Credit/Debit Card", "Net Banking", "Cash on Delivery"], key="pay_method")
                    
                    if method == "Credit/Debit Card":
                        st.text_input("Card Number", placeholder="0000 0000 0000 0000")
                        cc1, cc2 = st.columns(2)
                        cc1.text_input("Expiry", placeholder="MM/YY")
                        cc2.text_input("CVV", type="password", max_chars=3)
                    elif method == "UPI":
                        st.text_input("UPI ID", placeholder="example@okaxis")
                    elif method == "Net Banking":
                        st.selectbox("Select Bank", ["HDFC", "SBI", "ICICI", "Axis"])
            
            with check_c2:
                with st.container(border=True):
                    st.markdown("#### Order Summary")
                    st.dataframe(pd.DataFrame(st.session_state.cart)[['name', 'total']], hide_index=True, use_container_width=True)
                    
                    st.divider()
                    grand_total = total + 55
                    st.markdown(f"<div style='text-align:right; font-size:1.2rem; font-weight:bold;'>To Pay: ₹{grand_total}</div>", unsafe_allow_html=True)
                    st.caption("Includes Delivery & Taxes")
                    
                    if st.button("✅ Confirm & Pay", type="primary", use_container_width=True):
                         if not street or not city:
                             st.error("Please enter delivery address details.")
                             return
                         
                         with st.status("Processing Order...", expanded=True) as status:
                             st.write("Verifying Payment Details...")
                             time.sleep(1.5)
                             st.write("Connecting to Bank...")
                             time.sleep(1)
                             st.write("Payment Authorized!")
                             time.sleep(0.5)
                             status.update(label="Order Placed Successfully!", state="complete", expanded=False)
                         
                         # Generate PDF
                         pdf_bytes = generate_invoice_pdf({
                             'items': st.session_state.cart,
                             'subtotal': total,
                             'grand_total': grand_total,
                             'address': street,
                             'city': city,
                             'zip': zip_code,
                             'method': method,
                             'date': time.strftime("%Y-%m-%d %H:%M:%S")
                         })
                         
                         # Save bill details
                         st.session_state.last_bill = {
                             'items': st.session_state.cart.copy(),
                             'subtotal': total,
                             'grand_total': grand_total,
                             'address': street,
                             'city': city,
                             'zip': zip_code,
                             'method': method,
                             'date': time.strftime("%Y-%m-%d %H:%M:%S"),
                             'pdf': pdf_bytes
                         }

                         # DB Commit with Bill
                         conn = get_connection()
                         cursor = get_cursor(conn)
                         try:
                             # Insert Bill
                             cursor.execute(
                                 "INSERT INTO bills (customer, total_amount, pdf_data) VALUES (%s, %s, %s)",
                                 (st.session_state.user, grand_total, pdf_bytes)
                             )
                             bill_id = cursor.lastrowid
                             
                             # Insert Orders with Bill ID
                             for item in st.session_state.cart:
                                cursor.execute("UPDATE crops SET qty=qty-%s WHERE id=%s", (item['qty'], item['id']))
                                cursor.execute(
                                    "INSERT INTO orders (customer, farmer, crop, quantity, total_price, order_date, status, bill_id) VALUES (%s,%s,%s,%s,%s, NOW(), 'Pending', %s)",
                                    (st.session_state.user, item['farmer'], item['name'], item['qty'], item['total'], bill_id)
                                )
                             conn.commit()
                         except Exception as e:
                             st.error(f"Transaction Failed: {e}")
                             conn.rollback()
                         finally:
                             cursor.close()
                             conn.close()
                         
                         st.balloons()
                         st.session_state.cart = []
                         st.session_state.checkout_step = 3
                         time.sleep(1)
                         st.rerun()

        # === STEP 3: BILL / INVOICE ===
        elif st.session_state.checkout_step == 3:
            st.markdown("## 🧾 Order Invoice")
            bill = st.session_state.get('last_bill', {})
            
            if not bill:
                 st.error("Invoice not found. Please try again.")
                 if st.button("Back"): 
                     del st.session_state.checkout_step
                     st.rerun()
            else:
                 c_d1, c_d2 = st.columns([3, 1])
                 with c_d2:
                     st.download_button(
                         label="📥 Download PDF Invoice",
                         data=bill.get('pdf', b''),
                         file_name=f"Invoice_{str(time.time()).replace('.', '')[-8:]}.pdf",
                         mime="application/pdf"
                     )
                 
                 invoice_html = f"""
<div style="border: 1px solid #e0e0e0; padding: 40px; border-radius: 12px; background: white; color: #333; max-width: 900px; margin: auto; box-shadow: 0 5px 20px rgba(0,0,0,0.05); font-family: 'Poppins', sans-serif;">
<div style="display: flex; justify-content: space-between; align-items: start; border-bottom: 2px solid #f0f0f0; padding-bottom: 20px; margin-bottom: 20px;">
<div>
<h1 style="color: #2E7D32; margin: 0; font-size: 2rem;">AgriConnect</h1>
<p style="margin: 5px 0 0 0; color: #666; font-size: 0.9rem;">Direct Farm-to-Table Marketplace</p>
</div>
<div style="text-align: right;">
<h2 style="color: #333; margin: 0; text-transform: uppercase; letter-spacing: 1px;">Invoice</h2>
<p style="margin: 5px 0 0 0; font-weight: bold;">#{str(time.time()).replace('.', '')[-8:]}</p>
<p style="margin: 2px 0 0 0; color: #666; font-size: 0.9rem;">{bill.get('date')}</p>
</div>
</div>
<div style="display: flex; justify-content: space-between; margin-bottom: 30px;">
<div>
<p style="font-weight: bold; margin-bottom: 5px; color: #555; font-size: 0.8rem; text-transform: uppercase;">BILLED TO:</p>
<p style="margin: 0; font-size: 1.1rem; font-weight: bold;">{st.session_state.user}</p>
<p style="margin: 0; color: #555;">{bill.get('address')}</p>
<p style="margin: 0; color: #555;">{bill.get('city')} - {bill.get('zip')}</p>
</div>
<div style="text-align: right;">
<p style="font-weight: bold; margin-bottom: 5px; color: #555; font-size: 0.8rem; text-transform: uppercase;">PAYMENT INFO:</p>
<p style="margin: 0;">Method: {bill.get('method')}</p>
<div style="margin-top: 10px; display: inline-block; background: #e8f5e9; color: #2e7d32; padding: 5px 15px; border-radius: 20px; font-weight: bold; font-size: 0.9rem;">
PAID SUCCESSFULLY
</div>
</div>
</div>
<table style="width: 100%; border-collapse: collapse; margin-bottom: 20px;">
<thead>
<tr style="background: #f8f9fa; text-align: left; font-size: 0.95rem;">
<th style="padding: 12px; border-bottom: 1px solid #ddd;">ITEM</th>
<th style="padding: 12px; border-bottom: 1px solid #ddd;">FARMER</th>
<th style="padding: 12px; border-bottom: 1px solid #ddd; text-align: center;">QTY</th>
<th style="padding: 12px; border-bottom: 1px solid #ddd; text-align: right;">TOTAL</th>
</tr>
</thead>
<tbody>
{"".join([f"<tr><td style='padding: 12px; border-bottom: 1px solid #f0f0f0;'>{i['name']}</td><td style='padding: 12px; border-bottom: 1px solid #f0f0f0;'>{i['farmer']}</td><td style='padding: 12px; border-bottom: 1px solid #f0f0f0; text-align: center;'>{i['qty']} kg</td><td style='padding: 12px; border-bottom: 1px solid #f0f0f0; text-align: right;'>₹{i['total']}</td></tr>" for i in bill.get('items', [])])}
</tbody>
</table>
<div style="display: flex; justify-content: flex-end;">
<div style="width: 250px;">
<div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
<span style="color: #666;">Subtotal</span>
<span>₹{bill.get('subtotal')}</span>
</div>
<div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
<span style="color: #666;">Delivery</span>
<span>₹40</span>
</div>
<div style="display: flex; justify-content: space-between; margin-bottom: 15px; border-bottom: 1px solid #eee; padding-bottom: 15px;">
<span style="color: #666;">Tax (GST)</span>
<span>₹15</span>
</div>
<div style="display: flex; justify-content: space-between; font-size: 1.3rem; font-weight: bold; color: #2E7D32;">
<span>Grand Total</span>
<span>₹{bill.get('grand_total')}</span>
</div>
</div>
</div>
<div style="margin-top: 40px; border-top: 1px solid #eee; padding-top: 20px; text-align: center; color: #999; font-size: 0.9rem;">
<p>Thank you for choosing AgriConnect. We hope to see you again soon!</p>
<p>For support: support@agriconnect.com | +91 98765 43210</p>
</div>
</div>
"""
                 st.markdown(invoice_html, unsafe_allow_html=True)
                 
                 # Invoice Actions
                 c1, c2, c3 = st.columns([1, 2, 1])
                 with c2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("🏠 Return to Marketplace", type="primary", use_container_width=True):
                        del st.session_state.checkout_step
                        del st.session_state.last_bill
                        st.rerun()

    elif menu == "Orders":
        # Reset checkout step
        if 'checkout_step' in st.session_state: del st.session_state.checkout_step
        
        header("My Orders", "Track purchases", icon="📦", gradient="linear-gradient(135deg, #009688 0%, #4DB6AC 100%)")
        orders = run_query("SELECT * FROM orders WHERE customer=%s ORDER BY order_date DESC", (st.session_state.user,), fetch=True)
        if orders:
            for o in orders:
                # Professional Order Card
                with st.container(border=True):
                    c1, c2, c3 = st.columns([0.5, 3, 1])
                    c1.markdown("📦") # Icon
                    
                    with c2:
                         st.markdown(f"**{o['crop']}**")
                         st.caption(f"Order #{o['id']} • {o['order_date']}")
                         st.markdown(f"₹{o['total_price']} • {o['quantity']}kg")
                    
                    with c3:
                        status = o['status']
                        color = "orange" if status == 'Pending' else "green" if status == 'Accepted' else "red"
                        st.markdown(f"<span style='color:{color}; font-weight:bold;'>● {status}</span>", unsafe_allow_html=True)
                        
                        if status == 'Accepted':
                            if o['rating'] is None:
                                with st.popover("Rate"):
                                    val = st.slider("Stars", 1, 5, 5, key=f"rs_{o['id']}")
                                    if st.button("Submit", key=f"rb_{o['id']}"):
                                        run_query("UPDATE orders SET rating=%s WHERE id=%s", (val, o['id']))
                                        st.rerun()
                            else:
                                st.write(f"Rating: {o['rating']}⭐")
        else:
             st.info("No past orders.")

    elif menu == "My Bills":
        if 'checkout_step' in st.session_state: del st.session_state.checkout_step
        header("My Bills", "Download past invoices", icon="🧾", gradient="linear-gradient(135deg, #607D8B 0%, #90A4AE 100%)")
        
        bills = run_query("SELECT id, total_amount, bill_date, pdf_data FROM bills WHERE customer=%s ORDER BY bill_date DESC", (st.session_state.user,), fetch=True)
        
        if bills:
            # Header Row
            c1, c2, c3, c4 = st.columns([1, 2, 1.5, 1.5])
            c1.markdown("**Bill ID**")
            c2.markdown("**Date**")
            c3.markdown("**Total Amount**")
            c4.markdown("**Action**")
            st.markdown("---")
            
            for bill in bills:
                with st.container():
                    c1, c2, c3, c4 = st.columns([1, 2, 1.5, 1.5])
                    c1.write(f"#{bill['id']}")
                    c2.write(f"{bill['bill_date']}")
                    c3.write(f"₹{bill['total_amount']}")
                    
                    with c4:
                        if bill['pdf_data']:
                            st.download_button(
                                label="📥 PDF",
                                data=bill['pdf_data'],
                                file_name=f"Invoice_{bill['id']}.pdf",
                                mime="application/pdf",
                                key=f"bill_dl_{bill['id']}"
                            )
                        else:
                            st.caption("No PDF")
                    st.markdown("---")
        else:
            st.info("No bills generated yet.")

def admin_dashboard_view():
    # --- Top Navbar Style ---
    st.markdown("""
    <style>
    div[data-testid="stRadio"] > div {
        flex-direction: row;
        justify-content: center;
        align-items: center;
        background-color: white;
        padding: 5px 15px;
        border-radius: 50px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        gap: 20px;
        width: fit-content;
        margin: auto;
    }
    div[data-testid="stRadio"] label {
        background: transparent !important;
        padding: 5px 15px !important;
        border-radius: 20px !important;
        transition: all 0.3s !important;
        cursor: pointer;
        font-weight: 500;
        font-size: 1rem;
    }
    div[data-testid="stRadio"] label:hover {
        background: #e3f2fd !important;
        color: #1565C0 !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] > div[aria-checked="true"] label {
        background: #bbdefb !important;
        color: #0d47a1 !important;
        font-weight: bold;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

    # --- Navigation Header ---
    nc1, nc2, nc3 = st.columns([1, 2, 0.5])
    
    with nc1:
        st.markdown(f"### 🛡️ Admin Portal")
        st.caption(f"Logged in as: SuperUser")
    
    with nc2:
        def nav_fmt_admin(opt):
            if opt == "Overview": return "📊 Overview"
            if opt == "Users": return "👥 Users"
            if opt == "Inventory": return "📦 Inventory"
            return opt

        menu = st.radio("Navigation", 
            ["Overview", "Users", "Inventory"],
            horizontal=True,
            label_visibility="collapsed",
            format_func=nav_fmt_admin,
            key="admin_nav_radio"
        )

    with nc3:
        if st.button("🚪 Logout", key="logout_admin", use_container_width=True):
            st.session_state.user = None
            st.session_state.role = None
            st.session_state.step = 'login'
            st.rerun()

    st.markdown("---")

    # --- Dashboard Overview ---
    if menu == "Overview":
        header("Platform Overview", "Real-time system health and performance monitoring", icon="📊", gradient="linear-gradient(135deg, #1565C0 0%, #1E88E5 100%)")
        
        # Helper to safely get counts
        def get_count(table):
            res = run_query(f"SELECT COUNT(*) as c FROM {table}", fetch=True)
            return res[0]['c'] if res else 0

        fc = get_count("farmers")
        cc = get_count("customers")
        oc = get_count("orders")
        
        rev_res = run_query("SELECT SUM(total_price) as t FROM orders", fetch=True)
        rev = rev_res[0]['t'] if rev_res and rev_res[0]['t'] else 0

        # Metric Cards Layout
        m1, m2, m3, m4 = st.columns(4)
        
        def admin_metric(col, title, value, icon, color):
            with col:
                st.markdown(f"""
<div style="background:white; padding:20px; border-radius:12px; border-left:4px solid {color}; box-shadow:0 2px 8px rgba(0,0,0,0.05);">
<div style="display:flex; justify-content:space-between; align-items:start;">
<div>
<div style="color:#666; font-size:0.85rem; text-transform:uppercase; font-weight:600;">{title}</div>
<div style="font-size:1.8rem; font-weight:700; color:#333; margin-top:5px;">{value}</div>
</div>
<div style="background:{color}20; color:{color}; width:35px; height:35px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:1.2rem;">
{icon}
</div>
</div>
</div>
""", unsafe_allow_html=True)

        admin_metric(m1, "Farmers", fc, "👨‍🌾", "#2E7D32")
        admin_metric(m2, "Customers", cc, "🛒", "#FB8C00")
        admin_metric(m3, "Total Orders", oc, "📦", "#1976D2")
        admin_metric(m4, "Revenue", f"₹{rev:,.0f}", "💰", "#7B1FA2")

        st.markdown("<br>", unsafe_allow_html=True)

        # Charts Section
        c1, c2 = st.columns([2, 1])
        
        with c1:
            with st.container(border=True):
                st.subheader("📈 Platform Activity")
                # Simulated Trend Data
                chart_data = pd.DataFrame({
                    "Date": pd.date_range(end=pd.Timestamp.now(), periods=14).strftime("%b %d"),
                    "Orders": [5, 8, 12, 15, 10, 18, 22, 25, 30, 28, 35, 40, 38, 45],
                    "New Users": [2, 3, 5, 2, 4, 6, 8, 5, 9, 7, 10, 8, 12, 15]
                })
                st.line_chart(chart_data.set_index("Date"), height=300)

        with c2:
            with st.container(border=True):
                st.subheader("👥 User Split")
                st.markdown(f"""
<div style="margin-top:20px;">
<div style="display:flex; justify-content:space-between; margin-bottom:10px;">
<span>Farmers</span>
<span style="font-weight:bold;">{fc}</span>
</div>
<div style="background:#f0f0f0; height:8px; border-radius:4px; overflow:hidden; margin-bottom:20px;">
<div style="background:#2E7D32; width:{(fc/(fc+cc) if (fc+cc)>0 else 0)*100}%; height:100%;"></div>
</div>
<div style="display:flex; justify-content:space-between; margin-bottom:10px;">
<span>Customers</span>
<span style="font-weight:bold;">{cc}</span>
</div>
<div style="background:#f0f0f0; height:8px; border-radius:4px; overflow:hidden;">
<div style="background:#FB8C00; width:{(cc/(fc+cc) if (fc+cc)>0 else 0)*100}%; height:100%;"></div>
</div>
</div>
""", unsafe_allow_html=True)

    # --- Users Management ---
    elif menu == "Users":
        header("User Management", "Manage farmers and customers", icon="👥", gradient="linear-gradient(135deg, #455A64 0%, #607D8B 100%)")
        
        tab1, tab2 = st.tabs(["👨‍🌾 Farmers Directory", "🛒 Customer Directory"])
        
        with tab1:
            farmers = run_query("SELECT * FROM farmers", fetch=True)
            if farmers:
                df = pd.DataFrame(farmers)
                st.dataframe(
                    df[['username', 'name', 'email', 'mobile']], 
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "username": "Username",
                        "name": "Full Name",
                        "mobile": "Contact"
                    }
                )
                
                with st.expander("🗑️ Delete Farmer Account"):
                    st.warning("This action cannot be undone.")
                    col1, col2 = st.columns([3, 1])
                    uid = col1.selectbox("Select User", [f"{f['username']} - {f['name']}" for f in farmers], key="del_farm_sel")
                    if col2.button("Permanently Delete", type="primary"):
                        uname = uid.split(" - ")[0]
                        # Cleanup related data
                        run_query("DELETE FROM crops WHERE farmer=%s", (uname,))
                        run_query("DELETE FROM farmers WHERE username=%s", (uname,))
                        st.success(f"Deleted {uname} and their inventory.")
                        time.sleep(1)
                        st.rerun()
            else:
                st.info("No farmers registered.")

        with tab2:
            customers = run_query("SELECT * FROM customers", fetch=True)
            if customers:
                df = pd.DataFrame(customers)
                st.dataframe(
                    df[['username', 'name', 'email', 'mobile']], 
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No customers registered.")


    # --- Inventory System ---
    elif menu == "Inventory":
        header("Global Inventory Audit", "Monitor all listed products across the platform", icon="📦", gradient="linear-gradient(135deg, #00695C 0%, #00897B 100%)")
        
        crops = run_query("SELECT * FROM crops", fetch=True)
        
        if crops:
            c1, c2 = st.columns([3, 1])
            with c1:
                 search = st.text_input("🔍 Search Products", placeholder="Type crop name...")
            with c2:
                 st.metric("Total Listings", len(crops))
            
            if search:
                crops = [c for c in crops if search.lower() in c['name'].lower()]
            
            st.dataframe(
                pd.DataFrame(crops)[['id', 'name', 'category', 'price', 'qty', 'farmer']],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "price": st.column_config.NumberColumn("Price (₹)", format="%.2f"),
                    "qty": st.column_config.NumberColumn("Stock (kg)"),
                    "farmer": "Seller"
                }
            )
        else:
            st.info("Marketplace is empty.")

# --- Routing ---
def main():
    if st.session_state.step == 'login':
        login_register_page()
    elif st.session_state.step == 'dashboard':
        if st.session_state.role == 'farmer':
            farmer_dashboard_view()
        elif st.session_state.role == 'customer':
            customer_dashboard_view()
        elif st.session_state.role == 'admin':
            admin_dashboard_view()
    elif st.session_state.step == 'otp':
        otp_screen()
    else:
        st.session_state.step = 'login'
        st.rerun()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"Something went wrong: {e}")
        # Ideally log this to a file or monitoring service
        print(f"CRITICAL ERROR: {e}")

