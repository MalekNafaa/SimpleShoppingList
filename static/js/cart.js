/**
 * Cart functionality for the e-commerce site
 * Handles AJAX updates for cart items (add, remove, update quantity)
 */

// Function to update cart item quantity via AJAX
function updateCartItem(itemId, quantity) {
    const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]').value;
    
    fetch(`/cart/update/${itemId}/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': csrftoken,
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: `quantity=${quantity}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update the cart content
            if (document.getElementById('cart-content')) {
                document.getElementById('cart-content').innerHTML = data.cart_html;
            }
            // Update cart count in the header if it exists
            updateCartCount(data.cart_count);
        } else {
            showNotification('Error updating cart: ' + (data.error || 'Unknown error'), 'danger');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('An error occurred. Please try again.', 'danger');
    });
}

// Function to remove item from cart
function removeFromCart(itemId, button) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = `/cart/remove/${itemId}/`;
    
    const csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrfmiddlewaretoken';
    csrfInput.value = document.querySelector('[name=csrfmiddlewaretoken]').value;
    form.appendChild(csrfInput);
    
    fetch(form.action, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfInput.value,
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update the cart content
            if (document.getElementById('cart-content')) {
                document.getElementById('cart-content').innerHTML = data.cart_html;
            }
            // Update cart count in the header
            updateCartCount(data.cart_count);
            showNotification('Item removed from cart', 'success');
        } else {
            showNotification('Error removing item: ' + (data.error || 'Unknown error'), 'danger');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('An error occurred. Please try again.', 'danger');
    });
}

// Function to add item to cart
function addToCart(productId, button) {
    const form = button.closest('form');
    const csrftoken = form.querySelector('[name=csrfmiddlewaretoken]').value;
    const formData = new FormData(form);
    
    fetch(form.action, {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': csrftoken,
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update the cart content if cart is visible
            if (document.getElementById('cart-content')) {
                document.getElementById('cart-content').innerHTML = data.cart_html;
            }
            // Show success message
            showNotification('Item added to cart!', 'success');
            // Update cart count in the header
            updateCartCount(data.cart_count);
        } else {
            showNotification('Error adding item to cart: ' + (data.error || 'Unknown error'), 'danger');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('An error occurred. Please try again.', 'danger');
    });
}

// Function to update cart count in the header
function updateCartCount(count) {
    const cartCount = document.getElementById('cart-count');
    if (cartCount) {
        cartCount.textContent = count;
    }
}

// Show notification
export function showNotification(message, type = 'success') {
    // Remove any existing notifications
    document.querySelectorAll('.alert-notification').forEach(el => el.remove());
    
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed bottom-0 end-0 m-3 alert-notification`;
    notification.role = 'alert';
    notification.style.zIndex = '1100';
    notification.style.maxWidth = '350px';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    document.body.appendChild(notification);
    
    // Auto-remove after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Initialize cart functionality
document.addEventListener('DOMContentLoaded', function() {
    // Delegate events for dynamic content
    document.addEventListener('click', function(e) {
        // Handle quantity increase/decrease
        if (e.target.closest('.update-quantity')) {
            e.preventDefault();
            const button = e.target.closest('.update-quantity');
            const itemId = button.dataset.itemId;
            const action = button.dataset.action;
            const input = document.querySelector(`.quantity-input[data-item-id="${itemId}"]`);
            let quantity = parseInt(input.value);
            
            if (action === 'increase') {
                quantity += 1;
            } else if (action === 'decrease' && quantity > 1) {
                quantity -= 1;
            }
            
            if (quantity > 0 && quantity !== parseInt(input.value)) {
                input.value = quantity;
                updateCartItem(itemId, quantity);
            }
        }
        
        // Handle remove from cart
        if (e.target.closest('.remove-from-cart')) {
            e.preventDefault();
            const button = e.target.closest('.remove-from-cart');
            const itemId = button.dataset.itemId;
            if (confirm('Are you sure you want to remove this item from your cart?')) {
                removeFromCart(itemId, button);
            }
        }
    });

    // Handle direct input changes for quantity
    document.addEventListener('change', function(e) {
        if (e.target.classList.contains('quantity-input')) {
            const input = e.target;
            const itemId = input.dataset.itemId;
            let quantity = parseInt(input.value);
            
            if (quantity < 1) {
                quantity = 1;
                input.value = 1;
            }
            
            updateCartItem(itemId, quantity);
        }
    });
});
