
from flask import Flask, request, jsonify
from flask_cors import CORS

import json
import os
import torch
import base64
import cv2
import numpy as np

from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification
)

import google.generativeai as genai
from deepface import DeepFace

# =========================
# FLASK APP
# =========================

app = Flask(__name__)
CORS(app)

# =========================
# GEMINI API
# =========================

genai.configure(
    api_key="AIzaSyAttIcR9mCEaEDGnrWJ_jKnKDdAogRiHdA"
)

gemini_model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

# =========================
# LOAD MODEL
# =========================

MODEL_PATH = "./emotion_model"

model = DistilBertForSequenceClassification.from_pretrained(
    MODEL_PATH
)

tokenizer = DistilBertTokenizerFast.from_pretrained(
    MODEL_PATH
)

device = torch.device(
    "cuda" if torch.cuda.is_available()
    else "cpu"
)

model.to(device)
model.eval()

# =========================
# LABELS
# =========================

labels = [

    "admiration",
    "amusement",
    "anger",
    "annoyance",
    "approval",
    "caring",
    "confusion",
    "curiosity",
    "desire",
    "disappointment",
    "disapproval",
    "disgust",
    "embarrassment",
    "excitement",
    "fear",
    "gratitude",
    "grief",
    "joy",
    "love",
    "nervousness",
    "optimism",
    "pride",
    "realization",
    "relief",
    "remorse",
    "sadness",
    "surprise",
    "neutral"
]

# =========================
# SUGGESTIONS
# =========================

emotion_suggestions = {

    "joy": [
        "😄 Share your happiness",
        "🌸 Enjoy the moment",
        "✨ Spread positivity"
    ],

    "sadness": [
        "💜 Talk to someone",
        "🎵 Listen calming music",
        "🌿 Take deep breaths"
    ],

    "anger": [
        "❤️ Relax your mind",
        "🚶 Go for a walk",
        "🧘 Try meditation"
    ],

    "fear": [
        "🤍 Stay calm",
        "🌸 Focus on breathing",
        "💪 Trust yourself"
    ],

    "love": [
        "💖 Appreciate loved ones",
        "😊 Express gratitude",
        "✨ Enjoy positive moments"
    ],

    "neutral": [
        "🌿 Take care of yourself",
        "✨ Stay positive",
        "🙂 Keep moving forward"
    ]
}

# =========================
# MEMORY FILE
# =========================

MEMORY_FILE = "memory.json"

if not os.path.exists(MEMORY_FILE):

    with open(MEMORY_FILE, "w") as f:

        json.dump([], f)

# =========================
# SAVE MEMORY
# =========================

def save_memory(user_text, emotion):

    try:

        with open(MEMORY_FILE, "r") as f:

            memories = json.load(f)

        memories.append({

            "message": user_text,
            "emotion": emotion

        })

        memories = memories[-20:]

        with open(MEMORY_FILE, "w") as f:

            json.dump(memories, f)

    except Exception as e:

        print("MEMORY ERROR:", e)

# =========================
# LOAD MEMORY
# =========================

def load_memory():

    try:

        with open(MEMORY_FILE, "r") as f:

            memories = json.load(f)

        return memories[-5:]

    except:

        return []

# =========================
# HOME ROUTE
# =========================

@app.route("/")
def home():

    return "Backend Running"

# =========================
# TEXT EMOTION API
# =========================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.json

        text = data.get("text")

        if not text:

            return jsonify({

                "emotion": "neutral",

                "reply": "Please type something 🙂",

                "suggestions": [
                    "🌸 Stay positive"
                ]
            })

        # TOKENIZE

        inputs = tokenizer(

            text,

            return_tensors="pt",

            truncation=True,

            padding=True,

            max_length=128
        )

        inputs = {

            k: v.to(device)

            for k, v in inputs.items()
        }

        # MODEL PREDICTION

        with torch.no_grad():

            outputs = model(**inputs)

            prediction = torch.argmax(
                outputs.logits,
                dim=1
            ).item()

        # LABEL

        if prediction >= len(labels):

            emotion = "neutral"

        else:

            emotion = labels[prediction]

        # LOAD MEMORY

        past_memories = load_memory()

        # GEMINI PROMPT

        prompt = f"""

You are Sentio Therapist AI.

User previous memories:
{past_memories}

Current user message:
{text}

Detected emotion:
{emotion}

Your role:
- emotionally support user
- remember previous emotions
- sound human and caring
- act like real therapist
- give comforting replies
- ask supportive follow-up questions

Rules:
- keep response under 5 lines
- use warm emotional tone
- use emojis sometimes
- never sound robotic
- If the user talks in Urdu, then you have to reply in Urdu
- You just speak in English or Urdu as the user will; you will not use any other language.

"""

        # GEMINI RESPONSE

        response = gemini_model.generate_content(
            prompt
        )

        reply = response.text

        # SAVE MEMORY

        save_memory(text, emotion)

        # SUGGESTIONS

        suggestions = emotion_suggestions.get(

            emotion,

            [
                "🌸 Stay positive",
                "🙂 Take care"
            ]
        )

        return jsonify({

            "emotion": emotion,

            "reply": reply,

            "suggestions": suggestions
        })

    except Exception as e:

        print("TEXT ERROR:", e)

        return jsonify({

            "emotion": "neutral",

            "reply": "I'm here for you 🤍",

            "suggestions": [
                "🌸 Please try again"
            ]
        })

# =========================
# FACE EMOTION API
# =========================

@app.route("/detect-face-emotion", methods=["POST"])
def detect_face_emotion():

    try:

        data = request.json

        image = data.get("image")

        if not image:

            return jsonify({
                "emotion": "neutral"
            })

        # REMOVE BASE64 HEADER

        image_data = image.split(",")[1]

        # BASE64 TO IMAGE

        image_bytes = base64.b64decode(
            image_data
        )

        np_arr = np.frombuffer(
            image_bytes,
            np.uint8
        )

        img = cv2.imdecode(
            np_arr,
            cv2.IMREAD_COLOR
        )

        # FACE ANALYSIS

        result = DeepFace.analyze(

            img_path=img,

            actions=["emotion"],

            detector_backend="opencv",

            enforce_detection=False,

            silent=True
        )

        emotion = result[0]["dominant_emotion"]

        print("FACE EMOTION:", emotion)

        return jsonify({
            "emotion": emotion
        })

    except Exception as e:

        print("FACE ERROR:", str(e))

        return jsonify({
            "emotion": "neutral"
        })

# =========================
# RUN SERVER
# =========================

if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=False
    )
