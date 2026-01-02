"""
Database Connection Handler
Supports both MySQL and SQLite for flexibility.
"""

import sqlite3
import logging
from pathlib import Path
from contextlib import contextmanager
from typing import Optional, List, Dict, Any

logger = logging.getLogger('LocalConnect')

# Global database instance
_db_instance = None


class Database:
    """
    Database abstraction layer supporting MySQL and SQLite.
    """
    
    def __init__(self, config):
        """
        Initialize database connection.
        
        Args:
            config: Configuration object with database settings.
        """
        self.config = config
        self.db_type = getattr(config, 'DATABASE_TYPE', 'sqlite')
        self.connection = None
        
        if self.db_type == 'sqlite':
            self._init_sqlite()
        else:
            self._init_mysql()
    
    def _init_sqlite(self):
        """Initialize SQLite database."""
        db_path = getattr(self.config, 'SQLITE_PATH', Path('database/local_connect.db'))
        db_path = Path(db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.db_path = str(db_path)
        
        # Initialize schema if database doesn't exist
        if not db_path.exists():
            self._create_tables_sqlite()
            self._insert_sample_data()
        
        logger.info(f"SQLite database initialized at {self.db_path}")
    
    def _init_mysql(self):
        """Initialize MySQL connection."""
        try:
            import mysql.connector
            self.mysql_config = {
                'host': self.config.MYSQL_HOST,
                'user': self.config.MYSQL_USER,
                'password': self.config.MYSQL_PASSWORD,
                'database': self.config.MYSQL_DATABASE
            }
            logger.info("MySQL configuration set")
        except ImportError:
            logger.warning("mysql-connector not installed, falling back to SQLite")
            self.db_type = 'sqlite'
            self._init_sqlite()
    
    def _create_tables_sqlite(self):
        """Create tables for SQLite (simplified schema without MySQL-specific syntax)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Simplified SQLite-compatible schema
        tables = """
        -- Users
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            user_type TEXT DEFAULT 'buyer',
            phone TEXT,
            address TEXT,
            city TEXT,
            profile_image TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        -- Seller profiles
        CREATE TABLE IF NOT EXISTS seller_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            shop_name TEXT NOT NULL,
            shop_description TEXT,
            category TEXT,
            rating REAL DEFAULT 0.0,
            total_sales INTEGER DEFAULT 0,
            total_revenue REAL DEFAULT 0.0,
            is_featured INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        
        -- Categories
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            slug TEXT UNIQUE NOT NULL,
            description TEXT,
            image TEXT,
            parent_id INTEGER,
            display_order INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1
        );
        
        -- Products
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_id INTEGER NOT NULL,
            category_id INTEGER,
            name TEXT NOT NULL,
            slug TEXT UNIQUE NOT NULL,
            description TEXT,
            short_description TEXT,
            price REAL NOT NULL,
            original_price REAL,
            discount_percent INTEGER DEFAULT 0,
            stock_quantity INTEGER DEFAULT 0,
            images TEXT,
            tags TEXT,
            is_handmade INTEGER DEFAULT 1,
            is_featured INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            views_count INTEGER DEFAULT 0,
            sales_count INTEGER DEFAULT 0,
            rating REAL DEFAULT 0.0,
            rating_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (seller_id) REFERENCES users(id),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
        
        -- Orders
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number TEXT UNIQUE NOT NULL,
            buyer_id INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            final_amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            payment_status TEXT DEFAULT 'pending',
            shipping_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (buyer_id) REFERENCES users(id)
        );
        
        -- Order items
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            seller_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        
        -- Reviews
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            title TEXT,
            review_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (buyer_id) REFERENCES users(id)
        );
        
        -- Product analytics
        CREATE TABLE IF NOT EXISTS product_analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            views INTEGER DEFAULT 0,
            cart_adds INTEGER DEFAULT 0,
            purchases INTEGER DEFAULT 0,
            revenue REAL DEFAULT 0.0,
            UNIQUE(product_id, date),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        
        -- User behavior
        CREATE TABLE IF NOT EXISTS user_behavior (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            action_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        """
        
        cursor.executescript(tables)
        conn.commit()
        conn.close()
        
        logger.info("Database tables created")
    
    def _insert_sample_data(self):
        """Insert sample artisan product data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sample users (sellers)
        sellers = [
            (1, 'artisan1@localconnect.com', 'hashed_password', 'Priya Sharma', 'seller'),
            (2, 'artisan2@localconnect.com', 'hashed_password', 'Rajesh Kumar', 'seller'),
            (3, 'artisan3@localconnect.com', 'hashed_password', 'Meera Patel', 'seller'),
            (4, 'buyer1@test.com', 'hashed_password', 'Test Buyer', 'buyer'),
        ]
        cursor.executemany(
            'INSERT OR IGNORE INTO users (id, email, password_hash, name, user_type) VALUES (?, ?, ?, ?, ?)',
            sellers
        )
        
        # Seller profiles
        seller_profiles = [
            (1, 1, 'Priya\'s Handloom', 'Traditional handwoven textiles from Varanasi', 'Textiles', 4.8, 156, 245000),
            (2, 2, 'Rajesh Pottery', 'Handcrafted terracotta and ceramic art', 'Pottery', 4.6, 89, 178000),
            (3, 3, 'Meera Crafts', 'Handmade jewelry and accessories', 'Jewelry', 4.9, 234, 456000),
        ]
        cursor.executemany(
            'INSERT OR IGNORE INTO seller_profiles (id, user_id, shop_name, shop_description, category, rating, total_sales, total_revenue) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            seller_profiles
        )
        
        # Categories
        categories = [
            (1, 'Textiles & Fabrics', 'textiles', 'Handwoven sarees, fabrics, and textile art'),
            (2, 'Pottery & Ceramics', 'pottery', 'Traditional pottery, terracotta, and ceramic items'),
            (3, 'Jewelry & Accessories', 'jewelry', 'Handcrafted jewelry, accessories, and ornaments'),
            (4, 'Home Decor', 'home-decor', 'Handmade home decoration items'),
            (5, 'Art & Paintings', 'art', 'Traditional and contemporary art pieces'),
            (6, 'Handicrafts', 'handicrafts', 'Various handmade craft items'),
        ]
        cursor.executemany(
            'INSERT OR IGNORE INTO categories (id, name, slug, description) VALUES (?, ?, ?, ?)',
            categories
        )
        
        # Sample products
        products = [
            (1, 1, 1, 'Banarasi Silk Saree', 'banarasi-silk-saree-red-gold', 
             'Exquisite handwoven Banarasi silk saree with intricate gold zari work. Perfect for weddings and special occasions.',
             'Handwoven Banarasi silk saree with gold zari', 12500, 15000, 17, 15,
             '["saree1.jpg", "saree2.jpg"]', '["silk", "wedding", "traditional"]', 1, 1, 1, 1250, 45, 4.8, 32),
            (2, 1, 1, 'Cotton Khadi Fabric', 'cotton-khadi-fabric-meter',
             'Pure hand-spun khadi cotton fabric by the meter. Breathable and perfect for summer wear.',
             'Hand-spun khadi cotton fabric', 350, 400, 12, 100,
             '["khadi1.jpg"]', '["cotton", "khadi", "fabric"]', 1, 0, 1, 890, 78, 4.5, 45),
            (3, 2, 2, 'Terracotta Garden Pot Set', 'terracotta-pot-set',
             'Set of 3 handcrafted terracotta pots with traditional designs. Eco-friendly and durable.',
             'Handmade terracotta pot set of 3', 850, 1000, 15, 25,
             '["pot1.jpg", "pot2.jpg"]', '["terracotta", "garden", "eco-friendly"]', 1, 1, 1, 567, 34, 4.7, 28),
            (4, 2, 2, 'Blue Pottery Vase', 'blue-pottery-vase-jaipur',
             'Authentic Jaipur blue pottery vase with floral patterns. Handpainted by skilled artisans.',
             'Jaipur blue pottery decorative vase', 1800, 2200, 18, 12,
             '["vase1.jpg"]', '["blue-pottery", "jaipur", "decorative"]', 1, 1, 1, 423, 18, 4.9, 15),
            (5, 3, 3, 'Silver Oxidized Necklace', 'oxidized-silver-necklace-tribal',
             'Handcrafted oxidized silver necklace with tribal design. Lightweight and elegant.',
             'Tribal design oxidized silver necklace', 1200, 1500, 20, 30,
             '["necklace1.jpg", "necklace2.jpg"]', '["silver", "tribal", "oxidized"]', 1, 1, 1, 1890, 89, 4.8, 67),
            (6, 3, 3, 'Kundan Earrings Set', 'kundan-earrings-bridal',
             'Traditional Kundan earrings perfect for weddings. Gold plated with meenakari work.',
             'Bridal kundan earrings with meenakari', 2500, 3000, 17, 20,
             '["earrings1.jpg"]', '["kundan", "bridal", "gold-plated"]', 1, 1, 1, 678, 42, 4.6, 35),
            (7, 1, 4, 'Handwoven Wall Hanging', 'macrame-wall-hanging-boho',
             'Beautiful macrame wall hanging in bohemian style. Made with natural cotton rope.',
             'Boho style macrame wall decor', 950, 1100, 14, 18,
             '["wall1.jpg"]', '["macrame", "boho", "wall-decor"]', 1, 0, 1, 345, 23, 4.4, 18),
            (8, 2, 4, 'Brass Diya Set', 'brass-diya-traditional-set',
             'Set of 5 traditional brass diyas for Diwali and daily puja. Handcrafted with intricate patterns.',
             'Traditional brass diya set of 5', 650, 800, 19, 50,
             '["diya1.jpg", "diya2.jpg"]', '["brass", "diya", "puja", "diwali"]', 1, 1, 1, 2340, 156, 4.7, 98),
        ]
        cursor.executemany(
            '''INSERT OR IGNORE INTO products 
               (id, seller_id, category_id, name, slug, description, short_description, 
                price, original_price, discount_percent, stock_quantity, images, tags,
                is_handmade, is_featured, is_active, views_count, sales_count, rating, rating_count)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            products
        )
        
        # Sample product analytics (for ML training)
        import random
        from datetime import datetime, timedelta
        
        analytics = []
        for product_id in range(1, 9):
            for days_ago in range(30):
                date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
                views = random.randint(10, 100)
                cart_adds = random.randint(1, int(views * 0.3))
                purchases = random.randint(0, int(cart_adds * 0.4))
                revenue = purchases * random.uniform(500, 2000)
                analytics.append((product_id, date, views, cart_adds, purchases, revenue))
        
        cursor.executemany(
            'INSERT OR IGNORE INTO product_analytics (product_id, date, views, cart_adds, purchases, revenue) VALUES (?, ?, ?, ?, ?, ?)',
            analytics
        )
        
        conn.commit()
        conn.close()
        
        logger.info("Sample data inserted")
    
    @contextmanager
    def get_connection(self):
        """Get database connection (context manager)."""
        if self.db_type == 'sqlite':
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            try:
                yield conn
            finally:
                conn.close()
        else:
            import mysql.connector
            conn = mysql.connector.connect(**self.mysql_config)
            try:
                yield conn
            finally:
                conn.close()
    
    def execute(self, query: str, params: tuple = None) -> List[Dict]:
        """
        Execute a query and return results.
        
        Args:
            query: SQL query string.
            params: Query parameters.
            
        Returns:
            List of result dictionaries.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            
            if query.strip().upper().startswith('SELECT'):
                columns = [desc[0] for desc in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
                return results
            else:
                conn.commit()
                return [{'affected_rows': cursor.rowcount, 'lastrowid': cursor.lastrowid}]
    
    def fetch_one(self, query: str, params: tuple = None) -> Optional[Dict]:
        """Fetch single result."""
        results = self.execute(query, params)
        return results[0] if results else None
    
    def fetch_all(self, query: str, params: tuple = None) -> List[Dict]:
        """Fetch all results."""
        return self.execute(query, params)


def get_db(config=None) -> Database:
    """Get or create database instance."""
    global _db_instance
    
    if _db_instance is None:
        if config is None:
            from config import get_config
            config = get_config()
        _db_instance = Database(config)
    
    return _db_instance
