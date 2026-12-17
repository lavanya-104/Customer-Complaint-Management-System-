# ===== Notebook cell 1 =====
!pip install -q datasets pandas scikit-learn matplotlib seaborn joblib

# ===== Notebook cell 2 =====
# Load the Bitext data

from datasets import load_dataset
import pandas as pd

ds = load_dataset(
    "bitext/Bitext-customer-support-llm-chatbot-training-dataset"
)

print(ds)
print("\nAvailable splits:", list(ds.keys()))

# Convert the training split to a pandas DataFrame
split_name = "train" if "train" in ds else list(ds.keys())[0]
df = ds[split_name].to_pandas()

print("\nUsing split:", split_name)
print("Dataset shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nFirst five rows:")
display(df.head())

# ===== Notebook cell 3 =====
# Inspect data quality and labels

print("Data types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isnull().sum())

print("\nExact duplicate rows:", df.duplicated().sum())

print("\nUnique values per column:")
print(df.nunique(dropna=True).sort_values())

# Inspect distributions of columns with a manageable number of labels
for col in df.columns:
    if df[col].nunique(dropna=True) <= 50:
        print(f"\n--- {col} ---")
        display(df[col].value_counts(dropna=False).head(30))

# ===== Notebook cell 4 =====
# Check the intent and category distributions
print("Number of categories:", df["category"].nunique())
print("Number of intents:", df["intent"].nunique())

print("\nIntent distribution:")
display(df["intent"].value_counts().sort_values())

print("\nCategory distribution:")
display(df["category"].value_counts())

# Check repeated customer messages
print("\nDuplicate instructions:", df["instruction"].duplicated().sum())

print("\nExamples of repeated instructions:")
display(
    df[df["instruction"].duplicated(keep=False)]
    .sort_values("instruction")
    [["instruction", "category", "intent"]]
    .head(20)
)

# ===== Notebook cell 5 =====

from sklearn.model_selection import StratifiedGroupKFold
import numpy as np

# Keep only the two columns required for intent classification
data = df[["instruction", "intent"]].dropna().copy()

data["instruction"] = data["instruction"].astype(str).str.strip()
data["intent"] = data["intent"].astype(str).str.strip()

data = data[
    (data["instruction"] != "") &
    (data["intent"] != "")
].copy()

# Group identical messages together
groups = data["instruction"].str.lower().str.replace(
    r"\s+", " ", regex=True
)

# Create a group-aware split, stratified by intent
splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

train_idx, test_idx = next(
    splitter.split(data, data["intent"], groups=groups)
)

train_df = data.iloc[train_idx].copy()
test_df = data.iloc[test_idx].copy()

print("Training rows:", len(train_df))
print("Testing rows:", len(test_df))

print("\nTraining intent counts:")
display(train_df["intent"].value_counts().sort_index())

print("\nTesting intent counts:")
display(test_df["intent"].value_counts().sort_index())

train_groups = set(groups.iloc[train_idx])
test_groups = set(groups.iloc[test_idx])

print("\nOverlapping message groups:", len(train_groups & test_groups))

# ===== Notebook cell 6 =====

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)
import matplotlib.pyplot as plt

X_train = train_df["instruction"]
y_train = train_df["intent"]

X_test = test_df["instruction"]
y_test = test_df["intent"]

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=2,
        max_features=100_000,
        sublinear_tf=True
    )),
    ("classifier", LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ))
])

print("Training intent classifier...")
model.fit(X_train, y_train)
print("Training complete!")

y_pred = model.predict(X_test)

print("\nAccuracy:", round(accuracy_score(y_test, y_pred), 4))
print("\nClassification report:")
print(classification_report(y_test, y_pred, zero_division=0))

# ===== Notebook cell 7 =====

labels = sorted(y_test.unique())

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

fig, ax = plt.subplots(figsize=(16, 14))

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=labels
)

disp.plot(
    ax=ax,
    xticks_rotation=90,
    colorbar=False,
    values_format="d"
)

plt.title("Goodspace Baseline — Intent Classification")
plt.tight_layout()
plt.show()

# ===== Notebook cell 8 =====

examples = [
    "I want to cancel my order.",
    "Where is my refund?",
    "I cannot access my account.",
    "I need help with a payment issue.",
    "My delivery has not arrived."
]

for message in examples:
    prediction = model.predict([message])[0]
    probabilities = model.predict_proba([message])[0]
    confidence = probabilities.max()

    print("Message:", message)
    print("Predicted intent:", prediction)
    print("Model confidence:", round(float(confidence), 4))
    print("-" * 50)

# ===== Notebook cell 9 =====

from sklearn.metrics import accuracy_score, f1_score

accuracy = accuracy_score(y_test, y_pred)
macro_f1 = f1_score(y_test, y_pred, average="macro")
weighted_f1 = f1_score(y_test, y_pred, average="weighted")

print("GOODSPACE — BASELINE MODEL EVALUATION")
print("-" * 40)
print(f"Test Accuracy : {accuracy:.4f} ({accuracy * 100:.2f}%)")
print(f"Macro F1 Score: {macro_f1:.4f}")
print(f"Weighted F1   : {weighted_f1:.4f}")

# ===== Notebook cell 10 =====

# Compare actual intents with model predictions
results = test_df.copy()
results["predicted_intent"] = y_pred
results["correct"] = results["intent"] == results["predicted_intent"]

print("Total test messages:", len(results))
print("Correct predictions:", results["correct"].sum())
print("Incorrect predictions:", (~results["correct"]).sum())

print("\nMisclassified examples:")
display(
    results.loc[
        ~results["correct"],
        ["instruction", "intent", "predicted_intent"]
    ].head(25)
)

# ===== Notebook cell 11 =====

# Realistic Goodspace-style messages not taken from the dataset

goodspace_tests = [
    "My wooden chair arrived with a broken leg.",
    "My order has not arrived yet. Can you check its status?",
    "I received the wrong lamp in my package.",
    "I want my money back for the damaged table.",
    "The payment was deducted but my order was not placed.",
    "How can I cancel my furniture order?",
    "The product I received is different from the one I ordered.",
    "I want to complain about the poor quality of this product.",
    "My refund has been pending for two weeks.",
    "I need to change the delivery address for my order.",
    "The aroma diffuser stopped working after two days.",
    "I received only one item, but I ordered three."
]

print("GOODSPACE REAL-WORLD MESSAGE TEST")
print("=" * 60)

for message in goodspace_tests:
    predicted_intent = model.predict([message])[0]
    probabilities = model.predict_proba([message])[0]
    confidence = float(probabilities.max())

    print(f"\nMessage: {message}")
    print(f"Predicted intent: {predicted_intent}")
    print(f"Confidence: {confidence:.2%}")

# ===== Notebook cell 12 =====

# Inspect the dataset's complaint-related examples

complaint_data = df[
    df["intent"].isin([
        "complaint",
        "review",
        "get_refund",
        "track_refund",
        "payment_issue",
        "track_order",
        "change_order",
        "cancel_order"
    ])
][["instruction", "category", "intent", "response"]]

print("Complaint-related rows:", len(complaint_data))
print("\nRows per intent:")
display(complaint_data["intent"].value_counts())

print("\nExample messages by intent:")
for intent in complaint_data["intent"].unique():
    print(f"\n--- {intent} ---")
    display(
        complaint_data.loc[
            complaint_data["intent"] == intent,
            ["instruction", "category"]
        ].head(5)
    )

# ===== Notebook cell 13 =====

import pandas as pd

goodspace_examples = [
    # Damaged product
    ("My wooden chair arrived with a broken leg", "damaged_product"),
    ("The table I received is cracked", "damaged_product"),
    ("My aroma diffuser stopped working after two days", "damaged_product"),
    ("The lamp arrived shattered in the box", "damaged_product"),
    ("The furniture has scratches and dents", "damaged_product"),
    ("My desk was damaged during delivery", "damaged_product"),
    ("The product is broken and unusable", "damaged_product"),
    ("The chair armrest is damaged", "damaged_product"),

    # Wrong item
    ("I received the wrong lamp", "wrong_item"),
    ("You sent me a chair instead of a table", "wrong_item"),
    ("The product delivered is different from my order", "wrong_item"),
    ("I ordered a diffuser but received a wall light", "wrong_item"),
    ("This is not the product I purchased", "wrong_item"),
    ("The color of the delivered item is not what I ordered", "wrong_item"),
    ("I received someone else's product", "wrong_item"),
    ("The wrong furniture item was delivered", "wrong_item"),

    # Missing item
    ("One item is missing from my package", "missing_item"),
    ("I ordered three items but received only two", "missing_item"),
    ("The lamp was missing from the delivery", "missing_item"),
    ("My package arrived without the accessories", "missing_item"),
    ("Part of my order was not included", "missing_item"),
    ("I did not receive one of the products I paid for", "missing_item"),
    ("The box is missing the table hardware", "missing_item"),
    ("My order is incomplete", "missing_item"),

    # Delivery issue
    ("My order has not arrived yet", "delivery_issue"),
    ("The delivery is delayed by several days", "delivery_issue"),
    ("Where is my furniture order", "delivery_issue"),
    ("The tracking status has not changed", "delivery_issue"),
    ("My package has not been delivered", "delivery_issue"),
    ("The delivery person could not find my address", "delivery_issue"),
    ("I was told my order would arrive yesterday", "delivery_issue"),
    ("My shipment is stuck in transit", "delivery_issue"),

    # Payment issue
    ("The payment was deducted but my order was not placed", "payment_issue"),
    ("My card was charged twice", "payment_issue"),
    ("I paid for my order but the payment shows as failed", "payment_issue"),
    ("The checkout payment is not working", "payment_issue"),
    ("I was charged the wrong amount", "payment_issue"),
    ("My online payment failed", "payment_issue"),
    ("The transaction was deducted from my bank account", "payment_issue"),
    ("I cannot complete payment for my order", "payment_issue"),

    # Refund request
    ("I want a refund for the damaged table", "refund_request"),
    ("Please return my money for this product", "refund_request"),
    ("My refund has been pending for two weeks", "refund_request"),
    ("When will I receive my refund", "refund_request"),
    ("I want my money back for the item I returned", "refund_request"),
    ("The refund has not reached my bank account", "refund_request"),
    ("Please reimburse me for the cancelled order", "refund_request"),
    ("I have not received the refund for my purchase", "refund_request"),
]

