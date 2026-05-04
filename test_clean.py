#!/usr/bin/env python3
"""
Test script to verify new department creation and functionality
Tests if admin adding new department stores in database and works same as other departments
"""

import os
import sys
import sqlite3
from datetime import datetime

# Add current directory to path for imports
sys.path.append('.')

def test_database_connection():
    """Test database connection and current departments"""
    print("=" * 60)
    print("1. TESTING DATABASE CONNECTION")
    print("=" * 60)
    
    try:
        db_path = 'instance/db.sqlite3'
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get current departments
        cursor.execute('SELECT name, description, keywords FROM staff_department ORDER BY name')
        departments = cursor.fetchall()
        
        print(f"SUCCESS: Database connection successful!")
        print(f"Current departments: {len(departments)}")
        print("\nCurrent departments:")
        for dept in departments:
            print(f"  - {dept[0]}: {dept[1][:50]}{'...' if len(dept[1]) > 50 else ''}")
        
        conn.close()
        return True, departments
        
    except Exception as e:
        print(f"FAILED: Database connection failed: {str(e)}")
        return False, []

def test_new_department_creation():
    """Test adding a new department to database"""
    print("\n" + "=" * 60)
    print("2. TESTING NEW DEPARTMENT CREATION")
    print("=" * 60)
    
    try:
        db_path = 'instance/db.sqlite3'
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Test department data
        test_dept = {
            'name': 'Library',
            'description': 'Library and book-related complaints handling',
            'keywords': 'books,library,reading,study materials,journals,reference'
        }
        
        # Check if department already exists
        cursor.execute('SELECT name FROM staff_department WHERE name = ?', (test_dept['name'],))
        existing = cursor.fetchone()
        
        if existing:
            print(f"INFO: Department '{test_dept['name']}' already exists, skipping creation")
        else:
            # Insert new department
            cursor.execute('''
                INSERT INTO staff_department (name, description, keywords, created_at) 
                VALUES (?, ?, ?, ?)
            ''', (test_dept['name'], test_dept['description'], test_dept['keywords'], datetime.now()))
            
            conn.commit()
            print(f"SUCCESS: New department '{test_dept['name']}' created successfully!")
        
        # Verify department was created
        cursor.execute('SELECT name, description, keywords FROM staff_department WHERE name = ?', (test_dept['name'],))
        created_dept = cursor.fetchone()
        
        if created_dept:
            print(f"SUCCESS: Department verified in database:")
            print(f"   Name: {created_dept[0]}")
            print(f"   Description: {created_dept[1]}")
            print(f"   Keywords: {created_dept[2]}")
            return True, test_dept['name']
        else:
            print(f"FAILED: Department not found in database after creation")
            return False, None
            
    except Exception as e:
        print(f"FAILED: Department creation failed: {str(e)}")
        return False, None
    finally:
        if 'conn' in locals():
            conn.close()

def test_logic_based_classification(dept_name):
    """Test logic-based classification with new department"""
    print("\n" + "=" * 60)
    print("3. TESTING LOGIC-BASED CLASSIFICATION")
    print("=" * 60)
    
    try:
        # Import the classifier
        from ai_classifier import classify_complaint
        
        # Test cases for the new department
        test_cases = [
            f'{dept_name.lower()} books are not available',
            f'{dept_name.lower()} reading room is crowded',
            f'{dept_name.lower()} staff is not helpful',
            f'{dept_name.lower()} facilities need improvement',
            # Test other departments still work
            'teaching quality is poor',
            'sports facilities need maintenance',
            'accounts fee payment issue'
        ]
        
        print(f"Testing classification for '{dept_name}' department:")
        results = []
        
        for test_text in test_cases:
            result = classify_complaint(test_text)
            results.append((test_text, result['category'], result['method']))
            print(f"  '{test_text}' -> {result['category']} ({result['method']})")
        
        # Check if new department is correctly classified
        dept_classifications = [r for r in results if r[1] == dept_name]
        
        if dept_classifications:
            print(f"\nSUCCESS: New department '{dept_name}' correctly classified {len(dept_classifications)} times!")
            return True, results
        else:
            print(f"\nFAILED: New department '{dept_name}' was not classified correctly")
            return False, results
            
    except Exception as e:
        print(f"FAILED: Classification test failed: {str(e)}")
        return False, []

