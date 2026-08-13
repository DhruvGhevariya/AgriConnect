/**
 * Farmer Portal Logic
 */

checkAuth('farmer');

// Helper to get my crops
function getMyCrops() {
    const user = DB.getCurrentUser();
    console.log('Current User:', user);

    if (!user) return [];

    const products = DB.getProducts();

    // Filter by farmer ID. We need to ensure we are comparing strings/numbers correctly.
    // In init(), we set ids like 'f1', 'f2'. 
    // If a new user registers, they get a timestamp ID.
    // We filter products where farmerId matches the user.id.
    const myCrops = products.filter(p => p.farmerId === user.id);

    console.log('My Crops:', myCrops); // Debug log
    return myCrops;
}

// Render Dashboard
// Render Dashboard
function renderDashboard() {
    const user = DB.getCurrentUser();
    if (!user) return;

    // Fetch from Backend (db.json)
    fetch('http://localhost:3000/api/products')
        .then(res => res.json())
        .then(products => {
            // Update LocalStorage to keep client-side logic in sync
            localStorage.setItem(DB.PRODUCTS, JSON.stringify(products));
            console.log('📦 Products fetched from server:', products.length);

            const myCrops = products.filter(p => p.farmerId === user.id);
            const cropCountEl = document.getElementById('cropCount');
            if (cropCountEl) {
                cropCountEl.textContent = myCrops.length;
            }

            const cropList = document.getElementById('cropList');
            if (cropList) {
                if (myCrops.length === 0) {
                    cropList.innerHTML = '<div style="padding:20px; text-align:center; color:#999">No crops added yet.</div>';
                } else {
                    cropList.innerHTML = myCrops.map(crop => `
                        <div class="crop-item">
                            <img src="${crop.image.startsWith('http') || crop.image.startsWith('..') ? crop.image : '../images/' + crop.image}" onerror="this.src='https://placehold.co/60?text=${crop.name}'" class="crop-img">
                            <div class="crop-details">
                                <div style="font-weight:600">${crop.name}</div>
                                <div style="font-size:0.9rem; color:#888">RS ${crop.price}/kg • ${crop.type}</div>
                            </div>
                            <div class="crop-actions">
                                <button class="btn-edit" onclick="editCrop(${crop.id}, '${crop.name}', ${crop.price})">Edit</button>
                                <button class="btn-delete" onclick="deleteCrop(${crop.id})">Delete</button>
                            </div>
                        </div>
                    `).join('');
                }
            }
        })
        .catch(err => {
            console.error('Error fetching dashboard data:', err);
            // Fallback to local filtering if server fails
            const crops = getMyCrops();
            // ... existing fallback render logic could go here, for now alerting
            document.getElementById('cropList').innerHTML = '<div style="padding:20px; color:red">Error loading data. Is the server running?</div>';
        });
}

