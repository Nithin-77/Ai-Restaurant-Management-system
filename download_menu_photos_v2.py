#!/usr/bin/env python3
"""
Download real food photographs from Wikimedia Commons for all 80 menu items.
Organizes images into veg/, non-veg/, desserts/, drinks/ subdirectories.
Processes in batches with resume capability.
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

# Increase PIL image pixel limit to handle large images
Image.MAX_IMAGE_PIXELS = None

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
MENU_DIR = BASE_DIR / "frontend" / "public" / "images" / "menu"
ATTRIBUTION_FILE = MENU_DIR / "ATTRIBUTION.md"
PROGRESS_FILE = BASE_DIR / "download_progress_v2.json"
USER_AGENT = "ParadiseRestaurantBot/1.0 (contact: admin@paradise-restaurant.example)"
API_BASE = "https://commons.wikimedia.org/w/api.php"
REQUEST_TIMEOUT = 30
DOWNLOAD_TIMEOUT = 60
BATCH_SIZE = 12
DELAY_BETWEEN_REQUESTS = 1.0

# Category to subdirectory mapping
CAT_DIR = {
    "Veg": "veg",
    "Non-Veg": "non-veg",
    "Desserts": "desserts",
    "Cool Drinks": "drinks",
}

# Read all 80 items from database
def get_menu_items():
    """Read all menu items from the database."""
    sys.path.insert(0, str(BASE_DIR / "backend"))
    from database import SessionLocal
    from models import Menu
    
    db = SessionLocal()
    try:
        items = db.query(Menu).all()
        return [(item.name, item.category, item.image_url) for item in items]
    finally:
        db.close()


def slugify(name: str) -> str:
    """Convert dish name to a lowercase filename slug."""
    s = name.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s + ".jpg"


def load_progress():
    """Load the progress manifest if it exists."""
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        data.setdefault("successful", [])
        data.setdefault("failed", [])
        data.setdefault("skipped", [])
        return data
    return {"successful": [], "failed": [], "skipped": []}


def save_progress(progress):
    """Save the progress manifest."""
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2)


def already_done(progress, name):
    """Check if a dish is already in successful or skipped list."""
    for entry in progress.get("successful", []) + progress.get("skipped", []):
        if entry[0].lower() == name.lower():
            return True
    return False


def search_commons(session, dish_name):
    """Search Wikimedia Commons for an image file matching the dish name."""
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
    """Get image URL, license, author, and dimensions for a Wikimedia file."""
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
                    "author": _clean_html(ext.get("Artist", {}).get("value", "Unknown")),
                    "license": ext.get("LicenseShortName", {}).get("value", "Unknown"),
                    "license_url": ext.get("LicenseUrl", {}).get("value", ""),
                    "file_page": f"https://commons.wikimedia.org/wiki/{filename.replace(' ', '_')}",
                    "description": _clean_html(ext.get("ImageDescription", {}).get("value", "")),
                }
    except Exception as e:
        print(f"  Image info error for '{filename}': {e}")
    return None


def _clean_html(text):
    """Strip basic HTML tags from a string."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
    return text.strip()


def download_image(session, image_url, output_path):
    """Download an image from a URL and save it locally."""
    try:
        resp = session.get(image_url, timeout=DOWNLOAD_TIMEOUT)
        resp.raise_for_status()
        content_type = resp.headers.get("Content-Type", "")
        if "image" not in content_type:
            return False, f"Not an image: {content_type}"
        img = Image.open(BytesIO(resp.content))
        img.verify()
        img = Image.open(BytesIO(resp.content))
        img.load()
        with open(output_path, "wb") as f:
            f.write(resp.content)
        return True, {
            "format": img.format,
            "size": img.size,
            "mode": img.mode,
            "bytes": len(resp.content),
        }
    except Exception as e:
        return False, str(e)


def append_attribution(entries):
    """Append attribution entries to the ATTRIBUTION.md file."""
    if not entries:
        return
    with open(ATTRIBUTION_FILE, "a", encoding="utf-8") as f:
        for e in entries:
            f.write(f"\n## {e['product_name']}\n")
            f.write(f"- **Local filename:** {e['filename']}\n")
            f.write(f"- **Category:** {e['category']}\n")
            f.write(f"- **File page:** {e['file_page']}\n")
            f.write(f"- **Direct URL:** {e['image_url']}\n")
            f.write(f"- **Author:** {e['author']}\n")
            f.write(f"- **License:** {e['license']}\n")
            f.write(f"- **License URL:** {e['license_url']}\n")