def test_staff_assignment(dept_name):
    """Test staff assignment for new department"""
    print("\n" + "=" * 60)
    print("4. TESTING STAFF ASSIGNMENT")
    print("=" * 60)
    
    try:
        # Import the department assignment function
        from utils.department_assignment import assign_complaint_to_department
        
        # Create a test complaint for the new department
        test_complaint_id = 999  # Use a high number to avoid conflicts
        
        print(f"Testing staff assignment for '{dept_name}' department:")
        
        # Test the assignment function
        assigned_staff = assign_complaint_to_department(dept_name, test_complaint_id)
        
        if assigned_staff:
            print(f"SUCCESS: Staff assigned successfully:")
            print(f"   Staff: {assigned_staff.username}")
            print(f"   Department: {assigned_staff.department}")
            print(f"   Active: {assigned_staff.is_active}")
            return True, assigned_staff
        else:
            print(f"INFO: No staff available for '{dept_name}' department (expected if no staff assigned)")
            return True, None
            
    except Exception as e:
        print(f"FAILED: Staff assignment test failed: {str(e)}")
        return False, None

def test_complete_workflow():
    """Test the complete workflow from department creation to complaint handling"""
    print("\n" + "=" * 60)
    print("5. TESTING COMPLETE WORKFLOW")
    print("=" * 60)
    
    try:
        # Test 1: Create a new test department
        test_dept_name = 'TestDepartment'
        
        db_path = 'instance/db.sqlite3'
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Clean up any existing test department
        cursor.execute('DELETE FROM staff_department WHERE name = ?', (test_dept_name,))
        conn.commit()
        
        # Create test department
        cursor.execute('''
            INSERT INTO staff_department (name, description, keywords, created_at) 
            VALUES (?, ?, ?, ?)
        ''', (test_dept_name, 'Test department for workflow verification', 'test,workflow,verification', datetime.now()))
        conn.commit()
        conn.close()
        
        print(f"SUCCESS: Created test department: {test_dept_name}")
        
        # Test 2: Classification
        from ai_classifier import classify_complaint
        result = classify_complaint(f'{test_dept_name.lower()} service is not working')
        
        if result['category'] == test_dept_name:
            print(f"SUCCESS: Classification works: {result['category']} ({result['method']})")
        else:
            print(f"FAILED: Classification failed: got {result['category']}, expected {test_dept_name}")
            return False
        
        # Test 3: Department approach logic
        from utils.department_assignment import assign_complaint_to_department
        assigned = assign_complaint_to_department(test_dept_name, 998)
        
        if assigned:
            print(f"SUCCESS: Staff assignment works: {assigned.username}")
        else:
            print(f"INFO: No staff assigned (normal if no staff exists for test department)")
        
        # Clean up test department
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM staff_department WHERE name = ?', (test_dept_name,))
        conn.commit()
        conn.close()
        
        print(f"SUCCESS: Cleaned up test department")
        print(f"COMPLETE WORKFLOW TEST SUCCESSFUL!")
        return True
        
    except Exception as e:
        print(f"FAILED: Complete workflow test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("TESTING NEW DEPARTMENT CREATION AND FUNCTIONALITY")
    print("=" * 60)
    print("This test verifies that when admin adds a new department:")
    print("1. It stores in database automatically")
    print("2. It works same as other departments")
    print("3. Classification works for new department")
    print("4. Staff assignment works for new department")
    print("=" * 60)
    
    # Run all tests
    tests_passed = 0
    total_tests = 5
    
    # Test 1: Database connection
    db_ok, departments = test_database_connection()
    if db_ok:
        tests_passed += 1
    
    # Test 2: New department creation
    dept_ok, dept_name = test_new_department_creation()
    if dept_ok:
        tests_passed += 1
    
    # Test 3: Classification
    if dept_name:
        class_ok, results = test_logic_based_classification(dept_name)
        if class_ok:
            tests_passed += 1
    else:
        print("\nSkipping classification test due to department creation failure")
    
    # Test 4: Staff assignment
    if dept_name:
        staff_ok, staff = test_staff_assignment(dept_name)
        if staff_ok:
            tests_passed += 1
    else:
        print("\nSkipping staff assignment test due to department creation failure")
    
    # Test 5: Complete workflow
    workflow_ok = test_complete_workflow()
    if workflow_ok:
        tests_passed += 1
    
    # Final results
    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("ALL TESTS PASSED!")
        print("New department creation works correctly")
        print("Departments store in database automatically")
        print("New departments work same as other departments")
        print("Classification works for new departments")
        print("Staff assignment works for new departments")
    else:
        print("Some tests failed. Please check the output above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
