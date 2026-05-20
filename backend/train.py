import pandas as pd
import numpy as np
from app.ml.recommender import ContentRecommender
from app.core.config import settings
from app.core.database import get_db
import os

def train():
    db = get_db()
    print("Loading data from MongoDB for training...")
    
    # Fetch products from MongoDB
    products_cursor = db.products.find()
    products_list = list(products_cursor)
    
    if not products_list:
        print("Error: No products found in MongoDB. Run load_data.py first.")
        return

    print(f"Processing {len(products_list)} products...")
    
    # Create feature strings using Name + Category + Brand + Description
    processed_data = []
    for p in products_list:
        features = f"{p.get('name', '')} {p.get('category', '')} {p.get('brand', '')} {p.get('description', '')}"
        processed_data.append({
            'itemid': p['_id'],
            'features': features
        })
    
    train_df = pd.DataFrame(processed_data)

    recommender = ContentRecommender()
    recommender.train(train_df)
    
    model_path = os.path.join(settings.MODEL_PATH, "content_recommender.joblib")
    recommender.save(model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train()
