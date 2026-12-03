from django.shortcuts import render, redirect
from django.contrib import messages
from mainapp.models import UserModel, Feedback
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from django.utils import timezone
import os
import pickle
from django.core.paginator import Paginator

# ------------------- Dashboard -------------------
def user_dashboard(request):
    feedback_count = Feedback.objects.count()
    return render(request, "user-dashboard.html", {"feedback_count": feedback_count})

# ------------------- Profile -------------------



def profile(request):
    user_id = request.session.get('user_id')  # Get logged-in user ID
    if not user_id:
        messages.error(request, "Please login first.")
        return redirect('login')

    user = UserModel.objects.get(user_id=user_id)

    if request.method == "POST":
        user.user_name = request.POST.get('username')
        user.user_email = request.POST.get('email')
        user.user_age = request.POST.get('age')
        user.user_address = request.POST.get('address')
        user.user_contact = request.POST.get('mobile_number')
        user.user_password = request.POST.get('password')
    
        # ✅ Handle uploaded image
        if 'profilepic' in request.FILES:
            user.user_image = request.FILES['profilepic']
            print("Uploaded image name:", request.FILES['profilepic'].name)
            print("Image file path (after saving):", user.user_image.url if user.user_image else "No image URL")

        user.save()
        messages.success(request, "Profile updated successfully.")
        return redirect('profile')

    context = {'i': user}
    return render(request, "profile.html", context)



   

# ------------------- Feedback -------------------
def userfeedback(request):
    user_id = request.session.get("user_id")
    user = UserModel.objects.get(user_id=user_id)

    if request.method == "POST":
        rating = request.POST.get("rating")
        review = request.POST.get("review")
        if not rating or not review:
            messages.warning(request, "Enter all fields!")
            return render(request, "userfeedback.html")

        sid = SentimentIntensityAnalyzer()
        score = sid.polarity_scores(review)
        compound = score["compound"]
        if compound >= 0.5:
            sentiment = "very positive"
        elif 0 < compound < 0.5:
            sentiment = "positive"
        elif -0.5 <= compound <= 0:
            sentiment = "very negative"
        else:
            sentiment = "negative"

        Feedback.objects.create(
            Rating=rating, Review=review, Sentiment=sentiment, Reviewer=user
        )
        messages.success(request, "Feedback recorded successfully")
        return redirect("userfeedback")

    return render(request, "userfeedback.html")

# ------------------- Logout -------------------
def user_logout(request):
    user_id = request.session.get("user_id")
    if user_id:
        try:
            user = UserModel.objects.get(user_id=user_id)
            user.Last_Login_Time = timezone.now().time()
            user.Last_Login_Date = timezone.now().date()
            user.save()
        except UserModel.DoesNotExist:
            pass
    request.session.flush()
    messages.info(request, "You are logged out.")
    return redirect("login")

import re
import pickle
from django.shortcuts import render

# Load vectorizer and model once globally
vectorizer = pickle.load(open('vectorizer.pkl','rb'))
mnb = pickle.load(open('rf_yt.pkl','rb'))
labels_dict = {0:'sadness', 1:'joy', 2:'love', 3:'anger', 4:'fear', 5:'surprise'}

def clean_text_func(text):
    """Basic cleaning to match vectorizer preprocessing."""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    return text.strip()

def predict_view(request):
    result = None
    text = ""
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text:
            clean_text = clean_text_func(text)

            # Transform text
            example_counts = vectorizer.transform([clean_text])

            # Prediction
            prediction = mnb.predict(example_counts)[0]
            probs = mnb.predict_proba(example_counts)[0]
            confidence = probs[prediction]

            # Map label
            label = labels_dict.get(prediction, "Unknown")

            # Extract top non-zero features
            feature_names = vectorizer.get_feature_names_out()
            word_counts = example_counts.toarray()[0]
            non_zero_features = [(feature_names[i], word_counts[i]) 
                                 for i in word_counts.nonzero()[0]]
            top_input_words = sorted(non_zero_features, key=lambda x: -x[1])[:5]

            # Build result dict
            result = {
                "label": label,
                "confidence": float(confidence),
                "non_zero_features": len(non_zero_features),
                "top_input_words": top_input_words,
                "clean_text": clean_text,
            }

    return render(request, "predict.html", {"result": result, "text": text})

