import os, json, hashlib
from PIL import Image

ROOT = r"C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main"
AI_PHOTOS = os.path.join(ROOT, "frontend", "public", "images", "ai photos")
MENU_IMAGES = os.path.join(ROOT, "frontend", "public", "images", "menu")

# Load the mapping report
report = json.load(open(os.path.join(ROOT, "image_mapping_report.json")))

# Confidence filter: only HIGH and MEDIUM confidence matches that are NOT extras/ambiguous
# From the report, matched dishes have match_status == "MATCHED"
# Extras have match_status starting with "EXTRA"
# UNMAPPED should not exist since we had 0 unmapped

# Define which source images to SKIP (ambiguous + extra source images)
SKIP_SOURCE_FILES = {
    "Kesar Pista Kulfi.png",  # medium confidence - manual review per user approval
    "Masala Chaas.png",       # ambiguous/extra per user approval
    "Sizzling Brownie with Ice Cream.png",  # ambiguous/extra per user approval
}

# Define the slugify function (same as in report generation)
def slugify(name):
    return name.lower().replace(" (non-alcoholic)","").replace(" ","-").replace("(","").replace(")","").replace("'","")

# Category folder mapping
CAT_MAP = {
    "veg": ("Veg", "veg"),
    "non veg": ("Non-Veg", "non-veg"),
    "desserts": ("Desserts", "desserts"),
    "cool drinks": ("Cool Drinks", "cool-drinks"),
}

# Track stats
stats = {
    "total_matched_in_report": 0,
    "skipped_existing": 0,
    "created_new": 0,
    "skipped_ambiguous_extra": 0,
    "errors": [],
}

# Process each report entry
for r in report:
    # Only process matched dishes (not extras)
    if r["match_status"] != "MATCHED":
        continue
    
    # Skip ambiguous dishes per user approval
    # Check by original filename (more precise than matched_dish which may differ)
    orig_filename = r["original_filename"]
    if orig_filename in SKIP_SOURCE_FILES:
        print(f"SKIP (ambiguous source): {r['matched_dish']} ({r['folder']}/{orig_filename})")
        stats["skipped_ambiguous_extra"] += 1
        continue
    
    # Skip if dish is None (shouldn't happen for MATCHED)
    if r["matched_dish"] is None:
        continue
    
    stats["total_matched_in_report"] += 1
    
    cat_name, dest_cat = CAT_MAP[r["folder"]]
    proposed_dest = r["proposed_destination"]  # e.g. /images/menu/veg/shahi-paneer.webp
    
    # Check if destination already exists
    dest_path = os.path.join(MENU_IMAGES, dest_cat, os.path.basename(proposed_dest))
    if os.path.exists(dest_path):
        print(f"EXISTS (skip): {r['matched_dish']} -> {dest_path}")
        stats["skipped_existing"] += 1
        continue
    
    # Create destination directory
    dest_dir = os.path.join(MENU_IMAGES, dest_cat)
    os.makedirs(dest_dir, exist_ok=True)
    
    # Reconstruct source path from folder + filename
    src_path = os.path.join(AI_PHOTOS, r["folder"], r["original_filename"])
    
    if not os.path.exists(src_path):
        print(f"ERROR: source not found: {src_path}")
        stats["errors"].append(f"Source not found: {src_path}")
        continue
    
    try:
        # Open PNG and convert to WebP
        with Image.open(src_path) as im:
            # Convert RGBA to RGB if necessary (WebP requires RGB for some cases)
            if im.mode == "RGBA":
                background = Image.new("RGB", im.size, (255, 255, 255))
                background.paste(im, (0, 0), im.split()[3])
                im = background
            elif im.mode != "RGB":
                im = im.convert("RGB")
            
            # Save as WebP
            webp_path = os.path.join(dest_dir, os.path.basename(proposed_dest))
            im.save(webp_path, "WEBP", quality=85)
            stats["created_new"] += 1
            print(f"CREATED: {r['matched_dish']} -> {webp_path} ({im.size[0]}x{im.size[1]}, mode={im.mode})")
    except Exception as e:
        print(f"ERROR creating {r['matched_dish']}: {e}")
        stats["errors"].append(f"Error creating {r['matched_dish']}: {e}")

# Print final stats
print()
print("="*50)
print("INTEGRATION SUMMARY")
print("="*50)
print(f"Total matched in report: {stats['total_matched_in_report']}")
print(f"Skipped (existing destination): {stats['skipped_existing']}")
print(f"Created new WebP files: {stats['created_new']}")
print(f"Skipped (ambiguous/extra): {stats['skipped_ambiguous_extra']}")
print(f"Errors: {len(stats['errors'])}")
for e in stats["errors"]:
    print(f"  - {e}")
print()
print("Integration complete. No ambiguous/extra images were assigned.")
PYEOF_PLACEHOLDER = None