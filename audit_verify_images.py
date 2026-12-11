import sys, os, json
sys.path.insert(0, 'backend')
from dotenv import load_dotenv
load_dotenv('backend/.env')
from main import app
from fastapi.testclient import TestClient
from PIL import Image

client = TestClient(app)
data = client.get('/api/menu/').json()

results = {
    "total": 0,
    "existing": 0,
    "missing": 0,
    "invalid": 0,
    "zero_byte": 0,
    "duplicate_urls": 0,
    "unique_files": 0,
    "details": []
}

url_to_files = {}
for item in data:
    name = item.get('name')
    cat = item.get('category')
    url = item.get('image_url')
    results["total"] += 1
    
    if not url:
        results["missing"] += 1
        results["details"].append({"name": name, "cat": cat, "url": url, "status": "NO URL"})
        continue
    
    # Resolve URL to filesystem path
    if url.startswith('/'):
        url = url[1:]
    path = os.path.join('frontend', 'public', url)
    
    if not os.path.exists(path):
        results["missing"] += 1
        results["details"].append({"name": name, "cat": cat, "url": url, "path": path, "status": "MISSING"})
        continue
    
    # Track URL usage
    url_to_files.setdefault(url, []).append(name)
    
    # Check zero-byte
    size = os.path.getsize(path)
    if size == 0:
        results["zero_byte"] += 1
        results["invalid"] += 1
        results["details"].append({"name": name, "cat": cat, "url": url, "path": path, "status": "ZERO BYTE"})
        continue
    
    # Try to open with Pillow
    try:
        with Image.open(path) as im:
            im.verify()  # verify integrity
        results["existing"] += 1
        results["details"].append({"name": name, "cat": cat, "url": url, "path": path, "status": "VALID", "size": size})
    except Exception as e:
        results["invalid"] += 1
        results["details"].append({"name": name, "cat": cat, "url": url, "path": path, "status": f"INVALID: {e}"})

# Check for duplicate URL assignments
dupes = {url: names for url, names in url_to_files.items() if len(names) > 1}
results["duplicate_urls"] = len(dupes)
results["unique_files"] = len(url_to_files)

print("=== AUDIT RESULTS ===")
print(f"Total menu items: {results['total']}")
print(f"Existing valid image files: {results['existing']}")
print(f"Missing image files: {results['missing']}")
print(f"Invalid image files: {results['invalid']}")
print(f"Zero-byte files: {results['zero_byte']}")
print(f"Duplicate URL assignments: {results['duplicate_urls']}")
print(f"Unique image files used: {results['unique_files']}")

print("\n=== MISSING ===")
for d in results["details"]:
    if d["status"] == "MISSING" or d["status"] == "NO URL":
        print(f"  {d['name']} ({d['cat']}): {d.get('url', 'NO URL')} -> {d.get('path', 'N/A')}")

print("\n=== INVALID ===")
for d in results["details"]:
    if d["status"].startswith("INVALID") or d["status"] == "ZERO BYTE":
        print(f"  {d['name']} ({d['cat']}): {d['status']}")

print("\n=== DUPLICATE URLS ===")
for url, names in dupes.items():
    print(f"  {url}: {names}")

# Save full results
with open('audit_results.json', 'w') as f:
    json.dump(results, f, indent=2)
print("\nFull results saved to audit_results.json")