goodspace_df = pd.DataFrame(
    goodspace_examples,
    columns=["message", "complaint_type"]
)

print("Total labeled examples:", len(goodspace_df))
print("\nExamples per category:")
display(goodspace_df["complaint_type"].value_counts())
display(goodspace_df.head(10))

# ===== Notebook cell 14 =====

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# Split the labeled examples
X_train_gs, X_test_gs, y_train_gs, y_test_gs = train_test_split(
    goodspace_df["message"],
    goodspace_df["complaint_type"],
    test_size=0.25,
    random_state=42,
    stratify=goodspace_df["complaint_type"]
)

print("Training examples:", len(X_train_gs))
print("Testing examples:", len(X_test_gs))

# Build the complaint classifier
goodspace_model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        sublinear_tf=True
    )),
    ("classifier", LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ))
])

# Train
goodspace_model.fit(X_train_gs, y_train_gs)

print("\nTraining completed successfully!")

# Evaluate on held-out examples
y_pred_gs = goodspace_model.predict(X_test_gs)

print("\nTest Accuracy:",
      round(accuracy_score(y_test_gs, y_pred_gs), 4))

print("\nClassification Report:")
print(classification_report(
    y_test_gs,
    y_pred_gs,
    zero_division=0
))

# ===== Notebook cell 15 =====

new_complaints = [
    "The wooden table arrived with a crack in the surface",
    "I received a wall lamp instead of the desk lamp I ordered",
    "My package is missing two accessories",
    "My shipment has been delayed for five days",
    "My bank account was charged but checkout failed",
    "I need my money back for a returned diffuser"
]

for message in new_complaints:
    predicted = goodspace_model.predict([message])[0]
    probabilities = goodspace_model.predict_proba([message])[0]
    confidence = float(probabilities.max())

    print("Complaint:", message)
    print("Predicted category:", predicted)
    print(f"Confidence: {confidence:.2%}")
    print("-" * 60)

# ===== Notebook cell 16 =====
!pip install -q nltk

# ===== Notebook cell 17 =====
# Preprocess a customer complaint step by step

# ===== Notebook cell 18 =====
# Preprocess a customer complaint step by step


import re
import nltk

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords, wordnet
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk import pos_tag

nltk.download("punkt")
nltk.download("punkt_tab")
nltk.download("stopwords")
nltk.download("wordnet")
nltk.download("omw-1.4")
nltk.download("averaged_perceptron_tagger_eng")

# Original customer complaint
text = "My Wooden Chairs are Damaged! The items were arriving late, and I am requesting a Refund."

print("1. ORIGINAL COMPLAINT")
print(text)

# Step 1: Lowercase conversion
lower_text = text.lower()
print("\n2. LOWERCASE CONVERSION")
print(lower_text)

# Step 2: Remove punctuation and special characters
clean_text = re.sub(r"[^a-zA-Z\s]", "", lower_text)
print("\n3. REMOVE PUNCTUATION")
print(clean_text)

# Step 3: Tokenization
tokens = word_tokenize(clean_text)
print("\n4. TOKENIZATION")
print(tokens)

# Step 4: Stop-word removal
stop_words = set(stopwords.words("english"))
filtered_tokens = [word for word in tokens if word not in stop_words]
print("\n5. STOP-WORD REMOVAL")
print(filtered_tokens)

# Step 5: Stemming
stemmer = PorterStemmer()
stemmed_tokens = [stemmer.stem(word) for word in filtered_tokens]
print("\n6. STEMMING")
print(stemmed_tokens)

# Step 6: Lemmatization
lemmatizer = WordNetLemmatizer()

def get_wordnet_pos(tag):
    if tag.startswith("J"):
        return wordnet.ADJ
    elif tag.startswith("V"):
        return wordnet.VERB
    elif tag.startswith("N"):
        return wordnet.NOUN
    elif tag.startswith("R"):
        return wordnet.ADV
    return wordnet.NOUN

pos_tags = pos_tag(filtered_tokens)

lemmatized_tokens = [
    lemmatizer.lemmatize(word, get_wordnet_pos(tag))
    for word, tag in pos_tags
]

print("\n7. LEMMATIZATION")
print(lemmatized_tokens)

# Final preprocessed complaint
final_text = " ".join(lemmatized_tokens)

print("\n8. FINAL PREPROCESSED COMPLAINT")
print(final_text)

# ===== Notebook cell 19 =====

import re
import nltk

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords, wordnet
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk import pos_tag

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)
nltk.download("wordnet", quiet=True)
nltk.download("omw-1.4", quiet=True)
nltk.download("averaged_perceptron_tagger_eng", quiet=True)

stop_words = set(stopwords.words("english"))
stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()


def get_wordnet_pos(tag):
    if tag.startswith("J"):
        return wordnet.ADJ
    if tag.startswith("V"):
        return wordnet.VERB
    if tag.startswith("N"):
        return wordnet.NOUN
    if tag.startswith("R"):
        return wordnet.ADV
    return wordnet.NOUN


def preprocess_complaint(text):
    # 1. Lowercase
    text = str(text).lower()

    # 2. Remove punctuation, keeping letters and spaces
    text = re.sub(r"[^a-z\s]", " ", text)

    # 3. Tokenize
    tokens = word_tokenize(text)

    # 4. Remove stop words, but preserve negation
    negation_words = {"no", "not", "nor", "never"}
    filtered = [
        word for word in tokens
        if word not in stop_words or word in negation_words
    ]

    # 5. Lemmatize using part-of-speech tags
    tagged_words = pos_tag(filtered)
    lemmatized = [
        lemmatizer.lemmatize(word, get_wordnet_pos(tag))
        for word, tag in tagged_words
    ]

    return {
        "cleaned_text": " ".join(lemmatized),
        "tokens": tokens,
        "filtered_tokens": filtered,
        "lemmatized_tokens": lemmatized,
        "stemmed_tokens": [stemmer.stem(word) for word in filtered]
    }


# Try the complete preprocessing function
sample = "My Wooden Chairs are damaged! I do not want another broken chair."

result = preprocess_complaint(sample)

print("Original complaint:")
print(sample)

print("\nTokens:")
print(result["tokens"])

print("\nAfter stop-word removal:")
print(result["filtered_tokens"])

print("\nAfter stemming:")
print(result["stemmed_tokens"])

print("\nAfter lemmatization:")
print(result["lemmatized_tokens"])

print("\nFinal cleaned text:")
print(result["cleaned_text"])

# ===== Notebook cell 20 =====

from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Make our preprocessing function compatible with scikit-learn
class ComplaintPreprocessor(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return [
            preprocess_complaint(text)["cleaned_text"]
            for text in X
        ]

# Split the labeled Goodspace examples
X_train_gs, X_test_gs, y_train_gs, y_test_gs = train_test_split(
    goodspace_df["message"],
    goodspace_df["complaint_type"],
    test_size=0.25,
    random_state=42,
    stratify=goodspace_df["complaint_type"]
)

# Full preprocessing + TF-IDF + classification pipeline
goodspace_nlp_pipeline = Pipeline([
    ("preprocessing", ComplaintPreprocessor()),
    ("tfidf", TfidfVectorizer(
        lowercase=False,
        ngram_range=(1, 2),
        sublinear_tf=True
    )),
    ("classifier", LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ))
])

# Train the complete pipeline
goodspace_nlp_pipeline.fit(X_train_gs, y_train_gs)

# Evaluate it
y_pred_nlp = goodspace_nlp_pipeline.predict(X_test_gs)