# views.py
import json
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.preprocessing.text import tokenizer_from_json
from nltk.stem import PorterStemmer
from django.shortcuts import render, redirect
from .models import EmotionHistory  # Make sure model is imported

# Load tokenizer
tokenizer_path = r"D:\emotion_app\tokenizer.json"
with open(tokenizer_path, "r") as f:
    tokenizer_json = f.read()
tokenizer = tokenizer_from_json(tokenizer_json)

# Load Model
model = load_model(r"D:\emotion_app\Emotion_Detection\your_model.h5", compile=False)

# Label Mapping
labels_dict = {0: 'sadness', 1: 'joy', 2: 'love', 3: 'anger', 4: 'fear', 5: 'surprise'}
MAX_LEN = 100

def preprocess_text(text):
    stemmer = PorterStemmer()
    words = [stemmer.stem(word.lower()) for word in text.split()]
    seq = tokenizer.texts_to_sequences([" ".join(words)])
    padded = pad_sequences(seq, maxlen=MAX_LEN, padding='post')
    return padded

# Suggestions based on emotion
# Game Suggestions (6 games each)
suggestions_map = {
    "sadness": [
        {"title": "Relaxing Puzzle", "image": "/static/main/images/s-1.png", "url": "https://www.jigsawexplorer.com", "type": "new"},
        {"title": "Deep Breathing", "image": "/static/main/images/s-2.jpeg", "url": "https://tools.wearewithyou.org.uk/deepbreathing", "type": "new"},
        {"title": "Zen Garden", "image": "/static/main/images/s-3.jpg", "url": "https://www.musicca.com/piano", "type": "new"},
        {"title": "Calm Memory Game", "image": "/static/main/images/s-4.jpeg", "url": "https://matchthememory.com", "type": "new"},
        {"title": "Color Therapy", "image": "/static/main/images/s-5.jpg", "url": "https://paint.toys/color/", "type": "new"},
        {"title": "Soothing Piano", "image": "/static/main/images/s-6.jpg", "url": "https://www.virtualpiano.net", "type": "new"},
    ],

    "joy": [
        {"title": "Cookie Clicker", "image": "/static/main/images/cookie.jpg", "url": "https://orteil.dashnet.org/cookieclicker", "type": "new"},
        {"title": "Jumping Ninja", "image": "/static/main/images/j-2.jpg", "url": "https://html5games.com/Game/Jumping-Ninja/ff1e3d3f-6ba0-4a14-82da-e997645dd404", "type": "new"},
        {"title": "Happy Balloon Pop", "image": "/static/main/images/j-3.jpeg", "url": "https://poki.com/en/g/balloon-pop", "type": "new"},
        {"title": "Fun Maze Game", "image": "/static/main/images/j-4.jpg", "url": "https://mazegame.io", "type": "new"},
        {"title": "Fruit Slice", "image": "/static/main/images/j-5.jpg", "url": "https://poki.com/en/g/fruit-slice", "type": "new"},
        {"title": "Lofi Chill Room", "image": "/static/main/images/j-6.jpg", "url": "https://lofi.co", "type": "new"},
    ],

    "love": [
        {"title": "Calm Piano", "image": "/static/main/images/s-6.jpg", "url": "https://www.musicca.com/piano", "type": "new"},
        {"title": "Cute Cat Game", "image": "/static/main/images/l-1.jpg", "url": "https://poki.com/en/g/cat-clicker", "type": "new"},
        {"title": "Gratitude Notes", "image": "/static/main/images/l-2.jpeg", "url": "https://notepad.js.org", "type": "new"},
        {"title": "Heart Puzzle", "image": "/static/main/images/love.jpg", "url": "https://www.jigsawplanet.com", "type": "new"},
        {"title": "Love Quiz", "image": "/static/main/images/l-4.png", "url": "https://www.proprofs.com/quiz-school/topic/love", "type": "new"},
        {"title": "Romantic Lofi", "image": "/static/main/images/l-5.jpeg", "url": "https://lofi.co", "type": "new"},
    ],

    "anger": [
        {"title": "Play 2048", "image": "/static/main/images/2048.png", "url": "https://play2048.co", "type": "new"},
        {"title": "Stress Ball", "image": "/static/main/images/stress.jpg", "url": "https://pixelsandbox.com", "type": "new"},
        {"title": "Hit the Dummy", "image": "/static/main/images/Hit.jpg", "url": "https://poki.com/en/g/whack", "type": "new"},
        {"title": "Speed Runner", "image": "/static/main/images/speed.jpeg", "url": "https://poki.com/en/g/run", "type": "new"},
        {"title": "Bubble Shooter", "image": "/static/main/images/bubble.png", "url": "https://poki.com/en/g/bubble-shooter", "type": "new"},
        {"title": "Drop Blocks", "image": "/static/main/images/drop.jpg", "url": "https://tetris.com/play-tetris", "type": "new"},
    ],

    "fear": [
        {"title": "Deep Breathing", "image": "/static/main/images/s-2.jpeg", "url": "https://tools.wearewithyou.org.uk/deepbreathing", "type": "new"},
        {"title": "Relax Forest", "image": "/static/main/images/f-2.png", "url": "https://soothingrelaxation.com", "type": "new"},
        {"title": "Calming Bubbles", "image": "/static/main/images/f-3.jpg", "url": "https://poki.com/en/g/bubble", "type": "new"},
        {"title": "Focus Puzzle", "image": "/static/main/images/f-4.png", "url": "https://www.jigsawplanet.com", "type": "new"},
        {"title": "Breathing Ball", "image": "/static/main/images/f-5.jpeg", "url": "https://xhalr.com", "type": "new"},
        {"title": "Lofi Calm", "image": "/static/main/images/lofi.jpg", "url": "https://lofi.co", "type": "new"},
    ],

    "surprise": [
        {"title": "2048 Game", "image": "/static/main/images/2048.png", "url": "https://play2048.co", "type": "new"},
        {"title": "Reaction Speed", "image": "/static/main/images/su-2.jpg", "url": "https://humanbenchmark.com/tests/reactiontime", "type": "new"},
        {"title": "Quick Puzzle", "image": "/static/main/images/su-3.jpeg", "url": "https://www.jigsawplanet.com", "type": "new"},
        {"title": "Color Match", "image": "/static/main/images/su-4.jpeg", "url": "https://paint.toys/color/", "type": "new"},
        {"title": "Speed Click", "image": "/static/main/images/su-5.png", "url": "https://clickspeedtest.com", "type": "new"},
        {"title": "Memory Rush", "image": "/static/main/images/su-6.png", "url": "https://matchthememory.com", "type": "new"},
    ],
}

