from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProductBase(BaseModel):
    name: str
    category: Optional[str] = None
    subcategory: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    available: bool = True
    brand: Optional[str] = None
    rating: Optional[float] = 0.0
    reviews_count: Optional[int] = 0
    stock: Optional[int] = 0


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class RecommendationItem(BaseModel):
    product_id: int
    score: float
    reason: Optional[str] = None


class RecommendationResponse(BaseModel):
    user_id: str
    recommendations: list[RecommendationItem]