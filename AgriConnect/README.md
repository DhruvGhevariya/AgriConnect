# 🌾 AgriConnect Unified Platform

[![Frontend](https://img.shields.io/badge/Frontend-HTML5%20%7C%20CSS3%20%7C%20JS-orange.svg)]()
[![Backend](https://img.shields.io/badge/Backend-Node.js%20%7C%20Express%20%7C%20Python-blue.svg)]()
[![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-red.svg)]()
[![Database](https://img.shields.io/badge/Database-SQLite%20%7C%20JSON-green.svg)]()

**AgriConnect** is an integrated e-commerce and direct-selling agricultural platform that bridges the gap between **Farmers**, **Customers**, and **Platform Administrators**. It enables farmers to list fresh produce directly, allows customers to browse and purchase crops, and provides administrators with management tools.

---

## 🌟 Key Platform Interfaces

The AgriConnect Unified Platform includes 3 interactive interfaces:

1. 🌐 **Full-Stack Web Interface** (`web/` & `server/`)
   - Interactive responsive web portal served via Express / Node.js on `http://localhost:3000`.
   - Separate dedicated portals for Farmers, Customers, and Administrators.

2. 📊 **Streamlit Web Dashboard** (`python_app/streamlit_app.py`)
   - Interactive data dashboard served on `http://localhost:8501`.
   - Dynamic crop analytics, order tracking, and inventory control.

3. 💻 **Terminal CLI Application** (`python_app/main.py`)
   - Command-line application for terminal usage.

---

## 📁 Repository Structure

```text
d:\B5_GP-9\
├── README.md                            # Comprehensive platform documentation
├── package.json                         # Node.js dependencies
├── requirements.txt                     # Python dependencies
├── db.json                              # Local JSON database
├── run.bat                              # One-click platform launcher
│
├── launcher/                            # Individual sub-project launch scripts
│   ├── run_web_node.bat                 # Launches Node.js Web Server (Port 3000)
│   ├── run_streamlit.bat                # Launches Streamlit App (Port 8501)
│   └── run_cli.bat                      # Launches Python CLI App
│
├── web/                                 # Full-Stack Web Frontend
│   ├── index.html                       # Main Landing Page
│   ├── admin/                           # Admin HTML portal
│   ├── farmer/                          # Farmer HTML portal
│   ├── customer/                        # Customer HTML portal
│   ├── css/                             # Stylesheets
│   ├── js/                              # Frontend scripts
│   └── assets/                          # Product & crop images
│
├── server/                              # Backend Server Endpoints
│   ├── server.js                        # Node.js Express REST API server
│   ├── server.py                        # Python HTTP REST API server
│   └── database.js                      # DB interface
│
└── python_app/                          # Python Modules & Streamlit
    ├── streamlit_app.py                 # Streamlit web dashboard
    ├── main.py                          # Terminal CLI entry point
    ├── admin.py                         # Admin module
    ├── farmer.py                        # Farmer module
    ├── customer.py                      # Customer module
    └── database.py                      # Database manager
```

---

## 🚀 How to Run

### Prerequisites
- **Node.js** (v14+)
- **Python** (v3.8+)

### Quick Launch
Simply double-click or run **`run.bat`** in `d:\B5_GP-9` to choose which interface to launch!

```cmd
.\run.bat
```

---

## 📜 License
Developed as part of the **AgriConnect Academic Project (B5_GP-9)**.
