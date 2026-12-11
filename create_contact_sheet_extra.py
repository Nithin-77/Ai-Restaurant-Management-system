from PIL import Image, ImageDraw, ImageFont
import os

ROOT = r"C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main"
AI_PHOTOS = os.path.join(ROOT, "frontend", "public", "images", "ai photos")

# 9 extra + 1 ambiguous (Kesar Pista Kulfi) = 10 images
# Note: Masala Chaas and Sizzling Brownie are both extra AND ambiguous
contact_items = [
    ("cool drinks", "Masala Chaas.png", "Extra + Ambiguous\npossibly Buttermilk"),
    ("cool drinks", "Mixed Fruit Juice.png", "Extra\nno matching dish"),
    ("cool drinks", "Rose Falooda.png", "Extra\nno matching dish"),
    ("cool drinks", "Salted Lassi.png", "Extra\nno matching dish"),
    ("desserts", "Malpua.png", "Extra\nno matching dish"),
    ("desserts", "Motichoor Ladoo.png", "Extra\nno matching dish"),
    ("desserts", "Mysore Pak.png", "Extra\nno matching dish"),
    ("desserts", "Phirni.png", "Extra\nno matching dish"),
    ("desserts", "Sizzling Brownie with Ice Cream.png", "Extra + Ambiguous\npossibly Chocolate Lava Cake"),
    ("desserts", "Kesar Pista Kulfi.png", "Ambiguous\nsaffron variant of Pista Kulfi"),
]

# Load images
images = []
for folder, filename, note in contact_items:
    src = os.path.join(AI_PHOTOS, folder, filename)
    if os.path.exists(src):
        try:
            img = Image.open(src)
            img.thumbnail((300, 300), Image.Resampling.LANCZOS)
            images.append((img, filename, note, folder))
            print(f"Loaded: {folder}/{filename} -> {img.size}")
        except Exception as e:
            print(f"Failed to load {src}: {e}")
    else:
        print(f"NOT FOUND: {src}")

# Create contact sheet grid (5 cols x 2 rows for 10 images)
cols = 5
rows = (len(images) + cols - 1) // cols
thumb_w, thumb_h = 300, 300
padding = 10
label_h = 60

sheet_w = cols * (thumb_w + padding) + padding
sheet_h = rows * (thumb_h + label_h + padding) + padding

sheet = Image.new("RGB", (sheet_w, sheet_h), "white")
draw = ImageDraw.Draw(sheet)

# Try to load a font
font = None
try:
    font = ImageFont.truetype("arial.ttf", 14)
except:
    try:
        font = ImageFont.load_default()
    except:
        pass

for idx, (img, filename, note, folder) in enumerate(images):
    row = idx // cols
    col = idx % cols
    x = padding + col * (thumb_w + padding)
    y = padding + row * (thumb_h + label_h + padding)
    
    # Paste image
    sheet.paste(img, (x, y))
    
    # Draw label
    label_y = y + thumb_h + 5
    text = f"{folder}/{filename}\n{note}"
    if font:
        draw.text((x, label_y), text, fill="black", font=font)
    else:
        draw.text((x, label_y), text, fill="black")

# Save
output = os.path.join(ROOT, "contact_sheet_extra_ambiguous.png")
sheet.save(output)
print(f"Contact sheet saved: {output} ({sheet_w}x{sheet_h})")
