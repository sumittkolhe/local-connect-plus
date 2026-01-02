"""
Products API Endpoints
"""

from flask import Blueprint, request, jsonify
import logging

logger = logging.getLogger('LocalConnect')

products_bp = Blueprint('products', __name__)


def get_db():
    """Get database instance."""
    from database import get_db as db_get
    return db_get()


@products_bp.route('/', methods=['GET'])
def get_products():
    """
    Get all products with filtering and pagination.
    
    Query params:
        - category: Category slug
        - search: Search term
        - min_price, max_price: Price range
        - sort: Sort field (price, rating, newest)
        - page, limit: Pagination
    """
    db = get_db()
    
    # Parse query params
    category = request.args.get('category')
    search = request.args.get('search')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort = request.args.get('sort', 'newest')
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 12, type=int)
    
    # Build query
    query = "SELECT * FROM products WHERE is_active = 1"
    params = []
    
    if category:
        query += " AND category_id = (SELECT id FROM categories WHERE slug = ?)"
        params.append(category)
    
    if search:
        query += " AND (name LIKE ? OR description LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])
    
    if min_price:
        query += " AND price >= ?"
        params.append(min_price)
    
    if max_price:
        query += " AND price <= ?"
        params.append(max_price)
    
    # Sorting
    sort_map = {
        'price_low': 'price ASC',
        'price_high': 'price DESC',
        'rating': 'rating DESC',
        'newest': 'created_at DESC',
        'popular': 'sales_count DESC'
    }
    query += f" ORDER BY {sort_map.get(sort, 'created_at DESC')}"
    
    # Pagination
    offset = (page - 1) * limit
    query += f" LIMIT {limit} OFFSET {offset}"
    
    products = db.fetch_all(query, tuple(params))
    
    # Get total count
    count_query = "SELECT COUNT(*) as total FROM products WHERE is_active = 1"
    total = db.fetch_one(count_query)['total']
    
    return jsonify({
        'products': products,
        'pagination': {
            'page': page,
            'limit': limit,
            'total': total,
            'pages': (total + limit - 1) // limit
        }
    })


@products_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get single product by ID."""
    db = get_db()
    
    product = db.fetch_one(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    )
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Get seller info
    seller = db.fetch_one(
        """SELECT u.name, u.id, sp.shop_name, sp.rating 
           FROM users u 
           LEFT JOIN seller_profiles sp ON u.id = sp.user_id 
           WHERE u.id = ?""",
        (product['seller_id'],)
    )
    
    # Get reviews
    reviews = db.fetch_all(
        """SELECT r.*, u.name as reviewer_name 
           FROM reviews r 
           JOIN users u ON r.buyer_id = u.id 
           WHERE r.product_id = ? 
           ORDER BY r.created_at DESC 
           LIMIT 5""",
        (product_id,)
    )
    
    # Increment view count
    db.execute(
        "UPDATE products SET views_count = views_count + 1 WHERE id = ?",
        (product_id,)
    )
    
    return jsonify({
        'product': product,
        'seller': seller,
        'reviews': reviews
    })


@products_bp.route('/featured', methods=['GET'])
def get_featured_products():
    """Get featured products for homepage."""
    db = get_db()
    
    limit = request.args.get('limit', 8, type=int)
    
    products = db.fetch_all(
        """SELECT * FROM products 
           WHERE is_active = 1 AND is_featured = 1 
           ORDER BY sales_count DESC 
           LIMIT ?""",
        (limit,)
    )
    
    return jsonify({'products': products})


@products_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all categories."""
    db = get_db()
    
    categories = db.fetch_all(
        "SELECT * FROM categories WHERE is_active = 1 ORDER BY display_order"
    )
    
    return jsonify({'categories': categories})


@products_bp.route('/seller/<int:seller_id>', methods=['GET'])
def get_seller_products(seller_id):
    """Get products by seller."""
    db = get_db()
    
    products = db.fetch_all(
        "SELECT * FROM products WHERE seller_id = ? AND is_active = 1",
        (seller_id,)
    )
    
    seller = db.fetch_one(
        """SELECT u.*, sp.shop_name, sp.shop_description, sp.rating, sp.total_sales
           FROM users u
           LEFT JOIN seller_profiles sp ON u.id = sp.user_id
           WHERE u.id = ?""",
        (seller_id,)
    )
    
    return jsonify({
        'products': products,
        'seller': seller
    })
