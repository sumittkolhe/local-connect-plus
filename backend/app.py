"""
Local Connect+ Flask Application
Main entry point for the backend API.
"""

import os
import logging
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('LocalConnect')


def create_app(config_class=None):
    """
    Application factory.
    
    Args:
        config_class: Configuration class to use.
        
    Returns:
        Flask application instance.
    """
    app = Flask(__name__)
    
    # Load configuration
    if config_class is None:
        from config import get_config
        config_class = get_config()
    
    app.config.from_object(config_class)
    
    # Enable CORS
    CORS(app, origins=config_class.CORS_ORIGINS)
    
    # Initialize database
    with app.app_context():
        from database import get_db
        db = get_db(config_class)
        logger.info("Database initialized")
    
    # Register blueprints
    from api.products import products_bp
    from api.ml_endpoints import ml_bp
    
    app.register_blueprint(products_bp, url_prefix='/api/products')
    app.register_blueprint(ml_bp, url_prefix='/api/ml')
    
    # Health check endpoint
    @app.route('/api/health')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'app': 'Local Connect+',
            'version': '1.0.0'
        })
    
    # Root endpoint
    @app.route('/api')
    def api_root():
        return jsonify({
            'name': 'Local Connect+ API',
            'version': '1.0.0',
            'endpoints': {
                'products': '/api/products',
                'featured': '/api/products/featured',
                'categories': '/api/products/categories',
                'recommendations': '/api/ml/recommendations',
                'demand_forecast': '/api/ml/demand-forecast/<product_id>',
                'pricing_analysis': '/api/ml/pricing-analysis/<product_id>',
                'seller_insights': '/api/ml/seller-insights/<seller_id>'
            }
        })
    
    # Serve static frontend files (for development)
    @app.route('/')
    def serve_frontend():
        return send_from_directory('../frontend', 'index.html')
    
    @app.route('/<path:path>')
    def serve_static(path):
        return send_from_directory('../frontend', path)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def server_error(error):
        logger.error(f"Server error: {error}")
        return jsonify({'error': 'Internal server error'}), 500
    
    return app


# Create app instance
app = create_app()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'development') == 'development'
    
    print(f"""
    ╔══════════════════════════════════════════════════════╗
    ║        LOCAL CONNECT+ API SERVER                     ║
    ║        ML-Driven Local Marketplace                   ║
    ╠══════════════════════════════════════════════════════╣
    ║  Server running on: http://localhost:{port}           ║
    ║  API docs: http://localhost:{port}/api                ║
    ║  Debug mode: {debug}                                   ║
    ╚══════════════════════════════════════════════════════╝
    """)
    
    app.run(host='0.0.0.0', port=port, debug=debug)
