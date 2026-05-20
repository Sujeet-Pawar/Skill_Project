# MongoDB doesn't require strict schema classes like SQLAlchemy, 
# but we'll use this file to document our collection structures.

"""
Collections:

1. products
   - _id: int (itemid)
   - name: str
   - category: str
   - description: str
   - price: float
   - available: bool

2. interactions
   - visitorid: str
   - itemid: int
   - event: str
   - timestamp: datetime
"""
