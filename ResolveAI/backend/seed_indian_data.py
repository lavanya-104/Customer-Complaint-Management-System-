"""
Migration and Seeding Script: Populate Indian Customers and Realistic Complaints into resolveai.db
"""
import os
import json
import sqlite3
import shutil
from datetime import datetime, timezone, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "resolveai.db")
BACKUP_PATH = os.path.join(os.path.dirname(__file__), "resolveai_backup_pre_indian.db")

# Backup existing database
if os.path.exists(DB_PATH):
    shutil.copy2(DB_PATH, BACKUP_PATH)
    print(f"[Backup] Saved backup to {BACKUP_PATH}")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Ensure missing columns exist in complaints table
cursor.execute("PRAGMA table_info(complaints)")
existing_cols = [col[1] for col in cursor.fetchall()]

for col_name, col_type in [
    ("order_id", "TEXT"),
    ("product_id", "TEXT"),
    ("product_name", "TEXT"),
    ("collection", "TEXT")
]:
    if col_name not in existing_cols:
        cursor.execute(f"ALTER TABLE complaints ADD COLUMN {col_name} {col_type}")
        print(f"[Schema] Added column {col_name} to complaints table.")

# 20 Indian Customers
CUSTOMERS = [
    {"id": "CUST-1001", "name": "Aarav Sharma", "email": "aarav.sharma@example.com", "phone": "+91 98201 12345", "location": "Worli, Mumbai, Maharashtra", "tier": "Platinum", "member_since": "2024-02-15", "lifetime_orders": 18, "total_spent": "₹1,48,500", "sentiment_trend": "Positive", "notes": "Long-time subscriber of GoodSpace eco-home essentials. Sensitive to shipping delays."},
    {"id": "CUST-1002", "name": "Ananya Patel", "email": "ananya.patel@example.com", "phone": "+91 98202 23456", "location": "Bodakdev, Ahmedabad, Gujarat", "tier": "Gold", "member_since": "2024-05-10", "lifetime_orders": 7, "total_spent": "₹64,200", "sentiment_trend": "Neutral", "notes": "Reported duplicate billing on checkout via UPI."},
    {"id": "CUST-1003", "name": "Rohan Mehta", "email": "rohan.mehta@example.com", "phone": "+91 98203 34567", "location": "Bandra West, Mumbai, Maharashtra", "tier": "Platinum", "member_since": "2023-11-20", "lifetime_orders": 29, "total_spent": "₹2,75,000", "sentiment_trend": "Positive", "notes": "Premium subscriber; frequent buyer of living room and lighting collections."},
    {"id": "CUST-1004", "name": "Priya Shah", "email": "priya.shah@example.com", "phone": "+91 98204 45678", "location": "Alkapuri, Vadodara, Gujarat", "tier": "Standard", "member_since": "2024-08-01", "lifetime_orders": 3, "total_spent": "₹24,999", "sentiment_trend": "Negative", "notes": "Followed up on fragile packaging for ceramic tableware."},
    {"id": "CUST-1005", "name": "Arjun Verma", "email": "arjun.verma@example.com", "phone": "+91 98205 56789", "location": "Indiranagar, Bengaluru, Karnataka", "tier": "Gold", "member_since": "2024-03-12", "lifetime_orders": 12, "total_spent": "₹98,400", "sentiment_trend": "Positive", "notes": "Reported shattered glassware in parcel; prompt replacement appreciated."},
    {"id": "CUST-1006", "name": "Kavya Desai", "email": "kavya.desai@example.com", "phone": "+91 98206 67890", "location": "Kothrud, Pune, Maharashtra", "tier": "Standard", "member_since": "2024-06-25", "lifetime_orders": 5, "total_spent": "₹42,100", "sentiment_trend": "Neutral", "notes": "Inquired about monitor stand riser balance and leveling feet."},
    {"id": "CUST-1007", "name": "Aditya Gupta", "email": "aditya.gupta@example.com", "phone": "+91 98207 78901", "location": "Connaught Place, New Delhi, Delhi", "tier": "Platinum", "member_since": "2023-09-18", "lifetime_orders": 21, "total_spent": "₹1,85,900", "sentiment_trend": "Positive", "notes": "Ordered large wool area rug and fluted coffee table."},
    {"id": "CUST-1008", "name": "Neha Joshi", "email": "neha.joshi@example.com", "phone": "+91 98208 89012", "location": "Navrangpura, Ahmedabad, Gujarat", "tier": "Gold", "member_since": "2024-01-05", "lifetime_orders": 11, "total_spent": "₹82,300", "sentiment_trend": "Positive", "notes": "Aromatherapy connoisseur; reported essential oil leakage during transit."},
    {"id": "CUST-1009", "name": "Ishaan Rao", "email": "ishaan.rao@example.com", "phone": "+91 98209 90123", "location": "Banjara Hills, Hyderabad, Telangana", "tier": "Platinum", "member_since": "2024-04-14", "lifetime_orders": 14, "total_spent": "₹1,24,000", "sentiment_trend": "Positive", "notes": "Purchased Minimalist Desk Lamp and ceramic tableware."},
    {"id": "CUST-1010", "name": "Sneha Iyer", "email": "sneha.iyer@example.com", "phone": "+91 98210 01234", "location": "Koramangala, Bengaluru, Karnataka", "tier": "Gold", "member_since": "2024-07-02", "lifetime_orders": 9, "total_spent": "₹74,500", "sentiment_trend": "Neutral", "notes": "Active home decor enthusiast; experienced UPI session timeout on checkout."},
    {"id": "CUST-1011", "name": "Vivaan Malhotra", "email": "vivaan.malhotra@example.com", "phone": "+91 98211 12345", "location": "C-Scheme, Jaipur, Rajasthan", "tier": "Standard", "member_since": "2024-09-11", "lifetime_orders": 3, "total_spent": "₹18,200", "sentiment_trend": "Negative", "notes": "Requested exchange of cable management spine for Silver variant."},
    {"id": "CUST-1012", "name": "Aditi Kapoor", "email": "aditi.kapoor@example.com", "phone": "+91 98212 23456", "location": "Vasant Vihar, New Delhi, Delhi", "tier": "Gold", "member_since": "2024-03-30", "lifetime_orders": 11, "total_spent": "₹94,800", "sentiment_trend": "Positive", "notes": "Reported hairline crack along timber grain on round fluted coffee table."},
    {"id": "CUST-1013", "name": "Rahul Nair", "email": "rahul.nair@example.com", "phone": "+91 98213 34567", "location": "Marine Drive, Kochi, Kerala", "tier": "Platinum", "member_since": "2023-12-05", "lifetime_orders": 22, "total_spent": "₹2,10,000", "sentiment_trend": "Positive", "notes": "Requested VIP anniversary gift packaging and calligraphy note."},
    {"id": "CUST-1014", "name": "Meera Kulkarni", "email": "meera.kulkarni@example.com", "phone": "+91 98214 45678", "location": "Shivaji Nagar, Pune, Maharashtra", "tier": "Standard", "member_since": "2024-08-19", "lifetime_orders": 5, "total_spent": "₹38,100", "sentiment_trend": "Neutral", "notes": "Returned matte black titanium cutlery set; requested intake receipt."},
    {"id": "CUST-1015", "name": "Karan Shah", "email": "karan.shah@example.com", "phone": "+91 98215 56789", "location": "Panampilly Nagar, Kochi, Kerala", "tier": "Gold", "member_since": "2024-05-22", "lifetime_orders": 8, "total_spent": "₹69,900", "sentiment_trend": "Positive", "notes": "Requested order cancellation on accidentally duplicated throw cushion."},
    {"id": "CUST-1016", "name": "Pooja Mishra", "email": "pooja.mishra@example.com", "phone": "+91 98216 67890", "location": "Salt Lake, Sector V, Kolkata, West Bengal", "tier": "Standard", "member_since": "2024-09-01", "lifetime_orders": 4, "total_spent": "₹28,800", "sentiment_trend": "Neutral", "notes": "Inquired on magnetic pegboard headphone weight capacities."},
    {"id": "CUST-1017", "name": "Siddharth Jain", "email": "siddharth.jain@example.com", "phone": "+91 98217 78901", "location": "Adyar, Chennai, Tamil Nadu", "tier": "Gold", "member_since": "2024-02-28", "lifetime_orders": 12, "total_spent": "₹1,05,000", "sentiment_trend": "Positive", "notes": "Complimentary organic beeswax wood care balm sent for olive wood servers."},
    {"id": "CUST-1018", "name": "Riya Choudhary", "email": "riya.choudhary@example.com", "phone": "+91 98218 89012", "location": "Vijay Nagar, Indore, Madhya Pradesh", "tier": "Standard", "member_since": "2024-10-01", "lifetime_orders": 2, "total_spent": "₹14,300", "sentiment_trend": "Negative", "notes": "Inquired about express replacement turnaround time."},
    {"id": "CUST-1019", "name": "Dhruv Agarwal", "email": "dhruv.agarwal@example.com", "phone": "+91 98219 90123", "location": "Mansarovar, Jaipur, Rajasthan", "tier": "Gold", "member_since": "2024-06-15", "lifetime_orders": 7, "total_spent": "₹58,400", "sentiment_trend": "Neutral", "notes": "Followed up on tracking status for living room textile items."},
    {"id": "CUST-1020", "name": "Tanvi Trivedi", "email": "tanvi.trivedi@example.com", "phone": "+91 98220 01234", "location": "Jubilee Hills, Hyderabad, Telangana", "tier": "Platinum", "member_since": "2023-10-10", "lifetime_orders": 19, "total_spent": "₹1,95,000", "sentiment_trend": "Positive", "notes": "Architectural client; ceiling pendant cord adjustment guide shared."}
]

