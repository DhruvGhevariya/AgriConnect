/**
 * Customer Portal Logic
 */

// Check Auth
checkAuth('customer');

// DOM Elements
const cartCount = document.getElementById('cartCount');
const productsContainer = document.getElementById('productsContainer');

// Update Cart Count
function updateCartCount() {
    const cart = DB.getCart();
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    if (cartCount) cartCount.textContent = count;
}

// Render Products
function renderProducts(category = 'all') {
    if (!productsContainer) return;

    // Fetch from Backend (db.json)
    fetch('http://localhost:3000/api/products')
        .then(res => res.json())
        .then(products => {
            // Update LocalStorage to keep Cart logic working (DB.getProducts used in addToCart)
            localStorage.setItem(DB.PRODUCTS, JSON.stringify(products));

            const filtered = category === 'all' ? products : products.filter(p => p.category === category);

            productsContainer.innerHTML = filtered.map(product => `
                <div class="product-card fade-in">
                    <div class="product-img">
                        <!-- Using placeholder if image not found, or real image path -->
                        <img src="${product.image.startsWith('http') || product.image.startsWith('..') ? product.image : '../images/' + product.image}" class="product-img" onerror="this.src='https://placehold.co/400x300?text=${product.name}'" alt="${product.name}">
                    </div>
                    <div class="product-info">
                        <div class="product-title">${product.name}</div>
                        <div class="product-meta">By ${getFarmerName(product.farmerId)} • ${product.type}</div>
                        <div class="product-footer">
                            <span class="price">RS ${product.price}/kg</span>
                            <button class="btn-add" onclick="addToCart(${product.id})">Add to Cart</button>
                        </div>
                    </div>
                </div>
            `).join('');
        })
        .catch(err => {
            console.error('Error fetching products:', err);
            productsContainer.innerHTML = '<div style="padding:20px; text-align:center;">Failed to load products. Ensure server is running.</div>';
        });
}

// Helper to get farmer name
function getFarmerName(id) {
    const users = DB.getUsers();
    const farmer = users.find(u => u.id === id);
    return farmer ? farmer.name : 'Unknown Farmer';
}

// Add to Cart
function addToCart(productId) {
    const product = DB.getProducts().find(p => p.id === productId);
    if (product) {
        DB.addToCart(product);
        updateCartCount();
        alert(`${product.name} added to cart!`);
    }
}

// Initial Load
document.addEventListener('DOMContentLoaded', () => {
    updateCartCount();

    // Determine page type to render specific category
    const path = window.location.pathname;
    if (path.includes('fruits')) renderProducts('fruits');
    else if (path.includes('seasonal')) renderProducts('seasonal');
    else if (path.includes('organic')) renderProducts('organic');

    // Note: customer-home.html might not call renderProducts if it just shows categories
});
