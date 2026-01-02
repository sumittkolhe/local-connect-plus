"""
Dynamic Pricing Optimizer
ML-based pricing recommendations for sellers.
"""

import logging
from typing import Dict, List, Any, Optional
import numpy as np
import pandas as pd

logger = logging.getLogger('LocalConnect')


class PricingOptimizer:
    """
    Dynamic pricing optimization using demand elasticity
    and competitive analysis.
    """
    
    def __init__(self):
        """Initialize pricing optimizer."""
        self.price_elasticity = {}
        self.category_benchmarks = {}
    
    def analyze_pricing(
        self,
        product: Dict,
        analytics: List[Dict],
        category_products: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        Analyze and recommend optimal pricing.
        
        Args:
            product: Product details.
            analytics: Historical analytics data.
            category_products: Products in same category for comparison.
            
        Returns:
            Pricing analysis and recommendations.
        """
        current_price = product.get('price', 0)
        original_price = product.get('original_price', current_price)
        
        # Analyze demand at current price
        demand_analysis = self._analyze_demand(analytics)
        
        # Competitive analysis
        competitive_analysis = self._competitive_analysis(
            current_price, category_products or []
        )
        
        # Calculate optimal price
        optimal_price = self._calculate_optimal_price(
            current_price, demand_analysis, competitive_analysis
        )
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            current_price, optimal_price, demand_analysis, competitive_analysis
        )
        
        return {
            'current_price': current_price,
            'original_price': original_price,
            'current_discount': product.get('discount_percent', 0),
            'optimal_price': optimal_price,
            'suggested_discount': self._calculate_discount(original_price, optimal_price),
            'demand_analysis': demand_analysis,
            'competitive_analysis': competitive_analysis,
            'price_range': self._get_price_range(current_price, demand_analysis),
            'recommendations': recommendations,
            'confidence': self._calculate_confidence(analytics)
        }
    
    def _analyze_demand(self, analytics: List[Dict]) -> Dict[str, Any]:
        """Analyze demand patterns from analytics data."""
        if not analytics:
            return {
                'trend': 'stable',
                'elasticity': 'moderate',
                'conversion_rate': 0,
                'velocity': 'low'
            }
        
        df = pd.DataFrame(analytics)
        
        total_views = df['views'].sum()
        total_purchases = df['purchases'].sum()
        conversion_rate = total_purchases / total_views if total_views > 0 else 0
        
        # Calculate trend
        if len(df) >= 14:
            recent = df.tail(7)['purchases'].mean()
            previous = df.head(7)['purchases'].mean()
            
            if recent > previous * 1.1:
                trend = 'increasing'
            elif recent < previous * 0.9:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        # Estimate elasticity
        if conversion_rate > 0.1:
            elasticity = 'inelastic'  # High demand, price insensitive
        elif conversion_rate > 0.05:
            elasticity = 'moderate'
        else:
            elasticity = 'elastic'  # Low demand, price sensitive
        
        # Velocity
        avg_daily_sales = total_purchases / len(df) if len(df) > 0 else 0
        if avg_daily_sales >= 5:
            velocity = 'high'
        elif avg_daily_sales >= 1:
            velocity = 'medium'
        else:
            velocity = 'low'
        
        return {
            'trend': trend,
            'elasticity': elasticity,
            'conversion_rate': round(conversion_rate * 100, 2),
            'velocity': velocity,
            'avg_daily_sales': round(avg_daily_sales, 2),
            'total_sales': int(total_purchases)
        }
    
    def _competitive_analysis(
        self,
        current_price: float,
        category_products: List[Dict]
    ) -> Dict[str, Any]:
        """Analyze competitive positioning."""
        if not category_products:
            return {
                'position': 'unknown',
                'avg_category_price': current_price,
                'percentile': 50
            }
        
        prices = [p.get('price', 0) for p in category_products if p.get('price', 0) > 0]
        
        if not prices:
            return {
                'position': 'unknown',
                'avg_category_price': current_price,
                'percentile': 50
            }
        
        avg_price = np.mean(prices)
        median_price = np.median(prices)
        min_price = np.min(prices)
        max_price = np.max(prices)
        
        # Calculate percentile
        percentile = np.percentile(
            prices,
            (current_price - min_price) / (max_price - min_price) * 100
            if max_price > min_price else 50
        )
        
        # Determine position
        if current_price < avg_price * 0.8:
            position = 'budget'
        elif current_price > avg_price * 1.2:
            position = 'premium'
        else:
            position = 'competitive'
        
        return {
            'position': position,
            'avg_category_price': round(avg_price, 2),
            'median_price': round(median_price, 2),
            'min_price': min_price,
            'max_price': max_price,
            'percentile': round(percentile, 1),
            'competitors_count': len(prices)
        }
    
    def _calculate_optimal_price(
        self,
        current_price: float,
        demand: Dict,
        competitive: Dict
    ) -> float:
        """Calculate optimal price based on demand and competition."""
        # Start with current price
        optimal = current_price
        
        # Adjust based on demand elasticity
        elasticity = demand.get('elasticity', 'moderate')
        trend = demand.get('trend', 'stable')
        
        if elasticity == 'inelastic' and trend == 'increasing':
            # High demand, can increase price
            optimal *= 1.05
        elif elasticity == 'elastic' and trend == 'decreasing':
            # Low demand, consider reducing
            optimal *= 0.92
        
        # Adjust based on competitive position
        avg_category = competitive.get('avg_category_price', current_price)
        position = competitive.get('position', 'competitive')
        
        if position == 'premium' and demand.get('velocity') == 'low':
            # Premium pricing but slow sales - move toward average
            optimal = (optimal + avg_category) / 2
        elif position == 'budget' and demand.get('velocity') == 'high':
            # Budget pricing with high velocity - room to increase
            optimal = min(optimal * 1.08, avg_category)
        
        # Ensure minimum margin (assuming 30% minimum)
        min_price = current_price * 0.7
        optimal = max(optimal, min_price)
        
        # Round to nice number
        optimal = round(optimal / 50) * 50 if optimal > 500 else round(optimal / 10) * 10
        
        return optimal
    
    def _calculate_discount(self, original: float, optimal: float) -> int:
        """Calculate discount percentage."""
        if original <= 0:
            return 0
        discount = ((original - optimal) / original) * 100
        return max(0, min(70, int(discount)))
    
    def _get_price_range(
        self,
        current_price: float,
        demand: Dict
    ) -> Dict[str, float]:
        """Get recommended price range."""
        elasticity = demand.get('elasticity', 'moderate')
        
        if elasticity == 'inelastic':
            # Tight range for inelastic demand
            return {
                'min': round(current_price * 0.95),
                'max': round(current_price * 1.15)
            }
        elif elasticity == 'elastic':
            # Wider range for elastic demand
            return {
                'min': round(current_price * 0.80),
                'max': round(current_price * 1.05)
            }
        else:
            return {
                'min': round(current_price * 0.90),
                'max': round(current_price * 1.10)
            }
    
    def _generate_recommendations(
        self,
        current: float,
        optimal: float,
        demand: Dict,
        competitive: Dict
    ) -> List[str]:
        """Generate pricing recommendations."""
        recommendations = []
        
        price_diff = ((optimal - current) / current) * 100 if current > 0 else 0
        
        if abs(price_diff) > 5:
            if price_diff > 0:
                recommendations.append(
                    f"Consider increasing price by {abs(price_diff):.0f}% to ₹{optimal:.0f}"
                )
            else:
                recommendations.append(
                    f"Consider reducing price by {abs(price_diff):.0f}% to ₹{optimal:.0f}"
                )
        else:
            recommendations.append("Current pricing is optimal. No changes recommended.")
        
        # Demand-based recommendations
        if demand.get('trend') == 'increasing':
            recommendations.append("Demand is rising. Good time to maintain or increase prices.")
        elif demand.get('trend') == 'decreasing':
            recommendations.append("Demand is declining. Consider promotional pricing.")
        
        if demand.get('velocity') == 'low':
            recommendations.append("Low sales velocity. Consider time-limited discounts.")
        
        # Competitive recommendations
        position = competitive.get('position')
        if position == 'premium':
            recommendations.append("You're in the premium segment. Emphasize quality and uniqueness.")
        elif position == 'budget':
            recommendations.append("You're competitively priced. Consider bundle deals to increase order value.")
        
        return recommendations
    
    def _calculate_confidence(self, analytics: List[Dict]) -> str:
        """Calculate confidence level of recommendations."""
        if not analytics:
            return 'low'
        elif len(analytics) < 14:
            return 'medium'
        else:
            return 'high'
    
    def get_bulk_pricing_analysis(
        self,
        products: List[Dict],
        analytics_map: Dict[int, List[Dict]]
    ) -> List[Dict]:
        """
        Analyze pricing for multiple products.
        
        Args:
            products: List of products.
            analytics_map: Map of product_id to analytics.
            
        Returns:
            Pricing analysis for each product.
        """
        results = []
        
        for product in products:
            product_id = product.get('id')
            analytics = analytics_map.get(product_id, [])
            
            analysis = self.analyze_pricing(product, analytics)
            
            results.append({
                'product_id': product_id,
                'product_name': product.get('name', ''),
                'current_price': product.get('price', 0),
                'optimal_price': analysis['optimal_price'],
                'action': 'increase' if analysis['optimal_price'] > product.get('price', 0) 
                         else ('decrease' if analysis['optimal_price'] < product.get('price', 0) else 'maintain'),
                'confidence': analysis['confidence']
            })
        
        return results
