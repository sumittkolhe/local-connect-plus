/**
 * Local Connect+ Main JavaScript
 * Handles page initialization and UI interactions
 */

document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

function initializeApp() {
    loadCategories();
    loadFeaturedProducts();
    loadRecommendations();
    setupEventListeners();
}

// ==========================================
// DATA LOADING
// ==========================================

async function loadCategories() {
    const grid = document.getElementById('categoriesGrid');
    if (!grid) return;

    // Traditional Indian craft categories - using reliable image URLs
    const categories = [
        {
            name: 'Textiles & Weaves',
            slug: 'textiles',
            image: 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400&q=80',
            count: 156,
            tradition: 'Banarasi, Kanchipuram, Ikat'
        },
        {
            name: 'Pottery & Ceramics',
            slug: 'pottery',
            image: 'https://images.unsplash.com/photo-1565193566173-7a0ee3dbe261?w=400&q=80',
            count: 89,
            tradition: 'Blue Pottery, Terracotta, Longpi'
        },
        {
            name: 'Traditional Jewelry',
            slug: 'jewelry',
            image: 'https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=400&q=80',
            count: 234,
            tradition: 'Kundan, Meenakari, Temple Jewelry'
        },
        {
            name: 'Metal Crafts',
            slug: 'metal-crafts',
            image: 'https://images.unsplash.com/photo-1606722590583-6951b5ea92ad?w=400&q=80',
            count: 178,
            tradition: 'Bidriware, Dhokra, Brass Work'
        },
        {
            name: 'Wood & Lacquer',
            slug: 'wood-crafts',
            image: 'https://images.unsplash.com/photo-1503602642458-232111445657?w=400&q=80',
            count: 67,
            tradition: 'Sankheda, Channapatna, Kashmiri'
        },
        {
            name: 'Paintings & Art',
            slug: 'paintings',
            image: 'https://images.unsplash.com/photo-1579783902614-a3fb3927b6a5?w=400&q=80',
            count: 145,
            tradition: 'Madhubani, Warli, Pichwai'
        }
    ];

    grid.innerHTML = categories.map(cat => `
        <a href="#products" class="category-card" onclick="filterByCategory('${cat.slug}', '${cat.name}')">
            <img src="${cat.image}" alt="${cat.name}" loading="lazy" onerror="this.onerror=null; this.src='https://placehold.co/400x400/2c1810/c9a227?text=${encodeURIComponent(cat.name)}';">
            <div class="category-card-overlay">
                <div class="category-card-name">${cat.name}</div>
                <div class="category-card-count">${cat.count} artisan creations</div>
            </div>
        </a>
    `).join('');
}

async function loadFeaturedProducts() {
    const grid = document.getElementById('productsGrid');
    if (!grid) return;

    // Always use demo data for consistent images
    const demoProducts = getDemoProducts();
    renderProducts(grid, demoProducts);
}

async function loadRecommendations() {
    const grid = document.getElementById('recommendationsGrid');
    if (!grid) return;

    // Use demo data for consistent images
    const demoProducts = getDemoProducts().slice(4, 8);
    renderProducts(grid, demoProducts);
}