print("Preprocessing + TF-IDF + Logistic Regression")
print("Test accuracy:", round(
    accuracy_score(y_test_gs, y_pred_nlp), 4
))
print("\nClassification report:")
print(classification_report(
    y_test_gs, y_pred_nlp, zero_division=0
))

# ===== Notebook cell 21 =====
from sklearn.metrics import accuracy_score, classification_report

# Original model: no custom preprocessing
original_model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        sublinear_tf=True
    )),
    ("classifier", LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ))
])

original_model.fit(X_train_gs, y_train_gs)

original_predictions = original_model.predict(X_test_gs)
preprocessed_predictions = goodspace_nlp_pipeline.predict(X_test_gs)

print("Original TF-IDF + Logistic Regression:")
print("Accuracy:", round(
    accuracy_score(y_test_gs, original_predictions), 4
))

print("\nWith NLP preprocessing:")
print("Accuracy:", round(
    accuracy_score(y_test_gs, preprocessed_predictions), 4
))

# ===== Notebook cell 22 =====
import joblib

# Save the complete preprocessing + TF-IDF + classifier pipeline
joblib.dump(
    goodspace_nlp_pipeline,
    "goodspace_nlp_pipeline.pkl"
)

print("Goodspace NLP pipeline saved successfully!")

# ===== Notebook cell 23 =====
!pip install -q cloudpickle

import cloudpickle

print("cloudpickle is ready!")

# ===== Notebook cell 24 =====
with open("goodspace_nlp_pipeline.pkl", "wb") as file:
    cloudpickle.dump(goodspace_nlp_pipeline, file)

print("Goodspace NLP pipeline saved successfully!")

# ===== Notebook cell 25 =====
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Preprocess the training text before fitting TF-IDF
X_train_clean = [
    preprocess_complaint(text)["cleaned_text"]
    for text in X_train_gs
]

X_test_clean = [
    preprocess_complaint(text)["cleaned_text"]
    for text in X_test_gs
]

# Standard scikit-learn pipeline
saved_model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=False,
        ngram_range=(1, 2),
        sublinear_tf=True
    )),
    ("classifier", LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ))
])

saved_model.fit(X_train_clean, y_train_gs)

print("Simplified model trained successfully!")

# ===== Notebook cell 26 =====
joblib.dump(saved_model, "goodspace_nlp_model.joblib")

print("Model saved successfully!")

# ===== Notebook cell 27 =====
import joblib

loaded_model = joblib.load("goodspace_nlp_model.joblib")

complaint = "My wooden table arrived with a broken leg."

cleaned_complaint = preprocess_complaint(complaint)["cleaned_text"]

prediction = loaded_model.predict([cleaned_complaint])[0]
probabilities = loaded_model.predict_proba([cleaned_complaint])[0]

print("Original complaint:", complaint)
print("Cleaned complaint:", cleaned_complaint)
print("Predicted category:", prediction)
print(f"Model confidence: {max(probabilities) * 100:.2f}%")

# ===== Notebook cell 28 =====
from google.colab import files

files.download("goodspace_nlp_model.joblib")

# ===== Notebook cell 29 =====
test_complaints = [
    # Damaged product
    "My wooden table arrived with a broken leg.",

    # Wrong item
    "I ordered a desk lamp but received a wall lamp.",

    # Missing item
    "Two accessories are missing from my package.",

    # Delivery issue
    "My furniture order is delayed and has not arrived.",

    # Payment issue
    "My bank account was charged but my order failed.",

    # Refund request
    "I returned my diffuser but have not received my money.",

    # Different wording
    "The chair is cracked and unusable.",

    # A negative statement
    "The table is not damaged; I received the wrong item.",

    # Another unfamiliar complaint
    "The delivery box contained fewer products than I purchased.",

    # Ambiguous complaint
    "I am unhappy with my order and need help."
]

for complaint in test_complaints:
    cleaned = preprocess_complaint(complaint)["cleaned_text"]
    prediction = loaded_model.predict([cleaned])[0]
    probabilities = loaded_model.predict_proba([cleaned])[0]
    confidence = max(probabilities) * 100

    print("-" * 70)
    print("Complaint:", complaint)
    print("Cleaned:", cleaned)
    print("Predicted category:", prediction)
    print(f"Confidence: {confidence:.2f}%")

# ===== Notebook cell 30 =====
# Test that saving and loading preserved predictions
sample_complaints = [
    "My wooden table arrived with a broken leg.",
    "I received the wrong lamp.",
    "My refund is still pending."
]

for complaint in sample_complaints:
    cleaned = preprocess_complaint(complaint)["cleaned_text"]

    before_save = saved_model.predict([cleaned])[0]
    after_load = loaded_model.predict([cleaned])[0]

    print("Complaint:", complaint)
    print("Before saving:", before_save)
    print("After loading:", after_load)
    print("Match:", before_save == after_load)
    print()

# ===== Notebook cell 31 =====

import pandas as pd
from IPython.display import display

# Review threshold for this demonstration only.
# This is not yet a calibrated confidence threshold.
REVIEW_THRESHOLD = 40.0

CATEGORY_LABELS = {
    "damaged_product": "Damaged Product",
    "wrong_item": "Wrong Item Delivered",
    "missing_item": "Missing Item",
    "delivery_issue": "Delivery Issue",
    "payment_issue": "Payment Issue",
    "refund_request": "Refund Request"
}

def analyze_complaint(complaint):
    if not isinstance(complaint, str) or not complaint.strip():
        raise ValueError("Please enter a non-empty complaint.")

    # Step 1: NLP preprocessing
    cleaned = preprocess_complaint(complaint)["cleaned_text"]

    # Step 2: Predict category
    prediction = loaded_model.predict([cleaned])[0]

    # Step 3: Get model scores
    probabilities = loaded_model.predict_proba([cleaned])[0]
    confidence = float(max(probabilities) * 100)

    # Step 4: Flag uncertain or unsupported categories
    needs_review = confidence < REVIEW_THRESHOLD

    return {
        "Original Complaint": complaint,
        "Cleaned Text": cleaned,
        "Predicted Category": CATEGORY_LABELS.get(
            prediction, prediction
        ),
        "Category Code": prediction,
        "Confidence (%)": round(confidence, 2),
        "Review Status": (
            "Manual Review Recommended"
            if needs_review else "Prediction for Review"
        )
    }

print("Goodspace NLP Complaint Analyzer is ready!")

# ===== Notebook cell 32 =====

demo_complaints = [
    "My wooden table arrived with a broken leg.",
    "I ordered a desk lamp but received a wall lamp.",
    "Two accessories are missing from my package.",
    "My furniture order is delayed and has not arrived.",
    "My bank account was charged but my order failed.",
    "I returned my diffuser but have not received my money.",
    "The delivery box contained fewer products than I purchased.",
    "I am unhappy with my order and need help."
]

results = [analyze_complaint(text) for text in demo_complaints]
results_df = pd.DataFrame(results)

display(results_df)

# ===== Notebook cell 33 =====

complaint = "My new aroma diffuser stopped working after two days."

result = analyze_complaint(complaint)

for key, value in result.items():
    print(f"{key}: {value}")
  

# ===== Notebook cell 34 =====

complaint = "My new aroma diffuser stopped working after two days."

result = analyze_complaint(complaint)

for key, value in result.items():
    print(f"{key}: {value}")
  

# ===== Notebook cell 35 =====

def inspect_complaint(complaint):
    cleaned = preprocess_complaint(complaint)["cleaned_text"]

    probabilities = loaded_model.predict_proba([cleaned])[0]
    classes = loaded_model.classes_

    ranking = sorted(
        zip(classes, probabilities),
        key=lambda item: item[1],
        reverse=True
    )

    print("Complaint:", complaint)
    print("Cleaned text:", cleaned)
    print("\nCategory probability ranking:")

    for category, probability in ranking:
        print(f"{category:20s} {probability * 100:6.2f}%")

inspect_complaint(
    "The delivery box contained fewer products than I purchased."
)

# ===== Notebook cell 36 =====

import pandas as pd

