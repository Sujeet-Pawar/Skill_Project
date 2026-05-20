import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import os

class ContentRecommender:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = None
        self.item_ids = None
        self.item_idx_map = None

    def train(self, items_df):
        """
        items_df should have 'itemid' and a 'features' string column.
        """
        print("Training ContentRecommender...")
        # Group properties by itemid to create a feature string
        # For simplicity, we'll just use the property values
        
        # Prepare the feature strings
        self.item_ids = items_df['itemid'].unique()
        self.item_idx_map = {item_id: i for i, item_id in enumerate(self.item_ids)}
        
        # In a real scenario, we'd merge properties. 
        # Here we'll just use what we have in the DB or a simplified version.
        # Let's assume features is already prepared.
        self.tfidf_matrix = self.vectorizer.fit_transform(items_df['features'])
        print(f"Trained on {len(self.item_ids)} items.")

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({
            'vectorizer': self.vectorizer,
            'tfidf_matrix': self.tfidf_matrix,
            'item_ids': self.item_ids,
            'item_idx_map': self.item_idx_map
        }, path)

    def load(self, path):
        if not os.path.exists(path):
            return False
        data = joblib.load(path)
        self.vectorizer = data['vectorizer']
        self.tfidf_matrix = data['tfidf_matrix']
        self.item_ids = data['item_ids']
        self.item_idx_map = data['item_idx_map']
        return True

    def get_similar_items(self, item_id, n=10):
        if self.item_idx_map is None or item_id not in self.item_idx_map:
            return []
        
        idx = self.item_idx_map[item_id]
        cosine_sim = cosine_similarity(self.tfidf_matrix[idx], self.tfidf_matrix).flatten()
        
        # Get top n similar items (excluding itself)
        related_indices = cosine_sim.argsort()[-(n+1):-1][::-1]
        
        results = []
        for i in related_indices:
            # Only include if there is some similarity
            if cosine_sim[i] > 0.05:
                results.append({
                    'item_id': int(self.item_ids[i]),
                    'score': float(cosine_sim[i])
                })
        return results

    def recommend_for_text(self, text, n=10):
        """Recommend items based on a raw search string"""
        if self.tfidf_matrix is None:
            return []
            
        # Basic stemming for search query
        stemmed_text = text.rstrip('s') if len(text) > 3 and text.endswith('s') else text
        
        search_vec = self.vectorizer.transform([stemmed_text])
        cosine_sim = cosine_similarity(search_vec, self.tfidf_matrix).flatten()
        
        related_indices = cosine_sim.argsort()[-n:][::-1]
        results = []
        for i in related_indices:
            # Lower threshold to ensure we always show SOMETHING relevant
            if cosine_sim[i] > 0.01:
                results.append({
                    'item_id': int(self.item_ids[i]),
                    'score': float(cosine_sim[i])
                })
        return results

class CollaborativeRecommender:
    def __init__(self):
        self.user_item_matrix = None
        self.user_ids = None
        self.item_ids = None

    def train(self, interactions_df):
        print("Training CollaborativeRecommender...")
        # Simple co-occurrence based recommendation or matrix factorization
        # For a "simple" showcase, let's use a user-item matrix
        self.user_ids = interactions_df['visitorid'].unique()
        self.item_ids = interactions_df['itemid'].unique()
        
        # This might be too large for memory if not careful
        # Let's use a simpler approach: Item-Item similarity based on user overlap
        pass

    def get_recommendations(self, user_id, n=10):
        # Placeholder
        return []