// Edit Crop
function editCrop(id, currentName, currentPrice) {
    const newPrice = prompt(`Enter new price for ${currentName} (Current: RS ${currentPrice})`, currentPrice);

    if (newPrice !== null && newPrice !== "" && !isNaN(newPrice)) {
        const price = Number(newPrice);

        // Optimistically update UI/Local
        const products = DB.getProducts();
        const product = products.find(p => p.id === id);
        if (product) {
            product.price = price;

            // Send to Backend
            fetch(`http://localhost:3000/api/products/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ price: price })
            })
                .then(res => {
                    if (res.ok) {
                        alert('Crop price updated!');
                        // Save to local storage only on success to keep sync
                        localStorage.setItem(DB.PRODUCTS, JSON.stringify(products));
                        renderDashboard();
                    } else {
                        alert('Failed to update price on server.');
                    }
                })
                .catch(err => {
                    console.error('Error updating crop:', err);
                    alert('Server error. Could not update price.');
                });
        }
    }
}

function deleteCrop(id) {
    if (confirm('Stop selling this crop?')) {
        let products = DB.getProducts();
        // Ensure ID types match
        products = products.filter(p => p.id != id);
        localStorage.setItem(DB.PRODUCTS, JSON.stringify(products));
        renderDashboard();

        // Note: Delete API not yet implemented on server.py
        alert('Crop removed from your dashboard (Locally). Server delete coming soon.');
    }
}

// Add Crop Form
const addCropForm = document.getElementById('addCropForm');
if (addCropForm) {
    addCropForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const user = DB.getCurrentUser();
        const categorySelect = document.getElementById('category');

        const newCrop = {
            id: Date.now(), // Unique ID
            name: document.getElementById('cropName').value,
            price: Number(document.getElementById('price').value),
            category: categorySelect.value,
            type: categorySelect.options[categorySelect.selectedIndex].text,
            image: "https://placehold.co/400x300?text=" + encodeURIComponent(document.getElementById('cropName').value),
            farmerId: user.id
        };

        // Send to Backend (db.json)
        fetch('http://localhost:3000/api/products', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(newCrop)
        })
            .then(response => {
                if (response.ok) {
                    // Also update LocalStorage for immediate interaction in current session
                    DB.addProduct(newCrop);
                    alert('Crop listed successfully! Saved to db.json and visible to customers.');
                    window.location.href = 'farmer-home.html';
                } else {
                    alert('Failed to save crop to server.');
                }
            })
            .catch(err => {
                console.error('Error adding crop:', err);
                // Fallback to local storage if server is down
                DB.addProduct(newCrop);
                alert(`Server connection failed. Crop saved LOCALLY only.\n\nPLEASE RUN THE SERVER:\nOpen a terminal in e:\\AgriConnect and run:\n> python server.py`);
                window.location.href = 'farmer-home.html';
            });
    });
}

// Render Orders
function renderOrders() {
    const listEl = document.getElementById('orderListBody');
    if (!listEl) return;

    const user = DB.getCurrentUser();
    if (!user) return;

    // Fetch from Backend (db.json)
    fetch('http://localhost:3000/api/orders')
        .then(res => res.json())
        .then(orders => {
            // Update LocalStorage to keep client-side logic in sync
            localStorage.setItem(DB.ORDERS, JSON.stringify(orders));
            console.log('📦 Orders fetched from server:', orders.length);

            // Filter orders that contain at least one item from this farmer
            const myOrders = orders.filter(order =>
                order.items && Array.isArray(order.items) && order.items.some(item => item.farmerId === user.id)
            );

            if (myOrders.length === 0) {
                listEl.innerHTML = '<tr><td colspan="6" style="padding:20px; text-align:center; color:#999">No orders found.</td></tr>';
            } else {
                listEl.innerHTML = myOrders.map(order => {
                    const relevantItems = order.items.filter(i => i.farmerId === user.id);
                    const itemNames = relevantItems.map(i => `${i.name} (x${i.quantity})`).join(', ');

                    let statusColor = '#f39c12'; // Pending
                    if (order.status === 'Accepted') statusColor = '#2ecc71';
                    if (order.status === 'Rejected') statusColor = '#e74c3c';

                    const isActionable = order.status === 'Pending';

                    return `
                        <tr style="border-bottom: 1px solid #eee;">
                            <td style="padding: 15px;">#${order.id}</td>
                            <td style="padding: 15px;">${getCustomerName(order.customerId)}</td>
                            <td style="padding: 15px;">${itemNames}</td>
                            <td style="padding: 15px;">RS ${order.total}</td>
                            <td style="padding: 15px;"><span style="color: ${statusColor}; font-weight:600">${order.status || 'Pending'}</span></td>
                            <td style="padding: 15px;">
                                ${isActionable ? `
                                    <button class="btn" style="background:var(--primary-green); color:white; padding:5px 10px; font-size:0.8rem; margin-right:5px;" onclick="updatestartus(${order.id}, 'Accepted')">Accept</button>
                                    <button class="btn" style="background:#e74c3c; color:white; padding:5px 10px; font-size:0.8rem;" onclick="updatestartus(${order.id}, 'Rejected')">Reject</button>
                                ` : `
                                    <span style="color:#aaa; font-size:0.9rem">Completed</span>
                                `}
                            </td>
                        </tr>
                    `;
                }).join('');
            }
        })
        .catch(err => {
            console.error('Error fetching orders:', err);
            listEl.innerHTML = '<tr><td colspan="6" style="padding:20px; text-align:center; color:red">Error loading orders. Is the server running?</td></tr>';
        });
}

function getCustomerName(id) {
    if (!id) return 'Guest Customer';
    const users = DB.getUsers();
    const customer = users.find(u => u.id === id);
    return customer ? customer.name : 'Unknown Customer';
}

function updatestartus(orderId, status) {
    if (confirm(`Are you sure you want to mark this order as ${status}?`)) {
        DB.updateOrderStatus(orderId, status);
        renderOrders(); // Refresh UI
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Only run render if we are on dashboard
    if (document.getElementById('cropList')) {
        renderDashboard();
    }
    // Only run render if we are on orders page
    if (document.getElementById('orderListBody')) {
        renderOrders();
    }
    // Only run if on profit page
    if (document.getElementById('profitChart')) {
        renderProfitChart();
    }
});

function renderProfitChart() {
    console.log('Rendering Profit Chart...');
    const chartEl = document.getElementById('profitChart');
    if (!chartEl) return;

    const user = DB.getCurrentUser();
    if (!user) return;

    let data = [];
    let stats = { revenue: '0', product: 'N/A', growth: '0%' };

    if (user.username === 'farmer1') {
        // Farmer 1 Data (Steady growth)
        data = [
            { label: 'Jan', value: 40 },
            { label: 'Feb', value: 55 },
            { label: 'Mar', value: 45 },
            { label: 'Apr', value: 70 },
            { label: 'May', value: 60 },
            { label: 'Jun', value: 85, color: '#27ae60' }
        ];
        stats = { revenue: 'RS 12,450', product: 'Fresh Apples', growth: '↑ 12%' };
    } else if (user.username === 'farmer2') {
        // Farmer 2 Data (Seasonal peak)
        data = [
            { label: 'Jan', value: 20 },
            { label: 'Feb', value: 30 },
            { label: 'Mar', value: 90, color: '#27ae60' },
            { label: 'Apr', value: 50 },
            { label: 'May', value: 65 },
            { label: 'Jun', value: 45 }
        ];
        stats = { revenue: 'RS 8,200', product: 'Pumpkin', growth: '↑ 8%' };
    } else {
        // Other users
        chartEl.innerHTML = '<div style="width:100%; text-align:center; padding-top:100px; color:#999">No profit data available for this user.</div>';
        return;
    }

    // Render Chart
    // Fallback color logic handled in CSS class or inline default
    chartEl.innerHTML = data.map(item => `
        <div class="bar-group">
            <div class="bar" style="height: ${item.value}%; background-color: ${item.color || '#f39c12'};" title="${item.value}%"></div>
            <div class="bar-label">${item.label}</div>
        </div>
    `).join('');

    // Update Stats
    if (user.username === 'farmer1' || user.username === 'farmer2') {
        const revEl = document.getElementById('statRevenue');
        const prodEl = document.getElementById('statProduct');
        const growthEl = document.getElementById('statGrowth');

        if (revEl) revEl.textContent = stats.revenue;
        if (prodEl) prodEl.textContent = stats.product;
        if (growthEl) growthEl.textContent = stats.growth;
    }
}
