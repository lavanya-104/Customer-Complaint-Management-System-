import os
import json
import sqlite3
from datetime import datetime, timezone, timedelta
# pyrefly: ignore[import, missing-import]
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.user import User
from app.models.customer import Customer
from app.models.order import Order, OrderItem
from app.models.complaint import Complaint
from app.models.note import InternalNote
from app.models.ai import AiTriagePrediction
from app.core.security import get_password_hash
from app.core.permissions import UserRole

# -------------------------------------------------------------
# Fictional Test Dataset Definitions
# -------------------------------------------------------------

DEMO_CUSTOMERS = [
    {"id": "CUST-1001", "name": "Aarav Sharma", "email": "aarav.sharma@example.com", "phone": "+91 98201 12345", "location": "Worli, Mumbai, Maharashtra", "tier": "Platinum", "member_since": "2024-02-15", "lifetime_orders": 18, "total_spent": "₹1,48,500", "sentiment_trend": "Positive"},
    {"id": "CUST-1002", "name": "Ananya Patel", "email": "ananya.patel@example.com", "phone": "+91 98202 23456", "location": "Bodakdev, Ahmedabad, Gujarat", "tier": "Gold", "member_since": "2024-05-10", "lifetime_orders": 7, "total_spent": "₹64,200", "sentiment_trend": "Neutral"},
    {"id": "CUST-1003", "name": "Rohan Mehta", "email": "rohan.mehta@example.com", "phone": "+91 98203 34567", "location": "Bandra West, Mumbai, Maharashtra", "tier": "Platinum", "member_since": "2023-11-20", "lifetime_orders": 29, "total_spent": "₹2,75,000", "sentiment_trend": "Positive"},
    {"id": "CUST-1004", "name": "Priya Shah", "email": "priya.shah@example.com", "phone": "+91 98204 45678", "location": "Alkapuri, Vadodara, Gujarat", "tier": "Standard", "member_since": "2024-08-01", "lifetime_orders": 3, "total_spent": "₹24,999", "sentiment_trend": "Negative"},
    {"id": "CUST-1005", "name": "Arjun Verma", "email": "arjun.verma@example.com", "phone": "+91 98205 56789", "location": "Indiranagar, Bengaluru, Karnataka", "tier": "Gold", "member_since": "2024-03-12", "lifetime_orders": 12, "total_spent": "₹98,400", "sentiment_trend": "Positive"},
    {"id": "CUST-1006", "name": "Kavya Desai", "email": "kavya.desai@example.com", "phone": "+91 98206 67890", "location": "Kothrud, Pune, Maharashtra", "tier": "Standard", "member_since": "2024-06-25", "lifetime_orders": 5, "total_spent": "₹42,100", "sentiment_trend": "Neutral"},
    {"id": "CUST-1007", "name": "Aditya Gupta", "email": "aditya.gupta@example.com", "phone": "+91 98207 78901", "location": "Connaught Place, New Delhi, Delhi", "tier": "Platinum", "member_since": "2023-09-18", "lifetime_orders": 21, "total_spent": "₹1,85,900", "sentiment_trend": "Positive"},
    {"id": "CUST-1008", "name": "Neha Joshi", "email": "neha.joshi@example.com", "phone": "+91 98208 89012", "location": "Navrangpura, Ahmedabad, Gujarat", "tier": "Gold", "member_since": "2024-01-05", "lifetime_orders": 11, "total_spent": "₹82,300", "sentiment_trend": "Positive"},
    {"id": "CUST-1009", "name": "Ishaan Rao", "email": "ishaan.rao@example.com", "phone": "+91 98209 90123", "location": "Banjara Hills, Hyderabad, Telangana", "tier": "Platinum", "member_since": "2024-04-14", "lifetime_orders": 14, "total_spent": "₹1,24,000", "sentiment_trend": "Positive"},
    {"id": "CUST-1010", "name": "Sneha Iyer", "email": "sneha.iyer@example.com", "phone": "+91 98210 01234", "location": "Koramangala, Bengaluru, Karnataka", "tier": "Gold", "member_since": "2024-07-02", "lifetime_orders": 9, "total_spent": "₹74,500", "sentiment_trend": "Neutral"},
    {"id": "CUST-1011", "name": "Vivaan Malhotra", "email": "vivaan.malhotra@example.com", "phone": "+91 98211 12345", "location": "C-Scheme, Jaipur, Rajasthan", "tier": "Standard", "member_since": "2024-09-11", "lifetime_orders": 3, "total_spent": "₹18,200", "sentiment_trend": "Negative"},
    {"id": "CUST-1012", "name": "Aditi Kapoor", "email": "aditi.kapoor@example.com", "phone": "+91 98212 23456", "location": "Vasant Vihar, New Delhi, Delhi", "tier": "Gold", "member_since": "2024-03-30", "lifetime_orders": 11, "total_spent": "₹94,800", "sentiment_trend": "Positive"},
    {"id": "CUST-1013", "name": "Rahul Nair", "email": "rahul.nair@example.com", "phone": "+91 98213 34567", "location": "Marine Drive, Kochi, Kerala", "tier": "Platinum", "member_since": "2023-12-05", "lifetime_orders": 22, "total_spent": "₹2,10,000", "sentiment_trend": "Positive"},
    {"id": "CUST-1014", "name": "Meera Kulkarni", "email": "meera.kulkarni@example.com", "phone": "+91 98214 45678", "location": "Shivaji Nagar, Pune, Maharashtra", "tier": "Standard", "member_since": "2024-08-19", "lifetime_orders": 5, "total_spent": "₹38,100", "sentiment_trend": "Neutral"},
    {"id": "CUST-1015", "name": "Karan Shah", "email": "karan.shah@example.com", "phone": "+91 98215 56789", "location": "Panampilly Nagar, Kochi, Kerala", "tier": "Gold", "member_since": "2024-05-22", "lifetime_orders": 8, "total_spent": "₹69,900", "sentiment_trend": "Positive"},
    {"id": "CUST-1016", "name": "Pooja Mishra", "email": "pooja.mishra@example.com", "phone": "+91 98216 67890", "location": "Salt Lake, Sector V, Kolkata, West Bengal", "tier": "Standard", "member_since": "2024-09-01", "lifetime_orders": 4, "total_spent": "₹28,800", "sentiment_trend": "Neutral"},
    {"id": "CUST-1017", "name": "Siddharth Jain", "email": "siddharth.jain@example.com", "phone": "+91 98217 78901", "location": "Adyar, Chennai, Tamil Nadu", "tier": "Gold", "member_since": "2024-02-28", "lifetime_orders": 12, "total_spent": "₹1,05,000", "sentiment_trend": "Positive"},
    {"id": "CUST-1018", "name": "Riya Choudhary", "email": "riya.choudhary@example.com", "phone": "+91 98218 89012", "location": "Vijay Nagar, Indore, Madhya Pradesh", "tier": "Standard", "member_since": "2024-10-01", "lifetime_orders": 2, "total_spent": "₹14,300", "sentiment_trend": "Negative"},
    {"id": "CUST-1019", "name": "Dhruv Agarwal", "email": "dhruv.agarwal@example.com", "phone": "+91 98219 90123", "location": "Mansarovar, Jaipur, Rajasthan", "tier": "Gold", "member_since": "2024-06-15", "lifetime_orders": 7, "total_spent": "₹58,400", "sentiment_trend": "Neutral"},
    {"id": "CUST-1020", "name": "Tanvi Trivedi", "email": "tanvi.trivedi@example.com", "phone": "+91 98220 01234", "location": "Jubilee Hills, Hyderabad, Telangana", "tier": "Platinum", "member_since": "2023-10-10", "lifetime_orders": 19, "total_spent": "₹1,95,000", "sentiment_trend": "Positive"},
]

