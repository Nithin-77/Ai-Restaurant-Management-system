#!/usr/bin/env python3
"""
Fix remaining failed downloads for Paradise Restaurant menu items.
Handles category directory mapping and alternative search terms.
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
PROGRESS_FILE = BASE_DIR / "download_progress_v2.json"
USER_AGENT = "ParadiseRestaurantBot/1.0 (contact: admin@paradise-restaurant.example)"
API_BASE = "https://commons.wikimedia.org/w/api.php"
REQUEST_TIMEOUT = 30
DOWNLOAD_TIMEOUT = 60
DELAY_BETWEEN_REQUESTS = 2.0

# Category name → directory name mapping
CATEGORY_DIR_MAP = {
    "Veg": "veg",
    "Non-Veg": "non-veg",
    "Desserts": "desserts",
    "Cool Drinks": "drinks",
}

# Remaining failed dishes with alternative search terms
FAILED_DISHES = [
    ("Paneer Butter Masala", "Veg", "paneer butter masala curry"),
    ("Chicken Saagwala", "Non-Veg", "chicken palak"),
    ("Anjeer Halwa", "Desserts", "fig halwa"),
    ("Fresh Lime Soda", "Cool Drinks", "lemon soda"),
    ("Blue Lagoon", "Cool Drinks", "blue curacao drink"),
    ("Cranberry Cooler", "Cool Drinks", "cranberry juice"),
    ("Iced Tea", "Cool Drinks", "iced tea glass"),
    ("Rose Falooda", "Cool Drinks", "falooda rose"),
    ("Mango Juice", "Cool Drinks", "mango juice glass"),
    ("Apple Juice", "Cool Drinks", "apple juice glass"),
    ("Grape Juice", "Cool Drinks", "grape juice glass"),
    ("Pomegranate Juice", "Cool Drinks", "pomegranate juice glass"),
    ("Lemon Iced Tea", "Cool Drinks", "lemon iced tea"),
    ("Mojito", "Cool Drinks", "mojito drink"),
    ("Badam Milk", "Cool Drinks", "badam milk drink"),
    # Also retry some that may have failed
    ("Kadai Paneer", "Veg", "kadai paneer"),
    ("Shahi Paneer", "Veg", "shahi paneer"),
    ("Palak Paneer", "Veg", "palak paneer"),
    ("Mushroom Masala", "Veg", "mushroom curry"),
    ("Dal Makhani", "Veg", "dal makhani"),
    ("Malai Kofta", "Veg", "malai kofta"),
    ("Gobi Manchurian", "Veg", "gobi manchurian"),
    ("Chicken 65", "Non-Veg", "chicken 65 fry"),
    ("Tandoori Chicken", "Non-Veg", "tandoori chicken"),
    ("Chicken Lollipop", "Non-Veg", "chicken lollipop"),
    ("Mutton Biryani", "Non-Veg", "mutton biryani"),
    ("Fish Curry", "Non-Veg", "fish curry"),
    ("Prawn Masala", "Non-Veg", "prawn curry"),
    ("Chicken Kolhapuri", "Non-Veg", "kolhapuri chicken"),
    ("Amritsari Fish", "Non-Veg", "amritsari fish fry"),
    ("Egg Curry", "Non-Veg", "egg curry"),
    ("Mutton Korma", "Non-Veg", "mutton korma"),
    ("Fish Tikka", "Non-Veg", "fish tikka"),
    ("Gulab Jamun", "Desserts", "gulab jamun"),
    ("Rasmalai", "Desserts", "rasmalai"),
    ("Kesar Kulfi", "Desserts", "kulfi"),
    ("Gajar Ka Halwa", "Desserts", "gajar ka halwa"),
    ("Shahi Tukda", "Desserts", "shahi tukda"),
    ("Kaju Katli", "Desserts", "kaju katli"),
    ("Rasgulla", "Desserts", "rasgulla"),
    ("Mysore Pak", "Desserts", "mysore pak"),
    ("Phirni", "Desserts", "phirni"),
    ("Jalebi", "Desserts", "jalebi"),
    ("Malpua", "Desserts", "malpua"),
    ("Kheer", "Desserts", "kheer"),
    ("Sandesh", "Desserts", "sandesh"),
    ("Cham Cham", "Desserts", "cham cham"),
    ("Peda", "Desserts", "peda"),
    ("Modak", "Desserts", "modak"),
    ("Besan Ladoo", "Desserts", "besan ladoo"),
    ("Coconut Barfi", "Desserts", "coconut barfi"),
    ("Chocolate Brownie", "Desserts", "chocolate brownie"),
    ("Sweet Lassi", "Cool Drinks", "sweet lassi"),
    ("Salted Lassi", "Cool Drinks", "salted lassi"),
    ("Masala Chaas", "Cool Drinks", "masala chaas"),
    ("Watermelon Juice", "Cool Drinks", "watermelon juice"),
    ("Orange Juice", "Cool Drinks", "orange juice"),
    ("Pineapple Juice", "Cool Drinks", "pineapple juice"),
    ("Mix Fruit Juice", "Cool Drinks", "mixed fruit juice"),
    ("Cold Coffee", "Cool Drinks", "cold coffee"),
    ("Chocolate Milkshake", "Cool Drinks", "chocolate milkshake"),
    ("Strawberry Milkshake", "Cool Drinks", "strawberry milkshake"),
    ("Vanilla Milkshake", "Cool Drinks", "vanilla milkshake"),
    ("Oreo Milkshake", "Cool Drinks", "oreo milkshake"),
    ("Mango Milkshake", "Cool Drinks", "mango milkshake"),
    ("Virgin Mojito", "Cool Drinks", "virgin mojito"),
    ("Rose Falooda", "Cool Drinks", "rose falooda"),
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
        data.setdefault("skipped", [])
        return data
    return {"successful": [], "failed": [], "skipped": []}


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


def search_commons(session, dish_name):
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": dish_name,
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
        print(f"  Search error for '{dish_name}': {e}")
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
                    "license_url": ext.get("LicenseUrl", {}).get("value", ""),
                    "file_page": f"https://commons.wikimedia.org/wiki/{filename.replace(' ', '_')}",
                }
    except Exception as e:
        print(f"  Image info error for '{filename}': {e}")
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
            "mode": img.mode,
            "bytes": os.path.getsize(output_path_webp),
        }
    except Exception as e:
        return False, str(e)


def select_best_result(search_results, dish_name, search_term):
    dish_lower = dish_name.lower()
    exact_matches = []
    partial_matches = []
    for r in search_results:
        title = r.get("title", "")
        title_lower = title.lower()
        dish_words = [w for w in dish_lower.split() if len(w) > 2]
        search_words = [w for w in search_term.lower().split() if len(w) > 2]
        all_words = list(set(dish_words + search_words))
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
    # Ensure all subdirectories exist
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        (MENU_DIR / subdir).mkdir(parents=True, exist_ok=True)

    progress = load_progress()
    remaining = []
    for name, category, search_term in FAILED_DISHES:
        if already_done(progress, name):
            continue
        remaining.append((name, category, search_term))

    print(f"Remaining failed dishes to retry: {len(remaining)}")
    print()

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    newly_successful = []
    newly_failed = []

    for name, category, search_term in remaining:
        dir_name = CATEGORY_DIR_MAP.get(category, category.lower())
        filename = slugify(name)
        filepath = MENU_DIR / dir_name / filename

        print(f"\nProcessing: {name} ({category}) -> {dir_name}/{filename}")

        # Try multiple search terms
        search_terms = [search_term]
        # Add dish name words as additional search terms
        search_terms.append(name)

        downloaded = False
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
            print(f"  Found: {file_title} (search: '{st}')")
            info = get_image_info(session, file_title)
            if not info:
                continue

            image_url = info["thumburl"] or info["url"]
            if not image_url:
                continue

            print(f"  URL: {image_url[:100]}...")
            print(f"  License: {info['license']} | Author: {info['author']}")
            success, result = download_from_url(session, image_url, filepath)
            if success:
                detail = result
                print(f"  Downloaded OK: {detail['format']} {detail['size'][0]}x{detail['size'][1]} ({detail['bytes']} bytes)")
                newly_successful.append([name, category, filename, f"Downloaded from Wikimedia Commons ({st})"])
                downloaded = True
            else:
                print(f"  Download failed: {result}")

        if not downloaded:
            print(f"  FAILED: Could not download '{name}'")
            newly_failed.append([name, category, filename, "All search terms failed"])

        # Update progress incrementally
        progress["successful"].extend(newly_successful)
        progress["failed"] = [f for f in progress["failed"] if f[0].lower() != name.lower()]
        progress["failed"].extend(newly_failed)
        newly_successful = []
        newly_failed = []
        save_progress(progress)
        time.sleep(DELAY_BETWEEN_REQUESTS)

    # Final count of actual files on disk
    print(f"\n{'='*60}")
    print("ACTUAL FILES ON DISK")
    print(f"{'='*60}")
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        subdir_path = MENU_DIR / subdir
        files = list(subdir_path.glob("*.webp"))
        print(f"  {subdir}/: {len(files)} files")

    total = sum(len(list((MENU_DIR / d).glob("*.webp"))) for d in ["veg", "non-veg", "desserts", "drinks"])
    print(f"\nTotal images on disk: {total}/80")

    if total < 80:
        missing = 80 - total
        print(f"\nStill missing: {missing} images")
        print("These will need manual download or alternative sources.")

    save_progress(progress)
    return 0


if __name__ == "__main__":
    sys.exit(main())