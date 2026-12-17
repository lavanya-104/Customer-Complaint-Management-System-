
"""Load the pretrained sentiment classifier."""
from transformers import pipeline

SENTIMENT_MODEL_ID = (
    "cardiffnlp/twitter-roberta-base-sentiment-latest"
)

def load_sentiment_model():
    return pipeline(
        "sentiment-analysis",
        model=SENTIMENT_MODEL_ID,
        tokenizer=SENTIMENT_MODEL_ID
    )
