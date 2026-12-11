#!/usr/bin/env python3
"""
Download Anjeer Halwa image with alternative search terms.
"""

import hashlib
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
USER_AGENT = "ParadiseRestaurantBot/1.0 (contact: admin@paradise-restaurant.example)"
API_BASE = "https://commons.wikimedia.org/w/api.php"
REQUEST_TIMEOUT = 30
DOWNLOAD_TIMEOUT = 60

SEARCH_TERMS = [
    "anjeer halwa fig pudding",
    "fig halwa",
    "anjeer sweet",
    "dried fig halwa",
    "Indian fig dessert",
]

OUTPUT = MENU_DIR / "desserts" / "anjeer-halwa.webp"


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
        "srlimit": 15,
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


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    existing_hashes = set()
    for subdir in ["veg", "non-veg", "desserts", "drinks"]:
        for f in (MENU_DIR / subdir).glob("*.webp"):
            existing_hashes.add(file_hash(f))

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    downloaded = False
    for st in SEARCH_TERMS:
        if downloaded:
            break
        print(f"Searching: '{st}'")
        results = search_commons(session, st)
        if not results:
            continue

        best = select_best_result(results, "Anjeer Halwa", st)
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
        success, result = download_from_url(session, image_url, OUTPUT)
        if success:
            detail = result
            new_hash = file_hash(OUTPUT)
            if new_hash in existing_hashes:
                print(f"  WARNING: Duplicate hash")
                OUTPUT.unlink()
                continue
            existing_hashes.add(new_hash)
            print(f"  OK: {detail['format']} {detail['size'][0]}x{detail['size'][1]} ({detail['bytes']} bytes)")
            downloaded = True
        else:
            print(f"  Download failed: {result}")

        time.sleep(2.0)

    if not downloaded:
        print("FAILED: Could not download Anjeer Halwa image")
        return 1

    print("\nAnjeer Halwa image downloaded successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())