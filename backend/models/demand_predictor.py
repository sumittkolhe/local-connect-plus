"""
Demand Prediction ML Model
Forecasts product demand using historical sales data.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

logger = logging.getLogger('LocalConnect')


class DemandPredictor:
    """
    ML model for predicting product demand.
    
    Uses historical sales data to forecast future demand,
    helping sellers optimize inventory and pricing.
    """
    
    def __init__(self):
        """Initialize demand predictor."""
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_columns = [
            'day_of_week', 'day_of_month', 'month', 'is_weekend',
            'views_lag1', 'views_lag7', 'purchases_lag1', 'purchases_lag7',
            'price', 'discount_percent', 'rating', 'is_featured'
        ]
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for demand prediction.
        
        Args:
            df: DataFrame with product analytics data.
            
        Returns:
            DataFrame with engineered features.
        """
        df = df.copy()
        
        # Date features
        df['date'] = pd.to_datetime(df['date'])
        df['day_of_week'] = df['date'].dt.dayofweek
        df['day_of_month'] = df['date'].dt.day
        df['month'] = df['date'].dt.month
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        # Lag features (previous values)
        df = df.sort_values(['product_id', 'date'])
        
        for col in ['views', 'purchases']:
            df[f'{col}_lag1'] = df.groupby('product_id')[col].shift(1)
            df[f'{col}_lag7'] = df.groupby('product_id')[col].shift(7)
        
        # Rolling averages
        df['views_ma7'] = df.groupby('product_id')['views'].transform(
            lambda x: x.rolling(7, min_periods=1).mean()
        )
        df['purchases_ma7'] = df.groupby('product_id')['purchases'].transform(
            lambda x: x.rolling(7, min_periods=1).mean()
        )
        
        # Fill NaN values
        df = df.fillna(0)
        
        return df
    
    def train(self, analytics_data: List[Dict], product_data: List[Dict]) -> Dict[str, float]:
        """
        Train the demand prediction model.
        
        Args:
            analytics_data: List of product analytics records.
            product_data: List of product records.
            
        Returns:
            Training metrics.
        """
        # Convert to DataFrames
        analytics_df = pd.DataFrame(analytics_data)
        products_df = pd.DataFrame(product_data)
        
        if len(analytics_df) < 10:
            logger.warning("Insufficient data for training")
            return {'error': 'Insufficient data'}
        
        # Merge product info
        df = analytics_df.merge(
            products_df[['id', 'price', 'discount_percent', 'rating', 'is_featured']],
            left_on='product_id', right_on='id', how='left'
        )
        
        # Prepare features
        df = self.prepare_features(df)
        
        # Select features and target
        available_features = [f for f in self.feature_columns if f in df.columns]
        X = df[available_features].values
        y = df['purchases'].values
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            random_state=42
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        
        self.is_trained = True
        
        metrics = {
            'train_r2': float(train_score),
            'test_r2': float(test_score),
            'samples': len(df)
        }
        
        logger.info(f"Demand model trained. Test R²: {test_score:.4f}")
        
        return metrics
    
    def predict(
        self,
        product_id: int,
        days_ahead: int = 7,
        current_data: Dict = None
    ) -> List[Dict[str, Any]]:
        """
        Predict demand for upcoming days.
        
        Args:
            product_id: Product ID to predict for.
            days_ahead: Number of days to forecast.
            current_data: Current product data.
            
        Returns:
            List of predictions per day.
        """
        if not self.is_trained or self.model is None:
            return self._generate_heuristic_prediction(product_id, days_ahead, current_data)
        
        predictions = []
        base_date = datetime.now()
        
        for i in range(days_ahead):
            pred_date = base_date + timedelta(days=i)
            
            # Prepare features for this day
            features = self._prepare_prediction_features(pred_date, current_data)
            
            # Predict
            X = np.array([features])
            X_scaled = self.scaler.transform(X)
            predicted_demand = max(0, self.model.predict(X_scaled)[0])
            
            predictions.append({
                'date': pred_date.strftime('%Y-%m-%d'),
                'day_name': pred_date.strftime('%A'),
                'predicted_demand': round(predicted_demand, 2),
                'confidence': self._calculate_confidence(predicted_demand)
            })
        
        return predictions
    
    def _prepare_prediction_features(
        self,
        date: datetime,
        current_data: Dict
    ) -> List[float]:
        """Prepare features for a single prediction."""
        current_data = current_data or {}
        
        return [
            date.weekday(),                                    # day_of_week
            date.day,                                          # day_of_month
            date.month,                                        # month
            1 if date.weekday() >= 5 else 0,                   # is_weekend
            current_data.get('views', 50),                     # views_lag1
            current_data.get('views', 50),                     # views_lag7
            current_data.get('purchases', 5),                  # purchases_lag1
            current_data.get('purchases', 5),                  # purchases_lag7
            current_data.get('price', 1000),                   # price
            current_data.get('discount_percent', 0),           # discount_percent
            current_data.get('rating', 4.0),                   # rating
            current_data.get('is_featured', 0)                 # is_featured
        ]
    
    def _generate_heuristic_prediction(
        self,
        product_id: int,
        days_ahead: int,
        current_data: Dict
    ) -> List[Dict]:
        """Generate predictions using heuristics when model not trained."""
        predictions = []
        base_date = datetime.now()
        
        current_data = current_data or {}
        base_demand = current_data.get('sales_count', 10) / 30  # Daily average
        
        for i in range(days_ahead):
            pred_date = base_date + timedelta(days=i)
            
            # Weekend boost
            multiplier = 1.3 if pred_date.weekday() >= 5 else 1.0
            
            # Add some variation
            variation = np.random.uniform(0.8, 1.2)
            predicted = base_demand * multiplier * variation
            
            predictions.append({
                'date': pred_date.strftime('%Y-%m-%d'),
                'day_name': pred_date.strftime('%A'),
                'predicted_demand': round(max(0, predicted), 2),
                'confidence': 'low'
            })
        
        return predictions
    
    def _calculate_confidence(self, prediction: float) -> str:
        """Calculate prediction confidence level."""
        if prediction < 1:
            return 'low'
        elif prediction < 5:
            return 'medium'
        else:
            return 'high'
    
    def get_demand_score(self, product_id: int, analytics: List[Dict]) -> Dict[str, Any]:
        """
        Calculate overall demand score for a product.
        
        Args:
            product_id: Product ID.
            analytics: Recent analytics data.
            
        Returns:
            Demand score and trend analysis.
        """
        if not analytics:
            return {
                'score': 50,
                'trend': 'stable',
                'recommendation': 'Insufficient data for analysis'
            }
        
        df = pd.DataFrame(analytics)
        
        # Calculate metrics
        total_views = df['views'].sum()
        total_purchases = df['purchases'].sum()
        conversion_rate = total_purchases / total_views if total_views > 0 else 0
        
        # Calculate trend (last 7 days vs previous 7 days)
        recent = df.tail(7)['purchases'].sum()
        previous = df.tail(14).head(7)['purchases'].sum()
        
        if previous > 0:
            trend_pct = ((recent - previous) / previous) * 100
        else:
            trend_pct = 0
        
        # Determine trend direction
        if trend_pct > 10:
            trend = 'increasing'
        elif trend_pct < -10:
            trend = 'decreasing'
        else:
            trend = 'stable'
        
        # Calculate demand score (0-100)
        score = min(100, max(0, int(
            (conversion_rate * 100) * 0.4 +
            (min(total_purchases, 100) / 100) * 30 +
            ((trend_pct + 50) / 100) * 30
        )))
        
        # Generate recommendation
        if score >= 70:
            recommendation = 'High demand! Consider increasing stock and maintaining price.'
        elif score >= 40:
            recommendation = 'Moderate demand. Consider promotional pricing to boost sales.'
        else:
            recommendation = 'Low demand. Review product listing and consider discounts.'
        
        return {
            'score': score,
            'trend': trend,
            'trend_percent': round(trend_pct, 1),
            'conversion_rate': round(conversion_rate * 100, 2),
            'total_views': int(total_views),
            'total_purchases': int(total_purchases),
            'recommendation': recommendation
        }
