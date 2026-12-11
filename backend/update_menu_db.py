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

# Items to KEEP (exact name match) - verify/update prices, images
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

# ============================================================
# EXECUTE UPDATES
# ============================================================

updated_count = 0
renamed_count = 0

# 1. Update KEEP items
print("=== UPDATING KEEP ITEMS ===")
for name, data in keep_items.items():
    item = db.query(Menu).filter(Menu.name == name).first()
    if item:
        old_price = item.price
        old_image = item.image_url
        old_category = item.category
        old_is_veg = item.is_vegetarian
        
        item.price = data["price"]
        item.image_url = data["image"]
        item.category = data["category"]
        item.is_vegetarian = data["is_veg"]
        
        changes = []
        if old_price != data["price"]:
            changes.append(f"price: {old_price} -> {data['price']}")
        if old_image != data["image"]:
            changes.append(f"image: {old_image} -> {data['image']}")
        if old_category != data["category"]:
            changes.append(f"category: {old_category} -> {data['category']}")
        if old_is_veg != data["is_veg"]:
            changes.append(f"is_veg: {old_is_veg} -> {data['is_veg']}")
        
        if changes:
            print(f"  UPDATED: {name} - {', '.join(changes)}")
            updated_count += 1
        else:
            print(f"  OK: {name} (no changes)")
    else:
        print(f"  WARNING: {name} not found in DB!")

# 2. Update RENAME items
print("\n=== RENAMING ITEMS ===")
for old_name, data in rename_items.items():
    item = db.query(Menu).filter(Menu.name == old_name).first()
    if item:
        new_name = data["new_name"]
        # Check if new name already exists (shouldn't happen)
        existing = db.query(Menu).filter(Menu.name == new_name).first()
        if existing and existing.id != item.id:
            print(f"  ERROR: {new_name} already exists (ID: {existing.id}), skipping rename of {old_name}")
            continue
        
        old_price = item.price
        old_image = item.image_url
        old_category = item.category
        old_is_veg = item.is_vegetarian
        
        item.name = new_name
        item.price = data["price"]
        item.image_url = data["image"]
        item.category = data["category"]
        item.is_vegetarian = data["is_veg"]
        
        changes = [f"name: {old_name} -> {new_name}"]
        if old_price != data["price"]:
            changes.append(f"price: {old_price} -> {data['price']}")
        if old_image != data["image"]:
            changes.append(f"image: {old_image} -> {data['image']}")
        if old_category != data["category"]:
            changes.append(f"category: {old_category} -> {data['category']}")
        if old_is_veg != data["is_veg"]:
            changes.append(f"is_veg: {old_is_veg} -> {data['is_veg']}")
        
        print(f"  RENAMED: {', '.join(changes)}")
        renamed_count += 1
    else:
        print(f"  WARNING: {old_name} not found in DB!")

# 3. Commit all changes
print("\n=== COMMITTING CHANGES ===")
db.commit()
print(f"Committed: {updated_count} updated, {renamed_count} renamed")

# 4. Verify final state
print("\n=== VERIFICATION ===")
items = db.query(Menu).order_by(Menu.category, Menu.name).all()
print(f"Total items in DB: {len(items)}")

categories = {}
for item in items:
    cat = item.category
    if cat not in categories:
        categories[cat] = []
    categories[cat].append(item.name)

for cat, names in sorted(categories.items()):
    print(f"\n{cat} ({len(names)}):")
    for n in sorted(names):
        print(f"  - {n}")

# Verify all required items exist
required_items = [
    # Veg (20)
    "Paneer Butter Masala", "Kadai Paneer", "Shahi Paneer", "Palak Paneer",
    "Paneer Tikka Masala", "Malai Kofta", "Dal Makhani", "Chana Masala",
    "Aloo Gobi", "Veg Kolhapuri", "Vegetable Biryani", "Veg Pulao",
    "Gobi Manchurian", "Mushroom Masala", "Navratan Korma", "Paneer Tikka",
    "Hara Bhara Kebab", "Masala Dosa", "Veg Fried Rice", "Stuffed Cheese Naan",
    # Non-Veg (20)
    "Hyderabadi Chicken Dum Biryani", "Chicken 65", "Butter Chicken",
    "Chicken Tikka Masala", "Tandoori Chicken", "Chicken Chettinad",
    "Chicken Lollipop", "Chicken Korma", "Chicken Kolhapuri", "Chicken Shawarma",
    "Mutton Biryani", "Mutton Rogan Josh", "Mutton Kheema", "Mutton Korma",
    "Fish Curry", "Amritsari Fish Fry", "Fish Tikka", "Prawn Masala",
    "Prawn Fry", "Egg Curry",
    # Desserts (20)
    "Gulab Jamun", "Rasmalai", "Rasgulla", "Kaju Katli", "Gajar Ka Halwa",
    "Moong Dal Halwa", "Shahi Tukda", "Double Ka Meetha", "Kulfi",
    "Kesar Pista Kulfi", "Falooda", "Phirni", "Kheer", "Jalebi", "Malpua",
    "Mysore Pak", "Motichoor Ladoo", "Chocolate Brownie", "Cheesecake",
    "Sizzling Brownie with Ice Cream",
    # Drinks (20)
    "Mango Lassi", "Sweet Lassi", "Salted Lassi", "Rose Milk", "Badam Milk",
    "Masala Chaas", "Fresh Lime Soda", "Virgin Mojito", "Blue Lagoon Mocktail",
    "Watermelon Juice", "Orange Juice", "Pineapple Juice", "Mixed Fruit Juice",
    "Mango Milkshake", "Strawberry Milkshake", "Chocolate Milkshake",
    "Oreo Milkshake", "Cold Coffee", "Iced Lemon Tea", "Rose Falooda",
]

db_names = {item.name for item in items}
missing = [name for name in required_items if name not in db_names]
extra = [name for name in db_names if name not in required_items]

print(f"\n=== VALIDATION ===")
print(f"Required items: {len(required_items)}")
print(f"DB items: {len(db_names)}")
print(f"Missing: {missing}")
print(f"Extra: {extra}")

if not missing and not extra:
    print("\n✓ SUCCESS: All 80 required items present, no extras!")
else:
    print("\n✗ ISSUES FOUND")