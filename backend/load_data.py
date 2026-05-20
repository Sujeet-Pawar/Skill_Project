import os
from pathlib import Path
import pandas as pd
from datetime import datetime
from app.core.database import get_db

def load_data():
    db = get_db()

    # fresh start
    print("Dropping existing collections...")
    db.products.drop()
    db.interactions.drop()

    print("Loading data...")
    items_path = Path("data") / "item_properties_part1.csv"
    events_path = Path("data") / "events.csv"
    
    try:
        items_df = pd.read_csv(items_path)
    except Exception as e:
        print(f"Error loading items: {e}")
        return

    property_df = items_df[items_df['property'] == 'categoryid'].drop_duplicates('itemid')
    property_df = property_df.head(15000)

    # REFINED CATEGORY POOLS
    # We name them broadly so accessories fit in.
    CAT_POOLS = [
        "Computing & Accessories", "Mobile & Wireless", "Photography & Optics", 
        "Gaming & Gear", "Kitchen & Appliances", "Sports & Fitness", 
        "Garden & Outdoor", "Pets & Supplies", "Office & Furniture", "Fashion & Apparel", 
        "Watches & Accessories", "Musical Instruments", "Travel & Adventure", "Baby Care", 
        "Art & Crafts", "Smart Home", "Auto Care & Tools"
    ]

    # BUNDLED NOUN POOLS (Core Product + Relevant Accessories in same pool)
    # This ensures the ML model links them together.
    NOUN_POOLS = {
        "Computing": [
            "MacBook Pro", "ThinkPad Laptop", "Gaming Laptop", "Dell Latitude", # Core
            "Laptop Cooling Pad", "USB-C Hub adapter", "Laptop Privacy Screen", "Wireless Mouse", # Accessories
            "Mechanical Keyboard", "Monitor Stand", "Laptop Sleeve", "Laptop Bag"
        ],
        "Mobile": [
            "iPhone 15 Pro", "Samsung Galaxy S23", "Google Pixel 8", # Core
            "Phone Silicone Case", "Fast Charger 20W", "Glass Screen Protector", # Accessories
            "Wireless Power Bank", "MagSafe Wallet", "Phone Car Mount", "Lightning Cable"
        ],
        "Watch": [
            "Apple Watch Series 9", "Samsung Galaxy Watch", "Garmin Fenix 7", # Core
            "Genuine Leather Watch Band", "Milanese Loop Strap", "Watch Screen Guard", # Accessories
            "Watch Travel Case", "Watch Charging Dock", "Watch Repair Kit"
        ],
        "Camera": [
            "Sony Alpha 7", "Canon EOS R6", "Nikon Z8", # Core
            "SD Card 128GB", "Camera Tripod Elite", "Camera Backpack", # Accessories
            "Lens Cleaning Kit", "Camera Extra Battery", "Camera Shoulder Strap"
        ],
        "Gaming": [
            "PlayStation 5", "Xbox Series X", "Nintendo Switch OLED", # Core
            "Pro Wireless Controller", "Gaming Headset with Mic", "Console Vertical Stand", # Accessories
            "Controller Charging Dock", "VR Headset Kit", "Console Skin"
        ],
        "Kitchen": [
            "Espresso Machine", "Digital Air Fryer", "Multi-Cooker", # Core
            "Roasted Coffee Beans", "Reusable Coffee Filters", "Milk Frother Wand", # Accessories
            "Air Fryer Parchment Paper", "Chef Knife Sharpener", "Digital Kitchen Scale"
        ],
        "Sport": [
            "Eco-Friendly Yoga Mat", "Mountain Trail Bike", "Adjustable Dumbbells", # Core
            "Yoga Alignment Strap", "Bicycle Lock U-Lock", "Water Bottle 1L", # Accessories
            "Weightlifting Gloves", "Sports Gym Bag", "Yoga Block Set"
        ],
        "Office": [
            "Electric Standing Desk", "Ergonomic Mesh Chair", "Dimmable Desk Lamp", # Core
            "Large Felt Desk Mat", "Dual Monitor Arm", "Cable Management Box", # Accessories
            "Premium Fountain Pen", "Leather Notebook", "Desk Organizer"
        ]
    }

    ADJECTIVES = ["Ultra", "Premium", "Elite", "Pro", "Smart", "Classic", "Modern", "Advanced", "Signature", "Essential"]
    BRANDS = ["TechNova", "BioHealth", "StyleCore", "HomeEase", "SportMax", "OmniGear", "Nexus", "Aura", "Zenith", "EcoPure"]

    def generate_product_name(item_id, category):
        pool_key = "Office"
        for k in NOUN_POOLS.keys():
            if k.lower() in category.lower():
                pool_key = k
                break
        
        nouns = NOUN_POOLS.get(pool_key, ["Product", "Gear", "System"])
        noun = nouns[item_id % len(nouns)]
        adj = ADJECTIVES[item_id % len(ADJECTIVES)]
        return f"{adj} {noun} #{item_id % 1000}"

    print("Creating products...")
    products = []
    for _, row in property_df.iterrows():
        item_id = int(row['itemid'])
        cat_id = row['value']
        
        readable_cat = CAT_POOLS[int(cat_id) % len(CAT_POOLS)]
        name = generate_product_name(item_id, readable_cat)
        brand = BRANDS[item_id % len(BRANDS)]
        
        product = {
            "_id": item_id,
            "name": str(name),
            "category": str(readable_cat),
            "brand": str(brand),
            "description": f"Professional-grade {name}. This {readable_cat} item is part of our {brand} premium collection.",
            "price": float(round(15.99 + (item_id % 1000) / 2.0, 2)),
            "rating": float(round(4.0 + (item_id % 10) / 10.0, 1)),
            "reviews_count": int((item_id * 7) % 2000),
            "stock": int((item_id * 3) % 150),
            "available": True,
            "created_at": datetime.now()
        }
        products.append(product)

    if products:
        db.products.insert_many(products)
        print(f"Inserted {len(products)} products")

    try:
        events_df = pd.read_csv(events_path)
        valid_item_ids = [p["_id"] for p in products]
        events_df = events_df[events_df['itemid'].isin(valid_item_ids)].head(100000)
        interactions = []
        for _, row in events_df.iterrows():
            interactions.append({
                "visitorid": str(row['visitorid']),
                "itemid": int(row['itemid']),
                "event": str(row['event']),
                "timestamp": datetime.fromtimestamp(row['timestamp']/1000.0) if 'timestamp' in row else datetime.now()
            })
        if interactions:
            db.interactions.insert_many(interactions)
            print(f"Inserted {len(interactions)} interactions")
    except:
        pass

    print("Data loading complete!")

if __name__ == "__main__":
    load_data()
