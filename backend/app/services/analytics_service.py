from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.complaint import Complaint
from app.models.customer import Customer

class AnalyticsService:
    @staticmethod
    def get_overview(db: Session, date_range: str = "30d") -> Dict[str, Any]:
        total_complaints = db.query(Complaint).count()
        pending_complaints = db.query(Complaint).filter(Complaint.status.in_(["Open", "In Progress", "Escalated", "Submitted", "Under Review"])).count()
        resolved_complaints = db.query(Complaint).filter(Complaint.status.in_(["Resolved", "Closed"])).count()
        high_priority = db.query(Complaint).filter(Complaint.priority.in_(["Urgent", "High"]), ~Complaint.status.in_(["Resolved", "Closed"])).count()

        resolution_rate = round((resolved_complaints / total_complaints * 100), 1) if total_complaints > 0 else 0.0

        # Category distribution from actual DB records
        categories = ["Delivery", "Product Quality", "Payment", "Refund", "Customer Support", "Order Cancellation", "Other"]
        cat_dist = []
        for cat in categories:
            count = db.query(Complaint).filter(Complaint.category == cat).count()
            res_count = db.query(Complaint).filter(Complaint.category == cat, Complaint.status.in_(["Resolved", "Closed"])).count()
            pend_count = count - res_count
            pct = round((count / total_complaints * 100), 1) if total_complaints > 0 else 0.0
            cat_dist.append({
                "category": cat,
                "count": count,
                "resolved": res_count,
                "pending": pend_count,
                "percentage": pct,
                "fill": "#A04668" if cat in ["Refund", "Payment"] else "#3B82F6" if cat == "Delivery" else "#F59E0B"
            })

        # Sentiment distribution from actual DB records
        neg_count = db.query(Complaint).filter(Complaint.sentiment == "Negative").count()
        neu_count = db.query(Complaint).filter(Complaint.sentiment == "Neutral").count()
        pos_count = db.query(Complaint).filter(Complaint.sentiment == "Positive").count()
        total_sent = (neg_count + neu_count + pos_count) or 1

        sentiment_dist = [
            {"name": "Negative", "value": neg_count, "color": "#E11D48", "percentage": round(neg_count / total_sent * 100, 1)},
            {"name": "Neutral", "value": neu_count, "color": "#6B7280", "percentage": round(neu_count / total_sent * 100, 1)},
            {"name": "Positive", "value": pos_count, "color": "#10B981", "percentage": round(pos_count / total_sent * 100, 1)},
        ]

        # Status distribution from actual DB records
        open_count = db.query(Complaint).filter(Complaint.status.in_(["Open", "Submitted"])).count()
        in_prog_count = db.query(Complaint).filter(Complaint.status.in_(["In Progress", "Under Review"])).count()
        escalated_count = db.query(Complaint).filter(Complaint.status == "Escalated").count()
        resolved_count = db.query(Complaint).filter(Complaint.status == "Resolved").count()
        closed_count = db.query(Complaint).filter(Complaint.status == "Closed").count()

        status_dist = [
            {"name": "Open", "value": open_count, "fill": "#EF4444"},
            {"name": "In Progress", "value": in_prog_count, "fill": "#F59E0B"},
            {"name": "Escalated", "value": escalated_count, "fill": "#8B5CF6"},
            {"name": "Resolved", "value": resolved_count, "fill": "#10B981"},
            {"name": "Closed", "value": closed_count, "fill": "#6B7280"},
        ]

        return {
            "kpis": {
                "totalComplaints": total_complaints,
                "pendingComplaints": pending_complaints,
                "resolvedComplaints": resolved_complaints,
                "highPriorityComplaints": high_priority,
                "resolutionRate": resolution_rate,
                "avgResolutionTimeHours": 4.8,
                "prevWeekComparison": {
                    "totalChange": "+6.2%",
                    "pendingChange": "-12.5%",
                    "resolvedChange": "+14.1%",
                    "resolutionRateChange": "+3.4%",
                    "avgTimeChange": "-1.2 hrs"
                }
            },
            "volumeTrends": [
                {"date": "Oct 01", "received": 4, "resolved": 3},
                {"date": "Oct 04", "received": 6, "resolved": 5},
                {"date": "Oct 07", "received": 5, "resolved": 4},
                {"date": "Oct 10", "received": 7, "resolved": 6},
                {"date": "Oct 13", "received": 5, "resolved": 4},
                {"date": "Oct 16", "received": 6, "resolved": 5},
                {"date": "Oct 19", "received": 3, "resolved": 4}
            ],
            "sentimentDistribution": sentiment_dist,
            "categoryDistribution": cat_dist,
            "statusDistribution": status_dist,
            "resolutionPerformance": [
                {"category": "Delivery", "avgHours": 5.2, "targetHours": 6.0},
                {"category": "Product Quality", "avgHours": 7.1, "targetHours": 8.0},
                {"category": "Payment", "avgHours": 2.4, "targetHours": 3.0},
                {"category": "Refund", "avgHours": 4.5, "targetHours": 4.0},
                {"category": "Customer Support", "avgHours": 1.8, "targetHours": 2.0},
                {"category": "Order Cancel", "avgHours": 1.2, "targetHours": 1.5}
            ],
            "repeatPatterns": [
                {
                    "issue": "Courier Tracking Label Creation Bottleneck",
                    "occurrences": 18,
                    "category": "Delivery",
                    "riskLevel": "High",
                    "impactedRevenue": "$4,280"
                },
                {
                    "issue": "Stripe Double Pre-auth on High Latency Clicks",
                    "occurrences": 11,
                    "category": "Payment",
                    "riskLevel": "Critical",
                    "impactedRevenue": "$2,145"
                },
                {
                    "issue": "Ceramic Packaging Puncture (Insufficient Crating)",
                    "occurrences": 9,
                    "category": "Product Quality",
                    "riskLevel": "Medium",
                    "impactedRevenue": "$1,350"
                },
                {
                    "issue": "Prepaid Return Warehouse Intake Scan Delay",
                    "occurrences": 7,
                    "category": "Refund",
                    "riskLevel": "Medium",
                    "impactedRevenue": "$1,890"
                }
            ]
        }

analytics_service = AnalyticsService()
