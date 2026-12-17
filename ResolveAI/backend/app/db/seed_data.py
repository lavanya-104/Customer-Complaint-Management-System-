import json
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.db.base import Base
from app.db.session import engine
from app.models.user import User
from app.models.customer import Customer
from app.models.complaint import Complaint, InternalNote, AiTriagePrediction
from app.core.security import get_password_hash

INDIAN_CUSTOMERS = [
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

def init_db(db: Session):
    Base.metadata.create_all(bind=engine)

    # 1. Admin User
    admin = db.query(User).filter(User.email == "ananya.mehta@goodspace.eco").first()
    if not admin:
        admin = User(
            id="usr-admin-01",
            email="ananya.mehta@goodspace.eco",
            hashed_password=get_password_hash("AdminPass123!"),
            name="Ananya Mehta",
            role="Lead Complaint Operations Officer",
            department="Customer Experience & Trust",
            is_active=True
        )
        db.add(admin)

    # 2. Customers
    for c_data in INDIAN_CUSTOMERS:
        existing = db.query(Customer).filter(Customer.id == c_data["id"]).first()
        if not existing:
            db.add(Customer(**c_data))

    db.commit()
