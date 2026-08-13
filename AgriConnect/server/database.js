const sqlite3 = require('sqlite3').verbose();
const path = require('path');

// Connect to SQLite database (creates file if not exists)
const dbPath = path.resolve(__dirname, 'agri_connect.db');
const db = new sqlite3.Database(dbPath, (err) => {
    if (err) {
        console.error('Error connecting to database:', err.message);
    } else {
        console.log('Connected to the AgriConnect SQLite database.');
        initDatabase();
    }
});

function initDatabase() {
    db.serialize(() => {
        // 1. Users Table
        db.run(`CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT,
            location TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )`);

        // 2. Products Table
        db.run(`CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT,
            category TEXT,
            price REAL,
            farmerId TEXT,
            image TEXT,
            type TEXT,
            FOREIGN KEY(farmerId) REFERENCES users(id)
        )`);

        // 3. Orders Table (storing items as JSON string for simplicity in SQLite)
        db.run(`CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customerId TEXT,
            date TEXT,
            total REAL,
            status TEXT DEFAULT 'Pending',
            items JSON, 
            FOREIGN KEY(customerId) REFERENCES users(id)
        )`);

        console.log('Database tables initialized.');
        seedData();
    });
}

// Seed initial data if empty
function seedData() {
    db.get("SELECT count(*) as count FROM users", (err, row) => {
        if (row.count === 0) {
            console.log('Seeding initial data...');
            const stmt = db.prepare("INSERT INTO users (id, name, username, email, password, role, location) VALUES (?, ?, ?, ?, ?, ?, ?)");

            stmt.run('admin', 'System Admin', 'admin', 'admin@agri.com', 'admin', 'admin', 'Headquarters');
            stmt.run('f1', 'John Farmer (Farmer 1)', 'farmer1', 'farmer1@agri.com', 'pass1', 'farmer', 'Green Valley');
            stmt.run('f2', 'Sarah Miller (Farmer 2)', 'farmer2', 'farmer2@agri.com', 'pass2', 'farmer', 'Sunny Hills');
            stmt.run('c1', 'Alice Customer', 'customer', 'customer@agri.com', 'pass1', 'customer', 'City Center');

            stmt.finalize();
            console.log('Default users seeded.');
        }
    });
}

module.exports = db;