def emotion_predict_view(request):
    if request.method == "POST":
        user_text = request.POST.get("user_text", "").strip()
        if user_text:
            seq = preprocess_text(user_text)
            preds = model.predict(seq)[0]

            main_index = preds.argmax()
            top_emotion = labels_dict[main_index]

            top_indices = preds.argsort()[::-1][:5]
            result = [(labels_dict[i], float(preds[i])) for i in top_indices]

            suggestions = suggestions_map.get(top_emotion, [])

            # Save to history
            user_id = request.session.get("user_id")
            if user_id:
                try:
                    user = UserModel.objects.get(user_id=user_id)
                    EmotionHistory.objects.create(
                        user=user,
                        input_text=user_text,
                        predicted_emotion=top_emotion
                    )
                except UserModel.DoesNotExist:
                    pass

            # Render **result page**
            return render(request, "emotion_result.html", {
                "result": result,
                "suggestions": suggestions,
                "top_emotion": top_emotion,
                "user_text": user_text,
                "model_name": "BiLSTM Model",
                "accuracy": 93.40,
                "precision": 89.46,
                "recall": 89.46,
                "f1_score": 89.46,
                        })

    # Render **form page**
    return render(request, "emotion_form.html")



from userapp.models import  EmotionHistory
from mainapp.models import UserModel

