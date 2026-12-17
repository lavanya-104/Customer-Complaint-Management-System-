from typing import Dict, Any
from sqlalchemy.orm import Session
from app.models.complaint import Complaint

class VoiceOfCustomerService:
    @staticmethod
    def get_voc(db: Session) -> Dict[str, Any]:
        total_complaints = db.query(Complaint).count()
        return {
            "isSimulated": True,
            "modelDescriptor": "ResolveAI VoC Extraction Pipeline (Sandbox)",
            "lastAggregated": "2026-10-15T09:30:00Z",
            "sentimentSnapshot": {
                "netSentimentScore": -0.34,
                "sentimentTrend": "+0.08 over past 7 days",
                "positiveRatio": 18.3,
                "neutralRatio": 33.8,
                "negativeRatio": 47.9
            },
            "frequentKeywords": [
                {"text": "delayed delivery", "weight": 48, "sentiment": "negative", "category": "Delivery"},
                {"text": "label created", "weight": 36, "sentiment": "negative", "category": "Delivery"},
                {"text": "duplicate charge", "weight": 28, "sentiment": "negative", "category": "Payment"},
                {"text": "shattered plates", "weight": 22, "sentiment": "negative", "category": "Product Quality"},
                {"text": "refund pending", "weight": 20, "sentiment": "neutral", "category": "Refund"},
                {"text": "chat disconnected", "weight": 18, "sentiment": "negative", "category": "Customer Support"},
                {"text": "fast resolution", "weight": 16, "sentiment": "positive", "category": "Customer Support"},
                {"text": "store credit", "weight": 14, "sentiment": "positive", "category": "Refund"},
                {"text": "500 error cancel", "weight": 12, "sentiment": "negative", "category": "Order Cancellation"},
                {"text": "color mismatch", "weight": 11, "sentiment": "neutral", "category": "Product Quality"},
                {"text": "express freight", "weight": 9, "sentiment": "negative", "category": "Delivery"},
                {"text": "helpful manager", "weight": 8, "sentiment": "positive", "category": "Customer Support"}
            ],
            "trendingTopics": [
                {
                    "id": "trend-1",
                    "topic": "Carrier Scan Delays (Chicago Hub)",
                    "mentions": 24,
                    "changePercent": "+38%",
                    "urgency": "High",
                    "primaryCategory": "Delivery",
                    "summary": 'Customers who selected 2-Day Express are reporting 5-9 day delays with parcels remaining in "Label Created" status.',
                    "impactedSKUs": ["Organic Linen Bedding", "Bamboo Weighted Blanket"]
                },
                {
                    "id": "trend-2",
                    "topic": "Checkout Double-Tap Debits",
                    "mentions": 14,
                    "changePercent": "+22%",
                    "urgency": "Urgent",
                    "primaryCategory": "Payment",
                    "summary": 'Users experiencing temporary latency during checkout submission tap "Place Order" twice, generating twin auth charges.',
                    "impactedSKUs": ["All store checkouts"]
                },
                {
                    "id": "trend-3",
                    "topic": "Ceramic Tableware Inner Pack Failures",
                    "mentions": 11,
                    "changePercent": "-5%",
                    "urgency": "Medium",
                    "primaryCategory": "Product Quality",
                    "summary": "Fragile dinnerware sets sustain transit cracks when carton drop height exceeds 3 feet due to lack of honeycomb spacers.",
                    "impactedSKUs": ["Artisan Ceramic Dinnerware (16pc)"]
                },
                {
                    "id": "trend-4",
                    "topic": "Self-Service Order Cancellation 500 Glitch",
                    "mentions": 8,
                    "changePercent": "+60%",
                    "urgency": "High",
                    "primaryCategory": "Order Cancellation",
                    "summary": 'Account portal throws unhandled exception when order status is in "Routing" rather than "Queued".',
                    "impactedSKUs": ["Customer Account Portal"]
                }
            ],
            "dissatisfactionPatterns": [
                {
                    "driver": "Unrealistic Shipping SLA Commitments",
                    "complaintShare": "34.2%",
                    "frictionPoint": "Promise of 2-day delivery when 3PL processing window is 48 hours before carrier pickup.",
                    "recommendedAction": "Dynamically update checkout dispatch estimates to include 24hr fulfillment buffer."
                },
                {
                    "driver": "Lack of Automated Refund Status Visibility",
                    "complaintShare": "22.1%",
                    "frictionPoint": "Once warehouse scans a return, customer receives no automated notification until fund settlement (3-5 days).",
                    "recommendedAction": 'Trigger transactional email "Return Received — Refund Initiated" immediately upon warehouse barcode scan.'
                },
                {
                    "driver": "Support Chat Session Abrupt Terminations",
                    "complaintShare": "14.8%",
                    "frictionPoint": "Agent connection loss instantly closes ticket instead of holding session in reconnection queue.",
                    "recommendedAction": "Implement client reconnect grace period with 5-minute timeout and automatic transcript delivery."
                }
            ],
            "aiExecutiveSummary": {
                "headline": "Logistics SLA friction and Checkout Idempotency remain top complaint drivers this cycle.",
                "synthesis": "Customer sentiment is heavily polarized around fulfillment reliability. While product satisfaction post-delivery is high (averaging 4.6/5 stars on un-damaged goods), 48% of all escalated complaints stem from delayed carrier handoffs and double-auth payment scares. Resolving the Chicago hub carrier backlog and deploying idempotent checkout will prevent an estimated 52% of tier-1 support tickets.",
                "confidenceScore": 0.92,
                "clusterCount": 4,
                "analyzedDocumentsCount": total_complaints
            }
        }

voice_of_customer_service = VoiceOfCustomerService()
