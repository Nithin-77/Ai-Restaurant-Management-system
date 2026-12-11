# Database Update Script for Paradise Restaurant - 80 Famous Menu Items

import os
import json
os.chdir(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\backend')

from database import SessionLocal
from models import Menu

db = SessionLocal()

# ============================================================
# MAPPING: Current DB items -> Required Task Items
# ============================================================

# RENAME mappings (similar items that just need name updates)
rename_map = {
    # Veg
    "Vegetable Dum Biryani": "Vegetable Biryani",
    "Vegetable Fried Rice": "Veg Fried Rice",
    # Non-Veg
    "Chicken Butter Masala": "Butter Chicken",
    "Amritsari Fish": "Amritsari Fish Fry",
    # Desserts
    "Kesar Kulfi": "Kulfi",
    "Besan Ladoo": "Motichoor Ladoo",
    # Drinks
    "Blue Lagoon": "Blue Lagoon Mocktail",
    "Mix Fruit Juice": "Mixed Fruit Juice",
    "Iced Tea": "Iced Lemon Tea",
}

# DELETE items (not in required list)
delete_items = [
    # Veg (8 items)
    "Vegetable Korma", "Jeera Rice", "Bhindi Masala", "Paneer Bhurji",
    "Vegetable Jalfrezi", "Corn Palak", "Navratan Korma", "Mushroom Masala",
    # Non-Veg (4 items)
    "Chicken Saagwala", "Chicken Vindaloo", "Chicken Kolhapuri", "Chicken Chettinad",
    # Desserts (8 items)
    "Sandesh", "Cham Cham", "Peda", "Modak", "Coconut Barfi", "Anjeer Halwa",
    "Kaju Katli", "Rasgulla",  # Note: Rasgulla IS required but Kaju Katli is not in current
    # Wait, Rasgulla is in required but not in current. Let me re-check.
    # Actually from comparison: Rasgulla is MISSING, so we need to ADD it
]

# Actually let me be more careful - the comparison shows:
# Required but missing: Shahi Paneer, Veg Kolhapuri, Vegetable Biryani, Paneer Tikka, Hara Bhara Kebab, Masala Dosa, Veg Fried Rice, Stuffed Cheese Naan
# Extra in current: Vegetable Dum Biryani, Vegetable Korma, Jeera Rice, Bhindi Masala, Paneer Bhurji, Vegetable Fried Rice, Vegetable Jalfrezi, Corn Palak

# Non-Veg: Missing Butter Chicken, Chicken Shawarma, Amritsari Fish Fry, Prawn Fry
# Extra: Chicken Butter Masala, Amritsari Fish, Chicken Saagwala, Chicken Vindaloo

# Desserts: Missing Moong Dal Halwa, Double Ka Meetha, Kulfi, Kesar Pista Kulfi, Falooda, Motichoor Ladoo, Cheesecake, Sizzling Brownie with Ice Cream
# Extra: Kesar Kulfi, Sandesh, Cham Cham, Peda, Modak, Besan Ladoo, Coconut Barfi, Anjeer Halwa

# Drinks: Missing Rose Milk, Blue Lagoon Mocktail, Mixed Fruit Juice, Iced Lemon Tea
# Extra: Blue Lagoon, Mix Fruit Juice, Iced Tea, Cranberry Cooler

# Wait, I need to be careful - some "extra" items are actually just name differences.
# Let me re-evaluate with proper mapping:

# Proper approach:
# 1. RENAME items that are essentially the same dish with different names
# 2. DELETE items that have no equivalent in required list
# 3. ADD new items that don't exist

# RENAME mappings (same dish, different name)
rename_map = {
    # Veg
    "Vegetable Dum Biryani": "Vegetable Biryani",
    "Vegetable Fried Rice": "Veg Fried Rice",
    # Non-Veg
    "Chicken Butter Masala": "Butter Chicken",
    "Amritsari Fish": "Amritsari Fish Fry",
    # Desserts
    "Kesar Kulfi": "Kulfi",
    "Besan Ladoo": "Motichoor Ladoo",
    # Drinks
    "Blue Lagoon": "Blue Lagoon Mocktail",
    "Mix Fruit Juice": "Mixed Fruit Juice",
    "Iced Tea": "Iced Lemon Tea",
}

# DELETE items (no equivalent in required list)
# From the comparison, these have no match:
delete_items = [
    # Veg - 6 items (since Vegetable Dum Biryani and Vegetable Fried Rice are renamed)
    "Vegetable Korma", "Jeera Rice", "Bhindi Masala", "Paneer Bhurji",
    "Vegetable Jalfrezi", "Corn Palak",
    # Non-Veg - 4 items (Chicken Butter Masala and Amritsari Fish are renamed)
    "Chicken Saagwala", "Chicken Vindaloo", "Chicken Kolhapuri", "Chicken Chettinad",
    # Desserts - 7 items (Kesar Kulfi renamed to Kulfi, Besan Ladoo renamed to Motichoor Ladoo)
    "Sandesh", "Cham Cham", "Peda", "Modak", "Coconut Barfi", "Anjeer Halwa",
    # Drinks - 2 items (Blue Lagoon, Mix Fruit Juice, Iced Tea are renamed)
    "Cranberry Cooler",
]

# But wait - Navratan Korma and Mushroom Masala are in current but NOT in required!
# Let me check required_veg again...
# Required veg: Paneer Butter Masala, Kadai Paneer, Shahi Paneer, Palak Paneer,
# Paneer Tikka Masala, Malai Kofta, Dal Makhani, Chana Masala, Aloo Gobi,
# Veg Kolhapuri, Vegetable Biryani, Veg Pulao, Gobi Manchurian, Mushroom Masala,
# Navratan Korma, Paneer Tikka, Hara Bhara Kebab, Masala Dosa, Veg Fried Rice, Stuffed Cheese Naan

# So Navratan Korma and Mushroom Masala ARE in required! I misread.
# And Kadai Paneer, Palak Paneer, Malai Kofta, Dal Makhani, Chana Masala, Aloo Gobi, Veg Pulao, Gobi Manchurian ARE in required.

# Current veg that match required (by name): Paneer Butter Masala, Kadai Paneer, Palak Paneer,
# Paneer Tikka Masala, Malai Kofta, Dal Makhani, Chana Masala, Aloo Gobi, Veg Pulao, Gobi Manchurian
# That's 10 items

# Current veg that need rename: Vegetable Dum Biryani -> Vegetable Biryani, Vegetable Fried Rice -> Veg Fried Rice
# That's 2 more = 12

# Current veg extra (no match in required): Vegetable Korma, Jeera Rice, Bhindi Masala, Paneer Bhurji, Vegetable Jalfrezi, Corn Palak
# That's 6 items to delete

# Required veg missing: Shahi Paneer, Veg Kolhapuri, Paneer Tikka, Hara Bhara Kebab, Masala Dosa, Stuffed Cheese Naan
# That's 6 items to add

# 10 + 2 + 6 = 18, but we need 20. 10 matching + 2 renamed = 12, need 8 more = 20. 
# Wait: 10 exact matches + 2 renamed = 12. Need 8 more. Missing: Shahi Paneer, Veg Kolhapuri, Paneer Tikka, Hara Bhara Kebab, Masala Dosa, Stuffed Cheese Naan = 6.
# But Mushroom Masala and Navratan Korma are in current AND required! I missed them in my count.
# Let me recount current veg: Aloo Gobi, Bhindi Masala, Chana Masala, Corn Palak, Dal Makhani, Gobi Manchurian, Jeera Rice, Kadai Paneer, Malai Kofta, Mushroom Masala, Navratan Korma, Palak Paneer, Paneer Bhurji, Paneer Butter Masala, Paneer Tikka Masala, Veg Pulao, Vegetable Dum Biryani, Vegetable Fried Rice, Vegetable Jalfrezi, Vegetable Korma = 20 items

# Items in both current and required (12): 
# Aloo Gobi, Chana Masala, Dal Makhani, Gobi Manchurian, Kadai Paneer, Malai Kofta, Mushroom Masala, Navratan Korma, Palak Paneer, Paneer Butter Masala, Paneer Tikka Masala, Veg Pulao

# Items to rename (2):
# Vegetable Dum Biryani -> Vegetable Biryani
# Vegetable Fried Rice -> Veg Fried Rice

# Items to delete (6):
# Vegetable Korma, Jeera Rice, Bhindi Masala, Paneer Bhurji, Vegetable Jalfrezi, Corn Palak

# Items to add (6):
# Shahi Paneer, Veg Kolhapuri, Paneer Tikka, Hara Bhara Kebab, Masala Dosa, Stuffed Cheese Naan

# 12 + 2 + 6 + 6 = 26? That doesn't work. Let me think again.
# We start with 20 items.
# 12 match exactly (keep as-is)
# 2 get renamed (still 2 items, just different names)
# 6 get deleted
# 6 get added
# Result: 12 + 2 + 6 = 20. Perfect.

# Non-Veg:
# Current: 20 items
# Required: 20 items

# Match exactly (12):
# Chicken 65, Chicken Tikka Masala, Chicken Korma, Chicken Lollipop, Egg Curry,
# Fish Curry, Fish Tikka, Hyderabadi Chicken Dum Biryani, Mutton Biryani, Mutton Kheema, Mutton Korma, Mutton Rogan Josh, Prawn Masala, Tandoori Chicken
# That's 14

# Rename (2):
# Chicken Butter Masala -> Butter Chicken
# Amritsari Fish -> Amritsari Fish Fry

# Delete (4):
# Chicken Saagwala, Chicken Vindaloo, Chicken Kolhapuri, Chicken Chettinad

# Add (4):
# Chicken Shawarma, Prawn Fry, Chicken Kolhapuri? No wait Chicken Kolhapuri is in required!
# Let me check required_nonveg again:
# Hyderabadi Chicken Dum Biryani, Chicken 65, Butter Chicken, Chicken Tikka Masala,
# Tandoori Chicken, Chicken Chettinad, Chicken Lollipop, Chicken Korma,
# Chicken Kolhapuri, Chicken Shawarma, Mutton Biryani, Mutton Rogan Josh,
# Mutton Kheema, Mutton Korma, Fish Curry, Amritsari Fish Fry, Fish Tikka,
# Prawn Masala, Prawn Fry, Egg Curry

# So Chicken Chettinad and Chicken Kolhapuri ARE in required!
# Current has Chicken Chettinad and Chicken Kolhapuri but I marked them as delete. WRONG.

# Let me redo Non-Veg:
# Current (20): Amritsari Fish, Chicken 65, Chicken Butter Masala, Chicken Chettinad,
# Chicken Kolhapuri, Chicken Korma, Chicken Lollipop, Chicken Saagwala, Chicken Tikka Masala,
# Chicken Vindaloo, Egg Curry, Fish Curry, Fish Tikka, Hyderabadi Chicken Dum Biryani,
# Mutton Biryani, Mutton Kheema, Mutton Korma, Mutton Rogan Josh, Prawn Masala, Tandoori Chicken

# Required (20): Hyderabadi Chicken Dum Biryani, Chicken 65, Butter Chicken,
# Chicken Tikka Masala, Tandoori Chicken, Chicken Chettinad, Chicken Lollipop,
# Chicken Korma, Chicken Kolhapuri, Chicken Shawarma, Mutton Biryani, Mutton Rogan Josh,
# Mutton Kheema, Mutton Korma, Fish Curry, Amritsari Fish Fry, Fish Tikka,
# Prawn Masala, Prawn Fry, Egg Curry

# Exact matches (12): Chicken 65, Chicken Tikka Masala, Tandoori Chicken, Chicken Chettinad,
# Chicken Lollipop, Chicken Korma, Chicken Kolhapuri, Egg Curry, Fish Curry, Fish Tikka,
# Hyderabadi Chicken Dum Biryani, Mutton Biryani, Mutton Kheema, Mutton Korma, Mutton Rogan Josh, Prawn Masala
# That's 16!

# Rename (2):
# Chicken Butter Masala -> Butter Chicken
# Amritsari Fish -> Amritsari Fish Fry

# Delete (2):
# Chicken Saagwala, Chicken Vindaloo

# Add (2):
# Chicken Shawarma, Prawn Fry

# 16 + 2 + 2 = 20. Perfect!

# Desserts:
# Current (20): Anjeer Halwa, Besan Ladoo, Cham Cham, Chocolate Brownie, Coconut Barfi,
# Gajar Ka Halwa, Gulab Jamun, Jalebi, Kaju Katli, Kesar Kulfi, Kheer, Malpua,
# Modak, Mysore Pak, Peda, Phirni, Rasgulla, Rasmalai, Sandesh, Shahi Tukda

# Required (20): Gulab Jamun, Rasmalai, Rasgulla, Kaju Katli, Gajar Ka Halwa,
# Moong Dal Halwa, Shahi Tukda, Double Ka Meetha, Kulfi, Kesar Pista Kulfi,
# Falooda, Phirni, Kheer, Jalebi, Malpua, Mysore Pak, Motichoor Ladoo,
# Chocolate Brownie, Cheesecake, Sizzling Brownie with Ice Cream

# Exact matches (9): Gulab Jamun, Rasmalai, Gajar Ka Halwa, Kaju Katli, Phirni, Kheer, Jalebi, Malpua, Mysore Pak, Shahi Tukda, Chocolate Brownie
# Wait - Chocolate Brownie is in both, Shahi Tukda in both. Let me recount:
# Gulab Jamun, Rasmalai, Gajar Ka Halwa, Kaju Katli, Phirni, Kheer, Jalebi, Malpua, Mysore Pak, Shahi Tukda, Chocolate Brownie = 11

# Rename (2):
# Kesar Kulfi -> Kulfi
# Besan Ladoo -> Motichoor Ladoo

# Delete (7):
# Anjeer Halwa, Cham Cham, Coconut Barfi, Modak, Peda, Sandesh, (Kaju Katli is in required!) 
# Wait Kaju Katli IS in required! Let me check: "Kaju Katli" is in required.
# So Coconut Barfi, Anjeer Halwa, Cham Cham, Modak, Peda, Sandesh = 6

# Add (7):
# Moong Dal Halwa, Double Ka Meetha, Kesar Pista Kulfi, Falooda, Cheesecake, Sizzling Brownie with Ice Cream, Rasgulla

# 11 + 2 + 7 = 20. But we have 20 current, remove 7 = 13, add 7 = 20. Wait: 11 match + 2 renamed = 13. Remove 6 (not 7) = 13. Add 7 = 20. Yes.

# Drinks:
# Current (20): Badam Milk, Blue Lagoon, Chocolate Milkshake, Cold Coffee, Cranberry Cooler,
# Fresh Lime Soda, Iced Tea, Mango Juice, Mango Lassi, Mango Milkshake, Masala Chaas,
# Mix Fruit Juice, Oreo Milkshake, Orange Juice, Pineapple Juice, Rose Falooda,
# Salted Lassi, Strawberry Milkshake, Sweet Lassi, Vanilla Milkshake, Virgin Mojito, Watermelon Juice
# Wait that's 21? Let me count again from the query output:
# Blue Lagoon, Chocolate Milkshake, Cold Coffee, Cranberry Cooler, Fresh Lime Soda,
# Iced Tea, Mango Lassi, Mango Milkshake, Masala Chaas, Mix Fruit Juice,
# Orange Juice, Oreo Milkshake, Pineapple Juice, Rose Falooda, Salted Lassi,
# Strawberry Milkshake, Sweet Lassi, Vanilla Milkshake, Virgin Mojito, Watermelon Juice
# That's 20. No Mango Juice, no Badam Milk in current.

# Required (20): Mango Lassi, Sweet Lassi, Salted Lassi, Rose Milk, Badam Milk,
# Masala Chaas, Fresh Lime Soda, Virgin Mojito, Blue Lagoon Mocktail,
# Watermelon Juice, Orange Juice, Pineapple Juice, Mixed Fruit Juice,
# Mango Milkshake, Strawberry Milkshake, Chocolate Milkshake, Oreo Milkshake,
# Cold Coffee, Iced Lemon Tea, Rose Falooda

# Exact matches (12): Mango Lassi, Sweet Lassi, Salted Lassi, Masala Chaas,
# Fresh Lime Soda, Virgin Mojito, Watermelon Juice, Orange Juice, Pineapple Juice,
# Mango Milkshake, Strawberry Milkshake, Chocolate Milkshake, Oreo Milkshake, Cold Coffee, Rose Falooda
# That's 15!

# Rename (3):
# Blue Lagoon -> Blue Lagoon Mocktail
# Mix Fruit Juice -> Mixed Fruit Juice
# Iced Tea -> Iced Lemon Tea

# Delete (2):
# Cranberry Cooler, Vanilla Milkshake

# Add (2):
# Rose Milk, Badam Milk

# 15 + 3 + 2 = 20. But we start with 20, remove 2 = 18, rename 3 (still 3 items), add 2 = 20. Wait:
# 15 exact matches stay
# 3 renamed (still 3 items, just different names)
# 2 deleted
# 2 added
# Total: 15 + 3 + 2 = 20. Perfect.

print("Plan confirmed!")