additional_examples = [
    # Damaged product
    ("The bookshelf arrived with a broken shelf", "damaged_product"),
    ("My lamp has a cracked base", "damaged_product"),
    ("The diffuser is damaged and will not turn on", "damaged_product"),
    ("The chair arrived with a torn seat", "damaged_product"),
    ("My table has a deep scratch on its surface", "damaged_product"),
    ("The product was broken when I opened the box", "damaged_product"),

    # Wrong item
    ("I ordered a black lamp but received a white one", "wrong_item"),
    ("The package contains a different product than ordered", "wrong_item"),
    ("You delivered a bookshelf instead of a desk", "wrong_item"),
    ("This is the wrong model of diffuser", "wrong_item"),
    ("The item in the box does not match my order", "wrong_item"),
    ("I received the wrong furniture piece", "wrong_item"),

    # Missing item
    ("My order contains fewer items than I purchased", "missing_item"),
    ("I paid for three products but only two arrived", "missing_item"),
    ("One of the items listed on my invoice is missing", "missing_item"),
    ("The box arrived without one of my ordered lamps", "missing_item"),
    ("Some products from my order were not included", "missing_item"),
    ("I received only part of my furniture order", "missing_item"),
    ("The delivery contains fewer products than my receipt", "missing_item"),
    ("An item I paid for is absent from the package", "missing_item"),

    # Delivery issue
    ("My shipment has been delayed for five days", "delivery_issue"),
    ("The tracking page says in transit for too long", "delivery_issue"),
    ("My furniture has not arrived on the promised date", "delivery_issue"),
    ("The courier has not delivered my package", "delivery_issue"),
    ("My order is stuck at the delivery facility", "delivery_issue"),
    ("I still haven't received my shipment", "delivery_issue"),

    # Payment issue
    ("I was charged but received no order confirmation", "payment_issue"),
    ("The checkout page charged me twice", "payment_issue"),
    ("My payment transaction failed after money was deducted", "payment_issue"),
    ("The website won't accept my card payment", "payment_issue"),
    ("The amount charged is higher than my order total", "payment_issue"),
    ("My bank shows a debit but the store says unpaid", "payment_issue"),

    # Refund request
    ("Please refund the money for my returned chair", "refund_request"),
    ("I am still waiting for my cancelled order refund", "refund_request"),
    ("The refund for my damaged lamp has not arrived", "refund_request"),
    ("Please return the amount charged for this product", "refund_request"),
    ("My refund was approved but the money is missing", "refund_request"),
    ("I need reimbursement for the item I sent back", "refund_request"),
]

additional_df = pd.DataFrame(
    additional_examples,
    columns=["message", "complaint_type"]
)

# Combine and remove exact duplicate message-label pairs
expanded_df = pd.concat(
    [goodspace_df, additional_df],
    ignore_index=True
).drop_duplicates(subset=["message", "complaint_type"])

print("Original examples:", len(goodspace_df))
print("Expanded examples:", len(expanded_df))
print("\nExamples per category:")
print(expanded_df["complaint_type"].value_counts())

# ===== Notebook cell 37 =====
print("Total examples:", len(expanded_df))
print("\nExamples per category:")
print(expanded_df["complaint_type"].value_counts())

print("\nMissing values:")
print(expanded_df.isnull().sum())

print("\nDuplicate messages:", expanded_df["message"].duplicated().sum())

# ===== Notebook cell 38 =====
# SPlit 

from sklearn.model_selection import train_test_split

X_train_gs, X_test_gs, y_train_gs, y_test_gs = train_test_split(
    expanded_df["message"],
    expanded_df["complaint_type"],
    test_size=0.25,
    random_state=42,
    stratify=expanded_df["complaint_type"]
)

print("Training examples:", len(X_train_gs))
print("Testing examples:", len(X_test_gs))

print("\nTraining category distribution:")
print(y_train_gs.value_counts())

print("\nTesting category distribution:")
print(y_test_gs.value_counts())

# ===== Notebook cell 39 =====
# Retrain the NLP pipeline

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Preprocess training and testing text
X_train_clean = [
    preprocess_complaint(text)["cleaned_text"]
    for text in X_train_gs
]

X_test_clean = [
    preprocess_complaint(text)["cleaned_text"]
    for text in X_test_gs
]

# Build and train the model
saved_model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=False,
        ngram_range=(1, 2),
        sublinear_tf=True
    )),
    ("classifier", LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ))
])

saved_model.fit(X_train_clean, y_train_gs)

print("Expanded Goodspace NLP model trained successfully!")

# ===== Notebook cell 40 =====
# EValuate the model

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
import pandas as pd

y_pred_gs = saved_model.predict(X_test_clean)

print("Test accuracy:", round(
    accuracy_score(y_test_gs, y_pred_gs), 4
))

print("\nClassification report:")
print(classification_report(
    y_test_gs,
    y_pred_gs,
    zero_division=0
))

print("\nConfusion matrix:")
cm = confusion_matrix(
    y_test_gs,
    y_pred_gs,
    labels=saved_model.classes_
)

display(pd.DataFrame(
    cm,
    index=saved_model.classes_,
    columns=saved_model.classes_
))

# ===== Notebook cell 41 =====
test_complaints = [
    "The delivery box contained fewer products than I purchased.",
    "I ordered a desk lamp but received a wall lamp.",
    "My wooden table arrived with a broken leg.",
    "My bank account was charged but my order failed.",
    "My refund has not arrived.",
    "My furniture order is delayed."
]

for complaint in test_complaints:
    cleaned = preprocess_complaint(complaint)["cleaned_text"]

    prediction = saved_model.predict([cleaned])[0]
    probabilities = saved_model.predict_proba([cleaned])[0]
    confidence = max(probabilities) * 100

    print("-" * 60)
    print("Complaint:", complaint)
    print("Cleaned:", cleaned)
    print("Predicted category:", prediction)
    print(f"Confidence: {confidence:.2f}%")

# ===== Notebook cell 42 =====
import joblib

joblib.dump(saved_model, "goodspace_nlp_model_v2.joblib")

print("Updated model saved successfully!")

# ===== Notebook cell 43 =====
from google.colab import files

files.download("goodspace_nlp_model_v2.joblib")

# ===== Notebook cell 44 =====
from google.colab import files

files.download("goodspace_nlp_model_v2.joblib")

# ===== Notebook cell 45 =====
import joblib

loaded_model_v2 = joblib.load("goodspace_nlp_model_v2.joblib")

complaint = "The delivery box contained fewer products than I purchased."
cleaned = preprocess_complaint(complaint)["cleaned_text"]

prediction = loaded_model_v2.predict([cleaned])[0]

print("Complaint:", complaint)
print("Cleaned text:", cleaned)
print("Predicted category:", prediction)
print("Model loaded and prediction completed:", prediction == "missing_item")

# ===== Notebook cell 46 =====

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
import pandas as pd

# Apply the same preprocessing used during training
X_test_final = [
    preprocess_complaint(text)["cleaned_text"]
    for text in X_test_gs
]

# Predict using the saved v2 model
y_pred_final = loaded_model_v2.predict(X_test_final)

# Calculate evaluation metrics
final_accuracy = accuracy_score(y_test_gs, y_pred_final)

print(f"Final Test Accuracy: {final_accuracy * 100:.2f}%")
print(f"Correct predictions: {(y_test_gs == y_pred_final).sum()} / {len(y_test_gs)}")

print("\nClassification Report:")
print(classification_report(
    y_test_gs,
    y_pred_final,
    zero_division=0
))

print("\nConfusion Matrix:")
labels = loaded_model_v2.classes_

display(pd.DataFrame(
    confusion_matrix(y_test_gs, y_pred_final, labels=labels),
    index=labels,
    columns=labels
))

# ===== Notebook cell 47 =====
!pip -q install transformers torch

# ===== Notebook cell 48 =====
from transformers import pipeline

sentiment_analyzer = pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
)

print("Sentiment model loaded successfully!")

# ===== Notebook cell 49 =====

test_complaints = [
    "My lamp arrived broken and I am extremely disappointed.",
    "My order has not arrived yet.",
    "Thank you, my replacement arrived safely and works perfectly.",
    "I received the product I ordered.",
    "I was charged twice and nobody has helped me.",
    "My refund was processed successfully. Thank you for your support."
]

for complaint in test_complaints:
    result = sentiment_analyzer(
        complaint,
        truncation=True,
        max_length=512
    )[0]

    print("Complaint:", complaint)
    print("Sentiment:", result["label"].upper())
    print("Confidence:", f'{result["score"] * 100:.2f}%')
    print("-" * 60)

# ===== Notebook cell 50 =====

