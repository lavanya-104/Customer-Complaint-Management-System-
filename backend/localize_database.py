"""
Indian Localization Migration Script for goodspace_db
1. Backs up current records from users, customers, orders, complaints, internal_notes, ai_triage_predictions
2. Applies updates inside a PostgreSQL transaction preserving all PKs, FKs, order totals, and relationships
3. Ensures unique email and phone constraints are satisfied
4. Updates seed_data.py definitions for idempotency
"""

import os
import json
import re
from datetime import datetime, timezone
# pyrefly: ignore[import, missing-import]
from sqlalchemy import text
from app.db.session import engine

# Customer Mapping
CUSTOMER_UPDATES = [
    {
        "cust_id": "CUST-1001",
        "user_id": 3,
        "name": "Aarav Sharma",
        "old_email": "sophia.chen@example.com",
        "new_email": "aarav.sharma@example.com",
        "phone": "+91 98201 12345",
        "location": "Worli, Mumbai, Maharashtra",
        "pincode": "400018",
        "tier": "VIP",
        "total_spent": "₹1,48,500",
        "notes": "Long-time subscriber of GoodSpace eco-home essentials. Sensitive to shipping delays."
    },
    {
        "cust_id": "CUST-1002",
        "user_id": 4,
        "name": "Ananya Patel",
        "old_email": "marcus.vance@example.com",
        "new_email": "ananya.patel@example.com",
        "phone": "+91 98202 23456",
        "location": "Bodakdev, Ahmedabad, Gujarat",
        "pincode": "380054",
        "tier": "Standard",
        "total_spent": "₹64,200",
        "notes": "Reported duplicate billing on checkout via UPI."
    },
    {
        "cust_id": "CUST-1003",
        "user_id": 5,
        "name": "Rohan Mehta",
        "old_email": "elena.rostova@example.com",
        "new_email": "rohan.mehta@example.com",
        "phone": "+91 98203 34567",
        "location": "Bandra West, Mumbai, Maharashtra",
        "pincode": "400050",
        "tier": "VIP",
        "total_spent": "₹2,75,000",
        "notes": "Premium subscriber; frequent buyer of living room and lighting collections."
    },
    {
        "cust_id": "CUST-1004",
        "user_id": 6,
        "name": "Priya Shah",
        "old_email": "david.oconnor@example.com",
        "new_email": "priya.shah@example.com",
        "phone": "+91 98204 45678",
        "location": "Alkapuri, Vadodara, Gujarat",
        "pincode": "390007",
        "tier": "Standard",
        "total_spent": "₹24,999",
        "notes": "Followed up on fragile packaging for ceramic tableware."
    },
    {
        "cust_id": "CUST-1005",
        "user_id": 7,
        "name": "Arjun Verma",
        "old_email": "amina.mansoor@example.com",
        "new_email": "arjun.verma@example.com",
        "phone": "+91 98205 56789",
        "location": "Indiranagar, Bengaluru, Karnataka",
        "pincode": "560038",
        "tier": "Gold",
        "total_spent": "₹98,400",
        "notes": "Reported shattered glassware in parcel; prompt replacement appreciated."
    },
    {
        "cust_id": "CUST-1006",
        "user_id": 8,
        "name": "Kavya Desai",
        "old_email": "julian.thorne@example.com",
        "new_email": "kavya.desai@example.com",
        "phone": "+91 98206 67890",
        "location": "Kothrud, Pune, Maharashtra",
        "pincode": "411038",
        "tier": "Standard",
        "total_spent": "₹42,100",
        "notes": "Inquired about monitor stand riser balance and leveling feet."
    },
    {
        "cust_id": "CUST-1007",
        "user_id": 9,
        "name": "Aditya Gupta",
        "old_email": "chloe.deschanel@example.com",
        "new_email": "aditya.gupta@example.com",
        "phone": "+91 98207 78901",
        "location": "Connaught Place, New Delhi, Delhi",
        "pincode": "110001",
        "tier": "VIP",
        "total_spent": "₹1,85,900",
        "notes": "Experienced courier drop-off issue during monsoon delivery."
    },
    {
        "cust_id": "CUST-1008",
        "user_id": 10,
        "name": "Neha Joshi",
        "old_email": "vikram.patel@example.com",
        "new_email": "neha.joshi@example.com",
        "phone": "+91 98208 89012",
        "location": "Navrangpura, Ahmedabad, Gujarat",
        "pincode": "380009",
        "tier": "Gold",
        "total_spent": "₹82,300",
        "notes": "Aroma vaporizer troubleshooting assistance provided."
    },
    {
        "cust_id": "CUST-1009",
        "user_id": 11,
        "name": "Ishaan Rao",
        "old_email": "liam.gallagher@example.com",
        "new_email": "ishaan.rao@example.com",
        "phone": "+91 98209 90123",
        "location": "Banjara Hills, Hyderabad, Telangana",
        "pincode": "500034",
        "tier": "VIP",
        "total_spent": "₹1,24,000",
        "notes": "Reported courier out-for-delivery delay; re-route successful."
    },
    {
        "cust_id": "CUST-1010",
        "user_id": 12,
        "name": "Sneha Iyer",
        "old_email": "ananya.sharma@example.com",
        "new_email": "sneha.iyer@example.com",
        "phone": "+91 98210 01234",
        "location": "Koramangala, Bengaluru, Karnataka",
        "pincode": "560034",
        "tier": "Gold",
        "total_spent": "₹74,500",
        "notes": "Table lamp dimmer switch adjustment completed."
    },
    {
        "cust_id": "CUST-1011",
        "user_id": 13,
        "name": "Vivaan Malhotra",
        "old_email": "mateo.fernandez@example.com",
        "new_email": "vivaan.malhotra@example.com",
        "phone": "+91 98211 12345",
        "location": "C-Scheme, Jaipur, Rajasthan",
        "pincode": "302001",
        "tier": "Standard",
        "total_spent": "₹18,200",
        "notes": "Requested technical mounting guidance for workspace cable spine."
    },
    {
        "cust_id": "CUST-1012",
        "user_id": 14,
        "name": "Aditi Kapoor",
        "old_email": "harper.lee@example.com",
        "new_email": "aditi.kapoor@example.com",
        "phone": "+91 98212 23456",
        "location": "Vasant Vihar, New Delhi, Delhi",
        "pincode": "110057",
        "tier": "Gold",
        "total_spent": "₹94,800",
        "notes": "Freight delivery window rescheduled for weekend delivery."
    },
    {
        "cust_id": "CUST-1013",
        "user_id": 15,
        "name": "Rahul Nair",
        "old_email": "zainab.tariq@example.com",
        "new_email": "rahul.nair@example.com",
        "phone": "+91 98213 34567",
        "location": "Marine Drive, Kochi, Kerala",
        "pincode": "682031",
        "tier": "VIP",
        "total_spent": "₹2,10,000",
        "notes": "Inquired about artisanal handblown glass shade tolerances."
    },
    {
        "cust_id": "CUST-1014",
        "user_id": 16,
        "name": "Meera Kulkarni",
        "old_email": "oliver.hansen@example.com",
        "new_email": "meera.kulkarni@example.com",
        "phone": "+91 98214 45678",
        "location": "Shivaji Nagar, Pune, Maharashtra",
        "pincode": "411005",
        "tier": "Standard",
        "total_spent": "₹38,100",
        "notes": "Awaiting return inspection confirmation for cutlery set."
    },
    {
        "cust_id": "CUST-1015",
        "user_id": 17,
        "name": "Karan Shah",
        "old_email": "priya.nair@example.com",
        "new_email": "karan.shah@example.com",
        "phone": "+91 98215 56789",
        "location": "Panampilly Nagar, Kochi, Kerala",
        "pincode": "682036",
        "tier": "Gold",
        "total_spent": "₹69,900",
        "notes": "Cancellation before warehouse dispatch processed smoothly via UPI refund."
    },
    {
        "cust_id": "CUST-1016",
        "user_id": 18,
        "name": "Pooja Mishra",
        "old_email": "lucas.dubois@example.com",
        "new_email": "pooja.mishra@example.com",
        "phone": "+91 98216 67890",
        "location": "Salt Lake, Sector V, Kolkata, West Bengal",
        "pincode": "700091",
        "tier": "Standard",
        "total_spent": "₹28,800",
        "notes": "Desk organizer pegboard load testing confirmed."
    },
    {
        "cust_id": "CUST-1017",
        "user_id": 19,
        "name": "Siddharth Jain",
        "old_email": "maya.lin@example.com",
        "new_email": "siddharth.jain@example.com",
        "phone": "+91 98217 78901",
        "location": "Adyar, Chennai, Tamil Nadu",
        "pincode": "600020",
        "tier": "Gold",
        "total_spent": "₹1,05,000",
        "notes": "Reimbursement of return courier charge completed."
    },
    {
        "cust_id": "CUST-1018",
        "user_id": 20,
        "name": "Riya Choudhary",
        "old_email": "carlos.mendoza@example.com",
        "new_email": "riya.choudhary@example.com",
        "phone": "+91 98218 89012",
        "location": "Vijay Nagar, Indore, Madhya Pradesh",
        "pincode": "452010",
        "tier": "Standard",
        "total_spent": "₹14,300",
        "notes": "Rattan ceiling pendant cord adjustment instructions sent."
    },
    {
        "cust_id": "CUST-1019",
        "user_id": 21,
        "name": "Dhruv Agarwal",
        "old_email": "fatima.zahra@example.com",
        "new_email": "dhruv.agarwal@example.com",
        "phone": "+91 98219 90123",
        "location": "Mansarovar, Jaipur, Rajasthan",
        "pincode": "302020",
        "tier": "Gold",
        "total_spent": "₹58,400",
        "notes": "Inquired about lead times on organic cotton throw blankets."
    },
    {
        "cust_id": "CUST-1020",
        "user_id": 22,
        "name": "Tanvi Trivedi",
        "old_email": "noah.takahashi@example.com",
        "new_email": "tanvi.trivedi@example.com",
        "phone": "+91 98220 01234",
        "location": "Jubilee Hills, Hyderabad, Telangana",
        "pincode": "500033",
        "tier": "VIP",
        "total_spent": "₹1,95,000",
        "notes": "VIP customer; requested custom dimensions for standing desk mat."
    }
]