# Upsert Customers
for c in CUSTOMERS:
    cursor.execute("""
        INSERT INTO customers (id, name, email, phone, location, tier, member_since, lifetime_orders, total_spent, sentiment_trend, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            name=excluded.name,
            email=excluded.email,
            phone=excluded.phone,
            location=excluded.location,
            tier=excluded.tier,
            member_since=excluded.member_since,
            lifetime_orders=excluded.lifetime_orders,
            total_spent=excluded.total_spent,
            sentiment_trend=excluded.sentiment_trend,
            notes=excluded.notes
    """, (
        c["id"], c["name"], c["email"], c["phone"], c["location"], c["tier"],
        c["member_since"], c["lifetime_orders"], c["total_spent"], c["sentiment_trend"],
        c["notes"], datetime.now(timezone.utc).isoformat()
    ))
print(f"[Customers] Upserted {len(CUSTOMERS)} Indian customer profiles.")

# Realistic Indian Complaints Dataset
COLLECTIONS_MAP = {
    "prod-lt": "Lighting",
    "prod-at": "Aromatherapy",
    "prod-ws": "Workspace",
    "prod-lr": "Living Room",
    "prod-kd": "Kitchen & Dining"
}

RAW_COMPLAINTS = [
    # Benchmark Case
    {
        "id": "CMP00124", "cust_id": "CUST-1009", "cust_name": "Ishaan Rao", "email": "ishaan.rao@example.com",
        "order_id": "ORD-GS-8821", "product_id": "prod-lt-03", "product_name": "Minimalist Desk Lamp", "collection": "Lighting",
        "category": "Product Quality", "sentiment": "Negative", "priority": "High", "status": "Open",
        "text": "The desk lamp arrived with a cracked ceramic base and does not turn on even after testing with three different wall sockets.",
        "assigned": "Ananya Mehta", "resolution": "",
        "notes": [
            ("Ananya Mehta", "Reviewing attached photo proof; hairline fracture across cast-ceramic stabilizing base has severed internal low-voltage wiring. Requesting zero-cost warranty swap authorization.")
        ],
        "keywords": ["cracked base", "does not turn on", "lighting defect", "damaged lamp", "replacement required"],
        "root_cause": "Fragile Ceramic Base Transit Impact",
        "rec_res": "Dispatch replacement desk lamp with reinforced internal corner cushioning. Zero-cost warranty swap authorized.",
        "summary": "Minimalist Desk Lamp arrived with cracked ceramic base and electrical failure; customer requests warranty replacement."
    },
    {
        "id": "CMP-2026-8801", "cust_id": "CUST-1001", "cust_name": "Aarav Sharma", "email": "aarav.sharma@example.com",
        "order_id": "ORD-GS-1001", "product_id": "prod-at-01", "product_name": "Ceramic Essential Oil Diffuser — White", "collection": "Aromatherapy",
        "category": "Delivery", "sentiment": "Negative", "priority": "High", "status": "In Progress",
        "text": "Parcel dispatch scan indicates package has been stuck at the Bhiwandi logistics hub for 7 days without any scan update. I paid extra for expedited express shipping.",
        "assigned": "Ananya Mehta", "resolution": "",
        "notes": [
            ("Ananya Mehta", "Contacted 3PL carrier hub supervisor. Expedited scan override initiated."),
            ("Operations Team", "Refunded ₹1,500 express delivery surcharge directly to original payment method.")
        ],
        "keywords": ["delayed delivery", "express shipping", "bhiwandi hub", "tracking stuck"],
        "root_cause": "Carrier Hub Staging & Scan Latency",
        "rec_res": "Expedite replacement parcel via courier air cargo; credit ₹1,500 shipping surcharge back to customer card.",
        "summary": "Expedited diffuser order delayed 7 days in regional carrier hub; shipping fee refunded and tracer opened."
    },
    {
        "id": "CMP-2026-8802", "cust_id": "CUST-1002", "cust_name": "Ananya Patel", "email": "ananya.patel@example.com",
        "order_id": "ORD-GS-1002", "product_id": "prod-ws-01", "product_name": "Solid Oak Desk Organizer Tray", "collection": "Workspace",
        "category": "Payment", "sentiment": "Negative", "priority": "Urgent", "status": "Open",
        "text": "Double charged during checkout on my Visa card. I tapped Submit Order once, but received two transaction confirmation SMS notifications from my bank for ₹3,798.",
        "assigned": "Ananya Mehta", "resolution": "",
        "notes": [
            ("Finance Desk", "Checking UPI gateway idempotent authorization keys for duplicate capture.")
        ],
        "keywords": ["duplicate charge", "double billing", "visa debit", "payment gateway"],
        "root_cause": "Payment Gateway Network Retry Collision",
        "rec_res": "Verify gateway authorization IDs and initiate instant reversal of redundant hold within 4 business hours.",
        "summary": "Customer charged twice for ₹3,798 on desk organizer purchase; duplicate authorization void pending."
    },
    {
        "id": "CMP-2026-8803", "cust_id": "CUST-1004", "cust_name": "Priya Shah", "email": "priya.shah@example.com",
        "order_id": "ORD-GS-1003", "product_id": "prod-lr-01", "product_name": "Textured Boucle Lounge Armchair", "collection": "Living Room",
        "category": "Product Quality", "sentiment": "Negative", "priority": "High", "status": "Escalated",
        "text": "The lounge armchair arrived with heavy transit freight damage. The timber frame beneath the left armrest is visibly fractured and the boucle fabric is scuffed.",
        "assigned": "Priya Shah", "resolution": "",
        "notes": [
            ("Priya Shah", "Freight carrier damage report received. Damage inspection team evaluating replacement dispatch.")
        ],
        "keywords": ["freight damage", "fractured frame", "scuffed fabric", "armchair"],
        "root_cause": "Bulky Furniture Stacking Impact in Freight Transit",
        "rec_res": "Schedule complimentary freight pickup for damaged unit and dispatch fresh factory-sealed armchair with corner armor.",
        "summary": "Boucle lounge armchair arrived with fractured structural wood and scuffed fabric; replacement scheduled."
    },
    {
        "id": "CMP-2026-8804", "cust_id": "CUST-1003", "cust_name": "Rohan Mehta", "email": "rohan.mehta@example.com",
        "order_id": "ORD-GS-1004", "product_id": "prod-at-03", "product_name": "Lavender & Chamomile Deep Sleep Mist", "collection": "Aromatherapy",
        "category": "Refund", "sentiment": "Positive", "priority": "Medium", "status": "Resolved",
        "text": "Return parcel was delivered to the warehouse 8 days ago via prepaid return label, but my refund had not been credited to my original payment card.",
        "assigned": "Ananya Mehta", "resolution": "Warehouse intake barcode matched. Full refund of ₹1,299 credited to Visa card ending in 4092. Reference TXN-998231.",
        "notes": [
            ("Finance Desk", "Refund processed via billing console. Customer notified by email.")
        ],
        "keywords": ["return delivered", "refund lag", "warehouse intake", "mist"],
        "root_cause": "Returns Quarantine Inspection Backlog",
        "rec_res": "Match return consignment slip manually in warehouse returns intake queue and release funds to customer card.",
        "summary": "Sleep mist return delivered 8 days ago; manual refund of ₹1,299 triggered successfully."
    },
    {
        "id": "CMP-2026-8805", "cust_id": "CUST-1005", "cust_name": "Arjun Verma", "email": "arjun.verma@example.com",
        "order_id": "ORD-GS-1005", "product_id": "prod-kd-03", "product_name": "Handblown Amber Wine Glasses (Set of 4)", "collection": "Kitchen & Dining",
        "category": "Product Quality", "sentiment": "Negative", "priority": "High", "status": "Resolved",
        "text": "Two out of the four handblown amber wine glasses arrived completely shattered inside the presentation box. The carton had insufficient bubble wrap protection.",
        "assigned": "Ananya Mehta", "resolution": "Issued instant 100% replacement set with reinforced air-cushion packaging. Courier tracking GS-EXP-9921.",
        "notes": [
            ("Ananya Mehta", "Warehouse packaging team instructed to double-box all handblown glassware.")
        ],
        "keywords": ["shattered glasses", "damaged in transit", "insufficient bubble wrap", "wine glasses"],
        "root_cause": "Artisanal Glassware Packaging Defect",
        "rec_res": "Issue 100% replacement set immediately using reinforced air-column packaging; notify packaging lead.",
        "summary": "Handblown wine glasses arrived broken due to thin interior wrap; priority replacement dispatched."
    },
    {
        "id": "CMP-2026-8806", "cust_id": "CUST-1006", "cust_name": "Kavya Desai", "email": "kavya.desai@example.com",
        "order_id": "ORD-GS-1006", "product_id": "prod-ws-03", "product_name": "Solid Walnut Monitor Stand Riser", "collection": "Workspace",
        "category": "Product Quality", "sentiment": "Negative", "priority": "Medium", "status": "In Progress",
        "text": "The walnut monitor stand has a noticeable wobble on flat surfaces because the left brass riser leg is approximately 3mm shorter than the right.",
        "assigned": "Priya Shah", "resolution": "",
        "notes": [
            ("Priya Shah", "Quality assurance inspected batch QA-WS-03. Dispatching precision leveling feet set.")
        ],
        "keywords": ["wobble", "uneven legs", "monitor stand", "walnut"],
        "root_cause": "Machined Leg Tolerances Inconsistency",
        "rec_res": "Send adhesive acoustic micro-shims or replacement CNC-machined brass riser feet set.",
        "summary": "Monitor stand exhibits 3mm uneven leg discrepancy; precision leveling feet package dispatched."
    },
    {
        "id": "CMP-2026-8807", "cust_id": "CUST-1007", "cust_name": "Aditya Gupta", "email": "aditya.gupta@example.com",
        "order_id": "ORD-GS-1007", "product_id": "prod-lr-03", "product_name": "Handwoven Wool Area Rug (5x7 ft)", "collection": "Living Room",
        "category": "Delivery", "sentiment": "Neutral", "priority": "Medium", "status": "Resolved",
        "text": "The courier marked my area rug delivery as 'Delivered to Resident' on Tuesday at 2 PM, but the package was left uncovered in the rain by the garden gate.",
        "assigned": "Ananya Mehta", "resolution": "Customer confirmed waterproof inner polybag protected the rug. Issued ₹2,500 store credit for courier negligence.",
        "notes": [
            ("Operations Team", "Filed SLA breach penalty notice with regional delivery service.")
        ],
        "keywords": ["unattended delivery", "rain exposure", "courier negligence", "area rug"],
        "root_cause": "Courier Proof of Delivery Protocol Non-Compliance",
        "rec_res": "Verify integrity of goods; compensate with courtesy store credit and log formal carrier violation penalty.",
        "summary": "Area rug left in rain by courier driver without signature; verified undamaged and issued ₹2,500 courtesy credit."
    },
    {
        "id": "CMP-2026-8808", "cust_id": "CUST-1008", "cust_name": "Neha Joshi", "email": "neha.joshi@example.com",
        "order_id": "ORD-GS-1008", "product_id": "prod-at-02", "product_name": "Ultrasonic Stone Aroma Vaporizer", "collection": "Aromatherapy",
        "category": "Product Quality", "sentiment": "Negative", "priority": "High", "status": "Open",
        "text": "The stone aroma vaporizer powers on and the LED light illuminates, but the ultrasonic plate produces no vapor mist even when filled to the max fill line.",
        "assigned": "Unassigned", "resolution": "",
        "notes": [],
        "keywords": ["no mist", "ultrasonic plate", "vaporizer", "led on"],
        "root_cause": "Ultrasonic Transducer Piezo Failure",
        "rec_res": "Authorize immediate replacement dispatch under GoodSpace 1-Year Quality Guarantee.",
        "summary": "Aroma vaporizer LED lights up but ultrasonic plate fails to vaporize water; defective unit."
    },
    {
        "id": "CMP-2026-8809", "cust_id": "CUST-1009", "cust_name": "Ishaan Rao", "email": "ishaan.rao@example.com",
        "order_id": "ORD-GS-1009", "product_id": "prod-kd-04", "product_name": "Stoneware Ramen Bowls (Set of 2)", "collection": "Kitchen & Dining",
        "category": "Delivery", "sentiment": "Negative", "priority": "High", "status": "In Progress",
        "text": "Shipment tracking shows 'Out for Delivery' for 3 consecutive days with no attempted delivery notice or phone call from the local delivery driver.",
        "assigned": "Priya Shah", "resolution": "",
        "notes": [
            ("Priya Shah", "Direct carrier dispatch manager contacted. Re-route scheduled for morning window.")
        ],
        "keywords": ["out for delivery loop", "delayed parcel", "no driver call", "ramen bowls"],
        "root_cause": "Last-Mile Delivery Route Overcapacity",
        "rec_res": "Instruct carrier supervisor to prioritize morning van delivery route with driver direct contact.",
        "summary": "Stoneware bowls stuck in 'Out for Delivery' status for 3 days; carrier escalations team notified."
    },
    {
        "id": "CMP-2026-8810", "cust_id": "CUST-1010", "cust_name": "Sneha Iyer", "email": "sneha.iyer@example.com",
        "order_id": "ORD-GS-1010", "product_id": "prod-lt-02", "product_name": "Dimmable Matte Scandi Table Lamp", "collection": "Lighting",
        "category": "Product Quality", "sentiment": "Neutral", "priority": "Medium", "status": "Resolved",
        "text": "The rotary dimmer switch on the base of the table lamp causes an audible buzzing hum when adjusted between 30% and 70% brightness levels.",
        "assigned": "Ananya Mehta", "resolution": "Sent replacement electronic dimmer module compatible with LED trailing-edge bulbs.",
        "notes": [
            ("Ananya Mehta", "Customer tested replacement dimmer module and confirmed buzzing resolved.")
        ],
        "keywords": ["buzzing hum", "rotary dimmer", "scandi lamp", "electrical noise"],
        "root_cause": "Dimmer Triac Incompatibility with LED Driver",
        "rec_res": "Provide trailing-edge electronic dimmer replacement kit or swap complete fixture.",
        "summary": "Table lamp buzzing under partial dimming; resolved by sending compatible electronic dimmer module."
    },
    {
        "id": "CMP-2026-8811", "cust_id": "CUST-1011", "cust_name": "Vivaan Malhotra", "email": "vivaan.malhotra@example.com",
        "order_id": "ORD-GS-1011", "product_id": "prod-ws-02", "product_name": "Aluminum Under-Desk Cable Spine", "collection": "Workspace",
        "category": "Customer Support", "sentiment": "Positive", "priority": "Low", "status": "Closed",
        "text": "Requested assistance with mounting the cable spine onto a non-standard 40mm solid bamboo desk top without pre-drilled pilot holes.",
        "assigned": "Ananya Mehta", "resolution": "Provided technical mounting diagram and recommended 16mm wood screws. Customer successfully installed unit.",
        "notes": [
            ("Ananya Mehta", "Installation guide sent via PDF.")
        ],
        "keywords": ["cable spine", "mounting assistance", "bamboo desk", "screws"],
        "root_cause": "Inquiry on Non-Standard Tabletop Thickness",
        "rec_res": "Supply technical CAD guide and recommended screw gauge for solid wood substrates.",
        "summary": "Customer sought technical advice on under-desk cable organizer mounting; resolved with CAD guide."
    },
    {
        "id": "CMP-2026-8812", "cust_id": "CUST-1012", "cust_name": "Aditi Kapoor", "email": "aditi.kapoor@example.com",
        "order_id": "ORD-GS-1012", "product_id": "prod-lr-02", "product_name": "Solid Ash Fluted Round Coffee Table", "collection": "Living Room",
        "category": "Delivery", "sentiment": "Negative", "priority": "Urgent", "status": "Escalated",
        "text": "White-glove freight carrier missed the scheduled delivery window twice without notifying me, leaving me waiting at home for 8 hours across two days.",
        "assigned": "Ananya Mehta", "resolution": "",
        "notes": [
            ("Operations Team", "Carrier regional operations manager contacted. White-glove delivery rescheduled with priority Saturday slot.")
        ],
        "keywords": ["missed appointment", "white glove", "freight delay", "coffee table"],
        "root_cause": "Freight Carrier Dispatch Scheduling Default",
        "rec_res": "Enforce Saturday morning guaranteed delivery slot; issue ₹3,000 GoodSpace concierge gift voucher.",
        "summary": "White-glove furniture delivery missed two scheduled appointments; carrier management escalated."
    },
    {
        "id": "CMP-2026-8813", "cust_id": "CUST-1013", "cust_name": "Rahul Nair", "email": "rahul.nair@example.com",
        "order_id": "ORD-GS-1013", "product_id": "prod-lt-03", "product_name": "Smoked Glass Arc Floor Lamp", "collection": "Lighting",
        "category": "Product Quality", "sentiment": "Neutral", "priority": "Medium", "status": "Under Review",
        "text": "The smoked glass orb has a small 5mm air bubble trapped in the blown glass near the top rim. I would like to know if this is normal craftsmanship or a defect.",
        "assigned": "Priya Shah", "resolution": "",
        "notes": [
            ("Priya Shah", "Artisan glassblower reviewed photo. Minor bubble within normal artisanal tolerance, but offering exchange if customer prefers perfection.")
        ],
        "keywords": ["air bubble", "blown glass", "floor lamp", "craftsmanship"],
        "root_cause": "Handblown Glass Minor Trapped Inclusion",
        "rec_res": "Offer customer choice of artisanal variance explanation or complimentary exchange for machine-inspected orb.",
        "summary": "Customer inquiry regarding 5mm glass bubble on smoked floor lamp; artisan review in progress."
    },
    {
        "id": "CMP-2026-8814", "cust_id": "CUST-1014", "cust_name": "Meera Kulkarni", "email": "meera.kulkarni@example.com",
        "order_id": "ORD-GS-1014", "product_id": "prod-kd-02", "product_name": "Matte Black Titanium Cutlery Set (24pc)", "collection": "Kitchen & Dining",
        "category": "Refund", "sentiment": "Neutral", "priority": "Medium", "status": "In Progress",
        "text": "Returned the cutlery set unopened because the matte black finish did not match our existing tableware. Awaiting return receipt confirmation.",
        "assigned": "Ananya Mehta", "resolution": "",
        "notes": [
            ("Ananya Mehta", "Return scanned at Bhiwandi warehouse. Awaiting final warehouse intake checklist.")
        ],
        "keywords": ["cutlery return", "finish mismatch", "return tracking", "warehouse"],
        "root_cause": "Customer Preference Return Intake Flow",
        "rec_res": "Confirm receipt barcode and trigger instant payment reversal back to original payment method.",
        "summary": "Cutlery set returned unopened due to aesthetic preference; intake confirmation pending."
    },
    {
        "id": "CMP-2026-8815", "cust_id": "CUST-1015", "cust_name": "Karan Shah", "email": "karan.shah@example.com",
        "order_id": "ORD-GS-1015", "product_id": "prod-lr-04", "product_name": "Washed Belgian Linen Throw Cushion", "collection": "Living Room",
        "category": "Order Cancellation", "sentiment": "Positive", "priority": "Medium", "status": "Resolved",
        "text": "Accidentally selected 3 cushions instead of 1 during checkout. Requested cancellation within 15 minutes of placing the order.",
        "assigned": "Ananya Mehta", "resolution": "Cancelled order before warehouse picking slip generated. Instant full UPI refund issued.",
        "notes": [
            ("Customer Support", "Customer re-ordered 1 cushion under new order.")
        ],
        "keywords": ["order cancellation", "accidental quantity", "instant refund", "cushion"],
        "root_cause": "Checkout Cart Misclick Prior to Dispatch",
        "rec_res": "Void order picking ticket immediately and release full payment hold back to customer.",
        "summary": "Accidental order quantity caught within 15 minutes; successfully cancelled and refunded."
    },
    {
        "id": "CMP-2026-8816", "cust_id": "CUST-1016", "cust_name": "Pooja Mishra", "email": "pooja.mishra@example.com",
        "order_id": "ORD-GS-1016", "product_id": "prod-ws-05", "product_name": "Modular Magnetic Desk Pegboard", "collection": "Workspace",
        "category": "Payment", "sentiment": "Negative", "priority": "High", "status": "Open",
        "text": "My credit card was charged ₹2,999, but the checkout portal threw an error 'Transaction processing exception' and no order confirmation email was received.",
        "assigned": "Unassigned", "resolution": "",
        "notes": [],
        "keywords": ["payment deducted", "transaction error", "no confirmation", "pegboard"],
        "root_cause": "Checkout Session Timeout After Payment Capture",
        "rec_res": "Reconcile payment transaction ID with pending orders table; create order record or trigger instant reversal.",
        "summary": "Payment deducted for pegboard order without generated order confirmation; payment reconciliation needed."
    },
    {
        "id": "CMP-2026-8817", "cust_id": "CUST-1017", "cust_name": "Siddharth Jain", "email": "siddharth.jain@example.com",
        "order_id": "ORD-GS-1017", "product_id": "prod-kd-05", "product_name": "Hand-Carved Olive Wood Salad Servers", "collection": "Kitchen & Dining",
        "category": "Product Quality", "sentiment": "Positive", "priority": "Low", "status": "Resolved",
        "text": "The salad servers arrived with very dry wood grain and no food-safe oil treatment. They look dull compared to the catalog photographs.",
        "assigned": "Priya Shah", "resolution": "Dispatched complimentary organic beeswax and walnut oil care balm kit. Customer delighted with resulting luster.",
        "notes": [
            ("Priya Shah", "Customer sent updated photo with glowing review.")
        ],
        "keywords": ["dry wood", "salad servers", "oil treatment", "care balm"],
        "root_cause": "Unseasoned Olive Wood Timber Prep",
        "rec_res": "Send complimentary organic mineral oil and beeswax conditioning kit with instructions.",
        "summary": "Salad servers arrived unconditioned; resolved with complimentary organic wood balm kit."
    },
    {
        "id": "CMP-2026-8818", "cust_id": "CUST-1020", "cust_name": "Tanvi Trivedi", "email": "tanvi.trivedi@example.com",
        "order_id": "ORD-GS-1018", "product_id": "prod-lt-04", "product_name": "Handwoven Rattan Dome Ceiling Pendant", "collection": "Lighting",
        "category": "Delivery", "sentiment": "Negative", "priority": "High", "status": "Under Review",
        "text": "Package box arrived crushed on one side with torn exterior tape. The rattan weave has sustained an indentation that won't pop back into place.",
        "assigned": "Priya Shah", "resolution": "",
        "notes": [
            ("Priya Shah", "Evaluating whether steam re-shaping is safe or if priority courier replacement should be dispatched.")
        ],
        "keywords": ["crushed box", "dented rattan", "courier damage", "ceiling pendant"],
        "root_cause": "Fragile Woven Lamp Shade Transit Crushing",
        "rec_res": "Dispatch replacement pendant in rigid outer wooden crate and collect damaged unit.",
        "summary": "Rattan pendant shade arrived dented inside crushed outer box; replacement unit being prepped."
    },
    {
        "id": "CMP-2026-8819", "cust_id": "CUST-1001", "cust_name": "Aarav Sharma", "email": "aarav.sharma@example.com",
        "order_id": "ORD-GS-1001", "product_id": "prod-kd-01", "product_name": "Artisan Ceramic Dinnerware Set", "collection": "Kitchen & Dining",
        "category": "Product Quality", "sentiment": "Neutral", "priority": "Medium", "status": "In Progress",
        "text": "Two of the large dinner plates have uneven bottom foot glazing, causing them to slightly rock on our wooden dining table.",
        "assigned": "Ananya Mehta", "resolution": "",
        "notes": [
            ("Ananya Mehta", "Sending 2 replacement dinner plates with hand-sanded unglazed foot rings.")
        ],
        "keywords": ["uneven foot", "rocking plate", "dinnerware", "ceramic"],
        "root_cause": "Artisanal Foot Ring Kiln Settling",
        "rec_res": "Inspect batch for foot flatness and send 2 hand-trued replacement plates.",
        "summary": "Dinner plates have slight foot ring wobble; 2 hand-trued replacement plates being dispatched."
    },
    {
        "id": "CMP-2026-8820", "cust_id": "CUST-1002", "cust_name": "Ananya Patel", "email": "ananya.patel@example.com",
        "order_id": "ORD-GS-1002", "product_id": "prod-ws-01", "product_name": "Solid Oak Desk Organizer Tray", "collection": "Workspace",
        "category": "Customer Support", "sentiment": "Positive", "priority": "Low", "status": "Closed",
        "text": "Inquired whether the oak pen tray is treated with natural Danish oil and if it can accommodate a fountain pen collection safely without staining.",
        "assigned": "Priya Shah", "resolution": "Detailed wood finish specifications provided. Velvet pen insert accessory recommended.",
        "notes": [
            ("Priya Shah", "Inquiry handled within 45 minutes.")
        ],
        "keywords": ["pen tray", "danish oil", "fountain pen", "wood finish"],
        "root_cause": "Product Care & Finish Material Inquiry",
        "rec_res": "Provide archival safety specifications and maintenance guidelines for natural oiled wood.",
        "summary": "Customer inquired on fountain pen safety with oiled oak tray; material specs provided."
    }
]