DEMO_ORDERS = [
    {
        "id": 1001, "customer_email": "aarav.sharma@example.com", "status": "Delivered", "delivery_address": "Flat 402, Sea Green Apts, Worli, Mumbai, Maharashtra 400018", "payment_method": "UPI",
        "items": [
            {"product_id": "prod-kd-01", "name": "Artisan Ceramic Dinnerware Set", "price": 4999.0, "qty": 1},
            {"product_id": "prod-at-01", "name": "Ceramic Essential Oil Diffuser — White", "price": 2499.0, "qty": 1}
        ]
    },
    {
        "id": 1002, "customer_email": "ananya.patel@example.com", "status": "Delivered", "delivery_address": "Plot 18, Bodakdev Enclave, Ahmedabad, Gujarat 380054", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-ws-01", "name": "Solid Oak Desk Organizer Tray", "price": 1899.0, "qty": 2}
        ]
    },
    {
        "id": 1003, "customer_email": "rohan.mehta@example.com", "status": "Delivered", "delivery_address": "42 Hill Road, Bandra West, Mumbai, Maharashtra 400050", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-lr-01", "name": "Textured Boucle Lounge Armchair", "price": 24999.0, "qty": 1}
        ]
    },
    {
        "id": 1004, "customer_email": "priya.shah@example.com", "status": "Delivered", "delivery_address": "12 Jetalpur Road, Alkapuri, Vadodara, Gujarat 390007", "payment_method": "Net Banking",
        "items": [
            {"product_id": "prod-lt-01", "name": "Minimalist Brass Pendant Light", "price": 4599.0, "qty": 2},
            {"product_id": "prod-at-03", "name": "Lavender & Chamomile Deep Sleep Mist", "price": 1299.0, "qty": 1}
        ]
    },
    {
        "id": 1005, "customer_email": "arjun.verma@example.com", "status": "Delivered", "delivery_address": "204 Indiranagar 100ft Road, Bengaluru, Karnataka 560038", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-kd-03", "name": "Handblown Amber Wine Glasses (Set of 4)", "price": 3299.0, "qty": 1}
        ]
    },
    {
        "id": 1006, "customer_email": "kavya.desai@example.com", "status": "Delivered", "delivery_address": "88 Mayur Colony, Kothrud, Pune, Maharashtra 411038", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-ws-03", "name": "Solid Walnut Monitor Stand Riser", "price": 3899.0, "qty": 1},
            {"product_id": "prod-ws-04", "name": "Full Grain Leather Desk Mat — Saddle", "price": 2199.0, "qty": 1}
        ]
    },
    {
        "id": 1007, "customer_email": "aditya.gupta@example.com", "status": "Delivered", "delivery_address": "15 Barakhamba Road, Connaught Place, New Delhi, Delhi 110001", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-lr-03", "name": "Handwoven Wool Area Rug (5x7 ft)", "price": 14999.0, "qty": 1}
        ]
    },
    {
        "id": 1008, "customer_email": "neha.joshi@example.com", "status": "Delivered", "delivery_address": "7 Shreyas Crossing, Navrangpura, Ahmedabad, Gujarat 380009", "payment_method": "UPI",
        "items": [
            {"product_id": "prod-at-02", "name": "Ultrasonic Stone Aroma Vaporizer", "price": 3499.0, "qty": 1},
            {"product_id": "prod-at-04", "name": "Pure Sandalwood & Bergamot Oil (30ml)", "price": 899.0, "qty": 2}
        ]
    },
    {
        "id": 1009, "customer_email": "ishaan.rao@example.com", "status": "Shipped", "delivery_address": "Road No. 12, Banjara Hills, Hyderabad, Telangana 500034", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-kd-04", "name": "Stoneware Ramen Bowls (Set of 2)", "price": 1999.0, "qty": 2}
        ]
    },
    {
        "id": 1010, "customer_email": "sneha.iyer@example.com", "status": "Shipped", "delivery_address": "102 4th Block, Koramangala, Bengaluru, Karnataka 560034", "payment_method": "UPI",
        "items": [
            {"product_id": "prod-lt-02", "name": "Dimmable Matte Scandi Table Lamp", "price": 3799.0, "qty": 1}
        ]
    },
    {
        "id": 1011, "customer_email": "vivaan.malhotra@example.com", "status": "Confirmed", "delivery_address": "34 Prithviraj Road, C-Scheme, Jaipur, Rajasthan 302001", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-ws-02", "name": "Aluminum Under-Desk Cable Spine", "price": 1499.0, "qty": 1}
        ]
    },
    {
        "id": 1012, "customer_email": "aditi.kapoor@example.com", "status": "Delivered", "delivery_address": "B-45 Poorvi Marg, Vasant Vihar, New Delhi, Delhi 110057", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-lr-02", "name": "Solid Ash Fluted Round Coffee Table", "price": 18999.0, "qty": 1}
        ]
    },
    {
        "id": 1013, "customer_email": "rahul.nair@example.com", "status": "Delivered", "delivery_address": "18 Marine Drive Promenade, Kochi, Kerala 682031", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-lt-03", "name": "Smoked Glass Arc Floor Lamp", "price": 11499.0, "qty": 1},
            {"product_id": "prod-at-05", "name": "Cedarwood & Wild Patchouli Candle", "price": 1199.0, "qty": 2}
        ]
    },
    {
        "id": 1014, "customer_email": "meera.kulkarni@example.com", "status": "Delivered", "delivery_address": "65 Gokhale Road, Shivaji Nagar, Pune, Maharashtra 411005", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-kd-02", "name": "Matte Black Titanium Cutlery Set (24pc)", "price": 4299.0, "qty": 1}
        ]
    },
    {
        "id": 1015, "customer_email": "karan.shah@example.com", "status": "Confirmed", "delivery_address": "22 Panampilly Avenue, Kochi, Kerala 682036", "payment_method": "UPI",
        "items": [
            {"product_id": "prod-lr-04", "name": "Washed Belgian Linen Throw Cushion", "price": 1499.0, "qty": 3}
        ]
    },
    {
        "id": 1016, "customer_email": "pooja.mishra@example.com", "status": "Pending", "delivery_address": "Sector V, Salt Lake, Kolkata, West Bengal 700091", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-ws-05", "name": "Modular Magnetic Desk Pegboard", "price": 2999.0, "qty": 1}
        ]
    },
    {
        "id": 1017, "customer_email": "siddharth.jain@example.com", "status": "Delivered", "delivery_address": "14 Sardar Patel Road, Adyar, Chennai, Tamil Nadu 600020", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-kd-05", "name": "Hand-Carved Olive Wood Salad Servers", "price": 1899.0, "qty": 1},
            {"product_id": "prod-kd-01", "name": "Artisan Ceramic Dinnerware Set", "price": 4999.0, "qty": 1}
        ]
    },
    {
        "id": 1018, "customer_email": "tanvi.trivedi@example.com", "status": "Delivered", "delivery_address": "52 AB Road, Vijay Nagar, Indore, Madhya Pradesh 452010", "payment_method": "Credit Card",
        "items": [
            {"product_id": "prod-lt-04", "name": "Handwoven Rattan Dome Ceiling Pendant", "price": 5499.0, "qty": 1}
        ]
    }
]

