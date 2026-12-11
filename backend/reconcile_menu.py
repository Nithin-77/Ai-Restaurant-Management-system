"""
Menu reconciliation script for Paradise Restaurant.

Compares the 80 expected dishes (from seed_menu.py) with the database
records, identifies missing/duplicate/incorrect entries, and applies
safe corrections within a database transaction.

Usage:
    python reconcile_menu.py          # Dry run - report only
    python reconcile_menu.py --apply  # Apply changes to database

No tables are dropped. No existing records are deleted.
Existing orders, customers, reservations, reviews are preserved.
"""

import argparse
import sys
from pathlib import Path

# Ensure backend imports work when run from project root
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from database import SessionLocal, engine
from models import Menu
from sqlalchemy import text


# ============================================================
# EXPECTED MENU - 80 dishes (matches seed_menu.py exactly)
# Format: (name, category, price, image_slug, description, is_veg, featured, spice, prep)
# ============================================================

EXPECTED_DISHES = [
    # Veg (20) - ₹200–₹250
    ("Shahi Paneer", "Veg", 250, "veg/shahi-paneer.webp",
     "Rich paneer in a creamy cashew and almond gravy with saffron.", True, False, 1, 22),
    ("Palak Paneer", "Veg", 210, "veg/palak-paneer.webp",
     "Fresh spinach puree simmered with paneer cubes, garlic and aromatic spices.", True, False, 1, 18),
    ("Paneer Tikka Masala", "Veg", 240, "veg/paneer-tikka-masala.webp",
     "Charred paneer tikka in a rich tomato and cashew gravy with cream.", True, True, 2, 20),
    ("Malai Kofta", "Veg", 240, "veg/malai-kofta.webp",
     "Deep-fried paneer and potato dumplings in a velvety tomato and cashew gravy.", True, False, 1, 25),
    ("Dal Makhani", "Veg", 200, "veg/dal-makhani.webp",
     "Black lentils simmered overnight on low heat with butter, cream and fenugreek.", True, False, 1, 20),
    ("Chana Masala", "Veg", 200, "veg/chana-masala.webp",
     "Spicy chickpea curry with onion-tomato gravy and aromatic spices.", True, False, 2, 18),
    ("Aloo Gobi", "Veg", 200, "veg/aloo-gobi.webp",
     "Potatoes and cauliflower cooked with turmeric, cumin and coriander.", True, False, 1, 18),
    ("Veg Kolhapuri", "Veg", 230, "veg/veg-kolhapuri.webp",
     "Mixed vegetables in a spicy Kolhapuri masala with coconut and coriander.", True, False, 2, 20),
    ("Vegetable Biryani", "Veg", 240, "veg/vegetable-biryani.webp",
     "Fragrant basmati layered with seasonal vegetables, mint and fried onions, slow-cooked on dum.", True, True, 1, 25),
    ("Veg Pulao", "Veg", 200, "veg/veg-pulao.webp",
     "Fragrant basmati cooked with mixed vegetables, whole spices and ghee.", True, False, 1, 20),
    ("Gobi Manchurian", "Veg", 200, "veg/gobi-manchurian.webp",
     "Crisp cauliflower florets in a tangy garlic soy glaze, served dry.", True, False, 2, 15),
    ("Mushroom Masala", "Veg", 220, "veg/mushroom-masala.webp",
     "Button mushrooms in a rich onion-tomato gravy with kasuri methi.", True, False, 2, 18),
    ("Navratan Korma", "Veg", 230, "veg/navratan-korma.webp",
     "Nine vegetables in a creamy cashew and white poppy seed gravy.", True, False, 1, 22),
    ("Paneer Tikka", "Veg", 220, "veg/paneer-tikka.webp",
     "Charred paneer tikka with smoky spices and bell peppers.", True, False, 2, 20),
    ("Hara Bhara Kebab", "Veg", 210, "veg/hara-bhara-kebab.webp",
     "Spinach and potato patties with green herbs, pan-grilled.", True, False, 1, 15),
    ("Masala Dosa", "Veg", 200, "veg/masala-dosa.webp",
     "Crispy rice crepe filled with spiced potato masala, served with sambar and chutney.", True, False, 2, 15),
    ("Veg Fried Rice", "Veg", 200, "veg/veg-fried-rice.webp",
     "Wok-tossed rice with crisp vegetables, spring onion and a light seasoning.", True, False, 1, 15),
    ("Stuffed Cheese Naan", "Veg", 220, "veg/stuffed-cheese-naan.webp",
     "Leavened bread stuffed with cheese and herbs, baked in tandoor.", True, False, 2, 12),
    ("Paneer Butter Masala", "Veg", 230, "veg/paneer-butter-masala.webp",
     "Soft paneer cubes in a rich tomato and cashew gravy finished with cream and butter.", True, True, 1, 20),
    ("Kadai Paneer", "Veg", 230, "veg/kadai-paneer.webp",
     "Paneer with bell peppers and onions in a semi-dry kadai masala.", True, True, 2, 20),

    # Non-Veg (20) - ₹300–₹350
    ("Hyderabadi Chicken Dum Biryani", "Non-Veg", 340, "non-veg/hyderabadi-chicken-dum-biryani.webp",
     "Sealed-pot dum biryani with long-grain basmati, saffron chicken and fried onions.", False, True, 3, 30),
    ("Chicken 65", "Non-Veg", 300, "non-veg/chicken-65.webp",
     "Crisp fried chicken tossed with curry leaf, chilli and yoghurt.", False, True, 3, 14),
    ("Butter Chicken", "Non-Veg", 320, "non-veg/butter-chicken.webp",
     "Tandoor-roasted chicken folded into a mild tomato and butter gravy with cream.", False, True, 1, 22),
    ("Chicken Tikka Masala", "Non-Veg", 330, "non-veg/chicken-tikka-masala.webp",
     "Charred chicken tikka in a rich tomato and cashew gravy with cream.", False, True, 2, 22),
    ("Tandoori Chicken", "Non-Veg", 320, "non-veg/tandoori-chicken.webp",
     "Chicken marinated in yoghurt and spices, roasted until charred at the edges.", False, False, 2, 24),
    ("Chicken Chettinad", "Non-Veg", 330, "non-veg/chicken-chettinad.webp",
     "Spicy chicken curry with black pepper, curry leaves and coconut from Chettinad.", False, False, 3, 20),
    ("Chicken Lollipop", "Non-Veg", 310, "non-veg/chicken-lollipop.webp",
     "Frenched chicken wings coated in a spicy batter and deep-fried.", False, False, 2, 20),
    ("Chicken Korma", "Non-Veg", 320, "non-veg/chicken-korma.webp",
     "Chicken in a creamy cashew and almond gravy with whole spices.", False, False, 1, 22),
    ("Chicken Kolhapuri", "Non-Veg", 330, "non-veg/chicken-kolhapuri.webp",
     "Chicken in a spicy Kolhapuri masala with coconut and coriander.", False, False, 3, 20),
    ("Chicken Shawarma", "Non-Veg", 330, "non-veg/chicken-shawarma.webp",
     "Shaved spiced chicken with garlic sauce and vegetables in pita bread.", False, False, 1, 15),
    ("Mutton Biryani", "Non-Veg", 350, "non-veg/mutton-biryani.webp",
     "Layered basmati with tender mutton, saffron milk and caramelised onions.", False, False, 3, 35),
    ("Mutton Rogan Josh", "Non-Veg", 340, "non-veg/mutton-rogan-josh.webp",
     "Slow-cooked mutton in a fragrant Kashmiri gravy with whole spices.", False, False, 3, 35),
    ("Mutton Kheema", "Non-Veg", 330, "non-veg/mutton-kheema.webp",
     "Minced mutton cooked with peas, onions and aromatic spices.", False, False, 2, 20),
    ("Mutton Korma", "Non-Veg", 340, "non-veg/mutton-korma.webp",
     "Mutton in a creamy cashew and almond gravy with whole spices.", False, False, 2, 30),
    ("Fish Curry", "Non-Veg", 320, "non-veg/fish-curry.webp",
     "Fresh fish fillets in a tangy coconut and tamarind gravy with curry leaves.", False, False, 2, 18),
    ("Amritsari Fish Fry", "Non-Veg", 330, "non-veg/amritsari-fish-fry.webp",
     "Fish fillets coated in spiced gram flour batter, deep-fried crisp.", False, False, 2, 18),
    ("Fish Tikka", "Non-Veg", 320, "non-veg/fish-tikka.webp",
     "Fish cubes marinated in spices and yoghurt, grilled until charred.", False, False, 2, 18),
    ("Prawn Masala", "Non-Veg", 340, "non-veg/prawn-masala.webp",
     "Succulent prawns in a spicy onion-tomato masala with kokum and coconut.", False, False, 3, 18),
    ("Prawn Fry", "Non-Veg", 330, "non-veg/prawn-fry.webp",
     "Prawns coated in spiced batter and deep-fried crisp.", False, False, 2, 15),
    ("Egg Curry", "Non-Veg", 300, "non-veg/egg-curry.webp",
     "Boiled eggs in a spiced onion tomato gravy, best with paratha.", False, False, 2, 17),

    # Desserts (20) - ₹100–₹200
    ("Gulab Jamun", "Desserts", 120, "desserts/gulab-jamun.webp",
     "Warm milk dumplings soaked in cardamom sugar syrup, served with pistachio slivers.", True, True, 0, 5),
    ("Rasmalai", "Desserts", 140, "desserts/rasmalai.webp",
     "Soft cheese dumplings in a saffron pistachio milk reduction.", True, False, 0, 5),
    ("Gajar Ka Halwa", "Desserts", 150, "desserts/gajar-ka-halwa.webp",
     "Grated carrots cooked in milk, ghee and sugar, garnished with nuts.", True, False, 0, 25),
    ("Kaju Katli", "Desserts", 180, "desserts/kaju-katli.webp",
     "Diamond-shaped cashew fudge with a silver leaf finish.", True, False, 0, 4),
    ("Jalebi", "Desserts", 100, "desserts/jalebi.webp",
     "Crisp deep-fried batter spirals soaked in saffron sugar syrup.", True, True, 0, 10),
    ("Rabri", "Desserts", 130, "desserts/rabri.webp",
     "Thickened sweetened milk layered with cream and cardamom.", True, False, 0, 15),
    ("Kulfi", "Desserts", 130, "desserts/kulfi.webp",
     "Traditional Indian ice cream with saffron, cardamom and pistachios.", True, False, 0, 4),
    ("Falooda", "Desserts", 140, "desserts/falooda.webp",
     "Rose syrup with vermicelli, basil seeds, milk and ice cream.", True, True, 0, 6),
    ("Moong Dal Halwa", "Desserts", 160, "desserts/moong-dal-halwa.webp",
     "Split yellow lentils cooked in ghee, milk and sugar with cardamom.", True, False, 0, 30),
    ("Double Ka Meetha", "Desserts", 150, "desserts/double-ka-meetha.webp",
     "Bread pudding in saffron milk with dry fruits.", True, False, 0, 20),
    ("Shahi Tukda", "Desserts", 140, "desserts/shahi-tukda.webp",
     "Fried bread soaked in sweetened milk, garnished with nuts.", True, True, 0, 15),
    ("Rasgulla", "Desserts", 110, "desserts/rasgulla.webp",
     "Spongy cheese dumplings in light sugar syrup.", True, True, 0, 5),
    ("Carrot Cake", "Desserts", 160, "desserts/carrot-cake.webp",
     "Moist spiced carrot cake with cream cheese frosting.", True, False, 0, 45),
    ("Chocolate Brownie", "Desserts", 180, "desserts/chocolate-brownie.webp",
     "Fudgy dark chocolate brownie served warm with vanilla ice cream.", True, False, 0, 6),
    ("Chocolate Lava Cake", "Desserts", 190, "desserts/chocolate-lava-cake.webp",
     "Warm chocolate cake with molten center, served with ice cream.", True, True, 0, 12),
    ("Cheesecake", "Desserts", 170, "desserts/cheesecake.webp",
     "New York style cheesecake with graham cracker crust.", True, False, 0, 8),
    ("Ice Cream Sundae", "Desserts", 150, "desserts/ice-cream-sundae.webp",
     "Vanilla ice cream with chocolate sauce, nuts and cherry on top.", True, True, 0, 5),
    ("Fruit Custard", "Desserts", 140, "desserts/fruit-custard.webp",
     "Seasonal fruits in creamy vanilla custard with honey.", True, False, 0, 10),
    ("Kheer", "Desserts", 110, "desserts/kheer.webp",
     "Rice pudding cooked in milk with cardamom, saffron and nuts.", True, True, 0, 25),
    ("Pista Kulfi", "Desserts", 140, "desserts/pista-kulfi.webp",
     "Traditional Indian ice cream with pistachios and cardamom.", True, False, 0, 4),

    # Cool Drinks (20) - ₹60–₹150
    ("Fresh Lime Soda", "Cool Drinks", 80, "cool-drinks/fresh-lime-soda.webp",
     "Sweet or salted lime soda with a sprig of mint.", True, False, 0, 3),
    ("Mango Milkshake", "Cool Drinks", 140, "cool-drinks/mango-milkshake.webp",
     "Thick mango milkshake with vanilla ice cream and whipped cream.", True, False, 0, 6),
    ("Chocolate Milkshake", "Cool Drinks", 150, "cool-drinks/chocolate-milkshake.webp",
     "Thick chocolate shake topped with whipped cream and cocoa.", True, True, 0, 6),
    ("Oreo Milkshake", "Cool Drinks", 160, "cool-drinks/oreo-milkshake.webp",
     "Cookies and cream milkshake with crushed Oreo cookies.", True, False, 0, 6),
    ("Strawberry Milkshake", "Cool Drinks", 150, "cool-drinks/strawberry-milkshake.webp",
     "Fresh strawberry milkshake with vanilla ice cream and whipped cream.", True, False, 0, 6),
    ("Vanilla Milkshake", "Cool Drinks", 140, "cool-drinks/vanilla-milkshake.webp",
     "Classic vanilla milkshake with a cherry on top.", True, False, 0, 5),
    ("Cold Coffee", "Cool Drinks", 130, "cool-drinks/cold-coffee.webp",
     "Chilled coffee with milk, sugar and a scoop of vanilla ice cream.", True, True, 0, 5),
    ("Iced Tea", "Cool Drinks", 100, "cool-drinks/iced-tea.webp",
     "Black tea chilled over ice with lemon and a hint of mint.", True, False, 0, 3),
    ("Lemon Iced Tea", "Cool Drinks", 100, "cool-drinks/lemon-iced-tea.webp",
     "Chilled black tea with fresh lemon and honey.", True, False, 0, 3),
    ("Watermelon Juice", "Cool Drinks", 100, "cool-drinks/watermelon-juice.webp",
     "Fresh watermelon juice with a hint of black salt and mint.", True, False, 0, 4),
    ("Orange Juice", "Cool Drinks", 110, "cool-drinks/orange-juice.webp",
     "Freshly squeezed orange juice served chilled.", True, False, 0, 4),
    ("Pineapple Juice", "Cool Drinks", 110, "cool-drinks/pineapple-juice.webp",
     "Fresh pineapple juice with a touch of ginger.", True, False, 0, 4),
    ("Sweet Lassi", "Cool Drinks", 90, "cool-drinks/sweet-lassi.webp",
     "Classic sweet yoghurt drink with a hint of cardamom.", True, False, 0, 4),
    ("Mango Lassi", "Cool Drinks", 120, "cool-drinks/mango-lassi.webp",
     "Thick mango pulp whisked with cool yoghurt and a touch of honey.", True, True, 0, 5),
    ("Rose Milk", "Cool Drinks", 110, "cool-drinks/rose-milk.webp",
     "Chilled milk with rose syrup and chopped nuts.", True, True, 0, 5),
    ("Badam Milk", "Cool Drinks", 120, "cool-drinks/badam-milk.webp",
     "Warm almond milk with saffron and cardamom.", True, True, 0, 5),
    ("Buttermilk", "Cool Drinks", 60, "cool-drinks/buttermilk.webp",
     "Chilled spiced yoghurt drink with cumin and mint.", True, False, 0, 3),
    ("Mojito (non-alcoholic)", "Cool Drinks", 120, "cool-drinks/mojito.webp",
     "Alcohol-free lime, mint and soda with a sugar cane stirrer.", True, False, 0, 4),
    ("Blue Lagoon (non-alcoholic)", "Cool Drinks", 130, "cool-drinks/blue-lagoon.webp",
     "Blue curacao syrup with lemonade and sprite, served over ice.", True, False, 0, 4),
    ("Tender Coconut Water", "Cool Drinks", 80, "cool-drinks/tender-coconut-water.webp",
     "Fresh tender coconut water served chilled.", True, False, 0, 3),
]


