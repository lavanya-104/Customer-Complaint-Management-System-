import sqlite3
import json
import os

db_path = os.path.join(os.path.dirname(__file__), "resolveai.db")
seed_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "backend", "app", "catalogue_seed.json"))

print(f"Connecting to database: {db_path}")
print(f"Reading catalogue seed: {seed_path}")

conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    price REAL NOT NULL,
    formatted_price TEXT,
    image TEXT NOT NULL,
    in_stock INTEGER NOT NULL DEFAULT 1,
    rating REAL NOT NULL DEFAULT 4.5,
    created_at TEXT NOT NULL
)
""")

with open(seed_path, "r", encoding="utf-8") as f:
    products = json.load(f)

for p in products:
    formatted = p.get("formattedPrice") or f"₹{int(p['price']):,}"
    cur.execute("""
        INSERT INTO products (id, name, category, description, price, formatted_price, image, in_stock, rating, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            name=excluded.name,
            category=excluded.category,
            description=excluded.description,
            price=excluded.price,
            formatted_price=excluded.formatted_price,
            image=excluded.image,
            in_stock=excluded.in_stock,
            rating=excluded.rating
    """, (
        p["id"], p["name"], p["category"], p["description"], float(p["price"]),
        formatted, p["image"], 1 if p.get("inStock", True) else 0,
        float(p.get("rating", 4.5)), "2026-10-15T00:00:00Z"
    ))

conn.commit()
count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
print(f"SUCCESS: Seeded {count} products in resolveai.db!")

# Also check distribution across categories
distribution = cur.execute("SELECT category, COUNT(*) FROM products GROUP BY category").fetchall()
for cat, cnt in distribution:
    print(f"  - {cat}: {cnt} items")

conn.close()
