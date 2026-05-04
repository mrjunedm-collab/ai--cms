import os
import re
import pickle
import numpy as np
import pandas as pd
from flask import Flask, jsonify
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

class AIComplaintClassifier:
    def __init__(self):
        self.model = None
        self.model_path = 'ai_models/complaint_classifier.pkl'
        self.training_data_path = 'ai_models/training_data.csv'
        self.KEYWORDS = {}
        
        # Initial load
        self.refresh_logic()

    def refresh_logic(self):
        """Loads departments and retrains if new ones are found"""
        old_keys = set(self.KEYWORDS.keys())
        self.load_departments_from_database()
        
        # If departments changed, sync training data and retrain ML model
        if set(self.KEYWORDS.keys()) != old_keys:
            print("New departments detected. Re-initializing training data...")
            self.initialize_training_data()
            self.train_model()

    def load_departments_from_database(self):
        """Load departments and keywords directly from the SQLite DB"""
        try:
            import sys
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            
            from models import StaffDepartment, db
            from flask import Flask
            
            # Create a minimal Flask app context just for database access
            temp_app = Flask(__name__)
            # Use absolute path to database file
            db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'instance', 'db.sqlite3')
            temp_app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
            temp_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
            db.init_app(temp_app)
            
            with temp_app.app_context():
                departments = StaffDepartment.query.all()
                new_keywords = {}
                for dept in departments:
                    if dept.keywords:
                        kw_list = [k.strip().lower() for k in dept.keywords.split(',') if k.strip()]
                        if kw_list:
                            new_keywords[dept.name] = kw_list
                
                self.KEYWORDS = new_keywords
                print(f"Sync complete: {len(self.KEYWORDS)} departments active.")
                    
        except Exception as e:
            print(f"Database Sync Failed: {str(e)}. Using existing memory.")

    def keyword_match(self, text):
        """Priority-based matching to prevent conflicts"""
        text_lower = text.lower()
        
        # 1. Sort departments by name length (Longest first) 
        # Prevents "Health" matching before "Health Center"
        sorted_dept_names = sorted(self.KEYWORDS.keys(), key=len, reverse=True)
        
        # Check for exact Department Name matches in the text
        for dept_name in sorted_dept_names:
            if re.search(rf'\b{re.escape(dept_name.lower())}\b', text_lower):
                return dept_name

        # 2. Check individual keywords
        # We flatten all keywords into a list of (keyword, department) tuples
        all_kws = []
        for dept, kws in self.KEYWORDS.items():
            for kw in kws:
                all_kws.append((kw, dept))
        
        # Sort all keywords by length (Longest first)
        # Prevents "WiFi" matching "WiFi Router" incorrectly
        all_kws.sort(key=lambda x: len(x[0]), reverse=True)
        
        for kw, dept in all_kws:
            if re.search(rf'\b{re.escape(kw)}\b', text_lower):
                return dept
        
        # Create global AI classifier instance (for backward compatibility)
ai_classifier = None

# Standalone logic-based classification function
def classify_complaint(text):
        """
        Logic-based department classification (NO AI)
        Matches department names directly in complaint text
        """
        try:
            # Step 1: Direct department name matching in text
            matched_dept = match_department_by_name(text)
            if matched_dept:
                return {'category': matched_dept, 'confidence': 1.0, 'method': 'direct_match', 'priority': 'Medium'}
            
            # Step 2: Fallback to Accounts if no department found
            return {'category': 'Accounts', 'confidence': 0.1, 'method': 'fallback', 'priority': 'Low'}
        except Exception:
            return {'category': 'Accounts', 'confidence': 0.0, 'method': 'error', 'priority': 'Low'}

def match_department_by_name(text):
        """
        Logic-based department matching
        Returns department name if found in complaint text
        """
        try:
            # Load departments from database
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            
            from models import StaffDepartment, db
            from flask import Flask
            
            # Create Flask app context for database access
            temp_app = Flask(__name__)
            db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'instance', 'db.sqlite3')
            temp_app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
            temp_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
            db.init_app(temp_app)
            
            with temp_app.app_context():
                departments = StaffDepartment.query.all()
                text_lower = text.lower()
                
                # Check each department name in the complaint text
                for dept in departments:
                    dept_name = dept.name.lower()
                    # Check if department name appears anywhere in the text
                    if dept_name in text_lower:
            return None
            
    except Exception as e:
        print(f"Error in logic-based matching: {str(e)}")
        return None
        return False

# Exported Instance
ai_classifier = AIComplaintClassifier()

def classify_complaint(text):
    return ai_classifier.classify_complaint(text)