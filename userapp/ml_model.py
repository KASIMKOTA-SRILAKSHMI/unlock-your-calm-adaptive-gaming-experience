import re
import joblib, os
from collections import Counter

BASE_DIR = os.path.dirname(__file__)
VECTORIZER_PATH = os.path.join(BASE_DIR, r"C:\Users\VIKRAM\Desktop\text_emotion_detection\emotion_app\Emotion_Detection\vectorizer.pkl")   # or your absolute path
MODEL_PATH = os.path.join(BASE_DIR, r"C:\Users\VIKRAM\Desktop\text_emotion_detection\emotion_app\Emotion_Detection\rf_yt.pkl")

vectorizer = joblib.load(VECTORIZER_PATH)
model = joblib.load(MODEL_PATH)

# 1.1 Simple cleaning (must match training preprocessing as close as possible)
def clean_text(text):
    text = text.lower()
    text = re.sub(r'http\S+', '', text)       # remove urls
    text = re.sub(r'@\w+', '', text)          # remove mentions
    text = re.sub(r'[^a-z0-9\s]', ' ', text)  # remove punctuation (adjust if emojis matter)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# 1.2 helper: show which words from input are known to vectorizer
def input_words_present(text_clean):
    vocab = {}
    try:
        # for sklearn >= 1.0
        vocab = vectorizer.vocabulary_
    except Exception:
        # older vectorizers also have .vocabulary_
        vocab = getattr(vectorizer, 'vocabulary_', {})
    words = text_clean.split()
    present = [w for w in words if w in vocab]
    return Counter(present).most_common()

# 1.3 main predict function — returns dict with label, confidence and diagnostics
LABEL_MAP = {
    0: "sadness",
    1: "joy",
    2: "love",
    3: "anger",
    4: "fear",
    5: "surprise"
}

def predict_emotion(text):
    text_clean = clean_text(text)
    X = vectorizer.transform([text_clean])
    non_zero = X.nnz  # number of non-zero features (useful debug)
    
    # get numeric prediction
    pred_num = int(model.predict(X)[0])
    
    # confidence (if model supports predict_proba)
    conf = None
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)[0]
        conf = float(proba[pred_num])
    
    top_words = input_words_present(text_clean)  # words from input that exist in vectorizer vocab
    
    return {
        "label_num": pred_num,
        "label": LABEL_MAP.get(pred_num, str(pred_num)),
        "confidence": conf,
        "non_zero_features": non_zero,
        "top_input_words": top_words,
        "clean_text": text_clean
    }
