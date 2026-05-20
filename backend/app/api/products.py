from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from app.core.database import get_db
from app.schemas.schemas import ProductResponse

router = APIRouter()

@router.get("/products")
def get_products(
    skip: int = 0,
    limit: int = 20,
    category: Optional[str] = None,
    search: Optional[str] = None,
    db = Depends(get_db)
):
    query = {}
    if category:
        query["category"] = category
    if search:
        # Smart search: handle basic plural/singular (strip 's' if query ends in 's')
        stemmed_search = search.rstrip('s') if len(search) > 3 and search.endswith('s') else search
        
        # Case-insensitive regex search on name, category or description
        query["$or"] = [
            {"name": {"$regex": stemmed_search, "$options": "i"}},
            {"category": {"$regex": stemmed_search, "$options": "i"}},
            {"description": {"$regex": stemmed_search, "$options": "i"}}
        ]
    
    cursor = db.products.find(query).skip(skip).limit(limit)
    products = []
    for doc in cursor:
        doc["id"] = doc["_id"]
        # Ensure price and other fields are floats/ints for the frontend
        doc["price"] = float(doc.get("price", 29.99))
        doc["rating"] = float(doc.get("rating", 4.5))
        products.append(doc)
    return products

@router.get("/products/{product_id}")
def get_product(product_id: int, db = Depends(get_db)):
    product = db.products.find_one({"_id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product["id"] = product["_id"]
    return product

@router.post("/products")
def create_product(product_data: dict, db = Depends(get_db)):
    if "id" in product_data:
        product_data["_id"] = product_data.pop("id")
    result = db.products.insert_one(product_data)
    return {"status": "created", "id": result.inserted_id}
