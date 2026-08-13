/**
 * AgriConnect Data Manager
 * Handles data persistence using localStorage to mock a backend database.
 */

const DB = {
    // Keys
    USERS: 'agri_users_v3',
    PRODUCTS: 'agri_products',
    ORDERS: 'agri_orders',
    CURRENT_USER: 'agri_current_user',
    CART: 'agri_cart',

    // Initialization
    init() {
        if (!localStorage.getItem(this.USERS)) {
            localStorage.setItem(this.USERS, JSON.stringify([
                { id: 'admin', name: 'System Admin', username: 'admin', email: 'admin@agri.com', password: 'admin', role: 'admin' },
                { id: 'f1', name: 'John Farmer (Farmer 1)', username: 'farmer1', email: 'farmer1@agri.com', password: 'pass1', role: 'farmer', location: 'Green Valley' },
                { id: 'f2', name: 'Sarah Miller (Farmer 2)', username: 'farmer2', email: 'farmer2@agri.com', password: 'pass2', role: 'farmer', location: 'Sunny Hills' },
                { id: 'c1', name: 'Alice Customer', username: 'customer', email: 'customer@agri.com', password: 'pass1', role: 'customer' }
            ]));
        }

        // Helper to assign specific crops to Farmer 1
        const farmer1Crops = [
            'Organic Kale', 'Fresh Spinach', 'Sweet Potatoes', 'Organic Carrots',
            'Crisp Cucumber', 'Fresh Strawberries', 'Quinoa', 'Brown Rice', 'Raw Almonds',
            'Red Tomatoes', 'Fresh Broccoli', 'Juicy Oranges'
        ];

        const getFarmer = (cropName) => {
            return farmer1Crops.includes(cropName) ? 'f1' : 'f2';
        };

        // Initialize Products (Forcing update to ensure new data appears)
        const products = [
            // --- Organic Category (15 items) ---
            { id: 101, name: 'Organic Kale', category: 'organic', price: 80, farmerId: getFarmer('Organic Kale'), image: '../photos/kale.jpeg', type: 'Vegetable' },
            { id: 102, name: 'Red Tomatoes', category: 'organic', price: 45, farmerId: getFarmer('Red Tomatoes'), image: 'https://images.unsplash.com/photo-1592924357228-91a4daadcfea?auto=format&fit=crop&w=400&q=80', type: 'Vegetable' },
            { id: 103, name: 'Fresh Spinach', category: 'organic', price: 60, farmerId: getFarmer('Fresh Spinach'), image: 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=400&q=80', type: 'Vegetable' },
            { id: 104, name: 'Organic Avocados', category: 'organic', price: 200, farmerId: getFarmer('Organic Avocados'), image: '../photos/avocado.jpeg', type: 'Fruit' },
            { id: 105, name: 'Sweet Potatoes', category: 'organic', price: 55, farmerId: getFarmer('Sweet Potatoes'), image: '../photos/sweetpoptato.webp', type: 'Vegetable' },
            { id: 106, name: 'Fresh Broccoli', category: 'organic', price: 90, farmerId: getFarmer('Fresh Broccoli'), image: 'https://images.unsplash.com/photo-1459411621453-7b03977f4bfc?auto=format&fit=crop&w=400&q=80', type: 'Vegetable' },
            { id: 107, name: 'Bell Peppers', category: 'organic', price: 120, farmerId: getFarmer('Bell Peppers'), image: '../photos/bellpeper.jpeg', type: 'Vegetable' },
            { id: 108, name: 'Organic Carrots', category: 'organic', price: 50, farmerId: getFarmer('Organic Carrots'), image: 'https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?auto=format&fit=crop&w=400&q=80', type: 'Vegetable' },
            { id: 109, name: 'Crisp Cucumber', category: 'organic', price: 40, farmerId: getFarmer('Crisp Cucumber'), image: 'https://images.unsplash.com/photo-1449300079323-02e209d9d3a6?auto=format&fit=crop&w=400&q=80', type: 'Vegetable' },
            { id: 110, name: 'Fresh Strawberries', category: 'organic', price: 150, farmerId: getFarmer('Fresh Strawberries'), image: '../photos/strawbeey.webp', type: 'Fruit' },
            { id: 111, name: 'Blueberries', category: 'organic', price: 180, farmerId: getFarmer('Blueberries'), image: 'https://images.unsplash.com/photo-1498557850523-fd3d118b962e?auto=format&fit=crop&w=400&q=80', type: 'Fruit' },
            { id: 112, name: 'Organic Honey', category: 'organic', price: 350, farmerId: getFarmer('Organic Honey'), image: 'https://images.unsplash.com/photo-1587049352846-4a222e784d38?auto=format&fit=crop&w=400&q=80', type: 'Pantry' },
            { id: 113, name: 'Brown Rice', category: 'organic', price: 95, farmerId: getFarmer('Brown Rice'), image: 'https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=400&q=80', type: 'Grains' },
            { id: 114, name: 'Quinoa', category: 'organic', price: 220, farmerId: getFarmer('Quinoa'), image: 'https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=400&q=80', type: 'Grains' },
            { id: 115, name: 'Raw Almonds', category: 'organic', price: 400, farmerId: getFarmer('Raw Almonds'), image: '../photos/raw_almonds.jpeg', type: 'Nuts' },

            // --- Fruits Category (15 items) ---
            { id: 201, name: 'Premium Bananas', category: 'fruits', price: 60, farmerId: getFarmer('Premium Bananas'), image: 'https://images.unsplash.com/photo-1603833665858-e61d17a86224?auto=format&fit=crop&w=400&q=80', type: 'Fruit' },
            { id: 202, name: 'Green Grapes', category: 'fruits', price: 100, farmerId: getFarmer('Green Grapes'), image: '../photos/green-graps.jpg', type: 'Fruit' },
            { id: 203, name: 'Red Apples', category: 'fruits', price: 140, farmerId: getFarmer('Red Apples'), image: 'https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=400&q=80', type: 'Fruit' },
            { id: 204, name: 'Juicy Oranges', category: 'fruits', price: 80, farmerId: getFarmer('Juicy Oranges'), image: '../photos/orange.webp', type: 'Citrus' },
            { id: 205, name: 'Ripe Mangoes', category: 'fruits', price: 150, farmerId: getFarmer('Ripe Mangoes'), image: 'https://images.unsplash.com/photo-1553279768-865429fa0078?auto=format&fit=crop&w=400&q=80', type: 'Tropical' },
            { id: 206, name: 'Pineapple', category: 'fruits', price: 90, farmerId: getFarmer('Pineapple'), image: 'https://images.unsplash.com/photo-1550258987-190a2d41a8ba?auto=format&fit=crop&w=400&q=80', type: 'Tropical' },
            { id: 207, name: 'Watermelon', category: 'fruits', price: 40, farmerId: getFarmer('Watermelon'), image: '../photos/watermelon-6640124_1280.jpg', type: 'Melon' },
            { id: 208, name: 'Pomegranates', category: 'fruits', price: 160, farmerId: getFarmer('Pomegranates'), image: 'https://images.unsplash.com/photo-1615484477778-ca3b77940c25?auto=format&fit=crop&w=400&q=80', type: 'Exotic' },
            { id: 209, name: 'Dragon Fruit', category: 'fruits', price: 250, farmerId: getFarmer('Dragon Fruit'), image: 'https://images.unsplash.com/photo-1527325678964-54921661f888?auto=format&fit=crop&w=400&q=80', type: 'Exotic' },
            { id: 210, name: 'Kiwi', category: 'fruits', price: 200, farmerId: getFarmer('Kiwi'), image: 'https://images.unsplash.com/photo-1518495973542-4542c06a5843?auto=format&fit=crop&w=400&q=80', type: 'Berry' },
            { id: 211, name: 'Papaya', category: 'fruits', price: 60, farmerId: getFarmer('Papaya'), image: '../photos/papaya.jpeg', type: 'Tropical' },
            { id: 212, name: 'Cherries', category: 'fruits', price: 300, farmerId: getFarmer('Cherries'), image: '../photos/cherry.jpg', type: 'Berry' },
            { id: 213, name: 'Pears', category: 'fruits', price: 110, farmerId: getFarmer('Pears'), image: '../photos/pears.jpeg', type: 'Pome' },
            { id: 214, name: 'Peaches', category: 'fruits', price: 130, farmerId: getFarmer('Peaches'), image: 'https://images.unsplash.com/photo-1595123550441-d377e017de6a?auto=format&fit=crop&w=400&q=80', type: 'Stone Fruit' },
            { id: 215, name: 'Plums', category: 'fruits', price: 120, farmerId: getFarmer('Plums'), image: 'https://images.unsplash.com/photo-1603569283847-aa295f0d016a?auto=format&fit=crop&w=400&q=80', type: 'Stone Fruit' },

            // --- Seasonal Category (15 items) ---
            { id: 301, name: 'Winter Squash', category: 'seasonal', price: 70, farmerId: getFarmer('Winter Squash'), image: '../photos/winter_squash.jpeg', type: 'Winter' },
            { id: 302, name: 'Pumpkins', category: 'seasonal', price: 150, farmerId: getFarmer('Pumpkins'), image: '../photos/pumpkin.jpeg', type: 'Autumn' },
            { id: 303, name: 'Sweet Corn', category: 'seasonal', price: 30, farmerId: getFarmer('Sweet Corn'), image: 'https://images.unsplash.com/photo-1551754655-cd27e38d2076?auto=format&fit=crop&w=400&q=80', type: 'Summer' },
            { id: 304, name: 'Radishes', category: 'seasonal', price: 40, farmerId: getFarmer('Radishes'), image: 'https://images.unsplash.com/photo-1506459225024-1428097a7e18?auto=format&fit=crop&w=400&q=80', type: 'Spring' },
            { id: 305, name: 'Asparagus', category: 'seasonal', price: 180, farmerId: getFarmer('Asparagus'), image: 'https://images.unsplash.com/photo-1515471209610-dae1c92d8777?auto=format&fit=crop&w=400&q=80', type: 'Spring' },
            { id: 306, name: 'Brussels Sprouts', category: 'seasonal', price: 90, farmerId: getFarmer('Brussels Sprouts'), image: '../photos/brucceels.jpg', type: 'Winter' },
            { id: 307, name: 'Mushrooms', category: 'seasonal', price: 120, farmerId: getFarmer('Mushrooms'), image: '../photos/mushrooms.jpg', type: 'Autumn' },
            { id: 308, name: 'Green Peas', category: 'seasonal', price: 80, farmerId: getFarmer('Green Peas'), image: '../photos/greenpeace.jpg', type: 'Spring' },
            { id: 309, name: 'Cauliflower', category: 'seasonal', price: 50, farmerId: getFarmer('Cauliflower'), image: 'https://images.unsplash.com/photo-1568584711075-3d021a7c3ca3?auto=format&fit=crop&w=400&q=80', type: 'Winter' },
            { id: 310, name: 'Eggplant', category: 'seasonal', price: 60, farmerId: getFarmer('Eggplant'), image: '../photos/eggphant.webp', type: 'Summer' },
            { id: 311, name: 'Zucchini', category: 'seasonal', price: 45, farmerId: getFarmer('Zucchini'), image: '../photos/zuchhini.webp', type: 'Summer' },
            { id: 312, name: 'Okra', category: 'seasonal', price: 70, farmerId: getFarmer('Okra'), image: '../photos/okra.jpg', type: 'Summer' },
            { id: 313, name: 'Beetroot', category: 'seasonal', price: 50, farmerId: getFarmer('Beetroot'), image: '../photos/beetroot.webp', type: 'Winter' },
            { id: 314, name: 'Cabbage', category: 'seasonal', price: 35, farmerId: getFarmer('Cabbage'), image: '../photos/cabbage.webp', type: 'Winter' },
            { id: 315, name: 'Figs', category: 'seasonal', price: 200, farmerId: getFarmer('Figs'), image: '../photos/figs.jpeg', type: 'Autumn' }
        ];

        // Initialize Products (Forcing update to ensure new data appears)
        // We ALWAYS update products to ensure dev changes (like reassigning farmer1 crops) are reflected immediately
        localStorage.setItem(this.PRODUCTS, JSON.stringify(products));
        console.log('📦 Products updated with new Farmer 1 assignments.');

        // Initialize Default Orders for Demo
        const defaultOrders = [
            {
                id: 1001,
                date: new Date().toLocaleDateString(),
                customerId: 'c1',
                status: 'Pending',
                total: 160,
                items: [
                    { id: 101, name: 'Organic Kale', price: 80, quantity: 2, farmerId: 'f1', image: '../photos/kale.jpeg' }
                ],
                paymentMethod: 'UPI'
            },
            {
                id: 1002,
                date: new Date().toLocaleDateString(),
                customerId: 'c1',
                status: 'Accepted',
                total: 60,
                items: [
                    { id: 103, name: 'Fresh Spinach', price: 60, quantity: 1, farmerId: 'f1', image: 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=400&q=80' }
                ],
                paymentMethod: 'Card'
            }
        ];

        // Always reset orders to defaults for this demo request to ensure they appear
        // Force reset if orders are empty or undefined to make sure specific demo orders show up
        const currentOrders = JSON.parse(localStorage.getItem(this.ORDERS));
        if (!currentOrders || currentOrders.length === 0) {
            localStorage.setItem(this.ORDERS, JSON.stringify(defaultOrders));
        }
        if (!localStorage.getItem(this.CART)) {
            localStorage.setItem(this.CART, JSON.stringify([]));
        }
    },

    logConnection() {
        console.log('%c Database Connected to Local Storage ', 'background: #222; color: #bada55; padding: 4px; border-radius: 4px;');
        console.log('📦 Products:', this.getProducts().length);
        console.log('👤 Users (Detailed View):');
        console.table(this.getUsers()); // Displays all admins, farmers, and customers in a table
    },

    // User Operations
    getUsers() {
        return JSON.parse(localStorage.getItem(this.USERS));
    },

    registerUser(user) {
        const users = this.getUsers();
        if (users.find(u => u.username === user.username)) {
            throw new Error('Username already exists');
        }
        if (users.find(u => u.email === user.email)) {
            throw new Error('Email already exists');
        }
        user.id = Date.now().toString();
        users.push(user);
        localStorage.setItem(this.USERS, JSON.stringify(users));
        return user;
    },

    login(username, password, role) {
        const users = this.getUsers();
        // Login with username
        const user = users.find(u => u.username === username && u.password === password && u.role === role);
        if (user) {
            localStorage.setItem(this.CURRENT_USER, JSON.stringify(user));
            return user;
        }
        return null;
    },

    logout() {
        localStorage.removeItem(this.CURRENT_USER);
        window.location.href = '../index.html';
    },

    getCurrentUser() {
        return JSON.parse(localStorage.getItem(this.CURRENT_USER));
    },

    // Product Operations
    getProducts() {
        return JSON.parse(localStorage.getItem(this.PRODUCTS));
    },

    addProduct(product) {
        const products = this.getProducts();
        product.id = Date.now();
        products.push(product);
        localStorage.setItem(this.PRODUCTS, JSON.stringify(products));
    },

    getProductsByFarmer(farmerId) {
        return this.getProducts().filter(p => p.farmerId === farmerId);
    },

    // Cart Operations
    getCart() {
        return JSON.parse(localStorage.getItem(this.CART));
    },

    addToCart(product) {
        let cart = this.getCart();
        const existing = cart.find(item => item.id === product.id);
        if (existing) {
            existing.quantity += 1;
        } else {
            cart.push({ ...product, quantity: 1 });
        }
        localStorage.setItem(this.CART, JSON.stringify(cart));
        return cart;
    },

    clearCart() {
        localStorage.setItem(this.CART, JSON.stringify([]));
    },

    // Order Operations
    getOrders() {
        return JSON.parse(localStorage.getItem(this.ORDERS));
    },

    placeOrder(order) {
        order.id = Date.now();
        order.date = new Date().toLocaleDateString();
        const user = this.getCurrentUser();
        if (user) order.customerId = user.id;

        // Send to Backend (db.json)
        fetch('http://localhost:3000/api/orders', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(order)
        })
            .then(res => {
                if (res.ok) console.log('Order sent to server');
                else console.error('Failed to send order to server');
            })
            .catch(err => console.error('Order server error:', err));

        // Update Local Storage immediately for UI responsiveness
        let orders = this.getOrders();
        orders.push(order);
        localStorage.setItem(this.ORDERS, JSON.stringify(orders));
        this.clearCart();
        return order;
    },

    updateOrderStatus(orderId, status) {
        let orders = this.getOrders();
        const order = orders.find(o => o.id == orderId); // Loose equality for string/number match
        if (order) {
            order.status = status;
            localStorage.setItem(this.ORDERS, JSON.stringify(orders));
            return true;
        }
        return false;
    }
};

// Initialize DB on load
DB.init();
DB.logConnection();