def main():
    # Read menu items from database
    menu_items = get_menu_items()
    print(f"Total menu items from database: {len(menu_items)}")
    
    # Group by category
    for cat in ["Veg", "Non-Veg", "Desserts", "Cool Drinks"]:
        count = sum(1 for _, c, _ in menu_items if c == cat)
        print(f"  {cat}: {count} items")
    
    # Create subdirectories
    for subdir in CAT_DIR.values():
        (MENU_DIR / subdir).mkdir(parents=True, exist_ok=True)
    
    progress = load_progress()
    
    # Determine which dishes still need processing
    remaining = []
    for name, category, db_url in menu_items:
        if already_done(progress, name):
            continue
        
        subdir = CAT_DIR.get(category, "")
        filename = slugify(name)
        filepath = MENU_DIR / subdir / filename
        
        if filepath.exists():
            progress["successful"].append([name, category, filename, "File already existed"])
            continue
        
        remaining.append((name, category, filename))
    
    print(f"\nAlready processed: {len(progress['successful']) + len(progress['skipped'])}")
    print(f"Remaining to download: {len(remaining)}")
    print(f"Output directory: {MENU_DIR}")
    print()
    
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    
    attribution_entries = []
    batch_num = 0
    
    for i in range(0, len(remaining), BATCH_SIZE):
        batch = remaining[i:i + BATCH_SIZE]
        batch_num += 1
        print(f"\n{'='*60}")
        print(f"BATCH {batch_num}: processing {len(batch)} dishes")
        print(f"{'='*60}")
        
        for name, category, filename in batch:
            subdir = CAT_DIR.get(category, "")
            filepath = MENU_DIR / subdir / filename
            
            print(f"\nProcessing: {name} ({category}) -> {subdir}/{filename}")
            
            # Step 1: Search
            results = search_commons(session, name)
            if not results:
                print(f"  No search results for '{name}'")
                progress["failed"].append([name, category, filename, "No search results"])
                save_progress(progress)
                time.sleep(DELAY_BETWEEN_REQUESTS)
                continue
            
            # Step 2: Select best result
            dish_lower = name.lower()
            exact_matches = []
            partial_matches = []
            for r in results:
                title = r.get("title", "")
                title_lower = title.lower()
                dish_words = dish_lower.split()
                if all(w in title_lower for w in dish_words if len(w) > 2):
                    exact_matches.append(r)
                else:
                    partial_matches.append(r)
            
            best = exact_matches[0] if exact_matches else (partial_matches[0] if partial_matches else None)
            if not best:
                print(f"  No suitable result for '{name}'")
                progress["failed"].append([name, category, filename, "No suitable result"])
                save_progress(progress)
                time.sleep(DELAY_BETWEEN_REQUESTS)
                continue
            
            file_title = best["title"]

            # Step 3: Get image info
            info = get_image_info(session, file_title)
            if not info:
                print(f"  Could not get image info for '{file_title}'")
                progress["failed"].append([name, category, filename, "No image info"])
                save_progress(progress)
                time.sleep(DELAY_BETWEEN_REQUESTS)
                continue

            # Sanitize title/author for printing (remove emojis and non-ASCII)
            safe_title = file_title.encode("ascii", errors="replace").decode("ascii")
            safe_author = info["author"].encode("ascii", errors="replace").decode("ascii")
            print(f"  Found: {safe_title}")
            
            if info["mime"] != "image/jpeg":
                print(f"  Skipping non-JPEG: {info['mime']}")
                progress["failed"].append([name, category, filename, f"Not JPEG: {info['mime']}"])
                save_progress(progress)
                time.sleep(DELAY_BETWEEN_REQUESTS)
                continue
            
            image_url = info["thumburl"] if info["thumburl"] else info["url"]
            if not image_url:
                print(f"  No image URL for '{file_title}'")
                progress["failed"].append([name, category, filename, "No image URL"])
                save_progress(progress)
                time.sleep(DELAY_BETWEEN_REQUESTS)
                continue
            
            print(f"  URL: {image_url[:100]}...")
            print(f"  License: {info['license']} | Author: {safe_author} | Size: {info['width']}x{info['height']}")
            
            # Step 4: Download
            success, result = download_image(session, image_url, filepath)
            if not success:
                print(f"  Download failed: {result}")
                progress["failed"].append([name, category, filename, f"Download failed: {result}"])
                save_progress(progress)
                time.sleep(DELAY_BETWEEN_REQUESTS)
                continue
            
            detail = result
            print(f"  Downloaded OK: {detail['format']} {detail['size'][0]}x{detail['size'][1]} ({detail['bytes']} bytes)")
            
            progress["successful"].append([name, category, filename, "Downloaded"])
            attribution_entries.append({
                "product_name": name,
                "filename": filename,
                "category": category,
                "file_page": info["file_page"],
                "image_url": image_url,
                "author": info["author"],
                "license": info["license"],
                "license_url": info["license_url"],
            })
            
            append_attribution(attribution_entries)
            attribution_entries = []
            
            save_progress(progress)
            time.sleep(DELAY_BETWEEN_REQUESTS)
    
    # Final summary
    print(f"\n{'='*60}")
    print("DOWNLOAD COMPLETE")
    print(f"{'='*60}")
    print(f"Successful: {len(progress['successful'])}")
    print(f"Failed: {len(progress['failed'])}")
    print(f"Skipped: {len(progress['skipped'])}")
    
    if progress["failed"]:
        print("\nFailed dishes:")
        for entry in progress["failed"]:
            print(f"  - {entry[0]} ({entry[1]}): {entry[3]}")
    
    save_progress(progress)
    return 0


if __name__ == "__main__":
    sys.exit(main())
