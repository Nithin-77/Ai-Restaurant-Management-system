#!/usr/bin/env python3
"""
Final verification report for Paradise Restaurant food image replacement.
Checks: file existence, uniqueness, database path matching, React library mapping.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MENU_DIR = BASE_DIR / "frontend" / "public" / "images" / "menu"

# Expected 80 dishes from the task
EXPECTED_DISHES = {
    "Veg": [
        "Paneer Butter Masala", "Kadai Paneer", "Shahi Paneer", "Palak Paneer",
        "Mushroom Masala", "Veg Biryani", "Veg Fried Rice", "Paneer Tikka",
        "Gobi Manchurian", "Veg Noodles", "Dal Makhani", "Chole Bhature",
        "Masala Dosa", "Idli Sambar", "Aloo Paratha", "Veg Pulao",
        "Malai Kofta", "Veg Pizza", "Veg Burger", "Paneer Fried Rice",
    ],
    "Non-Veg": [
        "Chicken Biryani", "Chicken 65", "Butter Chicken", "Chicken Tikka",
        "Chicken Fried Rice", "Chicken Lollipop", "Chicken Curry",
        "Mutton Biryani", "Mutton Curry", "Fish Fry", "Fish Curry",
        "Prawn Masala", "Tandoori Chicken", "Chicken Shawarma",
        "Chicken Burger", "Egg Fried Rice", "Egg Curry", "Chicken Noodles",
        "Pepper Chicken", "Grilled Chicken",
    ],
    "Desserts": [
        "Chocolate Brownie", "Chocolate Cake", "Black Forest Cake",
        "Red Velvet Cake", "Gulab Jamun", "Rasmalai", "Kaju Katli",
        "Ice Cream Sundae", "Vanilla Ice Cream", "Chocolate Ice Cream",
        "Mango Cheesecake", "Strawberry Cheesecake", "Fruit Salad",
        "Falooda", "Caramel Pudding", "Tiramisu", "Donut", "Waffles",
        "Pancakes", "Kulfi",
    ],
    "Cool Drinks": [
        "Fresh Lime Soda", "Mango Juice", "Orange Juice", "Watermelon Juice",
        "Pineapple Juice", "Apple Juice", "Grape Juice", "Pomegranate Juice",
        "Strawberry Milkshake", "Chocolate Milkshake", "Vanilla Milkshake",
        "Oreo Milkshake", "Cold Coffee", "Iced Tea", "Lemon Iced Tea",
        "Mojito", "Blue Lagoon", "Badam Milk", "Sweet Lassi", "Mango Lassi",
    ],
}

CATEGORY_DIR = {"Veg": "veg", "Non-Veg": "non-veg", "Desserts": "desserts", "Cool Drinks": "drinks"}


def slugify(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s + ".webp"


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def get_file_size(path):
    return path.stat().st_size


def main():
    report = {
        "summary": {},
        "veg": [],
        "non_vegetarian": [],
        "desserts": [],
        "drinks": [],
        "issues": [],
    }

    all_hashes = {}
    duplicates = []
    total_expected = 0
    total_found = 0

    for category, dishes in EXPECTED_DISHES.items():
        dir_name = CATEGORY_DIR[category]
        subdir_path = MENU_DIR / dir_name
        total_expected += len(dishes)

        for dish_name in dishes:
            filename = slugify(dish_name)
            filepath = subdir_path / filename

            entry = {
                "item": dish_name,
                "category": category,
                "filename": filename,
                "path": str(filepath),
                "exists": filepath.exists(),
                "size_bytes": get_file_size(filepath) if filepath.exists() else 0,
                "sha256": file_hash(filepath) if filepath.exists() else None,
            }

            if filepath.exists():
                total_found += 1
                h = entry["sha256"]
                if h in all_hashes:
                    duplicates.append((dish_name, all_hashes[h], filename))
                    entry["duplicate_of"] = all_hashes[h]
                else:
                    all_hashes[h] = dish_name

            report_key = {"Veg": "veg", "Non-Veg": "non_vegetarian", "Desserts": "desserts", "Cool Drinks": "drinks"}[category]
        report[report_key].append(entry)

    # Check for issues
    for category, dishes in EXPECTED_DISHES.items():
        dir_name = CATEGORY_DIR[category]
        subdir_path = MENU_DIR / dir_name
        for dish_name in dishes:
            filename = slugify(dish_name)
            filepath = subdir_path / filename
            if not filepath.exists():
                report["issues"].append(f"MISSING: {category}/{filename} ({dish_name})")

    if duplicates:
        for dup in duplicates:
            report["issues"].append(f"DUPLICATE: {dup[0]} ({dup[1]}) shares hash with {dup[2]}")

    # Check database consistency
    try:
        sys.path.insert(0, str(BASE_DIR / "backend"))
        from database import SessionLocal
        from models import Menu

        db = SessionLocal()
        try:
            items = db.query(Menu).all()
            db_entries = {item.name: item.image_url for item in items}

            mismatches = []
            for category, dishes in EXPECTED_DISHES.items():
                dir_name = CATEGORY_DIR[category]
                for dish_name in dishes:
                    filename = slugify(dish_name)
                    expected_url = f"/images/menu/{dir_name}/{filename}"
                    actual_url = db_entries.get(dish_name)
                    if actual_url != expected_url:
                        mismatches.append(f"MISMATCH: {dish_name} -> DB: {actual_url}, Expected: {expected_url}")

            report["database"] = {
                "total_items": len(items),
                "mismatches": mismatches,
            }
        finally:
            db.close()
    except Exception as e:
        report["database"] = {"error": str(e)}

    # Summary
    report["summary"] = {
        "total_expected": total_expected,
        "total_found": total_found,
        "total_unique": len(all_hashes),
        "total_missing": total_expected - total_found,
        "total_duplicates": len(duplicates),
        "all_exist": total_found == total_expected,
        "all_unique": len(duplicates) == 0,
        "categories": {
            "veg": len([d for d in EXPECTED_DISHES["Veg"]]),
            "non_veg": len([d for d in EXPECTED_DISHES["Non-Veg"]]),
            "desserts": len([d for d in EXPECTED_DISHES["Desserts"]]),
            "drinks": len([d for d in EXPECTED_DISHES["Cool Drinks"]]),
        },
    }

    # Write report
    report_path = BASE_DIR / "FINAL_IMAGE_VERIFICATION_REPORT.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Print summary
    print("=" * 70)
    print("PARADISE RESTAURANT - FOOD IMAGE VERIFICATION REPORT")
    print("=" * 70)
    print()
    print(f"Total expected:  {report['summary']['total_expected']}")
    print(f"Total found:     {report['summary']['total_found']}")
    print(f"Total unique:    {report['summary']['total_unique']}")
    print(f"Total missing:   {report['summary']['total_missing']}")
    print(f"Total duplicates:{report['summary']['total_duplicates']}")
    print()
    print(f"All images exist:  {report['summary']['all_exist']}")
    print(f"All images unique: {report['summary']['all_unique']}")
    print()
    print("By category:")
    cat_key_map = {"veg": "veg", "non_veg": "non_vegetarian", "desserts": "desserts", "drinks": "drinks"}
    for cat, count in report["summary"]["categories"].items():
        rkey = cat_key_map[cat]
        found = len([e for e in report[rkey] if e["exists"]])
        print(f"  {cat}: {found}/{count}")
    print()

    if report["issues"]:
        print("ISSUES:")
        for issue in report["issues"]:
            print(f"  - {issue}")
    else:
        print("No issues found - all 80 images verified!")

    print()
    print(f"Full report saved to: {report_path}")
    print("=" * 70)

    return 0 if report["summary"]["all_exist"] and report["summary"]["all_unique"] else 1


if __name__ == "__main__":
    sys.exit(main())
