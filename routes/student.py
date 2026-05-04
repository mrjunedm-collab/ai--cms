from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models import User, Complaint
from ai_classifier import classify_complaint
from firebase_notifications import send_firebase_notification
from datetime import datetime

student_bp = Blueprint('student', __name__)

@student_bp.route('/login', methods=['GET', 'POST'])
def student_login():
    """Student login page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        firebase_token = request.form.get('firebase_token', '')
        
        user = User.query.filter_by(
            username=username,
            password=password,
            role='student'
        ).first()
        
        if user:
            login_user(user)
            session['user'] = user.username
            session['role'] = user.role
            session['user_id'] = user.id
            
            # Update Firebase token if provided
            if firebase_token:
                user.firebase_token = firebase_token
                from models import db
                db.session.commit()
            
            flash('Login successful!')
            return redirect(url_for('student.home'))
        else:
            flash('Invalid student credentials')
    
    return render_template('student_login.html')

@student_bp.route('/register', methods=['GET', 'POST'])
def student_register():
    """Student registration page"""
    if request.method == 'POST':
        # Validate passwords match
        if request.form['password'] != request.form['confirm_password']:
            flash('Passwords do not match')
            return render_template('student_register.html')
        
        # Check if user exists
        if User.query.filter_by(username=request.form['username']).first():
            flash('Username already exists')
            return render_template('student_register.html')
        
        if User.query.filter_by(email=request.form['email']).first():
            flash('Email already registered')
            return render_template('student_register.html')
        
        # Create student
        student = User(
            username=request.form['username'],
            password=request.form['password'],
            email=request.form['email'],
            phone=request.form.get('phone', ''),
            role='student'
        )
        from models import db
        db.session.add(student)
        db.session.commit()
        
        flash('Student registration successful! Please login.')
        return redirect(url_for('student.login'))
    
    return render_template('student_register.html')

@student_bp.route('/home')
@login_required
def home():
    """Student home dashboard"""
    if current_user.role != 'student':
        return redirect(url_for('main.index'))
    
    # Get complaint statistics
    total_complaints = Complaint.query.filter_by(user_id=current_user.id).count()
    pending_complaints = Complaint.query.filter_by(user_id=current_user.id, status='Pending').count()
    resolved_complaints = Complaint.query.filter_by(user_id=current_user.id, status='Resolved').count()
    
    # Get recent complaints
    recent_complaints = Complaint.query.filter_by(user_id=current_user.id)\
                              .order_by(Complaint.created_at.desc())\
                              .limit(5).all()
    
    return render_template('student_home.html', 
                         total_complaints=total_complaints,
                         pending_complaints=pending_complaints,
                         resolved_complaints=resolved_complaints,
                         recent_complaints=recent_complaints)

@student_bp.route('/complaint', methods=['GET', 'POST'])
@login_required
def complaint():
    """Submit new complaint"""
    if current_user.role != 'student':
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # AI Classification
        ai_result = classify_complaint(request.form['description'])
        
        # Create complaint
        complaint = Complaint(
            user_id=current_user.id,
            user_name=current_user.username,
            email=current_user.email,
            topic=request.form['topic'],
            description=request.form['description'],
            category=ai_result['category'],
            ai_confidence=ai_result['confidence'],
            ai_keywords=','.join(ai_result['keywords']),
            priority=ai_result['priority'],
            is_anonymous='anonymous' in request.form,
            status='Pending'
        )
        
        from models import db
        db.session.add(complaint)
        db.session.commit()
        
        # Auto-assign to staff based on category and send notifications
        assigned_staff = assign_complaint_to_department(ai_result['category'], complaint.id)
        if assigned_staff:
            complaint.assigned_staff_id = assigned_staff.id
            db.session.commit()
            
            # Send notification to assigned staff
            complaint_data = {
                'id': complaint.id,
                'topic': complaint.topic,
                'category': complaint.category,
                'priority': complaint.priority,
                'description': complaint.description[:100] + '...' if len(complaint.description) > 100 else complaint.description
            }
            
            try:
                send_firebase_notification(
                    assigned_staff.firebase_token, 
                    'staff', 
                    'new_complaint', 
                    complaint_data
                )
                print(f"🔔 Notification sent to {assigned_staff.username} ({assigned_staff.department}) for {complaint.category} complaint")
            except Exception as e:
                print(f"Failed to send notification to {assigned_staff.username}: {e}")
        
        flash('Complaint submitted successfully! Assigned to relevant department staff.')
        return redirect(url_for('student.home'))
    
    return render_template('student_complaint.html', user=current_user)

@student_bp.route('/status')
@login_required
def status():
    """View complaint status"""
    if current_user.role != 'student':
        return redirect(url_for('main.index'))
    
    # Get student's complaints
    complaints = Complaint.query.filter_by(user_id=current_user.id)\
                         .order_by(Complaint.created_at.desc())\
                         .all()
    
    return render_template('student_status.html', complaints=complaints)

@student_bp.route('/status/<int:complaint_id>')
@login_required
def complaint_detail(complaint_id):
    """View specific complaint details"""
    complaint = Complaint.query.get_or_404(complaint_id)
    
    # Ensure user can only view their own complaints
    if complaint.user_id != current_user.id:
        flash('Access denied')
        return redirect(url_for('student.status'))
    
    return render_template('student_complaint_detail.html', complaint=complaint)