DEMO_COMPLAINTS = [
    # 4 Historical Complaints from ResolveAI
    {
        "id": "CMP-2026-8801", "customer_email": "aarav.sharma@example.com", "order_id": 1001, "product_id": "prod-at-01", "product_name": "Ceramic Essential Oil Diffuser — White",
        "category": "Delivery", "status": "In Progress", "priority": "High", "sentiment": "Negative",
        "description": "Parcel dispatch scan indicates package has been stuck at the Bhiwandi logistics hub for 7 days without any scan update. I paid for expedited shipping.",
        "assigned_to": "Ananya Mehta", "resolution": "", "notes": ["Contacted 3PL carrier hub supervisor. Expedited scan override initiated."]
    },
    {
        "id": "CMP-2026-8802", "customer_email": "ananya.patel@example.com", "order_id": 1002, "product_id": "prod-ws-01", "product_name": "Solid Oak Desk Organizer Tray",
        "category": "Payment", "status": "Open", "priority": "Urgent", "sentiment": "Negative",
        "description": "Double charged during checkout on my Visa card. I tapped Submit Order once, but received two transaction confirmation SMS notifications from my bank for ₹3,798.",
        "assigned_to": "Ananya Mehta", "resolution": "", "notes": ["Checking UPI gateway idempotent authorization keys for duplicate capture."]
    },
    {
        "id": "CMP-2026-8803", "customer_email": "priya.shah@example.com", "order_id": 1003, "product_id": "prod-lr-01", "product_name": "Textured Boucle Lounge Armchair",
        "category": "Product Quality", "status": "Escalated", "priority": "High", "sentiment": "Negative",
        "description": "The lounge armchair arrived with heavy transit freight damage. The timber frame beneath the left armrest is visibly fractured and the boucle fabric is scuffed.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Freight carrier damage report received. Damage inspection team evaluating replacement dispatch."]
    },
    {
        "id": "CMP-2026-8804", "customer_email": "rohan.mehta@example.com", "order_id": 1004, "product_id": "prod-at-03", "product_name": "Lavender & Chamomile Deep Sleep Mist",
        "category": "Refund", "status": "Resolved", "priority": "Medium", "sentiment": "Positive",
        "description": "Return parcel was delivered to the warehouse 8 days ago via prepaid return label, but my refund had not been credited to my original payment card.",
        "assigned_to": "Ananya Mehta", "resolution": "Warehouse intake barcode matched. Full refund of ₹1,299 credited to Visa card ending in 4092. Reference TXN-998231.",
        "notes": ["Refund processed via billing console. Customer notified by email."]
    },

    # Additional 32 Realistic Complaints
    {
        "id": "CMP-2026-8805", "customer_email": "arjun.verma@example.com", "order_id": 1005, "product_id": "prod-kd-03", "product_name": "Handblown Amber Wine Glasses (Set of 4)",
        "category": "Product Quality", "status": "Resolved", "priority": "High", "sentiment": "Negative",
        "description": "Two out of the four handblown amber wine glasses arrived completely shattered inside the presentation box. The carton had insufficient bubble wrap protection.",
        "assigned_to": "Ananya Mehta", "resolution": "Issued instant 100% replacement set with reinforced air-cushion packaging. Courier tracking GS-EXP-9921.",
        "notes": ["Warehouse packaging team instructed to double-box all handblown glassware."]
    },
    {
        "id": "CMP-2026-8806", "customer_email": "kavya.desai@example.com", "order_id": 1006, "product_id": "prod-ws-03", "product_name": "Solid Walnut Monitor Stand Riser",
        "category": "Product Quality", "status": "In Progress", "priority": "Medium", "sentiment": "Negative",
        "description": "The walnut monitor stand has a noticeable wobble on flat surfaces because the left brass riser leg is approximately 3mm shorter than the right.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Quality assurance inspected batch QA-WS-03. Dispatching precision leveling feet set."]
    },
    {
        "id": "CMP-2026-8807", "customer_email": "aditya.gupta@example.com", "order_id": 1007, "product_id": "prod-lr-03", "product_name": "Handwoven Wool Area Rug (5x7 ft)",
        "category": "Delivery", "status": "Resolved", "priority": "Medium", "sentiment": "Neutral",
        "description": "The courier marked my area rug delivery as 'Delivered to Resident' on Tuesday at 2 PM, but the package was left uncovered in the rain by the garden gate.",
        "assigned_to": "Ananya Mehta", "resolution": "Customer confirmed waterproof inner polybag protected the rug. Issued ₹2,500 store credit for courier negligence.",
        "notes": ["Filed SLA breach penalty notice with regional delivery service."]
    },
    {
        "id": "CMP-2026-8808", "customer_email": "neha.joshi@example.com", "order_id": 1008, "product_id": "prod-at-02", "product_name": "Ultrasonic Stone Aroma Vaporizer",
        "category": "Product Quality", "status": "Open", "priority": "High", "sentiment": "Negative",
        "description": "The stone aroma vaporizer powers on and the LED light illuminates, but the ultrasonic plate produces no vapor mist even when filled to the max fill line.",
        "assigned_to": "Unassigned", "resolution": "", "notes": []
    },
    {
        "id": "CMP-2026-8809", "customer_email": "ishaan.rao@example.com", "order_id": 1009, "product_id": "prod-kd-04", "product_name": "Stoneware Ramen Bowls (Set of 2)",
        "category": "Delivery", "status": "In Progress", "priority": "High", "sentiment": "Negative",
        "description": "Shipment tracking shows 'Out for Delivery' for 3 consecutive days with no attempted delivery notice or phone call from the local delivery driver.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Direct carrier dispatch manager contacted. Re-route scheduled for morning window."]
    },
    {
        "id": "CMP-2026-8810", "customer_email": "sneha.iyer@example.com", "order_id": 1010, "product_id": "prod-lt-02", "product_name": "Dimmable Matte Scandi Table Lamp",
        "category": "Product Quality", "status": "Resolved", "priority": "Medium", "sentiment": "Neutral",
        "description": "The rotary dimmer switch on the base of the table lamp causes an audible buzzing hum when adjusted between 30% and 70% brightness levels.",
        "assigned_to": "Ananya Mehta", "resolution": "Sent replacement electronic dimmer module compatible with LED trailing-edge bulbs.",
        "notes": ["Customer tested replacement dimmer module and confirmed buzzing resolved."]
    },
    {
        "id": "CMP-2026-8811", "customer_email": "vivaan.malhotra@example.com", "order_id": 1011, "product_id": "prod-ws-02", "product_name": "Aluminum Under-Desk Cable Spine",
        "category": "Customer Support", "status": "Closed", "priority": "Low", "sentiment": "Positive",
        "description": "Requested assistance with mounting the cable spine onto a non-standard 40mm solid bamboo desk top without pre-drilled pilot holes.",
        "assigned_to": "Ananya Mehta", "resolution": "Provided technical mounting diagram and recommended 16mm wood screws. Customer successfully installed unit.",
        "notes": ["Installation guide sent via PDF."]
    },
    {
        "id": "CMP-2026-8812", "customer_email": "aditi.kapoor@example.com", "order_id": 1012, "product_id": "prod-lr-02", "product_name": "Solid Ash Fluted Round Coffee Table",
        "category": "Delivery", "status": "Escalated", "priority": "Urgent", "sentiment": "Negative",
        "description": "White-glove freight carrier missed the scheduled delivery window twice without notifying me, leaving me waiting at home for 8 hours across two days.",
        "assigned_to": "Ananya Mehta", "resolution": "", "notes": ["Carrier regional operations manager contacted. White-glove delivery rescheduled with priority Saturday slot."]
    },
    {
        "id": "CMP-2026-8813", "customer_email": "rahul.nair@example.com", "order_id": 1013, "product_id": "prod-lt-03", "product_name": "Smoked Glass Arc Floor Lamp",
        "category": "Product Quality", "status": "Under Review", "priority": "Medium", "sentiment": "Neutral",
        "description": "The smoked glass orb has a small 5mm air bubble trapped in the blown glass near the top rim. I would like to know if this is normal craftsmanship or a defect.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Artisan glassblower reviewed photo. Minor bubble within normal artisanal tolerance, but offering exchange if customer prefers perfection."]
    },
    {
        "id": "CMP-2026-8814", "customer_email": "meera.kulkarni@example.com", "order_id": 1014, "product_id": "prod-kd-02", "product_name": "Matte Black Titanium Cutlery Set (24pc)",
        "category": "Refund", "status": "In Progress", "priority": "Medium", "sentiment": "Neutral",
        "description": "Returned the cutlery set unopened because the matte black finish did not match our existing tableware. Awaiting return receipt confirmation.",
        "assigned_to": "Ananya Mehta", "resolution": "", "notes": ["Return scanned at Bhiwandi warehouse. Awaiting final warehouse intake checklist."]
    },
    {
        "id": "CMP-2026-8815", "customer_email": "karan.shah@example.com", "order_id": 1015, "product_id": "prod-lr-04", "product_name": "Washed Belgian Linen Throw Cushion",
        "category": "Order Cancellation", "status": "Resolved", "priority": "Medium", "sentiment": "Positive",
        "description": "Accidentally selected 3 cushions instead of 1 during checkout. Requested cancellation within 15 minutes of placing the order.",
        "assigned_to": "Ananya Mehta", "resolution": "Cancelled order before warehouse picking slip generated. Instant full UPI refund issued.",
        "notes": ["Customer re-ordered 1 cushion under new order."]
    },
    {
        "id": "CMP-2026-8816", "customer_email": "pooja.mishra@example.com", "order_id": 1016, "product_id": "prod-ws-05", "product_name": "Modular Magnetic Desk Pegboard",
        "category": "Payment", "status": "Open", "priority": "High", "sentiment": "Negative",
        "description": "My credit card was charged ₹2,999, but the checkout portal threw an error 'Transaction processing exception' and no order confirmation email was received.",
        "assigned_to": "Unassigned", "resolution": "", "notes": []
    },
    {
        "id": "CMP-2026-8817", "customer_email": "siddharth.jain@example.com", "order_id": 1017, "product_id": "prod-kd-05", "product_name": "Hand-Carved Olive Wood Salad Servers",
        "category": "Product Quality", "status": "Resolved", "priority": "Low", "sentiment": "Positive",
        "description": "The salad servers arrived with very dry wood grain and no food-safe oil treatment. They look dull compared to the catalog photographs.",
        "assigned_to": "Priya Shah", "resolution": "Dispatched complimentary organic beeswax and walnut oil care balm kit. Customer delighted with resulting luster.",
        "notes": ["Customer sent updated photo with glowing review."]
    },
    {
        "id": "CMP-2026-8818", "customer_email": "tanvi.trivedi@example.com", "order_id": 1018, "product_id": "prod-lt-04", "product_name": "Handwoven Rattan Dome Ceiling Pendant",
        "category": "Delivery", "status": "Under Review", "priority": "High", "sentiment": "Negative",
        "description": "Package box arrived crushed on one side with torn exterior tape. The rattan weave has sustained an indentation that won't pop back into place.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Evaluating whether steam re-shaping is safe or if priority courier replacement should be dispatched."]
    },
    {
        "id": "CMP-2026-8819", "customer_email": "aarav.sharma@example.com", "order_id": 1001, "product_id": "prod-kd-01", "product_name": "Artisan Ceramic Dinnerware Set",
        "category": "Product Quality", "status": "In Progress", "priority": "Medium", "sentiment": "Neutral",
        "description": "Two of the large dinner plates have uneven bottom glazing, causing them to scratch our wooden dining table when moved.",
        "assigned_to": "Ananya Mehta", "resolution": "", "notes": ["Sending 2 replacement dinner plates with hand-sanded unglazed foot rings."]
    },
    {
        "id": "CMP-2026-8820", "customer_email": "ananya.patel@example.com", "order_id": 1002, "product_id": "prod-ws-01", "product_name": "Solid Oak Desk Organizer Tray",
        "category": "Customer Support", "status": "Closed", "priority": "Low", "sentiment": "Positive",
        "description": "Inquired whether the oak pen tray is treated with natural Danish oil and if it can accommodate a fountain pen collection safely.",
        "assigned_to": "Priya Shah", "resolution": "Detailed wood finish specifications provided. Velvet pen insert accessory recommended.",
        "notes": ["Inquiry handled within 45 minutes."]
    },
    {
        "id": "CMP-2026-8821", "customer_email": "priya.shah@example.com", "order_id": 1003, "product_id": "prod-lr-01", "product_name": "Textured Boucle Lounge Armchair",
        "category": "Delivery", "status": "Resolved", "priority": "High", "sentiment": "Neutral",
        "description": "Requested proof of delivery signature as freight carrier driver left the armchair box outside on the pavement during my absence.",
        "assigned_to": "Ananya Mehta", "resolution": "Proof of delivery inspected; driver failed to obtain signature. Courier company issued formal apology and ₹2,500 shipping fee credit.",
        "notes": ["Customer verified chair was undamaged after unboxing."]
    },
    {
        "id": "CMP-2026-8822", "customer_email": "rohan.mehta@example.com", "order_id": 1004, "product_id": "prod-lt-01", "product_name": "Minimalist Brass Pendant Light",
        "category": "Product Quality", "status": "Submitted", "priority": "Medium", "sentiment": "Neutral",
        "description": "The ceiling mounting bracket included in the box is missing two M4 grub screws needed to secure the brass canopy.",
        "assigned_to": "Unassigned", "resolution": "", "notes": []
    },
    {
        "id": "CMP-2026-8823", "customer_email": "arjun.verma@example.com", "order_id": 1005, "product_id": "prod-kd-03", "product_name": "Handblown Amber Wine Glasses (Set of 4)",
        "category": "Refund", "status": "Resolved", "priority": "Medium", "sentiment": "Positive",
        "description": "Price drop occurred 2 days after my purchase during the Autumn promotion. Requesting price match adjustment.",
        "assigned_to": "Ananya Mehta", "resolution": "Price protection policy applied. Difference of ₹600 refunded to original credit card.",
        "notes": ["Standard 7-day price guarantee honored."]
    },
    {
        "id": "CMP-2026-8824", "customer_email": "kavya.desai@example.com", "order_id": 1006, "product_id": "prod-ws-04", "product_name": "Full Grain Leather Desk Mat — Saddle",
        "category": "Product Quality", "status": "Open", "priority": "Low", "sentiment": "Neutral",
        "description": "The leather desk mat has curled edges along the left side that have not flattened out after 48 hours out of the shipping tube.",
        "assigned_to": "Unassigned", "resolution": "", "notes": []
    },
    {
        "id": "CMP-2026-8825", "customer_email": "aditya.gupta@example.com", "order_id": 1007, "product_id": "prod-lr-03", "product_name": "Handwoven Wool Area Rug (5x7 ft)",
        "category": "Product Quality", "status": "Under Review", "priority": "Medium", "sentiment": "Neutral",
        "description": "The wool rug has a strong lanolin fiber odor that persists despite ventilating the living room with open windows for four days.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Natural undyed wool fiber aeration instructions sent. Offering deodorizing dry treatment voucher if smell persists."]
    },
    {
        "id": "CMP-2026-8826", "customer_email": "neha.joshi@example.com", "order_id": 1008, "product_id": "prod-at-04", "product_name": "Pure Sandalwood & Bergamot Oil (30ml)",
        "category": "Delivery", "status": "Resolved", "priority": "High", "sentiment": "Negative",
        "description": "The essential oil bottle cap had loosened in transit and approximately half the liquid leaked into the carton packaging.",
        "assigned_to": "Ananya Mehta", "resolution": "Full bottle replacement dispatched via express courier with induction heat seal cap.",
        "notes": ["Packaged in leakproof heat-sealed sleeve."]
    },
    {
        "id": "CMP-2026-8827", "customer_email": "ishaan.rao@example.com", "order_id": 1009, "product_id": "prod-kd-04", "product_name": "Stoneware Ramen Bowls (Set of 2)",
        "category": "Product Quality", "status": "Submitted", "priority": "Low", "sentiment": "Positive",
        "description": "The ramen bowls are beautiful and very high quality! I am only writing to ask if they are officially safe for 800W microwave reheating.",
        "assigned_to": "Unassigned", "resolution": "", "notes": []
    },
    {
        "id": "CMP-2026-8828", "customer_email": "sneha.iyer@example.com", "order_id": 1010, "product_id": "prod-lt-02", "product_name": "Dimmable Matte Scandi Table Lamp",
        "category": "Payment", "status": "Resolved", "priority": "High", "sentiment": "Neutral",
        "description": "Bank debited payment via Google Pay UPI, but the store checkout screen displayed session timeout error.",
        "assigned_to": "Ananya Mehta", "resolution": "UPI reference matched with payment aggregator. Order manually confirmed and expedited to picking.",
        "notes": ["Manual order confirmation completed."]
    },
    {
        "id": "CMP-2026-8829", "customer_email": "vivaan.malhotra@example.com", "order_id": 1011, "product_id": "prod-ws-02", "product_name": "Aluminum Under-Desk Cable Spine",
        "category": "Order Cancellation", "status": "In Progress", "priority": "Medium", "sentiment": "Negative",
        "description": "Ordered wrong color variant (ordered Black instead of Silver). Requested exchange before package leaves facility.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Warehouse notified to swap SKU to Silver variant before carrier handoff."]
    },
    {
        "id": "CMP-2026-8830", "customer_email": "aditi.kapoor@example.com", "order_id": 1012, "product_id": "prod-lr-02", "product_name": "Solid Ash Fluted Round Coffee Table",
        "category": "Product Quality", "status": "Escalated", "priority": "Urgent", "sentiment": "Negative",
        "description": "Coffee table top has a prominent 4-inch hairline crack running parallel to the wood grain on the outer perimeter.",
        "assigned_to": "Ananya Mehta", "resolution": "", "notes": ["Production timber moisture kiln-drying logs reviewed. Arranging replacement tabletop."]
    },
    {
        "id": "CMP-2026-8831", "customer_email": "rahul.nair@example.com", "order_id": 1013, "product_id": "prod-at-05", "product_name": "Cedarwood & Wild Patchouli Candle",
        "category": "Customer Support", "status": "Closed", "priority": "Low", "sentiment": "Positive",
        "description": "Customer requested gift wrap and personalized greeting card added for an anniversary delivery.",
        "assigned_to": "Ananya Mehta", "resolution": "Luxury gift box with debossed ribbon and custom calligraphy card complimentary added.",
        "notes": ["VIP concierge treatment applied."]
    },
    {
        "id": "CMP-2026-8832", "customer_email": "meera.kulkarni@example.com", "order_id": 1014, "product_id": "prod-kd-02", "product_name": "Matte Black Titanium Cutlery Set (24pc)",
        "category": "Product Quality", "status": "Open", "priority": "Medium", "sentiment": "Negative",
        "description": "One salad fork in the set has a bent outer tine that was clearly damaged before being placed in the fitted felt tray.",
        "assigned_to": "Unassigned", "resolution": "", "notes": []
    },
    {
        "id": "CMP-2026-8833", "customer_email": "karan.shah@example.com", "order_id": 1015, "product_id": "prod-lr-04", "product_name": "Washed Belgian Linen Throw Cushion",
        "category": "Delivery", "status": "Submitted", "priority": "High", "sentiment": "Negative",
        "description": "Tracking link displays invalid tracking number on courier website for past 48 hours.",
        "assigned_to": "Unassigned", "resolution": "", "notes": []
    },
    {
        "id": "CMP-2026-8834", "customer_email": "pooja.mishra@example.com", "order_id": 1016, "product_id": "prod-ws-05", "product_name": "Modular Magnetic Desk Pegboard",
        "category": "Customer Support", "status": "In Progress", "priority": "Low", "sentiment": "Neutral",
        "description": "Requested advice on whether magnetic hooks can support heavy gaming headphones without sliding downward.",
        "assigned_to": "Priya Shah", "resolution": "", "notes": ["Tested with 450g studio headphones. Verified neodymium magnet rating supports up to 1.2kg."]
    },
    {
        "id": "CMP-2026-8835", "customer_email": "siddharth.jain@example.com", "order_id": 1017, "product_id": "prod-kd-01", "product_name": "Artisan Ceramic Dinnerware Set",
        "category": "Refund", "status": "Resolved", "priority": "Medium", "sentiment": "Neutral",
        "description": "Return shipping cost was mistakenly deducted from refund amount on a verified transit damage return.",
        "assigned_to": "Ananya Mehta", "resolution": "Processed reimbursement of ₹450 return freight fee to original payment card.",
        "notes": ["Automated return deduction waiver applied."]
    },
    {
        "id": "CMP-2026-8836", "customer_email": "tanvi.trivedi@example.com", "order_id": 1018, "product_id": "prod-lt-04", "product_name": "Handwoven Rattan Dome Ceiling Pendant",
        "category": "Product Quality", "status": "Resolved", "priority": "Low", "sentiment": "Positive",
        "description": "Pendant cord was slightly longer than expected for standard ceiling height. Inquired how to shorten cord safely.",
        "assigned_to": "Priya Shah", "resolution": "Provided step-by-step cord adjustment diagram with strain relief clamp guide. Installation successful.",
        "notes": ["Customer expressed deep gratitude for fast architectural advice."]
    }
]

