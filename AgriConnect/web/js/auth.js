/**
 * Auth Guard & Utilities
 */

function checkAuth(requiredRole) {
    const user = DB.getCurrentUser();

    if (!user) {
        // Redirect to specific login page based on role if trying to access protected area
        if (requiredRole === 'customer') window.location.href = 'customer-login.html';
        if (requiredRole === 'farmer') window.location.href = 'farmer-login.html';
        if (requiredRole === 'admin') window.location.href = 'admin-login.html';
        return;
    }

    if (requiredRole && user.role !== requiredRole) {
        alert('Unauthorized access');
        window.location.href = '../index.html';
    }

    // Update UI headers if logged in
    updateAuthUI(user);
}

function updateAuthUI(user) {
    // Common function to update 'Login' button to 'Logout' or 'Profile'
    const authLinks = document.querySelector('.auth-links');
    if (authLinks) {
        authLinks.innerHTML = `
            <span>Welcome, ${user.name}</span>
            <a href="#" onclick="DB.logout()" class="btn btn-secondary" style="margin-left: 10px; padding: 5px 15px; font-size: 0.9rem;">Logout</a>
        `;
    }
}
