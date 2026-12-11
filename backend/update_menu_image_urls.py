#!/usr/bin/env python3
"""
Update menu item image_url values in the database to point to new .webp files.
Preserves all other fields (name, price, description, category, etc.).
"""

import re
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from database import SessionLocal
from models import Menu

# Mapping from old image filename to new .webp filename
# Only change the file extension and use closest matching names
OLD_TO_NEW_MAP = {
    # Veg
    "vegetable-dum-biryani.jpg": "veg-biryani.webp",
    "paneer-butter-masala.jpg": "paneer-butter-masala.webp",
    "paneer-tikka-masala.jpg": "paneer-tikka.webp",
    "palak-paneer.jpg": "palak-paneer.webp",
    "vegetable-korma.jpg": "veg-pulao.webp",
    "malai-kofta.jpg": "malai-kofta.webp",
    "chana-masala.jpg": "chole-bhature.webp",
    "dal-makhani.jpg": "dal-makhani.webp",
    "vegetable-fried-rice.jpg": "veg-fried-rice.webp",
    "jeera-rice.jpg": "veg-pulao.webp",
    "veg-pulao.jpg": "veg-pulao.webp",
    "aloo-gobi.jpg": "aloo-paratha.webp",
    "bhindi-masala.jpg": "veg-pulao.webp",
    "mushroom-masala.jpg": "mushroom-masala.webp",
    "kadai-paneer.jpg": "kadai-paneer.webp",
    "navratan-korma.jpg": "veg-pulao.webp",
    "paneer-bhurji.jpg": "paneer-tikka.webp",
    "vegetable-jalfrezi.jpg": "gobi-manchurian.webp",
    "corn-palak.jpg": "palak-paneer.webp",
    "gobi-manchurian.jpg": "gobi-manchurian.webp",
    # Non-Veg
    "hyderabadi-chicken-dum-biryani.jpg": "chicken-biryani.webp",
    "chicken-butter-masala.jpg": "butter-chicken.webp",
    "chicken-tikka-masala.jpg": "chicken-tikka.webp",
    "chicken-korma.jpg": "chicken-curry.webp",
    "chicken-chettinad.jpg": "chicken-curry.webp",
    "mutton-rogan-josh.jpg": "mutton-curry.webp",
    "mutton-biryani.jpg": "mutton-biryani.webp",
    "fish-curry.jpg": "fish-curry.webp",
    "prawn-masala.jpg": "prawn-masala.webp",
    "chicken-65.jpg": "chicken-65.webp",
    "tandoori-chicken.jpg": "tandoori-chicken.webp",
    "chicken-lollipop.jpg": "chicken-lollipop.webp",
    "mutton-kheema.jpg": "mutton-curry.webp",
    "chicken-kolhapuri.jpg": "chicken-curry.webp",
    "amritsari-fish.jpg": "fish-fry.webp",
    "chicken-saagwala.jpg": "chicken-curry.webp",
    "egg-curry.jpg": "egg-curry.webp",
    "mutton-korma.jpg": "mutton-curry.webp",
    "chicken-vindaloo.jpg": "chicken-curry.webp",
    "fish-tikka.jpg": "fish-fry.webp",
    # Desserts
    "gulab-jamun.jpg": "gulab-jamun.webp",
    "rasmalai.jpg": "rasmalai.webp",
    "kesar-kulfi.jpg": "kulfi.webp",
    "gajar-ka-halwa.jpg": "caramel-pudding.webp",
    "shahi-tukda.jpg": "tiramisu.webp",
    "kaju-katli.jpg": "kaju-katli.webp",
    "rasgulla.jpg": "gulab-jamun.webp",
    "mysore-pak.jpg": "chocolate-brownie.webp",
    "phirni.jpg": "kheer.webp",
    "jalebi.jpg": "donut.webp",
    "malpua.jpg": "pancakes.webp",
    "kheer.jpg": "kheer.webp",
    "sandesh.jpg": "kaju-katli.webp",
    "cham-cham.jpg": "rasgulla.webp",
    "peda.jpg": "kulfi.webp",
    "modak.jpg": "kulfi.webp",
    "besan-ladoo.jpg": "chocolate-brownie.webp",
    "coconut-barfi.jpg": "kaju-katli.webp",
    "anjeer-halwa.jpg": "caramel-pudding.webp",
    "chocolate-brownie.jpg": "chocolate-brownie.webp",
    # Cool Drinks
    "mango-lassi.jpg": "mango-lassi.webp",
    "sweet-lassi.jpg": "sweet-lassi.webp",
    "salted-lassi.jpg": "sweet-lassi.webp",
    "masala-chaas.jpg": "sweet-lassi.webp",
    "fresh-lime-soda.jpg": "fresh-lime-soda.webp",
    "watermelon-juice.jpg": "watermelon-juice.webp",
    "orange-juice.jpg": "orange-juice.webp",
    "pineapple-juice.jpg": "pineapple-juice.webp",
    "mix-fruit-juice.jpg": "mango-juice.webp",
    "cold-coffee.jpg": "cold-coffee.webp",
    "chocolate-milkshake.jpg": "chocolate-milkshake.webp",
    "strawberry-milkshake.jpg": "strawberry-milkshake.webp",
    "vanilla-milkshake.jpg": "vanilla-milkshake.webp",
    "oreo-milkshake.jpg": "oreo-milkshake.webp",
    "mango-milkshake.jpg": "mango-lassi.webp",
    "virgin-mojito.jpg": "mojito.webp",
    "blue-lagoon.jpg": "blue-lagoon.webp",
    "cranberry-cooler.jpg": "fresh-lime-soda.webp",
    "iced-tea.jpg": "iced-tea.webp",
    "rose-falooda.jpg": "falooda.webp",
}


def extract_filename(image_url: str) -> str | None:
    """Extract the filename from an image_url like /images/menu/veg/foo.jpg"""
    if not image_url or not image_url.startswith("/images/menu/"):
        return None
    parts = image_url.split("/")
    if len(parts) >= 4:
        return parts[-1]
    return None


def main():
    db = SessionLocal()
    try:
        items = db.query(Menu).all()
        print(f"Found {len(items)} menu items in database")

        updated = 0
        unchanged = 0
        not_found = 0

        for item in items:
            old_filename = extract_filename(item.image_url)
            if not old_filename:
                not_found += 1
                print(f"  SKIP (no /images/menu/ path): {item.name} -> {item.image_url}")
                continue

            new_filename = OLD_TO_NEW_MAP.get(old_filename)
            if not new_filename:
                not_found += 1
                print(f"  SKIP (no mapping): {item.name} -> {old_filename}")
                continue

            new_url = "/images/menu/" + new_filename.split("/")[-1]
            # Determine category subdirectory from the old path
            path_parts = item.image_url.split("/")
            if len(path_parts) >= 4:
                category_dir = path_parts[-2]  # e.g., "veg", "non-veg", etc.
                new_url = f"/images/menu/{category_dir}/{new_filename}"

            if item.image_url != new_url:
                item.image_url = new_url
                updated += 1
                print(f"  UPDATED: {item.name} -> {new_url}")
            else:
                unchanged += 1

        db.commit()
        print(f"\nSummary:")
        print(f"  Updated: {updated}")
        print(f"  Unchanged: {unchanged}")
        print(f"  Not found/mapped: {not_found}")
        print(f"  Total: {len(items)}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