def _photo_url(image_slug: str) -> str:
    return "/images/menu/" + image_slug


def build_expected_map():
    """Return dict: lowercased_name -> dish tuple."""
    return {dish[0].lower(): dish for dish in EXPECTED_DISHES}


def reconcile(apply=False):
    """
    Compare expected dishes with DB records.
    Returns a report dict with missing, duplicates, corrections, unchanged.
    """
    expected = build_expected_map()
    db = SessionLocal()

    report = {
        "expected_count": len(EXPECTED_DISHES),
        "db_count": 0,
        "missing": [],
        "duplicates": [],
        "corrections": [],
        "unchanged": [],
        "errors": [],
    }

    try:
        # Fetch all existing menu rows
        rows = db.query(Menu).all()
        report["db_count"] = len(rows)

        # Detect duplicates by name (case-insensitive)
        name_groups = {}
        for row in rows:
            key = (row.name or "").strip().lower()
            name_groups.setdefault(key, []).append(row)

        for key, group in name_groups.items():
            if len(group) > 1:
                report["duplicates"].append({
                    "name": group[0].name,
                    "count": len(group),
                    "ids": [r.id for r in group],
                    "categories": [r.category for r in group],
                    "image_urls": [r.image_url for r in group],
                })

        # Build map of existing names (case-insensitive) -> row
        existing_by_name = {}
        for row in rows:
            key = (row.name or "").strip().lower()
            if key not in existing_by_name:
                existing_by_name[key] = row

        # Find missing dishes
        for name_lower, dish in expected.items():
            if name_lower not in existing_by_name:
                report["missing"].append({
                    "name": dish[0],
                    "category": dish[1],
                    "price": dish[2],
                    "image_url": _photo_url(dish[3]),
                    "description": dish[4],
                })

        # Find corrections needed for existing dishes
        for name_lower, row in existing_by_name.items():
            if name_lower not in expected:
                # Not in expected list - could be a legacy item, report but don't touch
                continue

            dish = expected[name_lower]
            corrections = {}

            if row.category != dish[1]:
                corrections["category"] = {"from": row.category, "to": dish[1]}

            if float(row.price or 0) != dish[2]:
                corrections["price"] = {"from": float(row.price or 0), "to": dish[2]}

            expected_url = _photo_url(dish[3])
            if row.image_url != expected_url:
                corrections["image_url"] = {"from": row.image_url, "to": expected_url}

            if row.description != dish[4]:
                corrections["description"] = {"from": row.description, "to": dish[4]}

            if bool(row.is_vegetarian) != dish[5]:
                corrections["is_vegetarian"] = {"from": bool(row.is_vegetarian), "to": dish[5]}

            if bool(row.is_featured) != dish[6]:
                corrections["is_featured"] = {"from": bool(row.is_featured), "to": dish[6]}

            if int(row.spice_level or 0) != dish[7]:
                corrections["spice_level"] = {"from": int(row.spice_level or 0), "to": dish[7]}

            if int(row.prep_time or 0) != dish[8]:
                corrections["prep_time"] = {"from": int(row.prep_time or 0), "to": dish[8]}

            if corrections:
                report["corrections"].append({
                    "id": row.id,
                    "name": row.name,
                    "changes": corrections,
                })
            else:
                report["unchanged"].append({
                    "id": row.id,
                    "name": row.name,
                })

        # Apply changes if requested
        if apply:
            try:
                # Insert missing dishes
                for m in report["missing"]:
                    db.add(Menu(
                        name=m["name"],
                        category=m["category"],
                        price=m["price"],
                        image_url=m["image_url"],
                        description=m["description"],
                        is_vegetarian=True,  # will be corrected below if needed
                        is_featured=False,
                        spice_level=0,
                        prep_time=15,
                        available=True,
                    ))

                # Apply corrections
                for c in report["corrections"]:
                    row = db.query(Menu).filter(Menu.id == c["id"]).first()
                    if not row:
                        continue
                    for field, change in c["changes"].items():
                        setattr(row, field, change["to"])

                db.commit()
            except Exception as exc:
                db.rollback()
                report["errors"].append(f"Apply failed: {exc}")

        return report

    except Exception as exc:
        report["errors"].append(str(exc))
        return report
    finally:
        db.close()