# Wipe old test complaints to replace with pure authentic Indian dataset
cursor.execute("DELETE FROM internal_notes")
cursor.execute("DELETE FROM ai_triage_predictions")
cursor.execute("DELETE FROM complaints")
print("[Database] Purged old complaints to insert authentic Indian customer records.")

for comp in RAW_COMPLAINTS:
    created_dt = datetime.now(timezone.utc) - timedelta(days=20 - (abs(hash(comp["id"])) % 18))
    cursor.execute("""
        INSERT INTO complaints (
            id, customer_id, customer_name, customer_email, order_id, product_id, product_name, collection,
            complaint_text, category, sentiment, priority, status, resolution, assigned_to, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        comp["id"], comp["cust_id"], comp["cust_name"], comp["email"],
        comp["order_id"], comp["product_id"], comp["product_name"], comp["collection"],
        comp["text"], comp["category"], comp["sentiment"], comp["priority"],
        comp["status"], comp["resolution"], comp["assigned"],
        created_dt.isoformat(), created_dt.isoformat()
    ))

    # Notes
    for idx, (author, note_text) in enumerate(comp.get("notes", [])):
        note_id = f"note-{comp['id']}-{idx+1}"
        cursor.execute("""
            INSERT INTO internal_notes (id, complaint_id, author, text, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            note_id, comp["id"], author, note_text,
            (created_dt + timedelta(hours=2)).isoformat()
        ))

    # AI Triage
    ai_id = f"ai-{comp['id']}"
    confidence = 0.94 if comp["priority"] in ["High", "Urgent"] else 0.88
    sent_score = -0.85 if comp["sentiment"] == "Negative" else (0.45 if comp["sentiment"] == "Positive" else 0.0)
    entities = [
        {"text": comp["product_name"], "type": "PRODUCT"},
        {"text": comp["collection"], "type": "COLLECTION"},
        {"text": comp["category"], "type": "CATEGORY"}
    ]
    cursor.execute("""
        INSERT INTO ai_triage_predictions (
            id, complaint_id, is_simulated, suggested_category, confidence_score, sentiment_score,
            predicted_priority, keywords_json, entities_json, similar_complaints_json,
            recommended_resolution, root_cause_cluster, summary
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        ai_id, comp["id"], 1, comp["category"], confidence, sent_score,
        comp["priority"], json.dumps(comp.get("keywords", [])),
        json.dumps(entities), json.dumps(["CMP00124", "CMP-2026-8801"]),
        comp.get("rec_res", "Assign to customer experience lead for swift verification."),
        comp.get("root_cause", "Operational Channel Lag"),
        comp.get("summary", comp["text"][:100])
    ))

conn.commit()
conn.close()

print(f"[Done] Successfully seeded {len(RAW_COMPLAINTS)} complaints with authentic Indian names in {DB_PATH}.")
