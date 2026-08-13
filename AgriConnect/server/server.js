const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = 3000;
const DB_FILE = path.join(__dirname, '..', 'db.json');

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(express.static(path.join(__dirname, '..', 'web'))); // Serve static files (HTML/CSS/JS)

// Helper to read DB
function readDB() {
    try {
        const data = fs.readFileSync(DB_FILE, 'utf8');
        return JSON.parse(data);
    } catch (err) {
        console.error('Error reading DB:', err);
        return { users: [], products: [], orders: [] };
    }
}

// Helper to write DB
function writeDB(data) {
    try {
        fs.writeFileSync(DB_FILE, JSON.stringify(data, null, 2));
        return true;
    } catch (err) {
        console.error('Error writing DB:', err);
        return false;
    }
}

// --- API Routes ---

// 1. Get All Users
app.get('/api/users', (req, res) => {
    const db = readDB();
    res.json(db.users);
});

// 2. Login
app.post('/api/login', (req, res) => {
    const { username, password, role } = req.body;
    const db = readDB();
    const user = db.users.find(u => u.username === username && u.password === password && u.role === role);

    if (user) {
        res.json({ success: true, user });
    } else {
        res.status(401).json({ success: false, message: 'Invalid credentials' });
    }
});

// 3. Get Products
app.get('/api/products', (req, res) => {
    const db = readDB();
    res.json(db.products);
});

// 4. Add Product
app.post('/api/products', (req, res) => {
    const newProduct = req.body;
    const db = readDB();

    // Assign ID if not present
    if (!newProduct.id) {
        newProduct.id = Date.now();
    }

    db.products.push(newProduct);

    if (writeDB(db)) {
        res.json(newProduct);
    } else {
        res.status(500).json({ error: 'Failed to write to database' });
    }
});

// 5. Get My Products (Farmer)
app.get('/api/products/farmer/:id', (req, res) => {
    const farmerId = req.params.id;
    const db = readDB();
    const myProducts = db.products.filter(p => p.farmerId === farmerId);
    res.json(myProducts);
});

// Start Server
app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
    console.log(`Using JSON database: ${DB_FILE}`);
});
