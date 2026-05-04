import os
import sys
import re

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
        Logic-based department matching (DIRECT SQLITE CONNECTION)
        Returns department name if found in complaint text
        """
        try:
            # Use relative path that works (same as main app)
            db_path = 'instance/db.sqlite3'
            
            import sqlite3
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get all department names from database
            cursor.execute('SELECT name FROM staff_department ORDER BY name')
            departments = cursor.fetchall()
            conn.close()
            
            text_lower = text.lower()
            
            # Extract department names from database
            dept_names = [dept[0] for dept in departments]
            
            # Sort by length (longest first) to avoid false matches
            # Prevents "IT" matching before "Student Affairs"
            dept_names.sort(key=len, reverse=True)
            
            # Check each department name in the complaint text (NO KEYWORDS)
            for dept in dept_names:
                dept_name = dept.lower()
                # Use word boundaries to avoid false matches like "it" → "IT"
                if re.search(rf'\b{re.escape(dept_name)}\b', text_lower):
                    return dept
            
            return None
            
        except Exception as e:
            print(f"Error in logic-based matching: {str(e)}")
            return None

# Create global classifier instance for backward compatibility
ai_classifier = None
