"""
Download missing food images from Wikimedia Commons using original file URLs with long delays.
"""
import os
import requests
from pathlib import Path
import time

# Base directory
BASE_DIR = Path(r"C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\public\images\menu")

# Missing images with original file URLs (not thumbnails)
MISSING_IMAGES = {
    # Veg (3)
    "veg/veg-kolhapuri.webp": "https://upload.wikimedia.org/wikipedia/commons/8/8a/Kolhapuri_misal.jpg",
    "veg/hara-bhara-kebab.webp": "https://upload.wikimedia.org/wikipedia/commons/7/7a/Hara_bhara_kebab.jpg",
    "veg/stuffed-cheese-naan.webp": "https://upload.wikimedia.org/wikipedia/commons/4/4d/Stuffed_naan.jpg",
    
    # Non-Veg (2)
    "non-veg/amritsari-fish-fry.webp": "https://upload.wikimedia.org/wikipedia/commons/9/9e/Amritsari_fish.jpg",
    "non-veg/prawn-fry.webp": "https://upload.wikimedia.org/wikipedia/commons/6/6a/Prawn_fry.jpg",
    
    # Desserts (6)
    "desserts/motichoor-ladoo.webp": "https://upload.wikimedia.org/wikipedia/commons/5/5c/Motichoor_ladoo.jpg",
    "desserts/kesar-pista-kulfi.webp": "https://upload.wikimedia.org/wikipedia/commons/3/3a/Kulfi_with_pistachios.jpg",
    "desserts/double-ka-meetha.webp": "https://upload.wikimedia.org/wikipedia/commons/2/2d/Double_ka_meetha.jpg",
    "desserts/cheesecake.webp": "https://upload.wikimedia.org/wikipedia/commons/6/64/Cheesecake_with_strawberries.jpg",
    "desserts/moong-dal-halwa.webp": "https://upload.wikimedia.org/wikipedia/commons/8/8d/Moong_dal_halwa.jpg",
    "desserts/sizzling-brownie-ice-cream.webp": "https://upload.wikimedia.org/wikipedia/commons/1/1e/Sizzling_brownie.jpg",
    
    # Drinks (4)
    "drinks/blue-lagoon-mocktail.webp": "https://upload.wikimedia.org/wikipedia/commons/8/8c/Blue_lagoon_cocktail.jpg",
    "drinks/mixed-fruit-juice.webp": "https://upload.wikimedia.org/wikipedia/commons/7/7d/Mixed_fruit_juice.jpg",
    "drinks/iced-lemon-tea.webp": "https://upload.wikimedia.org/wikipedia/commons/5/5e/Iced_tea_with_lemon.jpg",
    "drinks/rose-milk.webp": "https://upload.wikimedia.org/wikipedia/commons/4/4a/Rose_milk.jpg",
}

# Alternative URLs in case primary fails
ALTERNATIVE_URLS = {
    "veg/veg-kolhapuri.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/4/4e/Kolhapuri_vegetable.jpg",
    ],
    "veg/hara-bhara-kebab.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/5/5c/Hara_bhara_kebab_2.jpg",
    ],
    "veg/stuffed-cheese-naan.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/2/2f/Cheese_naan.jpg",
    ],
    "non-veg/amritsari-fish-fry.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/1/1c/Fish_fry_amritsari.jpg",
    ],
    "non-veg/prawn-fry.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/7/7d/Fried_prawns.jpg",
    ],
    "desserts/motichoor-ladoo.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/8/8f/Motichoor_laddu.jpg",
    ],
    "desserts/kesar-pista-kulfi.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/7/7b/Kulfi_pista.jpg",
    ],
    "desserts/double-ka-meetha.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/9/9b/Double_ka_meetha_2.jpg",
    ],
    "desserts/cheesecake.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/7/7f/New_York_cheesecake.jpg",
    ],
    "desserts/moong-dal-halwa.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/6/6b/Moong_dal_ka_halwa.jpg",
    ],
    "desserts/sizzling-brownie-ice-cream.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/2/2c/Brownie_with_ice_cream.jpg",
    ],
    "drinks/blue-lagoon-mocktail.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/3/3d/Blue_lagoon_drink.jpg",
    ],
    "drinks/mixed-fruit-juice.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/1/1a/Fruit_juice_mixture.jpg",
    ],
    "drinks/iced-lemon-tea.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/8/8b/Iced_lemon_tea.jpg",
    ],
    "drinks/rose-milk.webp": [
        "https://upload.wikimedia.org/wikipedia/commons/5/5f/Rose_milk_drink.jpg",
    ],
}

def download_image(url, filepath, alt_urls=None):
    """Download an image from URL and save as WebP."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://commons.wikimedia.org/',
    }
    
    urls_to_try = [url]
    if alt_urls:
        urls_to_try.extend(alt_urls)
    
    for try_url in urls_to_try:
        try:
            print(f"  Downloading: {try_url}")
            response = requests.get(try_url, headers=headers, timeout=60, stream=True)
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('Content-Type', '')
            if 'image' not in content_type:
                print(f"    Warning: Content-Type is {content_type}")
            
            # Save as WebP
            from PIL import Image
            import io
            
            img = Image.open(io.BytesIO(response.content))
            # Convert to RGB if necessary (for WebP)
            if img.mode in ('RGBA', 'LA', 'P'):
                # Create white background
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize to max 800px on longest side
            max_size = 800
            if max(img.size) > max_size:
                img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            
            # Save as WebP
            img.save(filepath, 'WEBP', quality=85, method=6)
            
            file_size = filepath.stat().st_size
            print(f"    [OK] Saved: {filepath.name} ({file_size:,} bytes, {img.size[0]}x{img.size[1]})")
            return True
            
        except Exception as e:
            print(f"    [FAIL] Failed: {try_url} - {e}")
            continue
    
    return False

def main():
    print(f"Downloading {len(MISSING_IMAGES)} missing images...")
    print("=" * 60)
    print("Using original file URLs with 60-second delays to avoid rate limiting")
    print("=" * 60)
    
    success_count = 0
    failed = []
    
    for i, (rel_path, url) in enumerate(MISSING_IMAGES.items()):
        filepath = BASE_DIR / rel_path
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"\n[{i+1}/{len(MISSING_IMAGES)}] {rel_path}")
        alt_urls = ALTERNATIVE_URLS.get(rel_path, [])
        
        if download_image(url, filepath, ALTERNATIVE_URLS.get(rel_path)):
            success_count += 1
        else:
            failed.append(rel_path)
        
        # Be very respectful to the server - 60 second delay
        if i < len(MISSING_IMAGES) - 1:
            print(f"    Waiting 60 seconds before next request...")
            time.sleep(60)
    
    print("\n" + "=" * 60)
    print(f"Completed: {success_count}/{len(MISSING_IMAGES)} successful")
    
    if failed:
        print(f"\nFailed ({len(failed)}):")
        for f in failed:
            print(f"  - {f}")
    else:
        print("\n[OK] All images downloaded successfully!")

if __name__ == "__main__":
    main()