def emotion_history_view(request):
    # 1️⃣ Check session login
    user_id = request.session.get("user_id")
    if not user_id:
        messages.error(request, "Please login first.")
        return redirect("login")

    # 2️⃣ Get logged-in user safely
    try:
        user = UserModel.objects.get(user_id=user_id)
    except UserModel.DoesNotExist:
        messages.error(request, "User not found. Please login again.")
        return redirect("login")

    # 3️⃣ Fetch emotion records of this user
    history_list = EmotionHistory.objects.filter(user=user).order_by("-created_at")

    # 4️⃣ Pagination
    paginator = Paginator(history_list, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, "emotion_history.html", {
        "page_obj": page_obj
    })

# import re
# import pickle
# import pandas as pd
# import speech_recognition as sr
# from django.shortcuts import render
# from nltk.stem import WordNetLemmatizer
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity

# import os
# BASE_DIR = r"D:\emotion_app\Mini_game_project"

# vectorizer = pickle.load(open(os.path.join(BASE_DIR, "vectorizer.pkl"), 'rb'))
# mnb = pickle.load(open(os.path.join(BASE_DIR, "dt_yt.pkl"), 'rb'))
# df = pd.read_csv(os.path.join(BASE_DIR, "cleaned_data.csv"))


# lemmatizer = WordNetLemmatizer()

# def preprocess(text):
#     text = text.lower()
#     text = re.sub(r'[^a-z\s]', '', text)
#     text = " ".join([lemmatizer.lemmatize(word) for word in text.split()])
#     return text


# def speech_text_view(request):
#     result = None

#     # When text is submitted
#     if request.method == "POST":
#         user_text = request.POST.get("user_text", "")

#         if user_text:
#             clean = preprocess(user_text)

#             example_counts = vectorizer.transform([clean])
#             predicted_emotion = mnb.predict(example_counts)[0]

#             df['processed'] = df['Journal_Entry'].apply(preprocess)

#             tfidf = TfidfVectorizer().fit(df['processed'])
#             tfidf_matrix = tfidf.transform(df['processed'])
#             input_vec = tfidf.transform([clean])

#             cos_sim = cosine_similarity(input_vec, tfidf_matrix).flatten()
#             closest_idx = cos_sim.argmax()

#             result = {
#                 "text": user_text,
#                 "emotion": predicted_emotion,
#                 "rumination_score": df.iloc[closest_idx]['Rumination_Score'],
#                 "theme": df.iloc[closest_idx]['Theme'],
#                 "pattern": df.iloc[closest_idx]['Rumination_Pattern']
#             }

#     return render(request, "speech_text.html", {"result": result})


# views.py
# import pandas as pd
# import joblib
# import matplotlib.pyplot as plt
# import io
# import base64
# from django.shortcuts import render

# # ✅ Load models and encoders
# MODEL_PATH = r"D:\emotion_app\Coal_Analysis_and_Prediction_in_India-main\saved_models\CatBoost.pkl"
# ENCODERS_PATH = r"D:\emotion_app\Coal_Analysis_and_Prediction_in_India-main\saved_models\label_encoders.pkl"
# Y_ENCODER_PATH = r"D:\emotion_app\Coal_Analysis_and_Prediction_in_India-main\saved_models\label_encoder_y.pkl"

# model = joblib.load(MODEL_PATH)
# label_encoders = joblib.load(ENCODERS_PATH)
# label_encoder_y = joblib.load(Y_ENCODER_PATH)

# # 🧾 Full forms for predictions
# FULL_FORMS = {
#     "OC": "Open Cast",
#     "UG": "Underground",
#     "Mixed": "Mixed Type"
# }