def analyze_sentiment(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Please enter a non-empty complaint.")

    result = sentiment_analyzer(
        text.strip(),
        truncation=True,
        max_length=512
    )[0]

    return {
        "sentiment": result["label"].lower(),
        "confidence": round(result["score"] * 100, 2)
    }


# Test the function
complaint = "My wooden chair arrived broken and I want a refund."

result = analyze_sentiment(complaint)

print("Complaint:", complaint)
print("Sentiment:", result["sentiment"])
print("Confidence:", f'{result["confidence"]}%')

# ===== Notebook cell 51 =====

sentiment_test_cases = [
    ("The table arrived completely broken.", "negative"),
    ("I am very disappointed with your service.", "negative"),
    ("My delivery is delayed and nobody responds.", "negative"),
    ("I received my order today.", "neutral"),
    ("My order contains a wooden chair.", "neutral"),
    ("The package is scheduled to arrive tomorrow.", "neutral"),
    ("The replacement is perfect. Thank you!", "positive"),
    ("Excellent quality and fast delivery.", "positive"),
    ("My refund was processed successfully.", "positive"),
    ("The lamp is beautiful, but it arrived late.", "negative"),
    ("The product is fine, but the packaging is damaged.", "negative"),
    ("I like the product and appreciate your support.", "positive")
]

results = []

for complaint, expected in sentiment_test_cases:
    prediction = analyze_sentiment(complaint)

    results.append({
        "complaint": complaint,
        "expected": expected,
        "predicted": prediction["sentiment"],
        "confidence": prediction["confidence"],
        "correct": prediction["sentiment"] == expected
    })

sentiment_results_df = pd.DataFrame(results)

display(sentiment_results_df)

accuracy = sentiment_results_df["correct"].mean() * 100
print(f"Test-set accuracy: {accuracy:.2f}%")

# ===== Notebook cell 52 =====

import re

def analyze_sentiment_v2(text):
    result = analyze_sentiment(text)
    cleaned_text = text.lower()

    # Detect contrast between positive feedback and a complaint
    contrast_words = r"\b(but|however|although|though|yet)\b"
    negative_words = [
        "late", "delayed", "broken", "damaged",
        "disappointed", "missing", "wrong", "failed",
        "defective", "charged twice"
    ]

    has_contrast = bool(re.search(contrast_words, cleaned_text))
    has_negative_issue = any(
        phrase in cleaned_text for phrase in negative_words
    )

    if has_contrast and has_negative_issue:
        result["sentiment"] = "negative"
        result["adjustment"] = "Rule-based mixed-feedback adjustment"
    else:
        result["adjustment"] = "Pretrained model prediction"

    return result


# Test the previously misclassified complaint
test_message = "The lamp is beautiful, but it arrived late."

print(analyze_sentiment_v2(test_message))

# ===== Notebook cell 53 =====

comparison_cases = [
    ("The lamp is beautiful, but it arrived late.", "negative"),
    ("The chair is excellent and arrived on time.", "positive"),
    ("My order has not arrived yet.", "negative"),
    ("I received my order today.", "neutral"),
    ("The product is fine, but the packaging is damaged.", "negative"),
    ("My refund was processed successfully.", "positive"),
    ("The product is damaged, but customer support was excellent.", "negative"),
    ("My order contains a wooden chair.", "neutral")
]

comparison_results = []

for complaint, expected in comparison_cases:
    original = analyze_sentiment(complaint)
    adjusted = analyze_sentiment_v2(complaint)

    comparison_results.append({
        "complaint": complaint,
        "expected": expected,
        "original": original["sentiment"],
        "adjusted": adjusted["sentiment"],
        "original_confidence": original["confidence"],
        "adjustment_applied": (
            adjusted["adjustment"] != "Pretrained model prediction"
        ),
        "adjusted_correct": adjusted["sentiment"] == expected
    })

comparison_df = pd.DataFrame(comparison_results)
display(comparison_df)

print(
    "Adjusted test accuracy:",
    f'{comparison_df["adjusted_correct"].mean() * 100:.2f}%'
)

# ===== Notebook cell 54 =====

comparison_df = pd.DataFrame(comparison_results)

print("Original model accuracy:",
      f'{(comparison_df["original"] == comparison_df["expected"]).mean() * 100:.2f}%')

print("Adjusted model accuracy:",
      f'{(comparison_df["adjusted"] == comparison_df["expected"]).mean() * 100:.2f}%')

display(
    comparison_df[
        ["complaint", "expected", "original",
         "adjusted", "adjustment_applied", "adjusted_correct"]
    ].to_string(index=False)
)

# ===== Notebook cell 55 =====
# Verify the comparison cleanly
comparison_df = pd.DataFrame(comparison_results)

print("Original model accuracy:",
      f'{(comparison_df["original"] == comparison_df["expected"]).mean() * 100:.2f}%')

print("Adjusted model accuracy:",
      f'{(comparison_df["adjusted"] == comparison_df["expected"]).mean() * 100:.2f}%')

display(
    comparison_df[
        ["complaint", "expected", "original",
         "adjusted", "adjustment_applied", "adjusted_correct"]
    ].to_string(index=False)
)

# ===== Notebook cell 56 =====

def analyze_goodspace_complaint(complaint):
    """
    Combines complaint classification and sentiment analysis.
    Requires the previously trained complaint model and
    the existing sentiment analysis functions.
    """
    if not isinstance(complaint, str) or not complaint.strip():
        raise ValueError("Please enter a non-empty complaint.")

    complaint = complaint.strip()

    # 1. Preprocess complaint text
    processed = preprocess_complaint(complaint)
    cleaned_text = processed["cleaned_text"]

    # 2. Predict complaint category
    category_prediction = loaded_model_v2.predict([cleaned_text])[0]

    category_probabilities = loaded_model_v2.predict_proba(
        [cleaned_text]
    )[0]

    category_confidence = float(max(category_probabilities) * 100)

    # 3. Analyze sentiment, including the experimental adjustment
    sentiment_result = analyze_sentiment_v2(complaint)

    # 4. Return all results together
    return {
        "complaint": complaint,
        "cleaned_text": cleaned_text,
        "complaint_category": category_prediction,
        "category_confidence": round(category_confidence, 2),
        "sentiment": sentiment_result["sentiment"],
        "sentiment_model_confidence": sentiment_result["confidence"],
        "sentiment_adjustment": sentiment_result["adjustment"],
        "manual_review_recommended": (
            category_confidence < 40
            or sentiment_result["adjustment"]
            != "Pretrained model prediction"
        )
    }

print("Goodspace all-in-one NLP analyzer is ready!")

# ===== Notebook cell 57 =====

def display_goodspace_analysis(complaint):
    result = analyze_goodspace_complaint(complaint)

    print("=" * 58)
    print("       GOODSPACE AI - COMPLAINT ANALYSIS")
    print("=" * 58)

    print(f"\nCustomer Complaint:\n{result['complaint']}")

    print("\n" + "-" * 58)
    print("NLP RESULTS")
    print("-" * 58)

    print(
        f"Complaint Category : "
        f"{result['complaint_category'].replace('_', ' ').title()}"
    )
    print(f"Category Confidence: {result['category_confidence']:.2f}%")

    print(
        f"\nCustomer Sentiment : "
        f"{result['sentiment'].upper()}"
    )
    print(
        f"Sentiment Model Confidence: "
        f"{result['sentiment_model_confidence']:.2f}%"
    )
    print(f"Sentiment Processing: {result['sentiment_adjustment']}")

    print("\n" + "-" * 58)
    review = "YES - Review recommended" if result[
        "manual_review_recommended"
    ] else "Not flagged by current rules"
    print(f"Manual Review      : {review}")

    print("\nPreprocessed Text:")
    print(result["cleaned_text"])
    print("=" * 58)

    return result


# Demo
demo_complaint = (
    "My wooden chair arrived broken, "
    "and I am disappointed because my refund is delayed."
)

demo_result = display_goodspace_analysis(demo_complaint)

# ===== Notebook cell 58 =====

import joblib
from pathlib import Path

model_path = "/content/goodspace_nlp_model_v2.joblib"

joblib.dump(loaded_model_v2, model_path)

print("Model saved:", Path(model_path).exists())
print("File size:", round(Path(model_path).stat().st_size / 1024, 2), "KB")

# ===== Notebook cell 59 =====

from google.colab import files

files.download("/content/goodspace_nlp_model_v2.joblib")

# ===== Notebook cell 60 =====

# ============================================
# GOODSPACE: EXPORT THE COMPLETE NLP PIPELINE
# Run this cell in Google Colab
# ============================================

import os
import json
import joblib
import zipfile
from pathlib import Path
from google.colab import files

# 1. Verify the final trained classifier is available
assert "loaded_model_v2" in globals(), (
    "loaded_model_v2 was not found. Run the final model-loading cell first."
)

OUT = Path("/content/goodspace_nlp_package")
OUT.mkdir(parents=True, exist_ok=True)

# 2. Save the actual trained complaint classifier
model_path = OUT / "goodspace_nlp_model_v2.joblib"
joblib.dump(loaded_model_v2, model_path)

# 3. Save the complete preprocessing module
preprocessing_code = r'''
import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords, wordnet
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk import pos_tag

stop_words = set(stopwords.words("english"))
stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()

def get_wordnet_pos(tag):
    if tag.startswith("J"):
        return wordnet.ADJ
    if tag.startswith("V"):
        return wordnet.VERB
    if tag.startswith("N"):
        return wordnet.NOUN
    if tag.startswith("R"):
        return wordnet.ADV
    return wordnet.NOUN

def preprocess_complaint(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Please enter a non-empty complaint.")

    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    tokens = word_tokenize(text)

    negation_words = {"no", "not", "nor", "never"}
    filtered = [
        word for word in tokens
        if word not in stop_words or word in negation_words
    ]

    tagged_words = pos_tag(filtered)
    lemmatized = [
        lemmatizer.lemmatize(word, get_wordnet_pos(tag))
        for word, tag in tagged_words
    ]

    return {
        "cleaned_text": " ".join(lemmatized),
        "tokens": tokens,
        "filtered_tokens": filtered,
        "lemmatized_tokens": lemmatized,
        "stemmed_tokens": [
            stemmer.stem(word) for word in filtered
        ]
    }
'''
(OUT / "preprocessing.py").write_text(
    preprocessing_code.strip() + "\n", encoding="utf-8"
)

# 4. Save sentiment analysis and mixed-feedback adjustment
sentiment_code = r'''
import re
from transformers import pipeline

SENTIMENT_MODEL_ID = "cardiffnlp/twitter-roberta-base-sentiment-latest"

def load_sentiment_analyzer():
    return pipeline(
        "sentiment-analysis",
        model=SENTIMENT_MODEL_ID
    )

def analyze_sentiment(text, sentiment_analyzer):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Please enter a non-empty complaint.")

    result = sentiment_analyzer(
        text.strip(),
        truncation=True,
        max_length=512
    )[0]

    return {
        "sentiment": result["label"].lower(),
        "confidence": round(float(result["score"]) * 100, 2)
    }

def analyze_sentiment_v2(text, sentiment_analyzer):
    result = analyze_sentiment(text, sentiment_analyzer)
    cleaned_text = text.lower()

    contrast_words = r"\b(but|however|although|though|yet)\b"
    negative_words = [
        "late", "delayed", "broken", "damaged",
        "disappointed", "missing", "wrong", "failed",
        "defective", "charged twice"
    ]

    has_contrast = bool(re.search(contrast_words, cleaned_text))
    has_negative_issue = any(
        phrase in cleaned_text for phrase in negative_words
    )

    original_sentiment = result["sentiment"]

    if has_contrast and has_negative_issue:
        result["sentiment"] = "negative"
        result["adjustment"] = "rule_based_mixed_feedback"
    else:
        result["adjustment"] = "pretrained_model"

    result["original_sentiment"] = original_sentiment
    return result
'''
(OUT / "sentiment.py").write_text(
    sentiment_code.strip() + "\n", encoding="utf-8"
)

# 5. Save the all-in-one pipeline
pipeline_code = r'''
from pathlib import Path
import joblib

from preprocessing import preprocess_complaint
from sentiment import (
    load_sentiment_analyzer,
    analyze_sentiment_v2
)

class GoodspaceNLP:
    def __init__(
        self,
        model_path=None,
        sentiment_analyzer=None
    ):
        if model_path is None:
            model_path = (
                Path(__file__).resolve().parent
                / "goodspace_nlp_model_v2.joblib"
            )

        self.complaint_model = joblib.load(model_path)

        # An injected analyzer is useful for testing.
        # Otherwise, load the pretrained RoBERTa model.
        self.sentiment_analyzer = (
            sentiment_analyzer
            if sentiment_analyzer is not None
            else load_sentiment_analyzer()
        )

    def analyze(self, complaint):
        if not isinstance(complaint, str) or not complaint.strip():
            raise ValueError("Please enter a non-empty complaint.")

        complaint = complaint.strip()
        processed = preprocess_complaint(complaint)
        cleaned_text = processed["cleaned_text"]

        category = self.complaint_model.predict([cleaned_text])[0]
        probabilities = self.complaint_model.predict_proba(
            [cleaned_text]
        )[0]
        category_confidence = round(
            float(max(probabilities)) * 100, 2
        )

        sentiment_result = analyze_sentiment_v2(
            complaint, self.sentiment_analyzer
        )

        adjusted = (
            sentiment_result["adjustment"]
            == "rule_based_mixed_feedback"
        )

        return {
            "complaint": complaint,
            "cleaned_text": cleaned_text,
            "complaint_category": str(category),
            "category_confidence": category_confidence,
            "sentiment": sentiment_result["sentiment"],
            "original_sentiment": sentiment_result[
                "original_sentiment"
            ],
            "sentiment_model_confidence": sentiment_result[
                "confidence"
            ],
            "sentiment_adjustment": sentiment_result["adjustment"],
            "manual_review_recommended": (
                category_confidence < 40 or adjusted
            )
        }
'''
(OUT / "goodspace_nlp.py").write_text(
    pipeline_code.strip() + "\n", encoding="utf-8"
)

# 6. Create a FastAPI integration example
api_code = r'''
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from goodspace_nlp import GoodspaceNLP

nlp = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global nlp
    nlp = GoodspaceNLP()
    yield
    nlp = None

app = FastAPI(
    title="Goodspace NLP Service",
    description="Complaint classification and sentiment analysis",
    lifespan=lifespan
)

class ComplaintRequest(BaseModel):
    complaint: str = Field(min_length=1, max_length=10000)

@app.get("/api/nlp/health")
def nlp_health():
    return {"status": "healthy", "service": "Goodspace NLP"}

@app.post("/api/nlp/analyze")
def analyze_complaint(request: ComplaintRequest):
    if nlp is None:
        raise HTTPException(
            status_code=503, detail="NLP model is not loaded"
        )
    try:
        return nlp.analyze(request.complaint)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
'''
(OUT / "nlp_api_example.py").write_text(
    api_code.strip() + "\n", encoding="utf-8"
)

# 7. Dependencies and setup instructions
requirements = """
joblib
scikit-learn
numpy
nltk
transformers
torch
fastapi
uvicorn[standard]
pydantic
"""
(OUT / "requirements.txt").write_text(
    requirements.strip() + "\n", encoding="utf-8"
)

readme = """
# Goodspace NLP Pipeline

## Included
- goodspace_nlp_model_v2.joblib: trained TF-IDF + Logistic Regression classifier
- preprocessing.py: complaint text preprocessing
- sentiment.py: pretrained RoBERTa sentiment model and experimental
  mixed-feedback adjustment
- goodspace_nlp.py: combined GoodspaceNLP analyzer
- nlp_api_example.py: standalone FastAPI integration example
- requirements.txt: Python dependencies
- metadata.json: model and integration notes

## Setup
Use a compatible Python environment. Install dependencies:

    pip install -r requirements.txt

Download required NLTK resources once:

    python -c "import nltk; [nltk.download(x) for x in ['punkt','punkt_tab','stopwords','wordnet','omw-1.4','averaged_perceptron_tagger_eng']]"

The RoBERTa sentiment weights are fetched from Hugging Face on first
load. The environment needs network access the first time, unless those
weights have already been cached or separately deployed.

## Use directly
Keep goodspace_nlp_model_v2.joblib, preprocessing.py, sentiment.py
and goodspace_nlp.py in the same directory.

    from goodspace_nlp import GoodspaceNLP

    nlp = GoodspaceNLP()
    result = nlp.analyze(
        "My delivery box contained fewer products than I purchased."
    )
    print(result)

## Run the example API
Place all package files in the same directory, then run:

    uvicorn nlp_api_example:app --host 0.0.0.0 --port 8001

Test:
- GET /api/nlp/health
- POST /api/nlp/analyze

Example request body:
    {"complaint": "My lamp arrived broken."}

## Backend integration notes
This is an example service, not an automatic modification to the
existing Goodspace backend. Your teammate should integrate the analyzer
with the existing complaint creation/analysis flow and database schema,
without replacing existing routes or tables.

Category confidence is the classifier's maximum predicted class score,
not a calibrated probability. The 40% review threshold is provisional.

The sentiment model was pretrained on social-media text, not specifically
Goodspace complaints. The mixed-feedback rule is experimental and should
be evaluated on a larger representative dataset before production use.
When the rule adjusts sentiment, sentiment_model_confidence still refers
to the original pretrained model score, not confidence in the adjustment.

The included joblib file contains the complaint classifier only.
The RoBERTa weights are not embedded in this ZIP.
"""
(OUT / "README.md").write_text(readme.strip() + "\n", encoding="utf-8")

metadata = {
    "project": "Goodspace",
    "component": "Combined complaint NLP pipeline",
    "complaint_classifier": "TF-IDF + Logistic Regression",
    "classifier_artifact": "goodspace_nlp_model_v2.joblib",
    "sentiment_model": "cardiffnlp/twitter-roberta-base-sentiment-latest",
    "complaint_categories": [
        "damaged_product",
        "wrong_item",
        "missing_item",
        "delivery_issue",
        "payment_issue",
        "refund_request"
    ],
    "includes_preprocessing": True,
    "includes_mixed_feedback_rule": True,
    "sentiment_weights_included": False,
    "confidence_note": "Scores are not calibrated probabilities.",
    "review_threshold_percent": 40,
    "api_example": "nlp_api_example.py"
}
(OUT / "metadata.json").write_text(
    json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
)

# 8. Package everything into one ZIP
zip_path = Path("/content/goodspace_complete_nlp_pipeline.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in OUT.rglob("*"):
        if path.is_file():
            archive.write(path, arcname=path.relative_to(OUT))

print("Package created:", zip_path)
print("Files included:")
with zipfile.ZipFile(zip_path, "r") as archive:
    for name in archive.namelist():
        print(" -", name)

print("\nDownloading the complete NLP package...")
files.download(str(zip_path))

# ===== Notebook cell 61 =====
import pandas as pd

# Inspect your existing complaint dataset
print("Dataset shape:", expanded_df.shape)
print("Columns:", expanded_df.columns.tolist())
print("\nMissing values:")
print(expanded_df.isnull().sum())

display(expanded_df.head())

# ===== Notebook cell 62 =====
!pip -q install scikit-learn pandas joblib

# ===== Notebook cell 63 =====
# Import libraries


import re
import nltk
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    ConfusionMatrixDisplay
)
import matplotlib.pyplot as plt

# Adjust these names if Step 1 showed different columns
TEXT_COL = "message"
TARGET_COL = "complaint_type"

df = expanded_df[[TEXT_COL, TARGET_COL]].dropna().copy()
df[TEXT_COL] = df[TEXT_COL].astype(str).str.strip()
df[TARGET_COL] = df[TARGET_COL].astype(str).str.strip()
df = df[
    (df[TEXT_COL] != "") &
    (df[TARGET_COL] != "")
].drop_duplicates()

X = df[TEXT_COL]
y = df[TARGET_COL]

print("Examples:", len(df))
print("Categories:", sorted(y.unique()))
print("\nCategory distribution:")
print(y.value_counts())

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# KNN: instance-based learning
knn_model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
    ("classifier", KNeighborsClassifier(n_neighbors=3, weights="distance"))
])

