"""
Database update script to match the required 80 famous menu items.
Run from backend directory.
"""
import os
os.chdir(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\backend')

from database import SessionLocal
from models import Menu

db = SessionLocal()

# ============================================================
# MAPPING: Current DB items -> Required Task Items
# ============================================================

# Items to KEEP (exact name match) - these just need price/image verification
keep_items = {
    # Veg (12)
    "Paneer Butter Masala": {"category": "Veg", "price": 230.00, "is_veg": True, "image": "/images/menu/veg/paneer-butter-masala.webp"},
    "Kadai Paneer": {"category": "Veg", "price": 230.00, "is_veg": True, "image": "/images/menu/veg/kadai-paneer.webp"},
    "Palak Paneer": {"category": "Veg", "price": 210.00, "is_veg": True, "image": "/images/menu/veg/palak-paneer.webp"},
    "Paneer Tikka Masala": {"category": "Veg", "price": 220.00, "is_veg": True, "image": "/images/menu/veg/paneer-tikka.webp"},
    "Malai Kofta": {"category": "Veg", "price": 240.00, "is_veg": True, "image": "/images/menu/veg/malai-kofta.webp"},
    "Dal Makhani": {"category": "Veg", "price": 200.00, "is_veg": True, "image": "/images/menu/veg/dal-makhani.webp"},
    "Chana Masala": {"category": "Veg", "price": 200.00, "is_veg": True, "image": "/images/menu/veg/chana-masala.webp"},
    "Aloo Gobi": {"category": "Veg", "price": 200.00, "is_veg": True, "image": "/images/menu/veg/aloo-gobi.webp"},
    "Gobi Manchurian": {"category": "Veg", "price": 200.00, "is_veg": True, "image": "/images/menu/veg/gobi-manchurian.webp"},
    "Mushroom Masala": {"category": "Veg", "price": 220.00, "is_veg": True, "image": "/images/menu/veg/mushroom-masala.webp"},
    "Navratan Korma": {"category": "Veg", "price": 250.00, "is_veg": True, "image": "/images/menu/veg/navratan-korma.webp"},
    "Veg Pulao": {"category": "Veg", "price": 200.00, "is_veg": True, "image": "/images/menu/veg/veg-pulao.webp"},
    
    # Non-Veg (16)
    "Chicken 65": {"category": "Non-Veg", "price": 300.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-65.webp"},
    "Chicken Tikka Masala": {"category": "Non-Veg", "price": 310.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-tikka.webp"},
    "Chicken Korma": {"category": "Non-Veg", "price": 320.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-korma.webp"},
    "Chicken Kolhapuri": {"category": "Non-Veg", "price": 330.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-kolhapuri.webp"},
    "Chicken Lollipop": {"category": "Non-Veg", "price": 310.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-lollipop.webp"},
    "Chicken Chettinad": {"category": "Non-Veg", "price": 330.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-chettinad.webp"},
    "Tandoori Chicken": {"category": "Non-Veg", "price": 320.00, "is_veg": False, "image": "/images/menu/non-veg/tandoori-chicken.webp"},
    "Egg Curry": {"category": "Non-Veg", "price": 300.00, "is_veg": False, "image": "/images/menu/non-veg/egg-curry.webp"},
    "Fish Curry": {"category": "Non-Veg", "price": 320.00, "is_veg": False, "image": "/images/menu/non-veg/fish-curry.webp"},
    "Fish Tikka": {"category": "Non-Veg", "price": 320.00, "is_veg": False, "image": "/images/menu/non-veg/fish-tikka.webp"},
    "Hyderabadi Chicken Dum Biryani": {"category": "Non-Veg", "price": 340.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-biryani.webp"},
    "Mutton Biryani": {"category": "Non-Veg", "price": 350.00, "is_veg": False, "image": "/images/menu/non-veg/mutton-biryani.webp"},
    "Mutton Kheema": {"category": "Non-Veg", "price": 330.00, "is_veg": False, "image": "/images/menu/non-veg/mutton-kheema.webp"},
    "Mutton Korma": {"category": "Non-Veg", "price": 350.00, "is_veg": False, "image": "/images/menu/non-veg/mutton-korma.webp"},
    "Mutton Rogan Josh": {"category": "Non-Veg", "price": 350.00, "is_veg": False, "image": "/images/menu/non-veg/mutton-curry.webp"},
    "Prawn Masala": {"category": "Non-Veg", "price": 340.00, "is_veg": False, "image": "/images/menu/non-veg/prawn-masala.webp"},
    
    # Desserts (12)
    "Gulab Jamun": {"category": "Desserts", "price": 120.00, "is_veg": True, "image": "/images/menu/desserts/gulab-jamun.webp"},
    "Rasmalai": {"category": "Desserts", "price": 140.00, "is_veg": True, "image": "/images/menu/desserts/rasmalai.webp"},
    "Rasgulla": {"category": "Desserts", "price": 110.00, "is_veg": True, "image": "/images/menu/desserts/rasgulla.webp"},
    "Kaju Katli": {"category": "Desserts", "price": 180.00, "is_veg": True, "image": "/images/menu/desserts/kaju-katli.webp"},
    "Gajar Ka Halwa": {"category": "Desserts", "price": 150.00, "is_veg": True, "image": "/images/menu/desserts/gajar-ka-halwa.webp"},
    "Shahi Tukda": {"category": "Desserts", "price": 160.00, "is_veg": True, "image": "/images/menu/desserts/shahi-tukda.webp"},
    "Chocolate Brownie": {"category": "Desserts", "price": 180.00, "is_veg": True, "image": "/images/menu/desserts/chocolate-brownie.webp"},
    "Jalebi": {"category": "Desserts", "price": 100.00, "is_veg": True, "image": "/images/menu/desserts/jalebi.webp"},
    "Malpua": {"category": "Desserts", "price": 130.00, "is_veg": True, "image": "/images/menu/desserts/malpua.webp"},
    "Mysore Pak": {"category": "Desserts", "price": 140.00, "is_veg": True, "image": "/images/menu/desserts/mysore-pak.webp"},
    "Kheer": {"category": "Desserts", "price": 110.00, "is_veg": True, "image": "/images/menu/desserts/kheer.webp"},
    "Phirni": {"category": "Desserts", "price": 120.00, "is_veg": True, "image": "/images/menu/desserts/phirni.webp"},
    
    # Drinks (15)
    "Mango Lassi": {"category": "Cool Drinks", "price": 120.00, "is_veg": True, "image": "/images/menu/drinks/mango-lassi.webp"},
    "Sweet Lassi": {"category": "Cool Drinks", "price": 90.00, "is_veg": True, "image": "/images/menu/drinks/sweet-lassi.webp"},
    "Salted Lassi": {"category": "Cool Drinks", "price": 90.00, "is_veg": True, "image": "/images/menu/drinks/salted-lassi.webp"},
    "Masala Chaas": {"category": "Cool Drinks", "price": 80.00, "is_veg": True, "image": "/images/menu/drinks/masala-chaas.webp"},
    "Fresh Lime Soda": {"category": "Cool Drinks", "price": 80.00, "is_veg": True, "image": "/images/menu/drinks/fresh-lime-soda.webp"},
    "Virgin Mojito": {"category": "Cool Drinks", "price": 120.00, "is_veg": True, "image": "/images/menu/drinks/mojito.webp"},
    "Watermelon Juice": {"category": "Cool Drinks", "price": 100.00, "is_veg": True, "image": "/images/menu/drinks/watermelon-juice.webp"},
    "Orange Juice": {"category": "Cool Drinks", "price": 110.00, "is_veg": True, "image": "/images/menu/drinks/orange-juice.webp"},
    "Pineapple Juice": {"category": "Cool Drinks", "price": 110.00, "is_veg": True, "image": "/images/menu/drinks/pineapple-juice.webp"},
    "Oreo Milkshake": {"category": "Cool Drinks", "price": 160.00, "is_veg": True, "image": "/images/menu/drinks/oreo-milkshake.webp"},
    "Rose Falooda": {"category": "Cool Drinks", "price": 140.00, "is_veg": True, "image": "/images/menu/drinks/rose-falooda.webp"},
    "Chocolate Milkshake": {"category": "Cool Drinks", "price": 150.00, "is_veg": True, "image": "/images/menu/drinks/chocolate-milkshake.webp"},
    "Strawberry Milkshake": {"category": "Cool Drinks", "price": 150.00, "is_veg": True, "image": "/images/menu/drinks/strawberry-milkshake.webp"},
    "Mango Milkshake": {"category": "Cool Drinks", "price": 150.00, "is_veg": True, "image": "/images/menu/drinks/mango-milkshake.webp"},
    "Cold Coffee": {"category": "Cool Drinks", "price": 130.00, "is_veg": True, "image": "/images/menu/drinks/cold-coffee.webp"},
}

# Items to RENAME/UPDATE (existing record, new name)
rename_items = {
    # Veg -> Veg
    "Vegetable Dum Biryani": {"new_name": "Vegetable Biryani", "category": "Veg", "price": 240.00, "is_veg": True, "image": "/images/menu/veg/veg-biryani.webp"},
    "Vegetable Fried Rice": {"new_name": "Veg Fried Rice", "category": "Veg", "price": 200.00, "is_veg": True, "image": "/images/menu/veg/veg-fried-rice.webp"},
    "Vegetable Korma": {"new_name": "Veg Kolhapuri", "category": "Veg", "price": 220.00, "is_veg": True, "image": "/images/menu/veg/veg-kolhapuri.webp"},
    "Corn Palak": {"new_name": "Hara Bhara Kebab", "category": "Veg", "price": 210.00, "is_veg": True, "image": "/images/menu/veg/hara-bhara-kebab.webp"},
    "Jeera Rice": {"new_name": "Stuffed Cheese Naan", "category": "Veg", "price": 200.00, "is_veg": True, "image": "/images/menu/veg/stuffed-cheese-naan.webp"},
    "Bhindi Masala": {"new_name": "Shahi Paneer", "category": "Veg", "price": 230.00, "is_veg": True, "image": "/images/menu/veg/shahi-paneer.webp"},
    "Vegetable Jalfrezi": {"new_name": "Masala Dosa", "category": "Veg", "price": 210.00, "is_veg": True, "image": "/images/menu/veg/masala-dosa.webp"},
    "Paneer Bhurji": {"new_name": "Paneer Tikka", "category": "Veg", "price": 220.00, "is_veg": True, "image": "/images/menu/veg/paneer-tikka.webp"},
    
    # Non-Veg -> Non-Veg
    "Chicken Butter Masala": {"new_name": "Butter Chicken", "category": "Non-Veg", "price": 320.00, "is_veg": False, "image": "/images/menu/non-veg/butter-chicken.webp"},
    "Amritsari Fish": {"new_name": "Amritsari Fish Fry", "category": "Non-Veg", "price": 330.00, "is_veg": False, "image": "/images/menu/non-veg/amritsari-fish-fry.webp"},
    "Chicken Saagwala": {"new_name": "Chicken Shawarma", "category": "Non-Veg", "price": 310.00, "is_veg": False, "image": "/images/menu/non-veg/chicken-shawarma.webp"},
    "Chicken Vindaloo": {"new_name": "Prawn Fry", "category": "Non-Veg", "price": 320.00, "is_veg": False, "image": "/images/menu/non-veg/prawn-fry.webp"},
    
    # Desserts -> Desserts
    "Kesar Kulfi": {"new_name": "Kulfi", "category": "Desserts", "price": 130.00, "is_veg": True, "image": "/images/menu/desserts/kulfi.webp"},
    "Besan Ladoo": {"new_name": "Motichoor Ladoo", "category": "Desserts", "price": 100.00, "is_veg": True, "image": "/images/menu/desserts/motichoor-ladoo.webp"},
    "Coconut Barfi": {"new_name": "Kesar Pista Kulfi", "category": "Desserts", "price": 130.00, "is_veg": True, "image": "/images/menu/desserts/kesar-pista-kulfi.webp"},
    "Anjeer Halwa": {"new_name": "Double Ka Meetha", "category": "Desserts", "price": 160.00, "is_veg": True, "image": "/images/menu/desserts/double-ka-meetha.webp"},
    "Modak": {"new_name": "Cheesecake", "category": "Desserts", "price": 180.00, "is_veg": True, "image": "/images/menu/desserts/cheesecake.webp"},
    "Peda": {"new_name": "Moong Dal Halwa", "category": "Desserts", "price": 140.00, "is_veg": True, "image": "/images/menu/desserts/moong-dal-halwa.webp"},
    "Cham Cham": {"new_name": "Falooda", "category": "Desserts", "price": 130.00, "is_veg": True, "image": "/images/menu/desserts/falooda.webp"},
    "Sandesh": {"new_name": "Sizzling Brownie with Ice Cream", "category": "Desserts", "price": 200.00, "is_veg": True, "image": "/images/menu/desserts/sizzling-brownie-ice-cream.webp"},
    
    # Drinks -> Cool Drinks
    "Blue Lagoon": {"new_name": "Blue Lagoon Mocktail", "category": "Cool Drinks", "price": 130.00, "is_veg": True, "image": "/images/menu/drinks/blue-lagoon-mocktail.webp"},
    "Mix Fruit Juice": {"new_name": "Mixed Fruit Juice", "category": "Cool Drinks", "price": 120.00, "is_veg": True, "image": "/images/menu/drinks/mixed-fruit-juice.webp"},
    "Iced Tea": {"new_name": "Iced Lemon Tea", "category": "Cool Drinks", "price": 100.00, "is_veg": True, "image": "/images/menu/drinks/iced-lemon-tea.webp"},
    "Vanilla Milkshake": {"new_name": "Rose Milk", "category": "Cool Drinks", "price": 140.00, "is_veg": True, "image": "/images/menu/drinks/rose-milk.webp"},
    "Cranberry Cooler": {"new_name": "Badam Milk", "category": "Cool Drinks", "price": 120.00, "is_veg": True, "image": "/images/menu/drinks/badam-milk.webp"},
}

# Items to ADD (completely new - no existing record)
# These are items in required list that have NO mapping in keep or rename
add_items = {
    # Non-Veg (1): Prawn Fry - wait, this is already covered by rename "Chicken Vindaloo" -> "Prawn Fry"
    # Actually, all required non-veg are covered by keep (16) + rename (4) = 20
    
    # Drinks: all covered by keep (15) + rename (5) = 20
    
    # Veg: all covered by keep (12) + rename (8) = 20
    
    # Desserts: keep (12) + rename (8) = 20, but we have Shahi Tukda in keep_items already
    # So no add needed for desserts either
    
    # The only item not covered: None actually
    # Let me verify: Required 80 items total
    # Veg: 12 keep + 8 rename = 20 ✓
    # Non-Veg: 16 keep + 4 rename = 20 ✓
    # Desserts: 12 keep + 8 rename = 20 ✓ (Shahi Tukda is in keep)
    # Drinks: 15 keep + 5 rename = 20 ✓
    # Total: 80 ✓
}

# Actually, I realize "Shahi Tukda" is already in keep_items, so it's covered.
# All 80 items are covered by keep + rename. No new records needed!
# We just need to:
# 1. Update keep_items (verify/update prices, images)
# 2. Rename rename_items (update name, category, price, image)
# 3. Delete any remaining items not in keep or rename

# Find items to delete: current DB items not in keep or rename keys
current_db_items = {
    # Veg
    "Aloo Gobi", "Bhindi Masala", "Chana Masala", "Corn Palak", "Dal Makhani", 
    "Gobi Manchurian", "Jeera Rice", "Kadai Paneer", "Malai Kofta", "Mushroom Masala", 
    "Navratan Korma", "Palak Paneer", "Paneer Bhurji", "Paneer Butter Masala", 
    "Paneer Tikka Masala", "Veg Pulao", "Vegetable Dum Biryani", "Vegetable Fried Rice", 
    "Vegetable Jalfrezi", "Vegetable Korma",
    # Non-Veg
    "Amritsari Fish", "Chicken 65", "Chicken Butter Masala", "Chicken Chettinad", 
    "Chicken Kolhapuri", "Chicken Korma", "Chicken Lollipop", "Chicken Saagwala", 
    "Chicken Tikka Masala", "Chicken Vindaloo", "Egg Curry", "Fish Curry", 
    "Fish Tikka", "Hyderabadi Chicken Dum Biryani", "Mutton Biryani", "Mutton Kheema", 
    "Mutton Korma", "Mutton Rogan Josh", "Prawn Masala", "Tandoori Chicken",
    # Desserts
    "Anjeer Halwa", "Besan Ladoo", "Cham Cham", "Chocolate Brownie", "Coconut Barfi", 
    "Gajar Ka Halwa", "Gulab Jamun", "Jalebi", "Kaju Katli", "Kesar Kulfi", "Kheer", 
    "Malpua", "Modak", "Mysore Pak", "Peda", "Phirni", "Rasgulla", "Rasmalai", 
    "Sandesh", "Shahi Tukda",
    # Drinks
    "Blue Lagoon", "Chocolate Milkshake", "Cold Coffee", "Cranberry Cooler", 
    "Fresh Lime Soda", "Iced Tea", "Mango Lassi", "Mango Milkshake", "Masala Chaas", 
    "Mix Fruit Juice", "Orange Juice", "Oreo Milkshake", "Pineapple Juice", "Rose Falooda", 
    "Salted Lassi", "Strawberry Milkshake", "Sweet Lassi", "Vanilla Milkshake", "Virgin Mojito", "Watermelon Juice"
}

keep_names = set(keep_items.keys())
rename_old_names = set(rename_items.keys())
protected_names = keep_names | rename_old_names

delete_names = current_db_items - protected_names
print("Items to DELETE:", sorted(delete_names))
print(f"Count: {len(delete_names)}")
print()
print(f"Keep: {len(keep_items)}")
print(f"Rename: {len(rename_items)}")
print(f"Total after update: {len(keep_items) + len(rename_items)}")