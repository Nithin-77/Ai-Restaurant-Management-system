import os
from collections import Counter

ROOT = r"C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main"

dirs = [
    "frontend/public/images/menu/veg",
    "frontend/public/images/menu/non-veg",
    "frontend/public/images/menu/desserts",
    "frontend/public/images/menu/cool-drinks",
    "frontend/public/images/menu/drinks",
    "frontend/public/images/menu/backup_original",
    "frontend/public/images/ai photos",
]

for d in dirs:
    print(f"\n=== {d} ===")
    if not os.path.exists(d):
        print("  [DIRECTORY DOES NOT EXIST]")
        continue
    files = sorted(os.listdir(d))
    counts = Counter()
    for f in files:
        path = os.path.join(d, f)
        if os.path.isfile(path):
            ext = os.path.splitext(f)[1].lower()
            counts[ext] += 1
    total = sum(counts.values())
    for ext, n in sorted(counts.items()):
        print(f"  {ext or '[none]'}: {n}")
    print(f  TOTAL: {total}")