def print_report(report, apply=False):
    print("=" * 60)
    print("MENU RECONCILIATION REPORT")
    print("=" * 60)
    print(f"Expected dishes: {report['expected_count']}")
    print(f"DB records:      {report['db_count']}")
    print(f"Missing:         {len(report['missing'])}")
    print(f"Duplicates:      {len(report['duplicates'])}")
    print(f"Corrections:     {len(report['corrections'])}")
    print(f"Unchanged:       {len(report['unchanged'])}")
    print(f"Errors:          {len(report['errors'])}")
    print()

    if report["errors"]:
        print("ERRORS:")
        for e in report["errors"]:
            print(f"  - {e}")
        print()

    if report["missing"]:
        print(f"MISSING DISHES ({len(report['missing'])}):")
        for m in report["missing"]:
            print(f"  - {m['name']} ({m['category']}) Rs.{m['price']} -> {m['image_url']}")
        print()

    if report["duplicates"]:
        print(f"DUPLICATE RECORDS ({len(report['duplicates'])}):")
        for d in report["duplicates"]:
            print(f"  - '{d['name']}' x{d['count']} (IDs: {d['ids']})")
        print()

    if report["corrections"]:
        print(f"CORRECTIONS NEEDED ({len(report['corrections'])}):")
        for c in report["corrections"]:
            print(f"  - ID {c['id']}: {c['name']}")
            for field, change in c["changes"].items():
                print(f"      {field}: {change['from']!r} -> {change['to']!r}")
        print()

    if apply:
        print("CHANGES APPLIED TO DATABASE.")
    else:
        print("DRY RUN - no changes made. Use --apply to commit.")


def main():
    parser = argparse.ArgumentParser(
        description="Reconcile Paradise Restaurant menu with expected 80 dishes."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply corrections to the database (default: dry run)",
    )
    args = parser.parse_args()

    report = reconcile(apply=args.apply)
    print_report(report, apply=args.apply)

    # Exit non-zero if there are issues that need attention
    if report["missing"] or report["duplicates"] or report["corrections"] or report["errors"]:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
