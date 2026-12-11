#!/usr/bin/env python3
"""
Download 39 additional unique food photographs for Paradise Restaurant.
These are for DB menu items that currently share or have wrong images.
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
PROGRESS_FILE = BASE_DIR / "download_progress_v4.json"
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

# New images needed for DB items that don't have good matches
NEW_IMAGES = [
    # Veg (9)
    ("Vegetable Korma", "Veg", "vegetable korma curry", "veg/vegetable-korma.webp"),
    ("Chana Masala", "Veg", "chana masala chickpea curry", "veg/chana-masala.webp"),
    ("Jeera Rice", "Veg", "jeera rice cumin rice", "veg/jeera-rice.webp"),
    ("Aloo Gobi", "Veg", "aloo gobi potato cauliflower", "veg/aloo-gobi.webp"),
    ("Bhindi Masala", "Veg", "bhindi masala okra curry", "veg/bhindi-masala.webp"),
    ("Navratan Korma", "Veg", "navratan korma mixed vegetable", "veg/navratan-korma.webp"),
    ("Paneer Bhurji", "Veg", "paneer bhurji scrambled paneer", "veg/paneer-bhurji.webp"),
    ("Vegetable Jalfrezi", "Veg", "vegetable jalfrezi stir fry", "veg/vegetable-jalfrezi.webp"),
    ("Corn Palak", "Veg", "corn palak sweet corn spinach", "veg/corn-palak.webp"),
    # Non-Veg (9)
    ("Chicken Korma", "Non-Veg", "chicken korma curry", "non-veg/chicken-korma.webp"),
    ("Chicken Chettinad", "Non-Veg", "chicken chettinad", "non-veg/chicken-chettinad.webp"),
    ("Chicken Kolhapuri", "Non-Veg", "chicken kolhapuri", "non-veg/chicken-kolhapuri.webp"),
    ("Chicken Saagwala", "Non-Veg", "chicken saag palak curry", "non-veg/chicken-saagwala.webp"),
    ("Mutton Kheema", "Non-Veg", "mutton kheema minced meat", "non-veg/mutton-kheema.webp"),
    ("Mutton Korma", "Non-Veg", "mutton korma curry", "non-veg/mutton-korma.webp"),
    ("Chicken Vindaloo", "Non-Veg", "chicken vindaloo", "non-veg/chicken-vindaloo.webp"),
    ("Amritsari Fish", "Non-Veg", "amritsari fish fry", "non-veg/amritsari-fish.webp"),
    ("Fish Tikka", "Non-Veg", "fish tikka", "non-veg/fish-tikka.webp"),
    # Desserts (15)
    ("Kesar Kulfi", "Desserts", "kesar kulfi saffron", "desserts/kesar-kulfi.webp"),
    ("Gajar Ka Halwa", "Desserts", "gajar ka halwa carrot pudding", "desserts/gajar-ka-halwa.webp"),
    ("Shahi Tukda", "Desserts", "shahi tukda bread pudding", "desserts/shahi-tukda.webp"),
    ("Rasgulla", "Desserts", "rasgulla cheese balls syrup", "desserts/rasgulla.webp"),
    ("Mysore Pak", "Desserts", "mysore pak gram flour fudge", "desserts/mysore-pak.webp"),
    ("Phirni", "Desserts", "phirni rice pudding", "desserts/phirni.webp"),
    ("Jalebi", "Desserts", "jalebi syrupy fried dessert", "desserts/jalebi.webp"),
    ("Malpua", "Desserts", "malpua sweet pancake", "desserts/malpua.webp"),
    ("Sandesh", "Desserts", "sandesh Bengali cheese sweet", "desserts/sandesh.webp"),
    ("Cham Cham", "Desserts", "cham cham chum chum sweet", "desserts/cham-cham.webp"),
    ("Peda", "Desserts", "peda milk fudge", "desserts/peda.webp"),
    ("Modak", "Desserts", "modak sweet dumpling", "desserts/modak.webp"),
    ("Besan Ladoo", "Desserts", "besan ladoo gram flour balls", "desserts/besan-ladoo.webp"),
    ("Coconut Barfi", "Desserts", "coconut barfi coconut fudge", "desserts/coconut-barfi.webp"),
    ("Anjeer Halwa", "Desserts", "anjeer halwa fig pudding", "desserts/anjeer-halwa.webp"),
    # Cool Drinks (6)
    ("Salted Lassi", "Cool Drinks", "salted lassi namkeen", "drinks/salted-lassi.webp"),
    ("Masala Chaas", "Cool Drinks", "masala chaas spiced buttermilk", "drinks/masala-chaas.webp"),
    ("Mix Fruit Juice", "Cool Drinks", "mixed fruit juice", "drinks/mix-fruit-juice.webp"),
    ("Mango Milkshake", "Cool Drinks", "mango milkshake", "drinks/mango-milkshake.webp"),
    ("Cranberry Cooler", "Cool Drinks", "cranberry cooler drink", "drinks/cranberry-cooler.webp"),
    ("Rose Falooda", "Cool Drinks", "rose falooda", "drinks/rose-falooda.webp"),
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
        print(f"    Image info error: {e}")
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
    # Ensure all subdirectories exist
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        (MENU_DIR / subdir).mkdir(parents=True, exist_ok=True)

    progress = load_progress()
    remaining = [(n, c, s, p) for n, c, s, p in NEW_IMAGES if not already_done(progress, n)]

    print(f"Total new images needed: {len(NEW_IMAGES)}")
    print(f"Already processed: {len(progress['successful']) + len(progress['failed'])}")
    print(f"Remaining: {len(remaining)}")
    print()

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    for idx, (name, category, search_term, rel_path) in enumerate(remaining, 1):
        filepath = MENU_DIR / rel_path

        print(f"[{idx}/{len(remaining)}] {name} ({category}) -> {rel_path}")

        downloaded = False
        search_terms = [search_term, name]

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

            print(f"  License: {safe_str(info['license'])} | Author: {safe_str(info['author'])}")
            success, result = download_from_url(session, image_url, filepath)
            if success:
                detail = result
                print(f"  OK: {detail['format']} {detail['size'][0]}x{detail['size'][1]} ({detail['bytes']} bytes)")
                progress["successful"].append([name, category, rel_path, f"Downloaded from Wikimedia Commons ({st})"])
                downloaded = True
            else:
                print(f"  Download failed: {result}")

        if not downloaded:
            print(f"  FAILED: {name}")
            progress["failed"].append([name, category, rel_path, "All Wikimedia Commons searches failed"])

        save_progress(progress)
        time.sleep(DELAY_BETWEEN_REQUESTS)

    # Final verification - check uniqueness against ALL files
    print(f"\n{'='*60}")
    print("UNIQUENESS VERIFICATION (ALL 80 + 39 = 119 files)")
    print(f"{'='*60}")
    all_hashes = {}
    duplicates = []
    total_files = 0
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        for f in sorted((MENU_DIR / subdir).glob("*.webp")):
            total_files += 1
            import hashlib
            h = hashlib.sha256(f.read_bytes()).hexdigest()
            if h in all_hashes:
                duplicates.append((f"{subdir}/{f.name}", all_hashes[h]))
            else:
                all_hashes[h] = f"{subdir}/{f.name}"

    print(f"Total image files on disk: {total_files}")
    print(f"Unique hashes: {len(all_hashes)}")
    if duplicates:
        print(f"DUPLICATES FOUND: {len(duplicates)}")
        for d in duplicates:
            print(f"  {d[0]} == {d[1]}")
    else:
        print("No duplicates found - all images unique!")

    save_progress(progress)
    return 0


if __name__ == "__main__":
    sys.exit(main())