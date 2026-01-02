"""
Product Recommendation Engine
Provides personalized product recommendations using collaborative and content-based filtering.
"""

import logging
from typing import Dict, List, Any, Optional
import numpy as np
import pandas as pd
from collections import defaultdict

logger = logging.getLogger('LocalConnect')


class ProductRecommender:
    """
    Hybrid recommendation engine combining:
    - Collaborative filtering (user behavior patterns)
    - Content-based filtering (product similarity)
    - Popularity-based recommendations (fallback)
    """
    
    def __init__(self):
        """Initialize recommender."""
        self.user_item_matrix = None
        self.item_similarity = None
        self.product_features = None
        self.is_trained = False
    
    def train(
        self,
        user_behavior: List[Dict],
        products: List[Dict]
    ) -> Dict[str, Any]:
        """
        Train the recommendation model.
        
        Args:
            user_behavior: User interaction data.
            products: Product catalog.
            
        Returns:
            Training metrics.
        """
        behavior_df = pd.DataFrame(user_behavior) if user_behavior else pd.DataFrame()
        products_df = pd.DataFrame(products)
        
        self.products_df = products_df
        
        if len(behavior_df) < 5:
            logger.warning("Insufficient behavior data, using content-based only")
            self._build_content_features(products_df)
            self.is_trained = True
            return {'method': 'content_based', 'products': len(products_df)}
        
        # Build user-item matrix
        self._build_user_item_matrix(behavior_df)
        
        # Build content features
        self._build_content_features(products_df)
        
        # Calculate item similarity
        self._calculate_item_similarity()
        
        self.is_trained = True
        
        return {
            'method': 'hybrid',
            'users': len(behavior_df['user_id'].unique()),
            'products': len(products_df),
            'interactions': len(behavior_df)
        }
    
    def _build_user_item_matrix(self, behavior_df: pd.DataFrame):
        """Build user-item interaction matrix."""
        # Weight different actions
        action_weights = {
            'view': 1,
            'cart': 3,
            'wishlist': 2,
            'purchase': 5,
            'review': 4
        }
        
        behavior_df = behavior_df.copy()
        behavior_df['weight'] = behavior_df['action_type'].map(action_weights).fillna(1)
        
        # Aggregate weights per user-product pair
        interactions = behavior_df.groupby(['user_id', 'product_id'])['weight'].sum().reset_index()
        
        # Create pivot matrix
        self.user_item_matrix = interactions.pivot(
            index='user_id',
            columns='product_id',
            values='weight'
        ).fillna(0)
    
    def _build_content_features(self, products_df: pd.DataFrame):
        """Build content-based feature matrix."""
        features = []
        
        for _, product in products_df.iterrows():
            feature_dict = {
                'id': product['id'],
                'category_id': product.get('category_id', 0),
                'price_normalized': self._normalize_price(product.get('price', 0)),
                'rating': product.get('rating', 0),
                'is_handmade': product.get('is_handmade', 1),
                'is_featured': product.get('is_featured', 0)
            }
            
            # Parse tags if available
            tags = product.get('tags', '[]')
            if isinstance(tags, str):
                try:
                    import json
                    tags = json.loads(tags.replace("'", '"'))
                except:
                    tags = []
            
            # Add tag features
            for tag in tags[:5]:  # Limit to 5 tags
                feature_dict[f'tag_{tag}'] = 1
            
            features.append(feature_dict)
        
        self.product_features = pd.DataFrame(features).set_index('id').fillna(0)
    
    def _normalize_price(self, price: float) -> float:
        """Normalize price to 0-1 range."""
        max_price = 50000  # Assumed max price
        return min(price / max_price, 1.0)
    
    def _calculate_item_similarity(self):
        """Calculate item-item similarity using cosine similarity."""
        if self.product_features is None or len(self.product_features) == 0:
            return
        
        # Use product features for similarity
        features = self.product_features.values
        
        # Cosine similarity
        norms = np.linalg.norm(features, axis=1, keepdims=True)
        norms[norms == 0] = 1  # Avoid division by zero
        normalized = features / norms
        
        self.item_similarity = np.dot(normalized, normalized.T)
        self.item_ids = self.product_features.index.tolist()
    
    def recommend_for_user(
        self,
        user_id: int,
        limit: int = 6,
        exclude_purchased: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Get personalized recommendations for a user.
        
        Args:
            user_id: User ID.
            limit: Number of recommendations.
            exclude_purchased: Whether to exclude already purchased items.
            
        Returns:
            List of recommended products with scores.
        """
        if not self.is_trained:
            return self._get_popular_products(limit)
        
        recommendations = []
        
        # Collaborative filtering scores
        collab_scores = self._get_collaborative_scores(user_id)
        
        # Combine with popularity
        for product_id, collab_score in collab_scores.items():
            product = self._get_product_info(product_id)
            if product:
                # Blend collaborative and popularity scores
                popularity_score = self._get_popularity_score(product)
                final_score = collab_score * 0.6 + popularity_score * 0.4
                
                recommendations.append({
                    'product_id': product_id,
                    'name': product.get('name', ''),
                    'price': product.get('price', 0),
                    'image': self._get_primary_image(product),
                    'rating': product.get('rating', 0),
                    'score': round(final_score, 3),
                    'reason': 'Based on your browsing history'
                })
        
        # Sort by score and limit
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        if len(recommendations) < limit:
            # Fill with popular products
            popular = self._get_popular_products(limit - len(recommendations))
            recommendations.extend(popular)
        
        return recommendations[:limit]
    
    def recommend_similar(
        self,
        product_id: int,
        limit: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Get similar product recommendations.
        
        Args:
            product_id: Reference product ID.
            limit: Number of recommendations.
            
        Returns:
            List of similar products.
        """
        if self.item_similarity is None or product_id not in self.item_ids:
            return self._get_popular_products(limit)
        
        # Get similarity scores for this product
        idx = self.item_ids.index(product_id)
        similarity_scores = self.item_similarity[idx]
        
        # Get top similar items (excluding self)
        similar_indices = np.argsort(similarity_scores)[::-1][1:limit+1]
        
        recommendations = []
        for sim_idx in similar_indices:
            sim_product_id = self.item_ids[sim_idx]
            product = self._get_product_info(sim_product_id)
            
            if product and sim_product_id != product_id:
                recommendations.append({
                    'product_id': sim_product_id,
                    'name': product.get('name', ''),
                    'price': product.get('price', 0),
                    'image': self._get_primary_image(product),
                    'rating': product.get('rating', 0),
                    'similarity': round(similarity_scores[sim_idx], 3),
                    'reason': 'Similar to this product'
                })
        
        return recommendations[:limit]
    
    def _get_collaborative_scores(self, user_id: int) -> Dict[int, float]:
        """Get collaborative filtering scores for a user."""
        scores = {}
        
        if self.user_item_matrix is None or user_id not in self.user_item_matrix.index:
            # New user - return empty (fall back to popularity)
            return scores
        
        user_ratings = self.user_item_matrix.loc[user_id]
        
        # Simple collaborative: recommend items similar users liked
        # that this user hasn't interacted with
        for product_id in self.user_item_matrix.columns:
            if user_ratings[product_id] == 0:  # Not yet interacted
                scores[product_id] = float(self.user_item_matrix[product_id].mean())
        
        return scores
    
    def _get_popularity_score(self, product: Dict) -> float:
        """Calculate popularity score for a product."""
        views = product.get('views_count', 0)
        sales = product.get('sales_count', 0)
        rating = product.get('rating', 0)
        rating_count = product.get('rating_count', 0)
        
        # Normalize and combine
        score = (
            min(views / 1000, 1) * 0.2 +
            min(sales / 100, 1) * 0.3 +
            (rating / 5) * 0.3 +
            min(rating_count / 50, 1) * 0.2
        )
        
        return score
    
    def _get_popular_products(self, limit: int) -> List[Dict[str, Any]]:
        """Get most popular products as fallback."""
        if self.products_df is None or len(self.products_df) == 0:
            return []
        
        df = self.products_df.copy()
        df['popularity'] = df.apply(
            lambda x: self._get_popularity_score(x.to_dict()), axis=1
        )
        
        top_products = df.nlargest(limit, 'popularity')
        
        recommendations = []
        for _, product in top_products.iterrows():
            recommendations.append({
                'product_id': product['id'],
                'name': product.get('name', ''),
                'price': product.get('price', 0),
                'image': self._get_primary_image(product.to_dict()),
                'rating': product.get('rating', 0),
                'score': round(product['popularity'], 3),
                'reason': 'Popular in your area'
            })
        
        return recommendations
    
    def _get_product_info(self, product_id: int) -> Optional[Dict]:
        """Get product information by ID."""
        if self.products_df is None:
            return None
        
        product = self.products_df[self.products_df['id'] == product_id]
        if len(product) == 0:
            return None
        
        return product.iloc[0].to_dict()
    
    def _get_primary_image(self, product: Dict) -> str:
        """Get primary image URL from product."""
        images = product.get('images', '[]')
        if isinstance(images, str):
            try:
                import json
                images = json.loads(images.replace("'", '"'))
            except:
                images = []
        
        return images[0] if images else 'placeholder.jpg'
    
    def get_category_recommendations(
        self,
        category_id: int,
        limit: int = 8
    ) -> List[Dict[str, Any]]:
        """Get top products in a category."""
        if self.products_df is None:
            return []
        
        category_products = self.products_df[
            self.products_df['category_id'] == category_id
        ]
        
        if len(category_products) == 0:
            return []
        
        category_products = category_products.copy()
        category_products['score'] = category_products.apply(
            lambda x: self._get_popularity_score(x.to_dict()), axis=1
        )
        
        top = category_products.nlargest(limit, 'score')
        
        return [{
            'product_id': row['id'],
            'name': row.get('name', ''),
            'price': row.get('price', 0),
            'image': self._get_primary_image(row.to_dict()),
            'rating': row.get('rating', 0),
            'score': round(row['score'], 3),
            'reason': 'Top in category'
        } for _, row in top.iterrows()]
