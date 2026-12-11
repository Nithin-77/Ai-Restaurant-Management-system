#!/usr/bin/env python3
"""
Download all 80 food photographs for Paradise Restaurant.
Properly maps categories to directories: Veg→veg, Non-Veg→non-veg, Desserts→desserts, Cool Drinks→drinks.
"""

import json
import os
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image
from io import BytesIO

BASE_DIR = Path(__file__).resolve().parent
MENU_DIR = BASE_DIR / "frontend" / "public" / "images" / "menu"
PROGRESS_FILE = BASE_DIR / "download_progress_v3.json"
USER_AGENT = "ParadiseRestaurantBot/1.0 (contact: admin@paradise-restaurant.example)"
API_BASE = "https://commons.wikimedia.org/w/api.php"
REQUEST_TIMEOUT = 30
DOWNLOAD_TIMEOUT = 60
DELAY_BETWEEN_REQUESTS = 2.0

CATEGORY_DIR_MAP = {
    "Veg": "veg",
    "Non-Veg": "non-veg",
    "Desserts": "desserts",
    "Cool Drinks": "drinks",
}

ALL_DISHES = [
    # Veg (20)
    ("Paneer Butter Masala", "Veg", "paneer butter masala"),
    ("Kadai Paneer", "Veg", "kadai paneer"),
    ("Shahi Paneer", "Veg", "shahi paneer"),
    ("Palak Paneer", "Veg", "palak paneer"),
    ("Mushroom Masala", "Veg", "mushroom masala curry"),
    ("Veg Biryani", "Veg", "vegetable biryani"),
    ("Veg Fried Rice", "Veg", "vegetable fried rice"),
    ("Paneer Tikka", "Veg", "paneer tikka"),
    ("Gobi Manchurian", "Veg", "gobi manchurian"),
    ("Veg Noodles", "Veg", "vegetable noodles"),
    ("Dal Makhani", "Veg", "dal makhani"),
    ("Chole Bhature", "Veg", "chole bhature"),
    ("Masala Dosa", "Veg", "masala dosa"),
    ("Idli Sambar", "Veg", "idli sambar"),
    ("Aloo Paratha", "Veg", "aloo paratha"),
    ("Veg Pulao", "Veg", "veg pulao"),
    ("Malai Kofta", "Veg", "malai kofta"),
    ("Veg Pizza", "Veg", "vegetable pizza"),
    ("Veg Burger", "Veg", "vegetable burger"),
    ("Paneer Fried Rice", "Veg", "paneer fried rice"),
    # Non-Veg (20)
    ("Chicken Biryani", "Non-Veg", "chicken biryani"),
    ("Chicken 65", "Non-Veg", "chicken 65"),
    ("Butter Chicken", "Non-Veg", "butter chicken"),
    ("Chicken Tikka", "Non-Veg", "chicken tikka"),
    ("Chicken Fried Rice", "Non-Veg", "chicken fried rice"),
    ("Chicken Lollipop", "Non-Veg", "chicken lollipop"),
    ("Chicken Curry", "Non-Veg", "chicken curry"),
    ("Mutton Biryani", "Non-Veg", "mutton biryani"),
    ("Mutton Curry", "Non-Veg", "mutton curry"),
    ("Fish Fry", "Non-Veg", "fish fry"),
    ("Fish Curry", "Non-Veg", "fish curry"),
    ("Prawn Masala", "Non-Veg", "prawn masala"),
    ("Tandoori Chicken", "Non-Veg", "tandoori chicken"),
    ("Chicken Shawarma", "Non-Veg", "chicken shawarma"),
    ("Chicken Burger", "Non-Veg", "chicken burger"),
    ("Egg Fried Rice", "Non-Veg", "egg fried rice"),
    ("Egg Curry", "Non-Veg", "egg curry"),
    ("Chicken Noodles", "Non-Veg", "chicken noodles"),
    ("Pepper Chicken", "Non-Veg", "pepper chicken"),
    ("Grilled Chicken", "Non-Veg", "grilled chicken"),
    # Desserts (20)
    ("Chocolate Brownie", "Desserts", "chocolate brownie"),
    ("Chocolate Cake", "Desserts", "chocolate cake"),
    ("Black Forest Cake", "Desserts", "black forest cake"),
    ("Red Velvet Cake", "Desserts", "red velvet cake"),
    ("Gulab Jamun", "Desserts", "gulab jamun"),
    ("Rasmalai", "Desserts", "rasmalai"),
    ("Kaju Katli", "Desserts", "kaju katli"),
    ("Ice Cream Sundae", "Desserts", "ice cream sundae"),
    ("Vanilla Ice Cream", "Desserts", "vanilla ice cream"),
    ("Chocolate Ice Cream", "Desserts", "chocolate ice cream"),
    ("Mango Cheesecake", "Desserts", "mango cheesecake"),
    ("Strawberry Cheesecake", "Desserts", "strawberry cheesecake"),
    ("Fruit Salad", "Desserts", "fruit salad"),
    ("Falooda", "Desserts", "falooda"),
    ("Caramel Pudding", "Desserts", "caramel pudding"),
    ("Tiramisu", "Desserts", "tiramisu"),
    ("Donut", "Desserts", "donut"),
    ("Waffles", "Desserts", "waffles"),
    ("Pancakes", "Desserts", "pancakes"),
    ("Kulfi", "Desserts", "kulfi"),
    # Cool Drinks (20)
    ("Fresh Lime Soda", "Cool Drinks", "lime soda"),
    ("Mango Juice", "Cool Drinks", "mango juice"),
    ("Orange Juice", "Cool Drinks", "orange juice"),
    ("Watermelon Juice", "Cool Drinks", "watermelon juice"),
    ("Pineapple Juice", "Cool Drinks", "pineapple juice"),
    ("Apple Juice", "Cool Drinks", "apple juice"),
    ("Grape Juice", "Cool Drinks", "grape juice"),
    ("Pomegranate Juice", "Cool Drinks", "pomegranate juice"),
    ("Strawberry Milkshake", "Cool Drinks", "strawberry milkshake"),
    ("Chocolate Milkshake", "Cool Drinks", "chocolate milkshake"),
    ("Vanilla Milkshake", "Cool Drinks", "vanilla milkshake"),
    ("Oreo Milkshake", "Cool Drinks", "oreo milkshake"),
    ("Cold Coffee", "Cool Drinks", "cold coffee"),
    ("Iced Tea", "Cool Drinks", "iced tea"),
    ("Lemon Iced Tea", "Cool Drinks", "lemon iced tea"),
    ("Mojito", "Cool Drinks", "mojito drink"),
    ("Blue Lagoon", "Cool Drinks", "blue curacao drink"),
    ("Badam Milk", "Cool Drinks", "badam milk"),
    ("Sweet Lassi", "Cool Drinks", "sweet lassi"),
    ("Mango Lassi", "Cool Drinks", "mango lassi"),
]