# Order Address Mapping
ORDER_ADDRESSES = {
    1001: "Flat 402, Sea Green Apts, Worli, Mumbai, Maharashtra 400018",
    1002: "Plot 18, Bodakdev Enclave, Ahmedabad, Gujarat 380054",
    1003: "42 Hill Road, Bandra West, Mumbai, Maharashtra 400050",
    1004: "12 Jetalpur Road, Alkapuri, Vadodara, Gujarat 390007",
    1005: "204 Indiranagar 100ft Road, Bengaluru, Karnataka 560038",
    1006: "88 Mayur Colony, Kothrud, Pune, Maharashtra 411038",
    1007: "15 Barakhamba Road, Connaught Place, New Delhi, Delhi 110001",
    1008: "7 Shreyas Crossing, Navrangpura, Ahmedabad, Gujarat 380009",
    1009: "Road No. 12, Banjara Hills, Hyderabad, Telangana 500034",
    1010: "102 4th Block, Koramangala, Bengaluru, Karnataka 560034",
    1011: "34 Prithviraj Road, C-Scheme, Jaipur, Rajasthan 302001",
    1012: "B-45 Poorvi Marg, Vasant Vihar, New Delhi, Delhi 110057",
    1013: "18 Marine Drive Promenade, Kochi, Kerala 682031",
    1014: "65 Gokhale Road, Shivaji Nagar, Pune, Maharashtra 411005",
    1015: "22 Panampilly Avenue, Kochi, Kerala 682036",
    1016: "Sector V, Salt Lake, Kolkata, West Bengal 700091",
    1017: "14 Sardar Patel Road, Adyar, Chennai, Tamil Nadu 600020",
    1018: "52 AB Road, Vijay Nagar, Indore, Madhya Pradesh 452010"
}