# # 🔹 Model expects exact column names
# EXPECTED_COLUMNS = [
#     "State/UT Name",
#     "Mine Name",
#     "Coal/ Lignite Production",  # note the space after '/'
#     "Coal Mine Owner Name",
#     "Coal/Lignite",
#     "Govt Owned/Private",
#     "Latitude",
#     "Longitude"
# ]

# def plot_accuracy_graph(model):
#     plt.figure(figsize=(6,4))
#     if hasattr(model, "get_feature_importance"):
#         importance = model.get_feature_importance()
#         features = [f"F{i}" for i in range(len(importance))]
#         plt.barh(features, importance, color="skyblue")
#         plt.xlabel("Importance")
#         plt.ylabel("Features")
#         plt.title("Feature Importance")
#         plt.tight_layout()
#         buf = io.BytesIO()
#         plt.savefig(buf, format="png")
#         plt.close()
#         buf.seek(0)
#         return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
#     return None

# def predict_catboost(request):
#     result = None
#     error = None

#     if request.method == "POST":
#         try:
#             # 1️⃣ Excel upload
#             if "excel_file" in request.FILES and request.FILES["excel_file"]:
#                 df = pd.read_excel(request.FILES["excel_file"])
#                 df.columns = df.columns.str.strip()
#                 original_values = df.iloc[0].to_dict()
#             else:
#                 # 2️⃣ Manual input
#                 data = {
#                     "State/UT Name": request.POST.get("state_ut", "").strip(),
#                     "Mine Name": request.POST.get("mine_name", "").strip(),
#                     "Coal/ Lignite Production": request.POST.get("production", 0),  # ✅ exact column name
#                     "Coal Mine Owner Name": request.POST.get("owner_name", "").strip(),
#                     "Coal/Lignite": request.POST.get("coal_type", "").strip(),
#                     "Govt Owned/Private": request.POST.get("ownership", "").strip(),
#                     "Latitude": request.POST.get("latitude", 0),
#                     "Longitude": request.POST.get("longitude", 0),
#                 }
#                 original_values = data.copy()
#                 df = pd.DataFrame([data])

#             # 🔹 Ensure all expected columns exist and in correct order
#             df = df.reindex(columns=EXPECTED_COLUMNS, fill_value=-1)

#             # 🔹 Encode categorical columns
#             for col in df.select_dtypes(include="object").columns:
#                 df[col] = df[col].astype(str).str.strip()
#                 if col in label_encoders:
#                     le = label_encoders[col]
#                     le_classes_lower = [c.lower() for c in le.classes_]

#                     def safe_transform(val):
#                         val_lower = val.lower()
#                         if val_lower in le_classes_lower:
#                             index = le_classes_lower.index(val_lower)
#                             return le.transform([le.classes_[index]])[0]
#                         else:
#                             return -1  # unknown category
#                     df[col] = df[col].apply(safe_transform)
#                 else:
#                     df[col] = -1

#             # 🔹 Convert numeric columns
#             numeric_cols = ["Coal/ Lignite Production", "Latitude", "Longitude"]
#             for col in numeric_cols:
#                 df[col] = pd.to_numeric(df[col], errors="coerce").fillna(-1)

#             # 🔹 Make prediction
#             preds = model.predict(df)
#             preds = preds.ravel()  # ensure 1D
#             preds_labels = label_encoder_y.inverse_transform(preds)
#             predicted_type = preds_labels[0]
#             predicted_full_form = FULL_FORMS.get(predicted_type, predicted_type)

#             # 🔹 Feature importance
#             accuracy_graph = plot_accuracy_graph(model)

#             # 🔹 Example accuracy (replace with real if available)
#             accuracy_value = 89

#             result = {
#                 **original_values,
#                 "predicted_type": predicted_type,
#                 "predicted_full_form": predicted_full_form,
#                 "model_used": "CatBoost",
#                 "accuracy": accuracy_value,
#                 "accuracy_graph": accuracy_graph
#             }

#         except Exception as e:
#             error = str(e)

#     return render(request, "coal-upload.html", {"result": result, "error": error})
