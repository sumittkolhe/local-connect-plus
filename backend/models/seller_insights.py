"""
Seller Insights Engine
Generate actionable business insights for sellers.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

logger = logging.getLogger('LocalConnect')


class SellerInsights:
    """
    Generate comprehensive seller analytics and insights.
    """
    
    def __init__(self):
        """Initialize insights engine."""
        pass
    
    def generate_dashboard_insights(
        self,
        seller_id: int,
        products: List[Dict],
        orders: List[Dict],
        analytics: List[Dict]
    ) -> Dict[str, Any]:
        """
        Generate complete dashboard insights for a seller.
        
        Args:
            seller_id: Seller ID.
            products: Seller's products.
            orders: Seller's orders.
            analytics: Products analytics.
            
        Returns:
            Comprehensive insights dictionary.
        """
        return {
            'overview': self._get_overview(products, orders),
            'performance': self._get_performance_metrics(orders, analytics),
            'top_products': self._get_top_products(products, analytics),
            'trends': self._get_trends(analytics),
            'recommendations': self._get_recommendations(products, orders, analytics),
            'health_score': self._calculate_health_score(products, orders, analytics)
        }
    
    def _get_overview(self, products: List[Dict], orders: List[Dict]) -> Dict[str, Any]:
        """Get seller overview metrics."""
        total_products = len(products)
        active_products = sum(1 for p in products if p.get('is_active', True))
        
        orders_df = pd.DataFrame(orders) if orders else pd.DataFrame()
        
        if len(orders_df) > 0:
            total_revenue = orders_df['total_price'].sum()
            total_orders = len(orders_df)
            avg_order_value = total_revenue / total_orders
        else:
            total_revenue = 0
            total_orders = 0
            avg_order_value = 0
        
        return {
            'total_products': total_products,
            'active_products': active_products,
            'total_revenue': round(total_revenue, 2),
            'total_orders': total_orders,
            'avg_order_value': round(avg_order_value, 2)
        }
    
    def _get_performance_metrics(
        self,
        orders: List[Dict],
        analytics: List[Dict]
    ) -> Dict[str, Any]:
        """Calculate performance metrics."""
        analytics_df = pd.DataFrame(analytics) if analytics else pd.DataFrame()
        
        if len(analytics_df) > 0:
            total_views = analytics_df['views'].sum()
            total_purchases = analytics_df['purchases'].sum()
            conversion_rate = (total_purchases / total_views * 100) if total_views > 0 else 0
        else:
            total_views = 0
            total_purchases = 0
            conversion_rate = 0
        
        # Calculate this week vs last week
        today = datetime.now()
        week_ago = today - timedelta(days=7)
        two_weeks_ago = today - timedelta(days=14)
        
        if len(analytics_df) > 0 and 'date' in analytics_df.columns:
            analytics_df['date'] = pd.to_datetime(analytics_df['date'])
            
            this_week = analytics_df[analytics_df['date'] >= week_ago.strftime('%Y-%m-%d')]
            last_week = analytics_df[
                (analytics_df['date'] >= two_weeks_ago.strftime('%Y-%m-%d')) &
                (analytics_df['date'] < week_ago.strftime('%Y-%m-%d'))
            ]
            
            this_week_revenue = this_week['revenue'].sum() if len(this_week) > 0 else 0
            last_week_revenue = last_week['revenue'].sum() if len(last_week) > 0 else 0
            
            if last_week_revenue > 0:
                revenue_change = ((this_week_revenue - last_week_revenue) / last_week_revenue) * 100
            else:
                revenue_change = 0
        else:
            this_week_revenue = 0
            revenue_change = 0
        
        return {
            'total_views': int(total_views),
            'total_purchases': int(total_purchases),
            'conversion_rate': round(conversion_rate, 2),
            'this_week_revenue': round(this_week_revenue, 2),
            'revenue_change_percent': round(revenue_change, 1),
            'revenue_trend': 'up' if revenue_change > 0 else ('down' if revenue_change < 0 else 'stable')
        }
    
    def _get_top_products(
        self,
        products: List[Dict],
        analytics: List[Dict]
    ) -> List[Dict[str, Any]]:
        """Get top performing products."""
        if not products:
            return []
        
        products_df = pd.DataFrame(products)
        
        # Sort by sales count
        top = products_df.nlargest(5, 'sales_count')
        
        return [{
            'id': row['id'],
            'name': row['name'],
            'sales': row.get('sales_count', 0),
            'revenue': row.get('price', 0) * row.get('sales_count', 0),
            'rating': row.get('rating', 0)
        } for _, row in top.iterrows()]
    
    def _get_trends(self, analytics: List[Dict]) -> Dict[str, Any]:
        """Analyze trends from analytics."""
        if not analytics:
            return {
                'sales_trend': 'stable',
                'views_trend': 'stable',
                'daily_data': []
            }
        
        df = pd.DataFrame(analytics)
        
        # Aggregate by date
        if 'date' in df.columns:
            daily = df.groupby('date').agg({
                'views': 'sum',
                'purchases': 'sum',
                'revenue': 'sum'
            }).reset_index()
            
            daily = daily.sort_values('date').tail(14)  # Last 14 days
            
            # Calculate trends
            if len(daily) >= 7:
                first_half = daily.head(len(daily)//2)['purchases'].mean()
                second_half = daily.tail(len(daily)//2)['purchases'].mean()
                
                if second_half > first_half * 1.1:
                    sales_trend = 'increasing'
                elif second_half < first_half * 0.9:
                    sales_trend = 'decreasing'
                else:
                    sales_trend = 'stable'
            else:
                sales_trend = 'stable'
            
            return {
                'sales_trend': sales_trend,
                'views_trend': 'stable',
                'daily_data': daily.to_dict('records')
            }
        
        return {
            'sales_trend': 'stable',
            'views_trend': 'stable',
            'daily_data': []
        }
    
    def _get_recommendations(
        self,
        products: List[Dict],
        orders: List[Dict],
        analytics: List[Dict]
    ) -> List[Dict[str, Any]]:
        """Generate actionable recommendations."""
        recommendations = []
        
        # Analyze products
        products_df = pd.DataFrame(products) if products else pd.DataFrame()
        
        if len(products_df) > 0:
            # Low stock alert
            low_stock = products_df[products_df['stock_quantity'] < 5]
            if len(low_stock) > 0:
                recommendations.append({
                    'type': 'warning',
                    'title': 'Low Stock Alert',
                    'message': f'{len(low_stock)} product(s) have low stock. Restock soon.',
                    'priority': 'high',
                    'action': 'restock'
                })
            
            # Products without images
            # (assuming empty or default images need update)
            no_images = products_df[products_df['images'].isin(['[]', '[""]', ''])]
            if len(no_images) > 0:
                recommendations.append({
                    'type': 'improvement',
                    'title': 'Add Product Images',
                    'message': f'{len(no_images)} product(s) need images for better visibility.',
                    'priority': 'medium',
                    'action': 'add_images'
                })
            
            # High performing products
            top_sellers = products_df.nlargest(3, 'sales_count')
            if len(top_sellers) > 0 and top_sellers.iloc[0]['sales_count'] > 10:
                recommendations.append({
                    'type': 'opportunity',
                    'title': 'Feature Top Products',
                    'message': 'Your top products are selling well. Consider featuring them.',
                    'priority': 'low',
                    'action': 'feature_products'
                })
            
            # Low performing products
            low_performers = products_df[
                (products_df['sales_count'] < 3) & 
                (products_df['views_count'] > 50)
            ]
            if len(low_performers) > 0:
                recommendations.append({
                    'type': 'improvement',
                    'title': 'Improve Conversion',
                    'message': f'{len(low_performers)} product(s) have views but low sales. Review pricing.',
                    'priority': 'medium',
                    'action': 'review_pricing'
                })
        
        # If no specific recommendations, add generic ones
        if not recommendations:
            recommendations.append({
                'type': 'tip',
                'title': 'Keep Growing',
                'message': 'Add more products and engage with customers for better visibility.',
                'priority': 'low',
                'action': 'general'
            })
        
        return recommendations
    
    def _calculate_health_score(
        self,
        products: List[Dict],
        orders: List[Dict],
        analytics: List[Dict]
    ) -> Dict[str, Any]:
        """Calculate overall store health score."""
        score = 0
        max_score = 100
        
        factors = {}
        
        # Product diversity (20 points)
        num_products = len(products)
        product_score = min(20, num_products * 2)
        factors['product_diversity'] = {'score': product_score, 'max': 20}
        score += product_score
        
        # Active products (15 points)
        if products:
            active_ratio = sum(1 for p in products if p.get('is_active', True)) / len(products)
            active_score = int(active_ratio * 15)
        else:
            active_score = 0
        factors['active_products'] = {'score': active_score, 'max': 15}
        score += active_score
        
        # Sales performance (25 points)
        total_sales = sum(p.get('sales_count', 0) for p in products)
        sales_score = min(25, total_sales // 2)
        factors['sales_performance'] = {'score': sales_score, 'max': 25}
        score += sales_score
        
        # Customer ratings (20 points)
        if products:
            avg_rating = np.mean([p.get('rating', 0) for p in products if p.get('rating', 0) > 0])
            rating_score = int((avg_rating / 5) * 20) if avg_rating > 0 else 0
        else:
            rating_score = 0
        factors['customer_ratings'] = {'score': rating_score, 'max': 20}
        score += rating_score
        
        # Engagement (20 points)
        if analytics:
            total_views = sum(a.get('views', 0) for a in analytics)
            engagement_score = min(20, total_views // 100)
        else:
            engagement_score = 0
        factors['engagement'] = {'score': engagement_score, 'max': 20}
        score += engagement_score
        
        # Determine status
        if score >= 80:
            status = 'excellent'
        elif score >= 60:
            status = 'good'
        elif score >= 40:
            status = 'average'
        else:
            status = 'needs_improvement'
        
        return {
            'score': score,
            'max_score': max_score,
            'status': status,
            'factors': factors
        }
    
    def get_competitor_comparison(
        self,
        seller_products: List[Dict],
        category_products: List[Dict]
    ) -> Dict[str, Any]:
        """Compare seller performance to category average."""
        if not seller_products or not category_products:
            return {'available': False}
        
        seller_df = pd.DataFrame(seller_products)
        category_df = pd.DataFrame(category_products)
        
        # Calculate averages
        seller_avg_price = seller_df['price'].mean()
        category_avg_price = category_df['price'].mean()
        
        seller_avg_rating = seller_df['rating'].mean()
        category_avg_rating = category_df['rating'].mean()
        
        seller_avg_sales = seller_df['sales_count'].mean()
        category_avg_sales = category_df['sales_count'].mean()
        
        return {
            'available': True,
            'price': {
                'seller': round(seller_avg_price, 2),
                'category': round(category_avg_price, 2),
                'position': 'above' if seller_avg_price > category_avg_price else 'below'
            },
            'rating': {
                'seller': round(seller_avg_rating, 2),
                'category': round(category_avg_rating, 2),
                'position': 'above' if seller_avg_rating > category_avg_rating else 'below'
            },
            'sales': {
                'seller': round(seller_avg_sales, 2),
                'category': round(category_avg_sales, 2),
                'position': 'above' if seller_avg_sales > category_avg_sales else 'below'
            }
        }
