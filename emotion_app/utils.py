import os
import pickle
from django.conf import settings

model_path = os.path.join(settings.BASE_DIR, "Emotion_Detection_Files", "emotion_model.pkl")

with open(model_path, "rb") as f:
    emotion_model = pickle.load(f)
