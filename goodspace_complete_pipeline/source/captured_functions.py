"""Source snapshot of functions captured from the Colab session."""


# ===== preprocess_complaint =====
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


# ===== analyze_goodspace_ml =====
def analyze_goodspace_ml(complaint):
    return {
        "knn_category": knn_model.predict([complaint])[0],
        "naive_bayes_category": nb_model.predict([complaint])[0],
        "similar_cases": find_similar_complaints(
            complaint, top_k=3
        ).to_dict(orient="records")
    }


# ===== analyze_complaint =====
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


# ===== analyze_sentiment =====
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


# ===== retrieve_similar_cases =====
def retrieve_similar_cases(complaint, top_k=3):
    cases = find_similar_complaints(complaint, top_k=top_k).copy()

    cases["case_based_reasoning_note"] = (
        "Review the original case and its recorded resolution "
        "before recommending an action."
    )

    return cases