# Naive Bayes: probabilistic classifier
nb_model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
    ("classifier", MultinomialNB(alpha=0.5))
])

knn_model.fit(X_train, y_train)
nb_model.fit(X_train, y_train)

predictions = {
    "KNN": knn_model.predict(X_test),
    "Naive Bayes": nb_model.predict(X_test)
}

for name, y_pred in predictions.items():
    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print(classification_report(y_test, y_pred, zero_division=0))

# ===== Notebook cell 64 =====
for name, model in [
    ("KNN", knn_model),
    ("Naive Bayes", nb_model)
]:
    print(f"Confusion matrix: {name}")
    ConfusionMatrixDisplay.from_predictions(
        y_test,
        model.predict(X_test),
        xticks_rotation=45,
        cmap="Blues"
    )
    plt.title(f"Goodspace — {name}")
    plt.tight_layout()
    plt.show()

# ===== Notebook cell 65 =====
# Demonstrate instance-based learning
from sklearn.metrics.pairwise import cosine_similarity

def find_similar_complaints(complaint, top_k=3):
    vectorizer = knn_model.named_steps["tfidf"]
    X_train_vectors = vectorizer.transform(X_train)
    query_vector = vectorizer.transform([complaint])

    similarities = cosine_similarity(
        query_vector, X_train_vectors
    ).flatten()

    top_indices = np.argsort(similarities)[::-1][:top_k]

    return pd.DataFrame({
        "similar_complaint": X_train.iloc[top_indices].values,
        "category": y_train.iloc[top_indices].values,
        "similarity": np.round(similarities[top_indices], 3)
    })

