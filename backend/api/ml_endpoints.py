"""
ML Endpoints - Demand Prediction, Recommendations, Pricing
"""

from flask import Blueprint, request, jsonify
import logging

logger = logging.getLogger('LocalConnect')

ml_bp = Blueprint('ml', __name__)

# Initialize ML models (lazy loading)
_demand_predictor = None
_recommender = None
_pricing_optimizer = None
_seller_insights = None


def get_db():
    """Get database instance."""
    from database import get_db as db_get
    return db_get()


def get_demand_predictor():
    """Get or initialize demand predictor."""
    global _demand_predictor
    if _demand_predictor is None:
        from models.demand_predictor import DemandPredictor
        _demand_predictor = DemandPredictor()
    return _demand_predictor


def get_recommender():
    """Get or initialize recommender."""
    global _recommender
    if _recommender is None:
        from models.recommender import ProductRecommender
        _recommender = ProductRecommender()
        
        # Train with existing data
        db = get_db()
        products = db.fetch_all("SELECT * FROM products WHERE is_active = 1")
        behavior = db.fetch_all("SELECT * FROM user_behavior")
        _recommender.train(behavior, products)
    
    return _recommender


def get_pricing_optimizer():
    """Get or initialize pricing optimizer."""
    global _pricing_optimizer
    if _pricing_optimizer is None:
        from models.pricing_optimizer import PricingOptimizer
        _pricing_optimizer = PricingOptimizer()
    return _pricing_optimizer


def get_seller_insights():
    """Get or initialize seller insights."""
    global _seller_insights
    if _seller_insights is None:
        from models.seller_insights import SellerInsights
        _seller_insights = SellerInsights()
    return _seller_insights


@ml_bp.route('/recommendations', methods=['GET'])
def get_recommendations():
    """
    Get product recommendations.
    
    Query params:
        - user_id: User ID for personalized recommendations
        - product_id: Product ID for similar products
        - category_id: Category ID for category recommendations
        - limit: Number of recommendations
    """
    user_id = request.args.get('user_id', type=int)
    product_id = request.args.get('product_id', type=int)
    category_id = request.args.get('category_id', type=int)
    limit = request.args.get('limit', 6, type=int)
    
    recommender = get_recommender()
    
    if product_id:
        # Similar products
        recommendations = recommender.recommend_similar(product_id, limit)
        rec_type = 'similar'
    elif user_id:
        # Personalized recommendations
        recommendations = recommender.recommend_for_user(user_id, limit)
        rec_type = 'personalized'
    elif category_id:
        # Category recommendations
        recommendations = recommender.get_category_recommendations(category_id, limit)
        rec_type = 'category'
    else:
        # Popular products
        recommendations = recommender._get_popular_products(limit)
        rec_type = 'popular'
    
    return jsonify({
        'recommendations': recommendations,
        'type': rec_type,
        'count': len(recommendations)
    })


@ml_bp.route('/demand-forecast/<int:product_id>', methods=['GET'])
def get_demand_forecast(product_id):
    """
    Get demand forecast for a product.
    
    Query params:
        - days: Number of days to forecast (default: 7)
    """
    days = request.args.get('days', 7, type=int)
    
    db = get_db()
    
    # Get product info
    product = db.fetch_one(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    )
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Get analytics data
    analytics = db.fetch_all(
        """SELECT * FROM product_analytics 
           WHERE product_id = ? 
           ORDER BY date DESC 
           LIMIT 30""",
        (product_id,)
    )
    
    predictor = get_demand_predictor()
    
    # Get predictions
    predictions = predictor.predict(product_id, days, product)
    
    # Get demand score
    demand_score = predictor.get_demand_score(product_id, analytics)
    
    return jsonify({
        'product_id': product_id,
        'product_name': product['name'],
        'forecast': predictions,
        'demand_score': demand_score
    })


@ml_bp.route('/pricing-analysis/<int:product_id>', methods=['GET'])
def get_pricing_analysis(product_id):
    """Get pricing analysis and recommendations for a product."""
    db = get_db()
    
    # Get product
    product = db.fetch_one(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    )
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Get analytics
    analytics = db.fetch_all(
        """SELECT * FROM product_analytics 
           WHERE product_id = ? 
           ORDER BY date DESC 
           LIMIT 30""",
        (product_id,)
    )
    
    # Get category products for comparison
    category_products = db.fetch_all(
        """SELECT * FROM products 
           WHERE category_id = ? AND is_active = 1 AND id != ?""",
        (product['category_id'], product_id)
    )
    
    optimizer = get_pricing_optimizer()
    analysis = optimizer.analyze_pricing(product, analytics, category_products)
    
    return jsonify({
        'product_id': product_id,
        'product_name': product['name'],
        'analysis': analysis
    })


@ml_bp.route('/seller-insights/<int:seller_id>', methods=['GET'])
def get_seller_dashboard_insights(seller_id):
    """Get comprehensive insights for seller dashboard."""
    db = get_db()
    
    # Verify seller exists
    seller = db.fetch_one(
        "SELECT * FROM users WHERE id = ? AND user_type = 'seller'",
        (seller_id,)
    )
    
    if not seller:
        return jsonify({'error': 'Seller not found'}), 404
    
    # Get seller's products
    products = db.fetch_all(
        "SELECT * FROM products WHERE seller_id = ?",
        (seller_id,)
    )
    
    # Get order items for this seller
    orders = db.fetch_all(
        """SELECT oi.*, o.created_at as order_date
           FROM order_items oi
           JOIN orders o ON oi.order_id = o.id
           WHERE oi.seller_id = ?
           ORDER BY o.created_at DESC""",
        (seller_id,)
    )
    
    # Get product analytics
    product_ids = [p['id'] for p in products]
    analytics = []
    for pid in product_ids:
        pa = db.fetch_all(
            "SELECT * FROM product_analytics WHERE product_id = ?",
            (pid,)
        )
        analytics.extend(pa)
    
    insights = get_seller_insights()
    dashboard = insights.generate_dashboard_insights(
        seller_id, products, orders, analytics
    )
    
    return jsonify({
        'seller_id': seller_id,
        'insights': dashboard
    })


@ml_bp.route('/train', methods=['POST'])
def train_models():
    """Trigger model training (admin only)."""
    db = get_db()
    
    # Get all data
    products = db.fetch_all("SELECT * FROM products WHERE is_active = 1")
    behavior = db.fetch_all("SELECT * FROM user_behavior")
    analytics = db.fetch_all("SELECT * FROM product_analytics")
    
    results = {}
    
    # Train recommender
    recommender = get_recommender()
    results['recommender'] = recommender.train(behavior, products)
    
    # Train demand predictor
    predictor = get_demand_predictor()
    results['demand_predictor'] = predictor.train(analytics, products)
    
    return jsonify({
        'status': 'success',
        'training_results': results
    })