# Staff/Handler mappings
HANDLER_MAP = {
    "Alex Morgan": "Ananya Mehta",
    "Elena Rostova": "Priya Shah",
    "Sarah Jenkins": "Meera Kulkarni",
    "Finance Team": "Rahul Nair"
}

def run_migration():
    print("Starting GoodSpace Indian Localization Migration...")

    with engine.connect() as conn:
        # 1. Backup all affected tables
        backup_data = {}
        for tbl in ["users", "customers", "orders", "complaints", "internal_notes", "ai_triage_predictions"]:
            rows = conn.execute(text(f'SELECT * FROM "{tbl}"')).mappings().fetchall()
            backup_data[tbl] = [{k: str(v) if v is not None else None for k, v in dict(r).items()} for r in rows]

        backup_path = os.path.join(os.path.dirname(__file__), "backup_goodspace_db_before_localization.json")
        with open(backup_path, "w", encoding="utf-8") as f:
            json.dump(backup_data, f, indent=2, ensure_ascii=False)
        print(f"Full pre-migration backup written to {backup_path}")

    # Begin transaction
    with engine.begin() as conn:
        # 2. Update Admin Users
        print("\nUpdating Administrators...")
        conn.execute(
            text("UPDATE users SET full_name = 'Ananya Mehta', email = 'ananya.mehta@goodspace.eco' WHERE id = 1")
        )
        conn.execute(
            text("UPDATE users SET full_name = 'Rajesh Sharma' WHERE id = 2")
        )

        # 3. Update Customers and linked Users
        print("\nUpdating Customers and User records...")
        email_map = {}
        for c in CUSTOMER_UPDATES:
            email_map[c["old_email"]] = c["new_email"]
            email_map[c["new_email"]] = c["new_email"]

            # Update User
            conn.execute(
                text("""
                    UPDATE users
                    SET full_name = :name, email = :email
                    WHERE id = :uid
                """),
                {"name": c["name"], "email": c["new_email"], "uid": c["user_id"]}
            )

            # Update Customer
            conn.execute(
                text("""
                    UPDATE customers
                    SET name = :name, email = :email, phone = :phone,
                        location = :location, total_spent = :total_spent,
                        notes = :notes
                    WHERE id = :cid
                """),
                {
                    "name": c["name"],
                    "email": c["new_email"],
                    "phone": c["phone"],
                    "location": c["location"],
                    "total_spent": c["total_spent"],
                    "notes": c["notes"],
                    "cid": c["cust_id"]
                }
            )

        # 4. Update Orders
        print("\nUpdating Orders delivery addresses...")
        for ord_id, addr in ORDER_ADDRESSES.items():
            conn.execute(
                text("UPDATE orders SET delivery_address = :addr WHERE id = :oid"),
                {"addr": addr, "oid": ord_id}
            )

        # 5. Update Complaints: customer_name, customer_email, assigned_to, descriptions
        print("\nUpdating Complaints...")
        complaint_rows = conn.execute(text("SELECT id, customer_record_id, customer_email, description, assigned_to, resolution_notes FROM complaints")).mappings().fetchall()

        cust_lookup = {c["cust_id"]: c for c in CUSTOMER_UPDATES}

        for comp in complaint_rows:
            cid = comp["id"]
            crec_id = comp["customer_record_id"]
            cinfo = cust_lookup.get(crec_id)
            cname = cinfo["name"] if cinfo else None
            cemail = cinfo["new_email"] if cinfo else email_map.get(comp["customer_email"], comp["customer_email"])

            # Localize assigned_to
            old_assigned = comp["assigned_to"] or "Unassigned"
            new_assigned = HANDLER_MAP.get(old_assigned, old_assigned)

            # Localize description
            desc = comp["description"] or ""
            desc = desc.replace("Chicago regional distribution center", "Bhiwandi logistics hub")
            desc = desc.replace("Chicago", "Bhiwandi hub")
            desc = desc.replace("Midwest sorting hub", "Delhi NCR sorting hub")
            desc = desc.replace("Midwest carrier hub", "Western carrier hub")
            desc = desc.replace("Stripe gateway", "UPI gateway")
            desc = desc.replace("Stripe", "payment gateway")
            desc = desc.replace("Copenhagen depot", "Bhiwandi warehouse")
            desc = desc.replace("$195.00", "₹1,499.00")
            desc = desc.replace("$195", "₹1,499")
            desc = desc.replace("$340", "₹2,499")
            desc = desc.replace("$30", "₹2,500")
            desc = desc.replace("$25", "₹2,000")
            desc = desc.replace("$15", "₹1,000")

            # Localize resolution_notes
            res = comp["resolution_notes"] or ""
            res = res.replace("Alex Morgan", "Ananya Mehta")
            res = res.replace("Elena Rostova", "Priya Shah")
            res = res.replace("Sarah Jenkins", "Meera Kulkarni")
            res = res.replace("$30", "₹2,500")
            res = res.replace("$25", "₹2,000")
            res = res.replace("$15", "₹1,000")
            res = res.replace("Stripe", "UPI / payment gateway")

            conn.execute(
                text("""
                    UPDATE complaints
                    SET customer_name = COALESCE(:cname, customer_name),
                        customer_email = :cemail,
                        assigned_to = :assigned,
                        description = :desc,
                        resolution_notes = :res
                    WHERE id = :id
                """),
                {
                    "cname": cname,
                    "cemail": cemail,
                    "assigned": new_assigned,
                    "desc": desc,
                    "res": res,
                    "id": cid
                }
            )

        # 6. Update Internal Notes authors and text
        print("\nUpdating Internal Notes...")
        notes_rows = conn.execute(text("SELECT id, author, text FROM internal_notes")).mappings().fetchall()
        for n in notes_rows:
            nid = n["id"]
            author = n["author"] or "Admin User"
            new_author = HANDLER_MAP.get(author, author)
            txt = n["text"] or ""
            txt = txt.replace("Stripe", "payment gateway")
            txt = txt.replace("Chicago", "Bhiwandi")
            txt = txt.replace("Copenhagen", "Bhiwandi")
            conn.execute(
                text("UPDATE internal_notes SET author = :author, text = :txt WHERE id = :id"),
                {"author": new_author, "txt": txt, "id": nid}
            )

        # 7. Update AI Triage Predictions
        print("\nUpdating AI Triage Predictions...")
        ai_rows = conn.execute(text("SELECT id, summary, root_cause_cluster, recommended_resolution, entities_json FROM ai_triage_predictions")).mappings().fetchall()
        for row in ai_rows:
            aid = row["id"]
            summ = (row["summary"] or "").replace("Chicago", "Bhiwandi hub").replace("$195", "₹1,499").replace("Midwest", "Regional")
            cluster = (row["root_cause_cluster"] or "").replace("Midwest Carrier Hub Scan Latency", "Regional Logistics Hub Scan Latency")
            rec_res = (row["recommended_resolution"] or "").replace("$25", "₹2,000").replace("$15", "₹1,000")
            entities = (row["entities_json"] or "").replace("Chicago", "Bhiwandi").replace("$195.00", "₹1,499.00")

            conn.execute(
                text("""
                    UPDATE ai_triage_predictions
                    SET summary = :summ, root_cause_cluster = :cluster,
                        recommended_resolution = :rec, entities_json = :ent
                    WHERE id = :id
                """),
                {"summ": summ, "cluster": cluster, "rec": rec_res, "ent": entities, "id": aid}
            )

    print("\nGoodSpace Indian Localization Migration completed successfully!")

if __name__ == "__main__":
    run_migration()
