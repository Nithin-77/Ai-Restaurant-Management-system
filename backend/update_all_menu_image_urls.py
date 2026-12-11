#!/usr/bin/env python3
"""
Update all 80 menu records with unique, correct image URLs.
Each database item gets its own unique image file.
"""

import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from database import SessionLocal
from models import Menu

# Complete mapping: dish_name -> image_url
# Every menu item gets a unique, relevant photograph
IMAGE_MAPPING = {
    # Veg (20 items)
    "Vegetable Dum Biryani": "/images/menu/veg/veg-biryani.webp",
    "Paneer Butter Masala": "/images/menu/veg/paneer-butter-masala.webp",
    "Paneer Tikka Masala": "/images/menu/veg/paneer-tikka.webp",
    "Palak Paneer": "/images/menu/veg/palak-paneer.webp",
    "Vegetable Korma": "/images/menu/veg/vegetable-korma.webp",
    "Malai Kofta": "/images/menu/veg/malai-kofta.webp",
    "Chana Masala": "/images/menu/veg/chana-masala.webp",
    "Dal Makhani": "/images/menu/veg/dal-makhani.webp",
    "Vegetable Fried Rice": "/images/menu/veg/veg-fried-rice.webp",
    "Jeera Rice": "/images/menu/veg/jeera-rice.webp",
    "Veg Pulao": "/images/menu/veg/veg-pulao.webp",
    "Aloo Gobi": "/images/menu/veg/aloo-gobi.webp",
    "Bhindi Masala": "/images/menu/veg/bhindi-masala.webp",
    "Mushroom Masala": "/images/menu/veg/mushroom-masala.webp",
    "Kadai Paneer": "/images/menu/veg/kadai-paneer.webp",
    "Navratan Korma": "/images/menu/veg/navratan-korma.webp",
    "Paneer Bhurji": "/images/menu/veg/paneer-bhurji.webp",
    "Vegetable Jalfrezi": "/images/menu/veg/vegetable-jalfrezi.webp",
    "Corn Palak": "/images/menu/veg/corn-palak.webp",
    "Gobi Manchurian": "/images/menu/veg/gobi-manchurian.webp",
    # Non-Veg (20 items)
    "Hyderabadi Chicken Dum Biryani": "/images/menu/non-veg/chicken-biryani.webp",
    "Chicken Butter Masala": "/images/menu/non-veg/butter-chicken.webp",
    "Chicken Tikka Masala": "/images/menu/non-veg/chicken-tikka.webp",
    "Chicken Korma": "/images/menu/non-veg/chicken-korma.webp",
    "Chicken Chettinad": "/images/menu/non-veg/chicken-chettinad.webp",
    "Mutton Rogan Josh": "/images/menu/non-veg/mutton-curry.webp",
    "Mutton Biryani": "/images/menu/non-veg/mutton-biryani.webp",
    "Fish Curry": "/images/menu/non-veg/fish-curry.webp",
    "Prawn Masala": "/images/menu/non-veg/prawn-masala.webp",
    "Chicken 65": "/images/menu/non-veg/chicken-65.webp",
    "Tandoori Chicken": "/images/menu/non-veg/tandoori-chicken.webp",
    "Chicken Lollipop": "/images/menu/non-veg/chicken-lollipop.webp",
    "Mutton Kheema": "/images/menu/non-veg/mutton-kheema.webp",
    "Chicken Kolhapuri": "/images/menu/non-veg/chicken-kolhapuri.webp",
    "Amritsari Fish": "/images/menu/non-veg/amritsari-fish.webp",
    "Chicken Saagwala": "/images/menu/non-veg/chicken-saagwala.webp",
    "Egg Curry": "/images/menu/non-veg/egg-curry.webp",
    "Mutton Korma": "/images/menu/non-veg/mutton-korma.webp",
    "Chicken Vindaloo": "/images/menu/non-veg/chicken-vindaloo.webp",
    "Fish Tikka": "/images/menu/non-veg/fish-tikka.webp",
    # Desserts (20 items)
    "Gulab Jamun": "/images/menu/desserts/gulab-jamun.webp",
    "Rasmalai": "/images/menu/desserts/rasmalai.webp",
    "Kesar Kulfi": "/images/menu/desserts/kesar-kulfi.webp",
    "Gajar Ka Halwa": "/images/menu/desserts/gajar-ka-halwa.webp",
    "Shahi Tukda": "/images/menu/desserts/shahi-tukda.webp",
    "Kaju Katli": "/images/menu/desserts/kaju-katli.webp",
    "Rasgulla": "/images/menu/desserts/rasgulla.webp",
    "Mysore Pak": "/images/menu/desserts/mysore-pak.webp",
    "Phirni": "/images/menu/desserts/phirni.webp",
    "Jalebi": "/images/menu/desserts/jalebi.webp",
    "Malpua": "/images/menu/desserts/malpua.webp",
    "Kheer": "/images/menu/desserts/kheer.webp",
    "Sandesh": "/images/menu/desserts/sandesh.webp",
    "Cham Cham": "/images/menu/desserts/cham-cham.webp",
    "Peda": "/images/menu/desserts/peda.webp",
    "Modak": "/images/menu/desserts/modak.webp",
    "Besan Ladoo": "/images/menu/desserts/besan-ladoo.webp",
    "Coconut Barfi": "/images/menu/desserts/coconut-barfi.webp",
    "Anjeer Halwa": "/images/menu/desserts/anjeer-halwa.webp",
    "Chocolate Brownie": "/images/menu/desserts/chocolate-brownie.webp",
    # Cool Drinks (20 items)
    "Mango Lassi": "/images/menu/drinks/mango-lassi.webp",
    "Sweet Lassi": "/images/menu/drinks/sweet-lassi.webp",
    "Salted Lassi": "/images/menu/drinks/salted-lassi.webp",
    "Masala Chaas": "/images/menu/drinks/masala-chaas.webp",
    "Fresh Lime Soda": "/images/menu/drinks/fresh-lime-soda.webp",
    "Watermelon Juice": "/images/menu/drinks/watermelon-juice.webp",
    "Orange Juice": "/images/menu/drinks/orange-juice.webp",
    "Pineapple Juice": "/images/menu/drinks/pineapple-juice.webp",
    "Mix Fruit Juice": "/images/menu/drinks/mix-fruit-juice.webp",
    "Cold Coffee": "/images/menu/drinks/cold-coffee.webp",
    "Chocolate Milkshake": "/images/menu/drinks/chocolate-milkshake.webp",
    "Strawberry Milkshake": "/images/menu/drinks/strawberry-milkshake.webp",
    "Vanilla Milkshake": "/images/menu/drinks/vanilla-milkshake.webp",
    "Oreo Milkshake": "/images/menu/drinks/oreo-milkshake.webp",
    "Mango Milkshake": "/images/menu/drinks/mango-milkshake.webp",
    "Virgin Mojito": "/images/menu/drinks/mojito.webp",
    "Blue Lagoon": "/images/menu/drinks/blue-lagoon.webp",
    "Cranberry Cooler": "/images/menu/drinks/cranberry-cooler.webp",
    "Iced Tea": "/images/menu/drinks/iced-tea.webp",
    "Rose Falooda": "/images/menu/drinks/rose-falooda.webp",
}


def main():
    db = SessionLocal()
    try:
        items = db.query(Menu).all()
        print(f"Found {len(items)} menu items in database")

        updated = 0
        not_found = 0

        for item in items:
            if item.name in IMAGE_MAPPING:
                new_url = IMAGE_MAPPING[item.name]
                if item.image_url != new_url:
                    item.image_url = new_url
                    updated += 1
                    print(f"  UPDATED: {item.name} -> {new_url}")
                else:
                    print(f"  OK: {item.name} -> {new_url} (already correct)")
            else:
                not_found += 1
                print(f"  MISSING MAPPING: {item.name} -> {item.image_url}")

        db.commit()
        print(f"\nSummary:")
        print(f"  Updated: {updated}")
        print(f"  Already correct: {len(items) - updated - not_found}")
        print(f"  Missing mapping: {not_found}")
        print(f"  Total: {len(items)}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
