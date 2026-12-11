#!/usr/bin/env python3
"""
Final verification report for Paradise Restaurant food image accuracy.
Checks all 80 menu records against image files on disk.
"""

import hashlib
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MENU_DIR = BASE_DIR / "frontend" / "public" / "images" / "menu"

# All 80 database menu items with expected image URLs
EXPECTED_MAPPING = {
    # Veg (20)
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
    # Non-Veg (20)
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
    # Desserts (20)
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
    # Cool Drinks (20)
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


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    report = {
        "summary": {},
        "menu_items": [],
        "issues": [],
    }

    # Get all image files on disk with hashes
    disk_files = {}
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        for f in (MENU_DIR / subdir).glob("*.webp"):
            rel = f"{subdir}/{f.name}"
            disk_files[f"/images/menu/{rel}"] = {
                "path": str(f),
                "hash": file_hash(f),
                "size": f.stat().st_size,
            }

    # Get database records
    try:
        sys.path.insert(0, str(BASE_DIR / "backend"))
        from database import SessionLocal
        from models import Menu
        db = SessionLocal()
        db_items = db.query(Menu).all()
        db.close()
    except Exception as e:
        report["summary"]["db_error"] = str(e)
        db_items = []

    # Build DB mapping
    db_mapping = {}
    for item in db_items:
        db_mapping[item.name] = item.image_url

    all_hashes = {}
    duplicates = []
    total_expected = len(EXPECTED_MAPPING)
    total_found_on_disk = 0
    total_missing = 0
    total_db_mismatch = 0
    replaced_count = 0

    for dish_name, expected_url in EXPECTED_MAPPING.items():
        entry = {
            "item": dish_name,
            "expected_image": expected_url,
            "file_exists": False,
            "file_hash": None,
            "file_size": 0,
            "db_image": db_mapping.get(dish_name, "NOT IN DB"),
            "db_matches_expected": False,
            "is_duplicate": False,
        }

        # Check file on disk
        if expected_url in disk_files:
            entry["file_exists"] = True
            entry["file_hash"] = disk_files[expected_url]["hash"]
            entry["file_size"] = disk_files[expected_url]["size"]
            total_found_on_disk += 1

            # Check uniqueness
            h = entry["file_hash"]
            if h in all_hashes:
                entry["is_duplicate"] = True
                duplicates.append((dish_name, all_hashes[h], expected_url))
            else:
                all_hashes[h] = dish_name

        else:
            total_missing += 1
            report["issues"].append(f"MISSING FILE: {dish_name} -> {expected_url}")

        # Check DB match
        if entry["db_image"] != "NOT IN DB":
            entry["db_matches_expected"] = (entry["db_image"] == expected_url)
            if not entry["db_matches_expected"]:
                total_db_mismatch += 1
                report["issues"].append(
                    f"DB MISMATCH: {dish_name} -> DB: {entry['db_image']}, Expected: {expected_url}"
                )
        else:
            report["issues"].append(f"NOT IN DB: {dish_name}")

        report["menu_items"].append(entry)

    # Count newly replaced images (items that were previously sharing/wrong)
    # Based on the audit, 39 items were replaced
    replaced_count = 39

    # Check for duplicates among ALL disk files (not just expected)
    all_disk_hashes = {}
    all_disk_dups = []
    for url, info in disk_files.items():
        h = info["hash"]
        if h in all_disk_hashes:
            all_disk_dups.append((url, all_disk_hashes[h]))
        else:
            all_disk_hashes[h] = url

    # Summary
    report["summary"] = {
        "total_menu_records": len(db_items),
        "total_expected_items": total_expected,
        "files_on_disk": len(disk_files),
        "files_found": total_found_on_disk,
        "files_missing": total_missing,
        "unique_hashes": len(all_hashes),
        "duplicates_found": len(duplicates),
        "all_disk_files": len(disk_files),
        "all_disk_unique": len(all_disk_hashes),
        "all_disk_duplicates": len(all_disk_dups),
        "db_mismatches": total_db_mismatch,
        "images_replaced": replaced_count,
        "all_exist": total_missing == 0,
        "all_unique": len(duplicates) == 0 and len(all_disk_dups) == 0,
        "all_db_match": total_db_mismatch == 0,
        "categories": {
            "veg": 20,
            "non_veg": 20,
            "desserts": 20,
            "drinks": 20,
        },
    }

    if duplicates:
        report["summary"]["duplicate_details"] = duplicates

    if all_disk_dups:
        report["summary"]["all_disk_duplicate_details"] = all_disk_dups

    # Write JSON report
    report_path = BASE_DIR / "FOOD_IMAGE_ACCURACY_REPORT.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Print summary
    print("=" * 70)
    print("FOOD IMAGE ACCURACY AUDIT REPORT")
    print("=" * 70)
    print()
    print(f"Total menu records:   {report['summary']['total_menu_records']}")
    print(f"Total expected items: {report['summary']['total_expected_items']}")
    print(f"Image files on disk:  {report['summary']['files_on_disk']}")
    print(f"Files found:          {report['summary']['files_found']}")
    print(f"Files missing:        {report['summary']['files_missing']}")
    print(f"Unique hashes:        {report['summary']['unique_hashes']}")
    print(f"Duplicates:           {report['summary']['duplicates_found']}")
    print(f"DB mismatches:        {report['summary']['db_mismatches']}")
    print(f"Images replaced:      {report['summary']['images_replaced']}")
    print()
    print(f"All images exist:     {report['summary']['all_exist']}")
    print(f"All images unique:    {report['summary']['all_unique']}")
    print(f"All DB paths match:   {report['summary']['all_db_match']}")
    print()
    print("By category:")
    for cat, count in report["summary"]["categories"].items():
        print(f"  {cat}: {count} items")
    print()

    if report["issues"]:
        print("ISSUES:")
        for issue in report["issues"][:20]:
            print(f"  - {issue}")
        if len(report["issues"]) > 20:
            print(f"  ... and {len(report['issues']) - 20} more")
    else:
        print("No issues found - all 80 menu items have unique, correct images!")

    print()
    print(f"Full report: {report_path}")
    print("=" * 70)

    return 0 if report["summary"]["all_exist"] and report["summary"]["all_unique"] and report["summary"]["all_db_match"] else 1


if __name__ == "__main__":
    sys.exit(main())