def slugify(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s + ".webp"


def load_progress():
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        data.setdefault("successful", [])
        data.setdefault("failed", [])
        return data
    return {"successful": [], "failed": []}


def save_progress(progress):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2)


def already_done(progress, name):
    for entry in progress.get("successful", []) + progress.get("failed", []):
        if entry[0].lower() == name.lower():
            return True
    return False


def clean_html(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
    return text.strip()


def safe_str(s):
    """Sanitize string for console output on Windows (cp1252)."""
    if s is None:
        return ""
    return str(s).encode('ascii', 'replace').decode('ascii')


def search_commons(session, search_term):
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": search_term,
        "srnamespace": 6,
        "srlimit": 10,
        "origin": "*",
    }
    try:
        resp = session.get(API_BASE, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        return data.get("query", {}).get("search", [])
    except Exception as e:
        print(f"    Search error for '{safe_str(search_term)}': {e}")
        return []


def get_image_info(session, filename):
    params = {
        "action": "query",
        "format": "json",
        "titles": filename,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1024,
        "iiurlheight": 1024,
        "origin": "*",
    }
    try:
        resp = session.get(API_BASE, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        pages = data.get("query", {}).get("pages", {})
        for page_id, page in pages.items():
            if "imageinfo" in page:
                info = page["imageinfo"][0]
                ext = info.get("extmetadata", {})
                return {
                    "url": info.get("url", ""),
                    "thumburl": info.get("thumburl", ""),
                    "width": info.get("width", 0),
                    "height": info.get("height", 0),
                    "mime": info.get("mime", ""),
                    "author": clean_html(ext.get("Artist", {}).get("value", "Unknown")),
                    "license": ext.get("LicenseShortName", {}).get("value", "Unknown"),
                    "file_page": f"https://commons.wikimedia.org/wiki/{filename.replace(' ', '_')}",
                }
    except Exception as e:
        print(f"    Image info error for '{filename}': {e}")
    return None


def download_from_url(session, url, output_path):
    try:
        resp = session.get(url, timeout=DOWNLOAD_TIMEOUT)
        resp.raise_for_status()
        content_type = resp.headers.get("Content-Type", "")
        if "image" not in content_type:
            return False, f"Not an image: {content_type}"
        img = Image.open(BytesIO(resp.content))
        img.verify()
        img = Image.open(BytesIO(resp.content))
        img.load()
        if img.mode in ("RGBA", "P", "CMYK"):
            img = img.convert("RGB")
        output_path_webp = output_path.with_suffix(".webp")
        img.save(output_path_webp, "WEBP", quality=85, method=6)
        return True, {
            "format": "WEBP",
            "size": img.size,
            "bytes": os.path.getsize(output_path_webp),
        }
    except Exception as e:
        return False, str(e)


def select_best_result(search_results, dish_name, search_term):
    dish_lower = dish_name.lower()
    exact_matches = []
    partial_matches = []
    dish_words = [w for w in dish_lower.split() if len(w) > 2]
    search_words = [w for w in search_term.lower().split() if len(w) > 2]
    all_words = list(set(dish_words + search_words))
    for r in search_results:
        title = r.get("title", "")
        title_lower = title.lower()
        if all(w in title_lower for w in all_words):
            exact_matches.append(r)
        elif any(w in title_lower for w in all_words):
            partial_matches.append(r)
    if exact_matches:
        return exact_matches[0]
    if partial_matches:
        return partial_matches[0]
    return None


def main():
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        (MENU_DIR / subdir).mkdir(parents=True, exist_ok=True)

    progress = load_progress()
    remaining = [(n, c, s) for n, c, s in ALL_DISHES if not already_done(progress, n)]

    print(f"Total dishes: {len(ALL_DISHES)}")
    print(f"Already processed: {len(progress['successful']) + len(progress['failed'])}")
    print(f"Remaining: {len(remaining)}")
    print()

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    for idx, (name, category, search_term) in enumerate(remaining, 1):
        dir_name = CATEGORY_DIR_MAP.get(category, category.lower())
        filename = slugify(name)
        filepath = MENU_DIR / dir_name / filename

        print(f"[{idx}/{len(remaining)}] {name} ({category}) -> {dir_name}/{filename}")

        downloaded = False
        # Try primary search term, then dish name, then simplified terms
        search_terms = [search_term, name]
        # Add simplified fallback terms
        if category == "Cool Drinks":
            search_terms.append(search_term.split()[0])  # e.g., "mango" from "mango juice"
        elif "Paneer" in name:
            search_terms.append("paneer curry")
        elif "Chicken" in name:
            search_terms.append("chicken curry")

        for st in search_terms:
            if downloaded:
                break
            results = search_commons(session, st)
            if not results:
                continue

            best = select_best_result(results, name, st)
            if not best:
                continue

            file_title = best["title"]
            print(f"  Found: {safe_str(file_title)}")
            info = get_image_info(session, file_title)
            if not info:
                continue

            image_url = info["thumburl"] or info["url"]
            if not image_url:
                continue

            safe_author = info['author'].encode('ascii', 'replace').decode('ascii')
            print(f"  License: {info['license']} | Author: {safe_author}")
            success, result = download_from_url(session, image_url, filepath)
            if success:
                detail = result
                print(f"  OK: {detail['format']} {detail['size'][0]}x{detail['size'][1]} ({detail['bytes']} bytes)")
                progress["successful"].append([name, category, filename, f"Downloaded from Wikimedia Commons ({st})"])
                downloaded = True
            else:
                print(f"  Download failed: {result}")

        if not downloaded:
            print(f"  FAILED: {safe_str(name)}")
            progress["failed"].append([name, category, filename, "All Wikimedia Commons searches failed"])

        save_progress(progress)
        time.sleep(DELAY_BETWEEN_REQUESTS)

    # Final summary
    print(f"\n{'='*60}")
    print("DOWNLOAD SUMMARY")
    print(f"{'='*60}")
    print(f"Successful: {len(progress['successful'])}")
    print(f"Failed: {len(progress['failed'])}")

    total_on_disk = sum(len(list((MENU_DIR / d).glob("*.webp"))) for d in ["veg", "non-veg", "desserts", "drinks"])
    print(f"\nFiles on disk: {total_on_disk}/80")
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        count = len(list((MENU_DIR / subdir).glob("*.webp")))
        print(f"  {subdir}/: {count}")

    if progress["failed"]:
        print(f"\nFailed dishes ({len(progress['failed'])}):")
        for entry in progress["failed"]:
            print(f"  - {entry[0]} ({entry[1]}): {entry[3]}")

    save_progress(progress)
    return 0


if __name__ == "__main__":
    sys.exit(main())