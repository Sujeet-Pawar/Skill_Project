from fastapi import APIRouter, Depends, Query
from typing import List, Optional
import os
from datetime import datetime

from app.core.database import get_db
from app.schemas.schemas import RecommendationItem, RecommendationResponse
from app.ml.recommender import ContentRecommender
from app.core.config import settings

router = APIRouter()

# Global recommender instance
recommender = ContentRecommender()
model_path = os.path.join(settings.MODEL_PATH, "content_recommender.joblib")
if os.path.exists(model_path):
    recommender.load(model_path)
    print("Loaded ContentRecommender model")
else:
    print("ContentRecommender model not found. Run train.py first.")


@router.get("/recommendations/{visitor_id}", response_model=RecommendationResponse)
def get_recommendations(
    visitor_id: str,
    limit: int = Query(default=10, le=50),
    db = Depends(get_db)
):
    # Get user's last interaction
    last_interaction = db.interactions.find_one(
        {"visitorid": visitor_id},
        sort=[("timestamp", -1)]
    )

    if not last_interaction or not os.path.exists(model_path):
        # Fallback to popular or random products
        cursor = db.products.find().limit(limit)
        return RecommendationResponse(
            user_id=visitor_id,
            recommendations=[
                RecommendationItem(product_id=p["_id"], score=1.0, reason="Popular product")
                for p in cursor
            ]
        )

    # Use ML model to find items similar to the last interacted item
    similar = recommender.get_similar_items(last_interaction["itemid"], n=limit)
    
    if not similar:
        # Fallback if item not in model
        product = db.products.find_one({"_id": last_interaction["itemid"]})
        category = product.get("category") if product else None
        
        cursor = db.products.find({"category": category}).limit(limit)
        return RecommendationResponse(
            user_id=visitor_id,
            recommendations=[
                RecommendationItem(product_id=p["_id"], score=0.5, reason=f"Similar category: {p.get('category')}")
                for p in cursor
            ]
        )

    return RecommendationResponse(
        user_id=visitor_id,
        recommendations=[
            RecommendationItem(
                product_id=s['item_id'],
                score=s['score'],
                reason="Based on your recent interest"
            )
            for s in similar
        ]
    )


@router.get("/recommendations/search")
def get_search_recommendations(
    query: str,
    limit: int = Query(default=12, le=50),
    db = Depends(get_db)
):
    if not os.path.exists(model_path):
        return {"recommendations": []}
        
    # Use the ML model to find items related to the search query text
    similar = recommender.recommend_for_text(query, n=limit)
    
    results = []
    for s in similar:
        p = db.products.find_one({"_id": s['item_id']})
        if p:
            results.append({
                "id": s['item_id'],
                "name": p.get("name"),
                "category": p.get("category"),
                "brand": p.get("brand"),
                "price": p.get("price"),
                "rating": p.get("rating"),
                "reviews_count": p.get("reviews_count"),
                "similarity_score": s['score']
            })
            
    return {"query": query, "recommendations": results}


@router.post("/log-search")
def log_search(data: dict, db = Depends(get_db)):
    """Log a search term to build the user interest profile"""
    session_id = data.get("session_id")
    query = data.get("query")
    if session_id and query:
        db.search_history.insert_one({
            "session_id": session_id,
            "query": query,
            "timestamp": datetime.now()
        })
    return {"status": "logged"}


@router.get("/recommendations/session/{session_id}")
def get_session_recommendations(
    session_id: str,
    limit: int = Query(default=12, le=50),
    db = Depends(get_db)
):
    """Generate a personalized feed based on recent search history"""
    # 1. Get last 5 searches for this session
    history = list(db.search_history.find(
        {"session_id": session_id},
        sort=[("timestamp", -1)]
    ).limit(5))
    
    if not history or not os.path.exists(model_path):
        return {"recommendations": []}
        
    # 2. Combine search terms into a 'Profile Vector'
    profile_text = " ".join([h["query"] for h in history])
    
    # 3. Get recommendations for the entire profile
    similar = recommender.recommend_for_text(profile_text, n=limit)
    
    results = []
    for s in similar:
        p = db.products.find_one({"_id": s['item_id']})
        if p:
            results.append({
                "id": s['item_id'],
                "name": p.get("name"),
                "category": p.get("category"),
                "brand": p.get("brand"),
                "price": p.get("price"),
                "rating": p.get("rating"),
                "reviews_count": p.get("reviews_count"),
                "similarity_score": s['score'],
                "reason": "Based on your recent searches"
            })
            
    return {"session_id": session_id, "recommendations": results}


@router.get("/similar-products/{product_id}")
def get_similar_products(
    product_id: int,
    limit: int = Query(default=12, le=50),
    db = Depends(get_db)
):
    if os.path.exists(model_path):
        similar = recommender.get_similar_items(product_id, n=limit)
        if similar:
            results = []
            for s in similar:
                p = db.products.find_one({"_id": s['item_id']})
                results.append({
                    "id": s['item_id'],
                    "name": p.get("name") if p else f"Product {s['item_id']}",
                    "category": p.get("category") if p else "Unknown",
                    "similarity_score": s['score']
                })
            return {
                "product_id": product_id,
                "similar_products": results
            }

    # Fallback logic
    product = db.products.find_one({"_id": product_id})
    if not product:
        return {"error": "Product not found"}

    cursor = db.products.find({
        "category": product.get("category"),
        "_id": {"$ne": product_id}
    }).limit(limit)

    return {
        "product_id": product_id,
        "similar_products": [
            {
                "id": p["_id"],
                "name": p.get("name"),
                "category": p.get("category"),
                "similarity_score": 0.7
            }
            for p in cursor
        ]
    }


@router.post("/interactions")
def log_interaction(interaction_data: dict, db = Depends(get_db)):
    interaction_data["timestamp"] = datetime.now()
    result = db.interactions.insert_one(interaction_data)
    return {"status": "logged", "id": str(result.inserted_id)}
