import sys
sys.path.insert(0, r"C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\backend")
from database import SessionLocal
from models import Menu
db = SessionLocal()
items = db.query(Menu).all()
print("DB records:", len(items))
urls = [i.image_url for i in items]
print("Unique URLs:", len(set(urls)))
print("All start with /images/menu/:", all(u.startswith("/images/menu/") for u in urls))
print("All end with .webp:", all(u.endswith(".webp") for u in urls))
db.close()
