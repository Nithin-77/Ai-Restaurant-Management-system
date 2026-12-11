#!/usr/bin/env python3
"""
Fix duplicate images for Paradise Restaurant.
Re-downloads Chicken Biryani and Egg Fried Rice with unique source images.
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

# Dishes to re-download with alternative search terms
REDO_DISHES = [
    ("Chicken Biryani", "Non-Veg", "chicken biryani rice", "non-veg/chicken-biryani.webp"),
    ("Egg Fried Rice", "Non-Veg", "egg fried rice vegetable", "non-veg/egg-fried-rice.webp"),
]


def clean_html(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
    return text.strip()


def search_commons(session, search_term):
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": search_term,
        "srnamespace": 6,
        "srlimit": 15,
        "origin": "*",
    }
    try:
        resp = session.get(API_BASE, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        return data.get("query", {}).get("search", [])
    except Exception as e:
        print(f"  Search error for '{search_term}': {e}")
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
        print(f"  Image info error: {e}")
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
    # Load current hashes to avoid re-downloading the same image
    import hashlib

    def file_hash(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    # Get existing hashes
    existing_hashes = set()
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        for f in (MENU_DIR / subdir).glob("*.webp"):
            existing_hashes.add(file_hash(f))

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    for name, category, search_term, rel_path in REDO_DISHES:
        filepath = MENU_DIR / rel_path
        print(f"\nRe-downloading: {name} -> {rel_path}")

        # Remove old file
        if filepath.exists():
            filepath.unlink()

        downloaded = False
        # Try multiple search terms
        search_terms = [search_term, name]
        if "Chicken Biryani" in name:
            search_terms.extend(["chicken biryani pot", "hyderabadi chicken", "chicken dum biryani"])
        if "Egg Fried Rice" in name:
            search_terms.extend(["fried rice egg only", "egg rice", "vegetable egg fried rice"])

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
            print(f"  Found: {file_title}")
            info = get_image_info(session, file_title)
            if not info:
                continue

            image_url = info["thumburl"] or info["url"]
            if not image_url:
                continue

            print(f"  License: {info['license']} | Author: {info['author']}")
            success, result = download_from_url(session, image_url, filepath)
            if success:
                detail = result
                # Check hash is unique
                new_hash = file_hash(filepath.with_suffix(".webp"))
                if new_hash in existing_hashes:
                    print(f"  WARNING: Image hash matches existing file, trying next...")
                    filepath.with_suffix(".webp").unlink()
                    continue
                existing_hashes.add(new_hash)
                print(f"  OK: {detail['format']} {detail['size'][0]}x{detail['size'][1]} ({detail['bytes']} bytes)")
                downloaded = True
            else:
                print(f"  Download failed: {result}")

            time.sleep(2.0)

        if not downloaded:
            print(f"  FAILED: Could not find unique image for '{name}'")

    # Final verification
    print(f"\n{'='*60}")
    print("VERIFICATION AFTER FIX")
    print(f"{'='*60}")
    all_hashes = set()
    duplicates = []
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        for f in sorted((MENU_DIR / subdir).glob("*.webp")):
            h = file_hash(f)
            if h in all_hashes:
                duplicates.append(f"{subdir}/{f.name}")
            all_hashes.add(h)

    total = sum(len(list((MENU_DIR / d).glob("*.webp"))) for d in ["veg", "non-veg", "desserts", "drinks"])
    print(f"Total images: {total}")
    print(f"Unique hashes: {len(all_hashes)}")
    if duplicates:
        print(f"DUPLICATES: {duplicates}")
    else:
        print("No duplicates found - all images are unique!")


if __name__ == "__main__":
    main()
