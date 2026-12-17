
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