function renderProducts(container, products) {
    container.innerHTML = products.map(product => {
        const discount = product.discount_percent || 0;
        const originalPrice = product.original_price || product.price;
        const fallbackImg = `https://placehold.co/400x300/faf6ed/c9a227?text=${encodeURIComponent(product.name)}`;

        return `
            <div class="card" onclick="viewProduct(${product.id})">
                <div class="card-image">
                    <img src="${product.imageUrl}" 
                         alt="${product.name}"
                         loading="lazy"
                         onerror="this.onerror=null; this.src='${fallbackImg}';">
                    ${discount > 0 ? `<span class="card-badge">${discount}% Off</span>` : ''}
                    <button class="card-wishlist" onclick="event.stopPropagation(); toggleWishlist(${product.id})">
                        <i class="far fa-heart"></i>
                    </button>
                </div>
                <div class="card-content">
                    <div class="card-category">${product.tradition || 'Handcrafted'}</div>
                    <h4 class="card-title">${product.name}</h4>
                    <div class="card-rating">
                        <span class="card-rating-stars">${getStarRating(product.rating || 4.5)}</span>
                        <span class="card-rating-count">(${product.rating_count || 0} reviews)</span>
                    </div>
                    <div class="card-price">
                        <span class="card-price-current">₹${product.price?.toLocaleString('en-IN') || '0'}</span>
                        ${discount > 0 ? `<span class="card-price-original">₹${originalPrice?.toLocaleString('en-IN')}</span>` : ''}
                    </div>
                    <div class="card-actions">
                        <button class="btn btn-primary btn-sm" style="flex: 1;" onclick="event.stopPropagation(); addToCart(${product.id})">
                            <i class="fas fa-shopping-bag"></i> Add to Bag
                        </button>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

function getStarRating(rating) {
    const fullStars = Math.floor(rating);
    const hasHalf = rating % 1 >= 0.5;
    let stars = '';

    for (let i = 0; i < fullStars; i++) {
        stars += '<i class="fas fa-star"></i>';
    }
    if (hasHalf) {
        stars += '<i class="fas fa-star-half-alt"></i>';
    }
    for (let i = fullStars + (hasHalf ? 1 : 0); i < 5; i++) {
        stars += '<i class="far fa-star"></i>';
    }

    return stars;
}

// ==========================================
// DEMO DATA - Traditional Indian Crafts
// All using reliable Unsplash images
// ==========================================

function getDemoProducts() {
    return [
        {
            id: 1,
            name: 'Banarasi Silk Saree',
            price: 12500,
            original_price: 15000,
            discount_percent: 17,
            rating: 4.8,
            rating_count: 32,
            tradition: 'Varanasi Weave',
            imageUrl: 'https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=400&q=80'
        },
        {
            id: 2,
            name: 'Blue Pottery Vase',
            price: 1800,
            original_price: 2200,
            discount_percent: 18,
            rating: 4.9,
            rating_count: 45,
            tradition: 'Jaipur Blue Pottery',
            imageUrl: 'https://images.unsplash.com/photo-1565193566173-7a0ee3dbe261?w=400&q=80'
        },
        {
            id: 3,
            name: 'Dhokra Metal Horse',
            price: 2850,
            rating: 4.7,
            rating_count: 28,
            tradition: 'Dhokra Metal Craft',
            imageUrl: 'https://images.unsplash.com/photo-1606722590583-6951b5ea92ad?w=400&q=80'
        },
        {
            id: 4,
            name: 'Madhubani Painting',
            price: 4500,
            original_price: 5500,
            discount_percent: 18,
            rating: 4.9,
            rating_count: 15,
            tradition: 'Mithila Painting',
            imageUrl: 'https://images.unsplash.com/photo-1579783902614-a3fb3927b6a5?w=400&q=80'
        },
        {
            id: 5,
            name: 'Kundan Necklace Set',
            price: 8500,
            original_price: 10000,
            discount_percent: 15,
            rating: 4.8,
            rating_count: 67,
            tradition: 'Rajasthani Kundan',
            imageUrl: 'https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=400&q=80'
        },
        {
            id: 6,
            name: 'Wooden Décor Box',
            price: 1650,
            rating: 4.6,
            rating_count: 35,
            tradition: 'Kashmiri Craft',
            imageUrl: 'https://images.unsplash.com/photo-1503602642458-232111445657?w=400&q=80'
        },
        {
            id: 7,
            name: 'Lacquer Toy Set',
            price: 950,
            rating: 4.4,
            rating_count: 18,
            tradition: 'Channapatna Toys',
            imageUrl: 'https://images.unsplash.com/photo-1558060370-d644479cb6f7?w=400&q=80'
        },
        {
            id: 8,
            name: 'Brass Temple Diya',
            price: 1250,
            original_price: 1500,
            discount_percent: 17,
            rating: 4.7,
            rating_count: 98,
            tradition: 'Moradabad Brass',
            imageUrl: 'https://images.unsplash.com/photo-1606722590583-6951b5ea92ad?w=400&q=80'
        }
    ];
}

// ==========================================
// EVENT HANDLERS
// ==========================================

function setupEventListeners() {
    // Search functionality
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                const query = searchInput.value.trim();
                if (query) {
                    showNotification(`Searching for "${query}"...`, 'info');
                }
            }
        });
    }

    // Navbar search button - scrolls to search bar and focuses it
    const searchBtn = document.getElementById('searchBtn');
    if (searchBtn) {
        searchBtn.addEventListener('click', () => {
            const searchInput = document.getElementById('searchInput');
            if (searchInput) {
                searchInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
                setTimeout(() => searchInput.focus(), 500);
            }
        });
    }

    // Navbar wishlist button
    const navbarWishlist = document.querySelector('.navbar-actions .btn-ghost .fa-heart')?.closest('button');
    if (navbarWishlist) {
        navbarWishlist.addEventListener('click', () => {
            showNotification('Your wishlist is empty. Browse collections and add items! ♥', 'info');
        });
    }

    // Navbar cart button
    const navbarCart = document.querySelector('.navbar-actions .btn-ghost .fa-shopping-bag')?.closest('button');
    if (navbarCart) {
        navbarCart.addEventListener('click', () => {
            showNotification('Your bag is empty. Start shopping! 🛍️', 'info');
        });
    }

    // Login button
    const loginBtn = document.querySelector('.navbar-actions .btn-primary');
    if (loginBtn) {
        loginBtn.addEventListener('click', () => {
            showNotification('Sign in feature coming soon! 🔐', 'info');
        });
    }

    // View All Collections button
    const viewAllBtn = document.getElementById('viewAllBtn');
    if (viewAllBtn) {
        viewAllBtn.addEventListener('click', (e) => {
            e.preventDefault();
            // Reset section title
            const sectionHeader = document.querySelector('#products .section-header h2');
            if (sectionHeader) {
                sectionHeader.textContent = 'Curated Collections';
            }
            // Show all products
            const grid = document.getElementById('productsGrid');
            if (grid) {
                renderProducts(grid, getDemoProducts());
            }
            showNotification('Showing all collections', 'info');
            document.getElementById('products').scrollIntoView({ behavior: 'smooth' });
        });
    }

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href === '#' || href.startsWith('#')) {
                const target = document.querySelector(href);
                if (target) {
                    e.preventDefault();
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
}

function viewProduct(productId) {
    showNotification('Opening product details...', 'info');
}

function toggleWishlist(productId) {
    const icon = event.currentTarget.querySelector('i');
    if (icon.classList.contains('far')) {
        icon.classList.remove('far');
        icon.classList.add('fas');
        icon.style.color = '#8b2635';
        showNotification('Added to your wishlist! ♥', 'success');
    } else {
        icon.classList.remove('fas');
        icon.classList.add('far');
        icon.style.color = '';
        showNotification('Removed from wishlist', 'info');
    }
}

function addToCart(productId) {
    showNotification('Added to your bag! 🛍️', 'success');
}

// Filter products by category
function filterByCategory(slug, name) {
    // Update section title
    const sectionHeader = document.querySelector('#products .section-header h2');
    if (sectionHeader) {
        sectionHeader.innerHTML = `<i class="fas fa-filter" style="color: var(--primary);"></i> ${name}`;
    }

    // Get demo products and filter by relevant items
    const allProducts = getDemoProducts();
    const categoryMap = {
        'textiles': [1],
        'pottery': [2],
        'jewelry': [5],
        'metal-crafts': [3, 8],
        'wood-crafts': [6, 7],
        'paintings': [4]
    };

    const productIds = categoryMap[slug] || [];
    const filtered = allProducts.filter(p => productIds.includes(p.id));

    // If no specific filter, show products that match by tradition/category
    const productsToShow = filtered.length > 0 ? filtered : allProducts.slice(0, 4);

    // Render filtered products
    const grid = document.getElementById('productsGrid');
    if (grid) {
        renderProducts(grid, productsToShow);
    }

    showNotification(`Showing ${name} collection`, 'info');

    // Smooth scroll to products
    document.getElementById('products').scrollIntoView({ behavior: 'smooth' });
}

function showNotification(message, type = 'success') {
    // Remove existing notifications
    document.querySelectorAll('.notification').forEach(n => n.remove());

    const notification = document.createElement('div');
    notification.className = 'notification';

    const colors = {
        success: '#2d6a4f',
        error: '#9d2c2c',
        info: '#2c3e7b',
        warning: '#cc8b00'
    };

    notification.style.cssText = `
        position: fixed;
        bottom: 24px;
        right: 24px;
        background: ${colors[type] || colors.success};
        color: #faf6ed;
        padding: 16px 28px;
        border-radius: 8px;
        box-shadow: 0 8px 24px rgba(44, 24, 16, 0.3);
        z-index: 1000;
        font-weight: 500;
        font-size: 0.95rem;
        animation: slideInRight 0.4s ease;
        border-left: 4px solid #c9a227;
    `;
    notification.textContent = message;

    // Add animation keyframes if not exists
    if (!document.getElementById('notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            @keyframes slideInRight {
                from {
                    opacity: 0;
                    transform: translateX(100px);
                }
                to {
                    opacity: 1;
                    transform: translateX(0);
                }
            }
        `;
        document.head.appendChild(style);
    }

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transform = 'translateX(100px)';
        notification.style.transition = 'all 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ==========================================
// UTILITIES
// ==========================================

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 0
    }).format(amount);
}

function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Console welcome message
console.log('%c🏺 Local Connect+ ', 'font-size: 24px; font-weight: bold; color: #c9a227;');
console.log('%cPreserving India\'s Craft Heritage', 'font-size: 14px; color: #8b2635; font-style: italic;');
