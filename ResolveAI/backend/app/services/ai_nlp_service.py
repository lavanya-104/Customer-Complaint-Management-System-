import json
from typing import Dict, Any
from app.core.config import settings

class AiNlpService:
    @staticmethod
    def analyze_text(text: str) -> Dict[str, Any]:
        """
        Processes complaint narrative using NLP model or clean simulated heuristics.
        Decoupled interface allows swapping with Hugging Face pipeline or custom microservice.
        """
        lower = text.lower()
        suggested_category = "Other"
        predicted_priority = "Medium"
        sentiment = "Neutral"
        sentiment_score = -0.4

        # Category heuristics
        if any(w in lower for w in ["deliver", "shipping", "late", "tracking", "courier", "porch", "package"]):
            suggested_category = "Delivery"
            predicted_priority = "High"
        elif any(w in lower for w in ["refund", "return", "money back", "credit"]):
            suggested_category = "Refund"
            predicted_priority = "Medium"
        elif any(w in lower for w in ["charge", "double", "card", "billing", "payment", "bank", "debit"]):
            suggested_category = "Payment"
            predicted_priority = "Urgent"
        elif any(w in lower for w in ["shatter", "broken", "damaged", "torn", "defective", "crack", "color"]):
            suggested_category = "Product Quality"
            predicted_priority = "High"
        elif any(w in lower for w in ["cancel", "cancellation", "order cancel"]):
            suggested_category = "Order Cancellation"
            predicted_priority = "High"
        elif any(w in lower for w in ["rude", "hung up", "agent", "support", "chat", "representative"]):
            suggested_category = "Customer Support"
            predicted_priority = "High"

        # Sentiment heuristics
        if any(w in lower for w in ["unacceptable", "terrible", "shattered", "angry", "scam", "immediately", "worst"]):
            sentiment = "Negative"
            sentiment_score = -0.85
        elif any(w in lower for w in ["thanks", "resolved", "great", "appreciate"]):
            sentiment = "Positive"
            sentiment_score = 0.70

        # Extract entities
        extracted_entities = []
        if "order" in lower:
            extracted_entities.append({"text": "Order Context", "type": "REFERENCE"})
        if "$" in text or "dollar" in lower:
            extracted_entities.append({"text": "Monetary Value", "type": "CURRENCY"})
        if suggested_category != "Other":
            extracted_entities.append({"text": suggested_category, "type": "DOMAIN_CATEGORY"})

        keywords = [suggested_category.lower(), "complaint triage"]
        if "delivery" in lower: keywords.append("shipping delay")
        if "card" in lower: keywords.append("payment collision")
        if "broken" in lower: keywords.append("transit damage")

        summary = text[:110] + ("..." if len(text) > 110 else "")

        return {
            "is_simulated": True, # Clear label for transparency
            "model_origin": "ResolveAI NLP Pipeline (Sandbox)",
            "suggested_category": suggested_category,
            "sentiment": sentiment,
            "sentiment_score": sentiment_score,
            "predicted_priority": predicted_priority,
            "confidence_score": 0.94 if suggested_category != "Other" else 0.78,
            "keywords": keywords,
            "extracted_entities": extracted_entities,
            "recommended_resolution": f"Assign to {suggested_category} resolution specialist and verify customer dispute history.",
            "root_cause_cluster": f"{suggested_category} Inbound Friction",
            "summary": summary
        }

ai_nlp_service = AiNlpService()