# -------------------------------------------------------------
# Idempotent Seeding Logic
# -------------------------------------------------------------

def init_database_data(db: Session):
    """
    Safely seeds initial product catalogue, administrators, 20 customers,
    18 realistic orders with line items, and 36 realistic complaints with
    internal notes and AI triage predictions without overwriting existing data.
    """
    stats = {
        "products_created": 0, "products_skipped": 0,
        "admins_created": 0, "admins_skipped": 0,
        "customers_created": 0, "customers_skipped": 0,
        "orders_created": 0, "orders_skipped": 0,
        "complaints_created": 0, "complaints_skipped": 0
    }

    # 1. Seed Products from catalogue_seed.json
    try:
        seed_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), "catalogue_seed.json")
        if os.path.exists(seed_file):
            with open(seed_file, "r", encoding="utf-8") as f:
                products_data = json.load(f)
            for item in products_data:
                prod_id = str(item["id"])
                existing = db.query(Product).filter(Product.id == prod_id).first()
                if not existing:
                    prod = Product(
                        id=prod_id,
                        name=item["name"],
                        category=item["category"],
                        description=item["description"],
                        price=float(item["price"]),
                        formatted_price=item.get("formattedPrice", f"₹{item['price']:,}"),
                        image=item.get("image", ""),
                        in_stock=item.get("inStock", True),
                        rating=float(item.get("rating", 4.5)),
                        created_at=datetime.now(timezone.utc)
                    )
                    db.add(prod)
                    stats["products_created"] += 1
                else:
                    stats["products_skipped"] += 1
            db.commit()
    except Exception as e:
        db.rollback()
        print(f"[Seed Notice] Product seed check: {e}")

    # 2. Seed Default Administrators
    try:
        admins = [
            {
                "email": "ananya.mehta@goodspace.eco",
                "full_name": "Ananya Mehta",
                "role": UserRole.ADMIN,
                "department": "Customer Experience & Trust",
                "password": "AdminPass123!"
            },
            {
                "email": "admin@goodspace.com",
                "full_name": "Rajesh Sharma",
                "role": UserRole.ADMIN,
                "department": "Platform Administration",
                "password": "Admin@12345"
            }
        ]

        for adm in admins:
            existing = db.query(User).filter(User.email == adm["email"]).first()
            if not existing:
                u = User(
                    email=adm["email"],
                    full_name=adm["full_name"],
                    hashed_password=get_password_hash(adm["password"]),
                    role=adm["role"],
                    department=adm["department"],
                    is_active=True,
                    created_at=datetime.now(timezone.utc)
                )
                db.add(u)
                stats["admins_created"] += 1
            else:
                stats["admins_skipped"] += 1
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[Seed Notice] Admin seed check: {e}")

    # 3. Seed 20 Fictional Customers with CRM profiles
    try:
        default_customer_password = get_password_hash("CustomerPass123!")
        for c_data in DEMO_CUSTOMERS:
            # Check or create User
            user = db.query(User).filter(User.email == c_data["email"]).first()
            if not user:
                user = User(
                    email=c_data["email"],
                    full_name=c_data["name"],
                    hashed_password=default_customer_password,
                    role=UserRole.CUSTOMER,
                    department="Customer",
                    is_active=True,
                    created_at=datetime.now(timezone.utc) - timedelta(days=120)
                )
                db.add(user)
                db.flush()

            # Check or create Customer CRM profile
            existing_c = db.query(Customer).filter(Customer.id == c_data["id"]).first()
            if not existing_c:
                new_cust = Customer(
                    id=c_data["id"],
                    user_id=user.id,
                    name=c_data["name"],
                    email=c_data["email"],
                    phone=c_data["phone"],
                    location=c_data["location"],
                    tier=c_data["tier"],
                    member_since=c_data["member_since"],
                    lifetime_orders=c_data["lifetime_orders"],
                    total_spent=c_data["total_spent"],
                    sentiment_trend=c_data["sentiment_trend"],
                    notes=f"Seeded demo customer profile for {c_data['name']}.",
                    created_at=datetime.now(timezone.utc) - timedelta(days=120)
                )
                db.add(new_cust)
                stats["customers_created"] += 1
            else:
                stats["customers_skipped"] += 1
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[Seed Notice] Customer seed check: {e}")

    # 4. Seed 18 Realistic Orders with Line Items
    try:
        for ord_data in DEMO_ORDERS:
            user = db.query(User).filter(User.email == ord_data["customer_email"]).first()
            if not user:
                continue

            existing_order = db.query(Order).filter(Order.id == ord_data["id"]).first()
            if not existing_order:
                total_amt = sum(item["price"] * item["qty"] for item in ord_data["items"])
                order = Order(
                    id=ord_data["id"],
                    customer_id=user.id,
                    total_amount=total_amt,
                    status=ord_data["status"],
                    delivery_address=ord_data["delivery_address"],
                    payment_method=ord_data["payment_method"],
                    created_at=datetime.now(timezone.utc) - timedelta(days=25 - (ord_data["id"] % 20)),
                    updated_at=datetime.now(timezone.utc)
                )
                db.add(order)
                db.flush()

                for item in ord_data["items"]:
                    order_item = OrderItem(
                        order_id=order.id,
                        product_id=item["product_id"],
                        product_name=item["name"],
                        unit_price=item["price"],
                        quantity=item["qty"],
                        subtotal=item["price"] * item["qty"]
                    )
                    db.add(order_item)
                stats["orders_created"] += 1
            else:
                stats["orders_skipped"] += 1
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[Seed Notice] Order seed check: {e}")

    # 5. Seed 36 Realistic Complaints
    try:
        from app.services.ai_nlp_service import ai_nlp_service

        for cmp_data in DEMO_COMPLAINTS:
            existing_cmp = db.query(Complaint).filter(Complaint.id == cmp_data["id"]).first()
            if not existing_cmp:
                user = db.query(User).filter(User.email == cmp_data["customer_email"]).first()
                cust_profile = db.query(Customer).filter(Customer.email == cmp_data["customer_email"]).first()
                if not user:
                    continue

                complaint = Complaint(
                    id=cmp_data["id"],
                    customer_id=user.id,
                    customer_record_id=cust_profile.id if cust_profile else None,
                    customer_name=user.full_name,
                    customer_email=user.email,
                    order_id=cmp_data.get("order_id"),
                    product_id=cmp_data.get("product_id"),
                    product_name=cmp_data.get("product_name"),
                    category=cmp_data["category"],
                    description=cmp_data["description"],
                    sentiment=cmp_data["sentiment"],
                    priority=cmp_data["priority"],
                    status=cmp_data["status"],
                    resolution_notes=cmp_data.get("resolution", ""),
                    assigned_to=cmp_data.get("assigned_to", "Unassigned"),
                    created_at=datetime.now(timezone.utc) - timedelta(days=18 - (int(cmp_data["id"].split("-")[-1]) % 16)),
                    updated_at=datetime.now(timezone.utc)
                )
                db.add(complaint)
                db.flush()

                # Add Internal Notes
                for note_txt in cmp_data.get("notes", []):
                    note = InternalNote(
                        id=f"note-{complaint.id}-{abs(hash(note_txt)) % 10000}",
                        complaint_id=complaint.id,
                        author=cmp_data.get("assigned_to") or "CX Support Desk",
                        text=note_txt,
                        timestamp=datetime.now(timezone.utc) - timedelta(hours=6)
                    )
                    db.add(note)

                # Add AI Triage Prediction (Marked clearly as seeded baseline)
                ai_analysis = ai_nlp_service.analyze_text(complaint.description)
                similar_ids = ai_nlp_service.get_similar_cases(db, complaint.category, exclude_id=complaint.id)

                prediction = AiTriagePrediction(
                    id=f"ai-{complaint.id}",
                    complaint_id=complaint.id,
                    is_simulated=True,
                    suggested_category=ai_analysis["suggested_category"],
                    confidence_score=ai_analysis["confidence_score"],
                    sentiment=complaint.sentiment,
                    sentiment_score=ai_analysis["sentiment_score"],
                    predicted_priority=complaint.priority,
                    keywords_json=json.dumps(ai_analysis["keywords"]),
                    entities_json=json.dumps(ai_analysis["extracted_entities"]),
                    similar_complaints_json=json.dumps(similar_ids),
                    recommended_resolution=ai_analysis["recommended_resolution"],
                    root_cause_cluster=ai_analysis["root_cause_cluster"],
                    summary=ai_analysis["summary"],
                    model_version="ResolveAI NLP Baseline (Seeded)",
                    created_at=datetime.now(timezone.utc)
                )
                db.add(prediction)

                stats["complaints_created"] += 1
            else:
                stats["complaints_skipped"] += 1
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[Seed Notice] Complaint seed check: {e}")

    print(f"[Seed Report] Idempotent Seeding Completed:")
    print(f"  - Products: {stats['products_created']} created, {stats['products_skipped']} already existed.")
    print(f"  - Admins: {stats['admins_created']} created, {stats['admins_skipped']} already existed.")
    print(f"  - Customers: {stats['customers_created']} created, {stats['customers_skipped']} already existed.")
    print(f"  - Orders: {stats['orders_created']} created, {stats['orders_skipped']} already existed.")
    print(f"  - Complaints: {stats['complaints_created']} created, {stats['complaints_skipped']} already existed.")
    return stats

seed_all_data = init_database_data