display(
    find_similar_complaints(
        "My wooden chair arrived broken and damaged."
    )
)

# ===== Notebook cell 66 =====
# Case based reasoning

def retrieve_similar_cases(complaint, top_k=3):
    cases = find_similar_complaints(complaint, top_k=top_k).copy()

    cases["case_based_reasoning_note"] = (
        "Review the original case and its recorded resolution "
        "before recommending an action."
    )

    return cases

display(
    retrieve_similar_cases(
        "My refund has not arrived after returning a product."
    )
)

# ===== Notebook cell 67 =====
# Connect NLP pipeline to ML one
def analyze_goodspace_ml(complaint):
    return {
        "knn_category": knn_model.predict([complaint])[0],
        "naive_bayes_category": nb_model.predict([complaint])[0],
        "similar_cases": find_similar_complaints(
            complaint, top_k=3
        ).to_dict(orient="records")
    }

test_complaint = "My table arrived with a broken leg."

print("Input:", test_complaint)
print(analyze_goodspace_ml(test_complaint))

# ===== Notebook cell 68 =====
test_complaints = [
    "I received the wrong product instead of the one I ordered",
    "My package has not arrived and delivery is overdue",
    "I was charged twice for the same order",
    "One item is missing from my package",
    "I want a refund for the item I returned",
    "The product arrived with a cracked screen"
]

for complaint in test_complaints:
    result = analyze_goodspace_ml(complaint)

    print("\nComplaint:", complaint)
    print("KNN:", result["knn_category"])
    print("Naive Bayes:", result["naive_bayes_category"])
    print("Similar cases:")

    for case in result["similar_cases"][:2]:
        print(
            f'  - {case["similar_complaint"]} '
            f'| Category: {case["category"]} '
            f'| Similarity: {case["similarity"]}'
        )

# ===== Notebook cell 69 =====
import os
import json
import joblib
import zipfile
from google.colab import files

# Create a folder for the trained MLIS models
os.makedirs("goodspace_mlis", exist_ok=True)

# Save both complete pipelines, including TF-IDF vectorizers
joblib.dump(knn_pipeline, "goodspace_mlis/knn_model.joblib")
joblib.dump(nb_pipeline, "goodspace_mlis/naive_bayes_model.joblib")

# Save historical cases for Case-Based Reasoning
expanded_df.to_csv(
    "goodspace_mlis/historical_complaints.csv",
    index=False
)

# Save model information
metadata = {
    "project": "Goodspace",
    "models": {
        "knn": "knn_model.joblib",
        "naive_bayes": "naive_bayes_model.joblib"
    },
    "purpose": "Customer complaint category classification",
    "categories": sorted(
        expanded_df["complaint_type"].astype(str).unique().tolist()
    ),
    "historical_cases_file": "historical_complaints.csv",
    "note": (
        "Predictions and retrieval results must be evaluated on "
        "unseen complaints before production use."
    )
}

