import re
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import os

class AIComplaintClassifier:
    def __init__(self):
        # 1. THE MASTER LIST (Hard Triggers)
        # If any word here is found in the complaint, we skip the AI entirely.
        self.HARD_TRIGGERS = {
            "Event": ["event", "fest", "seminar", "workshop", "cultural", "program"],
            "Sports": ["sports", "game", "gym", "cricket", "football", "playground"],
            "Security": ["security", "guard", "theft", "stolen", "cctv", "gate"],
            "Maintenance": ["maintenance", "repair", "plumber", "electrician", "broken", "water"],
            "IT": ["it", "wifi", "internet", "network", "software", "login"],
            "Hostel": ["hostel", "warden", "mess", "dormitory"],
            "Health Center": ["health", "medical", "doctor", "medicine", "clinic"],
            "Examination": ["exam", "result", "marks", "hallticket"],
            "Cafeteria": ["cafeteria", "canteen", "food", "lunch", "meal"]
        }

        # 2. Setup AI (Fallback only)
        self.model_path = 'ai_models/complaint_classifier.pkl'
        self.data_path = 'data.csv' # Your existing data file
        self.model = self._initialize_model()

    def _initialize_model(self):
        # We create a simple base model so the code doesn't crash
        base_data = [("general issue", "Administration"), ("help needed", "Administration")]
        texts, labels = zip(*base_data)
        
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(stop_words='english')),
            ('clf', MultinomialNB(alpha=0.1))
        ])
        return pipeline.fit(texts, labels)

    def clean_text(self, text):
        if not text: return ""
        text = str(text).lower().strip()
        return re.sub(r'[^a-z0-9\s]', '', text)

    def analyze_complaint(self, text):
        cleaned = self.clean_text(text)
        
        # --- PHASE 1: THE HARD OVERRIDE (Solves your "Event" issue) ---
        # We check every department's triggers.
        for dept, triggers in self.HARD_TRIGGERS.items():
            for word in triggers:
                # Use regex to find the exact word anywhere in the sentence
                if re.search(rf'\b{word}\b', cleaned):
                    return {
                        "category": dept,
                        "priority": "Medium",
                        "confidence": 1.0, # 100% sure because of keyword
                        "method": "Keyword Match"
                    }

        # --- PHASE 2: AI FALLBACK (Only if no triggers found) ---
        prediction = self.model.predict([cleaned])[0]
        return {
            "category": prediction,
            "priority": "Low",
            "confidence": 0.5,
            "method": "AI Prediction"
        }

# Global function for app.py
def classify_complaint(text):
    classifier = AIComplaintClassifier()
    return classifier.analyze_complaint(text)