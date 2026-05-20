import pandas as pd
import os

def generate_sample():
    data_dir = "data"
    os.makedirs(data_dir, exist_ok=True)
    
    # 1. Create Sample Items (itemid, property, value)
    # Properties: categoryid, name, brand
    items = [
        # Electronics
        [101, 'categoryid', 'Electronics'], [101, 'name', 'Smartphone X'],
        [102, 'categoryid', 'Electronics'], [102, 'name', 'Smartphone Y'],
        [103, 'categoryid', 'Electronics'], [103, 'name', 'Tablet Pro'],
        [104, 'categoryid', 'Electronics'], [104, 'name', 'Laptop Air'],
        
        # Clothing
        [201, 'categoryid', 'Clothing'], [201, 'name', 'Cotton T-Shirt'],
        [202, 'categoryid', 'Clothing'], [202, 'name', 'Blue Jeans'],
        [203, 'categoryid', 'Clothing'], [203, 'name', 'Wool Sweater'],
        [204, 'categoryid', 'Clothing'], [204, 'name', 'Running Shoes'],
        
        # Home & Garden
        [301, 'categoryid', 'Home'], [301, 'name', 'Coffee Maker'],
        [302, 'categoryid', 'Home'], [302, 'name', 'Toaster'],
        [303, 'categoryid', 'Home'], [303, 'name', 'Air Fryer'],
        [304, 'categoryid', 'Home'], [304, 'name', 'Blender'],
        
        # Books
        [401, 'categoryid', 'Books'], [401, 'name', 'Python Programming'],
        [402, 'categoryid', 'Books'], [402, 'name', 'ML Basics'],
        [403, 'categoryid', 'Books'], [403, 'name', 'Data Science 101'],
        [404, 'categoryid', 'Books'], [404, 'name', 'React Patterns']
    ]
    
    items_df = pd.DataFrame(items, columns=['itemid', 'property', 'value'])
    items_df['timestamp'] = 1435460400000
    items_df.to_csv(os.path.join(data_dir, "item_properties_part1.csv"), index=False)
    
    # 2. Create Sample Events (timestamp, visitorid, event, itemid)
    events = [
        [1435460400000, 123, 'view', 101], # Visitor 123 likes phones
        [1435460500000, 123, 'view', 102],
        [1435460600000, 456, 'view', 401], # Visitor 456 likes books
        [1435460700000, 456, 'view', 402],
        [1435460800000, 789, 'view', 201], # Visitor 789 likes clothes
        [1435460900000, 789, 'view', 202]
    ]
    
    events_df = pd.DataFrame(events, columns=['timestamp', 'visitorid', 'event', 'itemid'])
    events_df.to_csv(os.path.join(data_dir, "events.csv"), index=False)
    
    print(f"Sample dataset generated in {data_dir}/")

if __name__ == "__main__":
    generate_sample()