with open("goodspace_mlis/metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

# Package everything into one ZIP
with zipfile.ZipFile(
    "goodspace_mlis_models.zip", "w", zipfile.ZIP_DEFLATED
) as z:
    for root, dirs, filenames in os.walk("goodspace_mlis"):
        for filename in filenames:
            path = os.path.join(root, filename)
            z.write(path, arcname=path)

print("Saved files:")
print(os.listdir("goodspace_mlis"))

files.download("goodspace_mlis_models.zip")

# ===== Notebook cell 70 =====
# Find model and pipeline variables currently stored in memory
for name, obj in globals().copy().items():
    if any(word in name.lower() for word in ["knn", "naive", "nb_pipeline", "model"]):
        if hasattr(obj, "predict"):
            print(name, "->", type(obj).__name__)

# ===== Notebook cell 71 =====
import os
import json
import joblib
import zipfile
from google.colab import files

# 1. Create output folder
os.makedirs("goodspace_mlis", exist_ok=True)

# 2. Save the trained models using your actual variable names
joblib.dump(knn_model, "goodspace_mlis/knn_model.joblib")
joblib.dump(nb_model, "goodspace_mlis/naive_bayes_model.joblib")

# 3. Save historical complaints for similar-case retrieval
expanded_df.to_csv(
    "goodspace_mlis/historical_complaints.csv",
    index=False
)

# 4. Save metadata
metadata = {
    "project": "Goodspace",
    "models": ["knn_model.joblib", "naive_bayes_model.joblib"],
    "categories": sorted(
        expanded_df["complaint_type"].astype(str).unique().tolist()
    ),
    "dataset_columns": expanded_df.columns.tolist()
}

with open("goodspace_mlis/metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

# 5. Package all files
zip_path = "goodspace_mlis_models.zip"

with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for filename in os.listdir("goodspace_mlis"):
        z.write(
            os.path.join("goodspace_mlis", filename),
            arcname=filename
        )

print("Files saved successfully:")
for filename in os.listdir("goodspace_mlis"):
    print("-", filename)

# 6. Download the ZIP
files.download(zip_path)

# ===== Notebook cell 72 =====

# ============================================================
# GOODSPACE: COMPLETE NLP + MLIS PIPELINE EXPORT
# Run directly in Google Colab after all training cells.
# ============================================================

import os
import json
import shutil
import inspect
import textwrap
import zipfile
from pathlib import Path
from datetime import datetime, timezone

import joblib
import pandas as pd

# Google Colab's working directory is normally /content.
# Using the current directory also works in other notebook setups.
BASE = Path.cwd() / "goodspace_complete_pipeline"
ZIP_FILE = Path.cwd() / "goodspace_complete_pipeline.zip"

if BASE.exists():
    shutil.rmtree(BASE)

for folder in ["models", "data", "source", "deployment"]:
    (BASE / folder).mkdir(parents=True, exist_ok=True)

manifest = {
    "project": "Goodspace AI Complaint Management",
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "models": {},
    "datasets": {},
    "functions": {},
    "sentiment": {
        "model_id": "cardiffnlp/twitter-roberta-base-sentiment-latest",
        "weights_embedded": False,
        "note": "Download pretrained weights when loading, or save them separately."
    }
}

# ------------------------------------------------------------
# 1. SAVE TRAINED MODEL PIPELINES
# Pipelines include fitted vectorizers when saved as sklearn Pipelines.
# ------------------------------------------------------------

model_names = {
    "nlp_complaint_classifier": "loaded_model_v2",
    "mlis_knn_classifier": "knn_model",
    "mlis_naive_bayes_classifier": "nb_model",
}

# Save these optional earlier models if they exist.
optional_models = {
    "earlier_model": "model",
    "goodspace_model": "goodspace_model",
    "original_model": "original_model",
    "saved_model": "saved_model",
    "loaded_model": "loaded_model",
}

model_names.update(optional_models)

for artifact_name, variable_name in model_names.items():
    obj = globals().get(variable_name)

    if obj is None or not hasattr(obj, "predict"):
        print(f"Not found; skipping model: {variable_name}")
        continue

    output = BASE / "models" / f"{artifact_name}.joblib"

    try:
        joblib.dump(obj, output)

        manifest["models"][artifact_name] = {
            "file": f"models/{output.name}",
            "original_variable": variable_name,
            "python_type": (
                f"{type(obj).__module__}.{type(obj).__name__}"
            )
        }
        print(f"Saved {variable_name} -> {output.name}")

    except Exception as exc:
        manifest["models"][artifact_name] = {
            "error": repr(exc)
        }
        print(f"Could not save {variable_name}: {exc}")

# ------------------------------------------------------------
# 2. SAVE DATASETS
# ------------------------------------------------------------

dataset_names = [
    "expanded_df",
    "df",
    "complaints_df",
    "historical_cases",
    "train_df",
    "test_df",
]

saved_dataset_ids = set()

for variable_name in dataset_names:
    obj = globals().get(variable_name)

    if obj is None or not isinstance(obj, pd.DataFrame):
        continue

    # Avoid saving the exact same DataFrame twice.
    if id(obj) in saved_dataset_ids:
        continue
    saved_dataset_ids.add(id(obj))

    # Prefer a descriptive filename for the primary dataset.
    filename = (
        "expanded_complaints.csv"
        if variable_name == "expanded_df"
        else f"{variable_name}.csv"
    )

    output = BASE / "data" / filename
    obj.to_csv(output, index=False)

    manifest["datasets"][variable_name] = {
        "file": f"data/{filename}",
        "rows": int(len(obj)),
        "columns": [str(col) for col in obj.columns]
    }

    print(f"Saved dataset {variable_name}: {len(obj)} rows")

if not manifest["datasets"]:
    print("WARNING: No recognized DataFrame was found.")

# ------------------------------------------------------------
# 3. CAPTURE SOURCE CODE OF NLP / MLIS FUNCTIONS
# ------------------------------------------------------------

function_names = [
    "preprocess_complaint",
    "analyze_goodspace_ml",
    "analyze_complaint",
    "analyze_complaint_pipeline",
    "predict_complaint",
    "classify_complaint",
    "get_sentiment",
    "analyze_sentiment",
    "retrieve_similar_cases",
    "find_similar_cases",
]

source_parts = [
    '"""Source snapshot of functions captured from the Colab session."""\n'
]

for function_name in function_names:
    func = globals().get(function_name)

    if not callable(func) or not inspect.isfunction(func):
        continue

    try:
        source = inspect.getsource(func)
        source_parts.append(
            f"\n\n# ===== {function_name} =====\n"
            + textwrap.dedent(source)
        )
        manifest["functions"][function_name] = {
            "source_captured": True
        }
        print(f"Captured function source: {function_name}")

    except (OSError, TypeError) as exc:
        manifest["functions"][function_name] = {
            "source_captured": False,
            "reason": str(exc)
        }
        print(
            f"Could not extract {function_name} automatically. "
            "Check the notebook cell history."
        )

(BASE / "source" / "captured_functions.py").write_text(
    "".join(source_parts),
    encoding="utf-8"
)

# Also save notebook input history when IPython provides it.
try:
    ip = get_ipython()
    history = ip.history_manager.input_hist_raw

    history_text = "\n\n".join(
        f"# ===== Notebook cell {i} =====\n{cell}"
        for i, cell in enumerate(history)
        if isinstance(cell, str) and cell.strip()
    )

    (BASE / "source" / "colab_cell_history.py").write_text(
        history_text,
        encoding="utf-8"
    )

    manifest["notebook_history"] = {
        "file": "source/colab_cell_history.py",
        "cell_count": len(history)
    }

    print(f"Captured notebook history: {len(history)} cells")

except Exception as exc:
    manifest["notebook_history"] = {
        "saved": False,
        "reason": str(exc)
    }

# ------------------------------------------------------------
# 4. ADD SENTIMENT MODEL LOADER
# Model weights are downloaded from Hugging Face at runtime.
# ------------------------------------------------------------

sentiment_loader = r'''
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
'''

(BASE / "source" / "sentiment_loader.py").write_text(
    sentiment_loader,
    encoding="utf-8"
)

# ------------------------------------------------------------
# 5. ADD MODEL LOADER FOR EXPORTED SKLEARN MODELS
# ------------------------------------------------------------

model_loader = r'''
"""Load trusted Goodspace model artifacts."""
from pathlib import Path
import joblib

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"

def load_model(filename):
    path = MODEL_DIR / filename
    if not path.exists():
        return None
    return joblib.load(path)

nlp_complaint_classifier = load_model(
    "nlp_complaint_classifier.joblib"
)
knn_model = load_model("mlis_knn_classifier.joblib")
nb_model = load_model("mlis_naive_bayes_classifier.joblib")

def predict_mlis(raw_complaint: str) -> dict:
    if not isinstance(raw_complaint, str) or not raw_complaint.strip():
        raise ValueError("Please provide a non-empty complaint.")

    return {
        "knn_category": (
            str(knn_model.predict([raw_complaint])[0])
            if knn_model is not None else None
        ),
        "naive_bayes_category": (
            str(nb_model.predict([raw_complaint])[0])
            if nb_model is not None else None
        )
    }
'''

(BASE / "model_loader.py").write_text(
    model_loader,
    encoding="utf-8"
)

# ------------------------------------------------------------
# 6. ADD FASTAPI EXAMPLE
# Merge this into the existing backend; do not replace it.
# ------------------------------------------------------------

fastapi_example = r'''
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from model_loader import predict_mlis

app = FastAPI(title="Goodspace MLIS API")

class ComplaintInput(BaseModel):
    complaint: str = Field(min_length=1, max_length=10000)

@app.post("/mlis/analyze")
def analyze_complaint(data: ComplaintInput):
    try:
        return {
            "complaint": data.complaint,
            **predict_mlis(data.complaint)
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
'''

(BASE / "deployment" / "fastapi_mlis_example.py").write_text(
    fastapi_example,
    encoding="utf-8"
)

# ------------------------------------------------------------
# 7. DEPENDENCIES
# ------------------------------------------------------------

requirements = """pandas
numpy
scikit-learn
joblib
fastapi
uvicorn[standard]
transformers
torch
"""

(BASE / "requirements.txt").write_text(
    requirements,
    encoding="utf-8"
)

# ------------------------------------------------------------
# 8. README AND METADATA
# ------------------------------------------------------------

readme = """
# Goodspace NLP + MLIS Pipeline

## Included
- Trained complaint-category classifier, if present in the notebook.
- Trained KNN and Naive Bayes pipelines, if present.
- Available complaint datasets.
- Captured preprocessing and analysis function source.
- Notebook input history, where available.
- Sentiment model loader.
- Model loader and example FastAPI endpoint.
- Metadata describing exported artifacts.

## Important
- Inspect metadata.json to confirm what was actually saved.
- Source extraction can fail for functions defined interactively.
  In that case, use source/colab_cell_history.py to recover the code.
- This export does not automatically include Hugging Face sentiment weights.
- KNN and Naive Bayes must receive text in the same format used during training.
- Integrate the example endpoint into the existing Goodspace backend.
- Do not load joblib files from untrusted sources.
- Verify model quality on held-out data before production use.

## Example
from model_loader import predict_mlis
print(predict_mlis("My order arrived damaged"))
"""

(BASE / "README.md").write_text(readme, encoding="utf-8")

(BASE / "metadata.json").write_text(
    json.dumps(manifest, indent=2, default=str),
    encoding="utf-8"
)

# ------------------------------------------------------------
# 9. CREATE ONE ZIP
# ------------------------------------------------------------

if ZIP_FILE.exists():
    ZIP_FILE.unlink()

with zipfile.ZipFile(
    ZIP_FILE, "w", compression=zipfile.ZIP_DEFLATED
) as archive:
    for path in BASE.rglob("*"):
        if path.is_file():
            archive.write(
                path,
                arcname=f"{BASE.name}/{path.relative_to(BASE)}"
            )

print("\n" + "=" * 55)
print("EXPORT FINISHED")
print("Folder:", BASE)
print("ZIP:", ZIP_FILE)
print("\nSaved model artifacts:")
for name, info in manifest["models"].items():
    print(f"- {name}: {info.get('file', info.get('error'))}")

print("\nOpen metadata.json to verify every included component.")

# Download in Google Colab
try:
    from google.colab import files
    files.download(str(ZIP_FILE))
except ImportError:
    print("Not running in Google Colab. ZIP saved at:", ZIP_FILE)