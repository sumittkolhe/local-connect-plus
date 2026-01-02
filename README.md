# Local Connect+ 

## ML-Driven Local Marketplace Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3+-orange.svg)](https://scikit-learn.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A data-driven local marketplace platform connecting local artisans with buyers, featuring ML-powered demand prediction, product recommendations, dynamic pricing optimization, and seller insights.

![Local Connect+](https://via.placeholder.com/800x400/1e1e2e/fff?text=Local+Connect%2B)

## ✨ Features

### For Buyers
- 🛍️ **Browse Products** - Discover unique handcrafted items from local artisans
- 🎯 **Smart Recommendations** - AI-powered personalized product suggestions
- 🔍 **Advanced Search** - Filter by category, price, rating
- ⭐ **Reviews & Ratings** - Make informed purchase decisions

### For Sellers
- 📊 **Analytics Dashboard** - Real-time sales and engagement metrics
- 📈 **Demand Prediction** - ML forecasting for inventory planning
- 💰 **Dynamic Pricing** - Optimal price recommendations
- 💡 **Business Insights** - Actionable recommendations to grow

### ML Capabilities

| Feature | Algorithm | Purpose |
|---------|-----------|---------|
| Demand Prediction | Gradient Boosting | Forecast future product demand |
| Recommendations | Collaborative + Content-based | Personalized suggestions |
| Dynamic Pricing | Demand elasticity analysis | Optimal price points |
| Seller Insights | Clustering + Analytics | Business intelligence |

## 🏗️ Project Structure

```
local connect+/
├── backend/
│   ├── app.py                    # Flask application
│   ├── config.py                 # Configuration
│   ├── requirements.txt          # Python dependencies
│   ├── models/
│   │   ├── demand_predictor.py   # Demand forecasting ML
│   │   ├── recommender.py        # Product recommendations
│   │   ├── pricing_optimizer.py  # Dynamic pricing
│   │   └── seller_insights.py    # Seller analytics
│   ├── api/
│   │   ├── products.py           # Product CRUD API
│   │   └── ml_endpoints.py       # ML prediction API
│   └── database/
│       ├── db.py                 # Database layer
│       └── schema.sql            # MySQL schema
├── frontend/
│   ├── index.html                # Landing page
│   ├── seller-dashboard.html     # Seller analytics
│   ├── css/
│   │   ├── style.css             # Main styles
│   │   └── dashboard.css         # Dashboard styles
│   └── js/
│       ├── api.js                # API client
│       └── main.js               # Main JavaScript
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MySQL (optional - SQLite fallback for testing)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/sumittkolhe/local-connect-plus.git
   cd local-connect-plus
   ```

2. **Setup Backend**
   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **Run the Server**
   ```bash
   python app.py
   ```
   
   Server starts at: http://localhost:5000

4. **Open Frontend**
   
   Open `frontend/index.html` in your browser, or access via:
   http://localhost:5000

## 📡 API Endpoints

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List products with filtering |
| GET | `/api/products/<id>` | Get product details |
| GET | `/api/products/featured` | Featured products |
| GET | `/api/products/categories` | All categories |

### ML Predictions
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/ml/recommendations` | Product recommendations |
| GET | `/api/ml/demand-forecast/<id>` | Demand prediction |
| GET | `/api/ml/pricing-analysis/<id>` | Pricing optimization |
| GET | `/api/ml/seller-insights/<id>` | Seller dashboard data |

## ⚙️ Configuration

Edit `backend/config.py`:

```python
# Database (SQLite for testing, MySQL for production)
DATABASE_TYPE = 'sqlite'  # or 'mysql'

# MySQL settings (if using MySQL)
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'password'
MYSQL_DATABASE = 'local_connect'
```

## 🎨 Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | HTML5, CSS3 (Custom Properties), Vanilla JavaScript |
| **Backend** | Python Flask, Flask-CORS |
| **ML** | scikit-learn, pandas, numpy |
| **Database** | MySQL / SQLite |
| **Charts** | Chart.js |

## 📊 Sample Data

The system includes sample artisan products:
- 🧵 Banarasi Silk Sarees
- 🏺 Terracotta Pottery
- 💎 Oxidized Silver Jewelry
- 🪔 Brass Diyas
- 🖼️ Handwoven Wall Hangings

## 🧪 Testing

```bash
# Run backend tests
cd backend
python -m pytest tests/ -v

# Test API endpoints
curl http://localhost:5000/api/health
curl http://localhost:5000/api/products
curl http://localhost:5000/api/ml/recommendations
```

## 📱 Screenshots

### Landing Page
Modern, responsive landing page with hero section, categories, and featured products.

### Seller Dashboard
Comprehensive analytics with ML insights, demand forecasting, and pricing recommendations.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to branch
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE)

## 👨‍💻 Author

**Sumit Kolhe**
- GitHub: [@sumittkolhe](https://github.com/sumittkolhe)

---

<p align="center">
  Made with ❤️ for Local Artisans
</p>
