#!/usr/bin/env python3
"""
Database initialization script for College Complaint Management System
Creates tables and initial data
"""

import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from models import User, Complaint, StaffDepartment

def init_database():
    """Initialize database with tables and default data"""
    app = create_app('development')
    
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        
        # Create default admin user
        if not User.query.filter_by(username="admin").first():
            admin = User(
                username="admin", 
                password="admin123", 
                email="admin@aismart.com",
                role="admin",
                firebase_token="admin_firebase_token_default",
                is_active=True
            )
            db.session.add(admin)
            print("Created admin user: admin / admin123")
        
        # Create default staff departments
        departments = [
            StaffDepartment(name="Teaching", description="Handles teaching-related complaints"),
            StaffDepartment(name="Sports", description="Handles sports-related complaints"),
            StaffDepartment(name="Event", description="Handles event-related complaints"),
            StaffDepartment(name="Laboratory", description="Handles laboratory-related complaints"),
            StaffDepartment(name="Hostel", description="Handles hostel-related complaints"),
            StaffDepartment(name="Cafeteria", description="Handles cafeteria-related complaints"),
            StaffDepartment(name="Library", description="Handles library-related complaints"),
            StaffDepartment(name="Transportation", description="Handles transportation-related complaints"),
            StaffDepartment(name="Infrastructure", description="Handles infrastructure-related complaints"),
            StaffDepartment(name="Technology", description="Handles technology-related complaints"),
            StaffDepartment(name="Administrative", description="Handles administrative complaints"),
            StaffDepartment(name="Financial", description="Handles financial complaints"),
            StaffDepartment(name="Security", description="Handles security-related complaints"),
            StaffDepartment(name="Health", description="Handles health-related complaints"),
            StaffDepartment(name="Other", description="Handles other miscellaneous complaints")
        ]
        
        for dept in departments:
            if not StaffDepartment.query.filter_by(name=dept.name).first():
                db.session.add(dept)
        
        print("Created default departments")
        
        # Create sample staff users
        staff_users = [
            {
                "username": "teacher1", 
                "password": "staff123", 
                "email": "teacher1@college.edu",
                "role": "staff",
                "department": "Teaching"
            },
            {
                "username": "sports1", 
                "password": "staff123", 
                "email": "sports1@college.edu",
                "role": "staff",
                "department": "Sports"
            },
            {
                "username": "event1", 
                "password": "staff123", 
                "email": "event1@college.edu",
                "role": "staff",
                "department": "Event"
            },
            {
                "username": "lab1", 
                "password": "staff123", 
                "email": "lab1@college.edu",
                "role": "staff",
                "department": "Laboratory"
            },
            {
                "username": "hostel1", 
                "password": "staff123", 
                "email": "hostel1@college.edu",
                "role": "staff",
                "department": "Hostel"
            },
            {
                "username": "multi_dept1", 
                "password": "staff123", 
                "email": "multi1@college.edu",
                "role": "staff",
                "department": "Teaching, Event, Laboratory"
            }
        ]
        
        for staff_data in staff_users:
            if not User.query.filter_by(username=staff_data["username"]).first():
                staff = User(
                    username=staff_data["username"],
                    password=staff_data["password"],
                    email=staff_data["email"],
                    role=staff_data["role"],
                    department=staff_data["department"],
                    is_active=True
                )
                db.session.add(staff)
                print(f"Created staff user: {staff_data['username']} / {staff_data['password']}")
        
        # Create sample student users
        student_users = [
            {
                "username": "student1",
                "password": "student123",
                "email": "student1@college.edu",
                "role": "student"
            },
            {
                "username": "student2",
                "password": "student123",
                "email": "student2@college.edu",
                "role": "student"
            }
        ]
        
        for student_data in student_users:
            if not User.query.filter_by(username=student_data["username"]).first():
                student = User(
                    username=student_data["username"],
                    password=student_data["password"],
                    email=student_data["email"],
                    role=student_data["role"],
                    is_active=True
                )
                db.session.add(student)
                print(f"Created student user: {student_data['username']} / {student_data['password']}")
        
        db.session.commit()
        print("\nDatabase initialization completed successfully!")
        print("\nDefault login credentials:")
        print("Admin: admin / admin123")
        print("Staff: teacher1 / staff123")
        print("Staff: multi_dept1 / staff123 (handles multiple departments)")
        print("Student: student1 / student123")

def reset_database():
    """Reset database - drop all tables and recreate"""
    app = create_app('development')
    
    with app.app_context():
        print("Dropping all tables...")
        db.drop_all()
        print("Recreating database...")
        init_database()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "reset":
        reset_database()
    else:
        init_database()
