from flask import Flask, render_template, request, redirect, session, flash, url_for, jsonify
from models import db, User, Complaint, StaffDepartment, Notification
from ai_classifier import classify_complaint
from firebase_notifications import send_firebase_notification
from utils.department_assignment import assign_complaint_to_department
from datetime import datetime
import re
from sqlalchemy import func
from sqlalchemy.orm import joinedload

app = Flask(__name__)
app.secret_key = "your_secret_key_here"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# ================= ROOT ROUTE =================
@app.route('/')
def index():
    return render_template('home_material.html')

# ================= STUDENT ROUTES =================
@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'], password=request.form['password'], role='student').first()
        if user:
            session['user_id'], session['user'], session['role'] = user.id, user.username, user.role
            return redirect('/student/home')
        flash('Invalid credentials')
    return render_template('student_login.html')

@app.route('/student/home')
def student_home():
    if session.get('role') != 'student': return redirect('/')
    complaints = Complaint.query.filter_by(user_id=session['user_id']).order_by(Complaint.created_at.desc()).all()
    
    # Calculate statistics
    total_complaints = len(complaints)
    pending_complaints = len([c for c in complaints if c.status == 'Pending'])
    resolved_complaints = len([c for c in complaints if c.status == 'Resolved'])
    
    return render_template('student_home.html', recent_complaints=complaints, 
                         total_complaints=total_complaints,
                         pending_complaints=pending_complaints,
                         resolved_complaints=resolved_complaints)

@app.route('/student/status')
def student_status():
    if session.get('role') != 'student': return redirect('/')
    complaints = Complaint.query.filter_by(user_id=session['user_id']).order_by(Complaint.created_at.desc()).all()
    return render_template('student_status.html', complaints=complaints)

@app.route('/student/complaint', methods=['GET', 'POST'])
def student_complaint():
    if session.get('role') != 'student': return redirect('/')
    if request.method == 'POST':
        topic = request.form.get('topic')
        desc = request.form.get('description')
        is_anonymous = request.form.get('anonymous') == 'on'  # Check if anonymous checkbox is checked
        
        # This call now uses the boundary-protected classifier
        ai_res = classify_complaint(f"{topic} {desc}")
        
        # Get user info
        user = User.query.get(session['user_id'])
        
        # Set user name and email based on anonymous flag
        if is_anonymous:
            display_name = "Anonymous"
            display_email = "anonymous@system.com"
        else:
            display_name = session['user']
            display_email = user.email
        
        complaint = Complaint(
            user_id=session['user_id'],
            user_name=display_name,
            email=display_email,
            topic=topic,
            description=desc,
            category=ai_res['category'],
            priority=ai_res['priority'],
            status='Pending',
            is_anonymous=is_anonymous,
            created_at=datetime.utcnow()
        )
        db.session.add(complaint)
        db.session.commit()
        
        # Auto-assign to staff based on category and send notifications
        assigned_staff = assign_complaint_to_department(ai_res['category'], complaint.id)
        if assigned_staff:
            complaint.assigned_staff_id = assigned_staff.id
            complaint.status = 'Processing'
            db.session.commit()
            
            # Send notification to assigned staff
            try:
                send_firebase_notification(
                    assigned_staff.firebase_token, 
                    'staff', 
                    'new_complaint', 
                    {
                        'id': complaint.id,
                        'topic': complaint.topic,
                        'category': complaint.category,
                        'priority': complaint.priority
                    }
                )
                print(f"🔔 Notification sent to {assigned_staff.username} ({assigned_staff.department}) for {complaint.category} complaint")
            except Exception as e:
                print(f"Failed to send notification to {assigned_staff.username}: {e}")
        
        flash(f'Complaint routed to: {ai_res["category"]}')
        return redirect('/student/home')
    return render_template('student_complaint.html')

# ================= STAFF ROUTES =================
@app.route('/staff/login', methods=['GET', 'POST'])
def staff_login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'], password=request.form['password'], role='staff').first()
        if user:
            session['user_id'], session['user'], session['role'] = user.id, user.username, user.role
            return redirect('/staff/dashboard')
    return render_template('staff_login.html')

@app.route('/staff/dashboard')
def staff_dashboard():
    if session.get('role') != 'staff': return redirect('/')
    
    user = User.query.get(session['user_id'])
    
    # Get staff member's departments
    staff_departments = [dept.strip() for dept in user.department.split(',') if dept.strip()]
    
    # Get complaints assigned to this staff member's departments
    complaints = Complaint.query.filter(
        Complaint.category.in_(staff_departments)
    ).order_by(Complaint.created_at.desc()).all()
    
    # Filter complaints that are assigned to this staff member or unassigned
    staff_complaints = []
    for complaint in complaints:
        if complaint.assigned_staff_id == user.id or complaint.assigned_staff_id is None:
            staff_complaints.append(complaint)
    
    # Calculate statistics
    total_complaints = len(staff_complaints)
    pending_complaints = len([c for c in staff_complaints if c.status == 'Pending'])
    processing_complaints = len([c for c in staff_complaints if c.status == 'Processing'])
    resolved_complaints = len([c for c in staff_complaints if c.status == 'Resolved'])
    
    # Department statistics
    dept_stats = {}
    for dept in staff_departments:
        dept_complaints = [c for c in staff_complaints if c.category == dept]
        dept_stats[dept] = {
            'total': len(dept_complaints),
            'pending': len([c for c in dept_complaints if c.status == 'Pending']),
            'processing': len([c for c in dept_complaints if c.status == 'Processing']),
            'resolved': len([c for c in dept_complaints if c.status == 'Resolved'])
        }
    
    return render_template('staff_dashboard.html', 
                         user=user,
                         complaints=staff_complaints,
                         total_complaints=total_complaints,
                         pending_complaints=pending_complaints,
                         processing_complaints=processing_complaints,
                         resolved_complaints=resolved_complaints,
                         staff_departments=staff_departments,
                         dept_stats=dept_stats)

@app.route('/staff/accept/<int:complaint_id>')
def staff_accept_complaint(complaint_id):
    """Accept a complaint and mark it as processing"""
    if session.get('role') != 'staff': return redirect('/')
    
    complaint = Complaint.query.get_or_404(complaint_id)
    staff_user = User.query.get(session['user_id'])
    
    # Check if this staff member can handle this complaint
    staff_departments = [dept.strip() for dept in staff_user.department.split(',') if dept.strip()]
    if complaint.category not in staff_departments:
        flash('You are not authorized to handle complaints from this department')
        return redirect('/staff/dashboard')
    
    # Update complaint status and assign to staff
    complaint.status = 'Processing'
    complaint.assigned_staff_id = session['user_id']
    complaint.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    # Send notification to student
    try:
        send_firebase_notification(
            complaint.user.firebase_token, 
            'student', 
            'complaint_accepted', 
            {
                'id': complaint.id,
                'topic': complaint.topic,
                'category': complaint.category,
                'staff_name': staff_user.username,
                'status': 'Processing'
            }
        )
        print(f"🔔 Notification sent to student for complaint #{complaint_id}")
    except Exception as e:
        print(f"Firebase notification error: {e}")
    
    flash(f'Complaint #{complaint_id} accepted and is now being processed!')
    return redirect('/staff/dashboard')

@app.route('/staff/resolve/<int:complaint_id>', methods=['GET', 'POST'])
def staff_resolve_complaint(complaint_id):
    """Resolve a complaint"""
    if session.get('role') != 'staff': return redirect('/')
    
    complaint = Complaint.query.get_or_404(complaint_id)
    staff_user = User.query.get(session['user_id'])
    
    # Check if this staff member can handle this complaint
    staff_departments = [dept.strip() for dept in staff_user.department.split(',') if dept.strip()]
    if complaint.category not in staff_departments:
        flash('You are not authorized to handle complaints from this department')
        return redirect('/staff/dashboard')
    
    if request.method == 'POST':
        resolution = request.form.get('resolution')
        
        complaint.status = 'Resolved'
        complaint.admin_response = resolution
        complaint.resolved_at = datetime.utcnow()
        complaint.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Send notification to student
        try:
            send_firebase_notification(
                complaint.user.firebase_token, 
                'student', 
                'complaint_resolved', 
                {
                    'id': complaint.id,
                    'topic': complaint.topic,
                    'category': complaint.category,
                    'staff_name': staff_user.username,
                    'resolution': resolution,
                    'status': 'Resolved'
                }
            )
            print(f"🔔 Notification sent to student for resolved complaint #{complaint_id}")
        except Exception as e:
            print(f"Firebase notification error: {e}")
        
        flash(f'Complaint #{complaint_id} resolved successfully!')
        return redirect('/staff/dashboard')
    
    return render_template('staff_resolve_complaint.html', complaint=complaint)

# ================= ADMIN ROUTES =================
@app.route('/admin')
def admin_root():
    if session.get('role') == 'admin':
        return redirect('/admin/dashboard')
    else:
        return redirect('/admin/login')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email'], password=request.form['password'], role='admin').first()
        if user:
            session['user_id'], session['user'], session['role'] = user.id, user.username, user.role
            return redirect('/admin/dashboard')
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin': return redirect('/')
    
    # Load complaints with assigned staff relationship
    complaints = Complaint.query.options(db.joinedload(Complaint.assigned_staff)).all()
    
    # Get all staff members grouped by department (convert to serializable format)
    all_staff = User.query.filter_by(role='staff').all()
    department_staff = {}
    for staff in all_staff:
        departments = [dept.strip() for dept in staff.department.split(',') if dept.strip()]
        for dept in departments:
            if dept not in department_staff:
                department_staff[dept] = []
            department_staff[dept].append({
                'id': staff.id,
                'username': staff.username,
                'email': staff.email,
                'department': staff.department
            })
    
    # Debug: Check assigned staff in detail
    print("=== ADMIN DASHBOARD DEBUG ===")
    assigned_count = 0
    for complaint in complaints:
        print(f"Complaint #{complaint.id}:")
        print(f"  - Topic: {complaint.topic}")
        print(f"  - Category: {complaint.category}")
        print(f"  - assigned_staff_id: {complaint.assigned_staff_id}")
        print(f"  - assigned_staff object: {complaint.assigned_staff}")
        if complaint.assigned_staff:
            assigned_count += 1
            print(f"  - Staff Name: {complaint.assigned_staff.username}")
            print(f"  - Staff Department: {complaint.assigned_staff.department}")
        else:
            print(f"  - No staff assigned")
        print("---")
    
    print(f"DEBUG: Total complaints: {len(complaints)}, Assigned: {assigned_count}")
    print("=== END DEBUG ===")
    
    # Calculate statistics
    total_complaints = len(complaints)
    pending_complaints = Complaint.query.filter_by(status='Pending').count()
    processing_complaints = Complaint.query.filter_by(status='Processing').count()
    resolved_complaints = Complaint.query.filter_by(status='Resolved').count()
    
    return render_template('admin_dashboard_ai.html', 
                         complaints=complaints,
                         department_staff=department_staff,
                         total_complaints=total_complaints,
                         pending_complaints=pending_complaints,
                         processing_complaints=processing_complaints,
                         resolved_complaints=resolved_complaints)

@app.route('/admin/view/<int:complaint_id>')
def admin_view_complaint(complaint_id):
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    complaint = Complaint.query.get_or_404(complaint_id)
    return render_template('admin_complaint_view.html', complaint=complaint)

@app.route('/admin/resolve/<int:complaint_id>', methods=['GET', 'POST'])
def admin_resolve_complaint(complaint_id):
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    complaint = Complaint.query.get_or_404(complaint_id)
    
    if request.method == 'POST':
        complaint.status = 'Resolved'
        complaint.resolved_at = datetime.utcnow()
        complaint.admin_response = request.form.get('resolution_response', '')
        db.session.commit()
        flash(f'Complaint #{complaint_id} marked as resolved!')
        return redirect('/admin/dashboard')
    
    return render_template('admin_resolve_complaint.html', complaint=complaint)

@app.route('/admin/analytics')
def admin_analytics():
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    # Get all complaints
    all_complaints = Complaint.query.all()
    total_complaints = len(all_complaints)
    pending_complaints = Complaint.query.filter_by(status='Pending').count()
    resolved_complaints = Complaint.query.filter_by(status='Resolved').count()
    processing_complaints = Complaint.query.filter_by(status='Processing').count()
    
    # Calculate department-wise statistics
    departments = [
        "Security", "Health Center", "Maintenance", "IT", "Sports", "Transportation", 
        "Hostel", "Cafeteria", "Examination", "Library", "Laboratory", "Teaching", 
        "Event", "Administration", "Student Affairs"
    ]
    
    # Color mapping for departments
    department_colors = {
        "Security": "#ef4444",
        "Health Center": "#10b981", 
        "Maintenance": "#f59e0b",
        "IT": "#3b82f6",
        "Sports": "#8b5cf6",
        "Transportation": "#ec4899",
        "Hostel": "#14b8a6",
        "Cafeteria": "#f97316",
        "Examination": "#6366f1",
        "Library": "#84cc16",
        "Laboratory": "#06b6d4",
        "Teaching": "#a855f7",
        "Event": "#f43f5e",
        "Administration": "#64748b",
        "Student Affairs": "#0ea5e9"
    }
    
    department_stats = []
    for dept in departments:
        dept_complaints = Complaint.query.filter_by(category=dept).all()
        dept_count = len(dept_complaints)
        dept_percentage = (dept_count / total_complaints * 100) if total_complaints > 0 else 0
        department_stats.append({
            'name': dept,
            'count': dept_count,
            'percentage': round(dept_percentage, 1),
            'color': department_colors.get(dept, '#6b7280')
        })
    
    # Sort by count (descending)
    department_stats.sort(key=lambda x: x['count'], reverse=True)
    
    return render_template('admin_analytics.html', 
                         total_complaints=total_complaints,
                         pending_complaints=pending_complaints,
                         resolved_complaints=resolved_complaints,
                         processing_complaints=processing_complaints,
                         complaints=all_complaints,
                         department_stats=department_stats)

@app.route('/admin/profile')
def admin_profile():
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    admin = User.query.filter_by(username='admin').first()
    return render_template('admin_profile.html', admin=admin)

@app.route('/admin/department-analytics')
def admin_department_analytics():
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    # Get all complaints
    all_complaints = Complaint.query.all()
    total_complaints = len(all_complaints)
    
    # Calculate department-wise statistics
    departments = [
        "Security", "Health Center", "Maintenance", "IT", "Sports", "Transportation", 
        "Hostel", "Cafeteria", "Examination", "Library", "Laboratory", "Teaching", 
        "Event", "Administration", "Student Affairs"
    ]
    
    # Color mapping for departments
    department_colors = {
        "Security": "#ef4444",
        "Health Center": "#10b981", 
        "Maintenance": "#f59e0b",
        "IT": "#3b82f6",
        "Sports": "#8b5cf6",
        "Transportation": "#ec4899",
        "Hostel": "#14b8a6",
        "Cafeteria": "#f97316",
        "Examination": "#6366f1",
        "Library": "#84cc16",
        "Laboratory": "#06b6d4",
        "Teaching": "#a855f7",
        "Event": "#f43f5e",
        "Administration": "#64748b",
        "Student Affairs": "#0ea5e9"
    }
    
    # Department descriptions and analysis
    department_info = {
        "Security": {
            "description": "Handles campus safety, security incidents, theft reports, and emergency situations",
            "common_issues": ["Theft", "Security breach", "Emergency response", "CCTV issues", "Gate access"],
            "priority": "High"
        },
        "Health Center": {
            "description": "Manages medical emergencies, health services, and wellness programs",
            "common_issues": ["Medical emergency", "Medicine requests", "Doctor availability", "Health services"],
            "priority": "High"
        },
        "Maintenance": {
            "description": "Responsible for building maintenance, repairs, and infrastructure issues",
            "common_issues": ["Electrical problems", "Plumbing issues", "AC malfunction", "Building repairs"],
            "priority": "Medium"
        },
        "IT": {
            "description": "Handles technology support, network issues, and computer services",
            "common_issues": ["WiFi problems", "Software issues", "Login problems", "Computer malfunctions"],
            "priority": "Medium"
        },
        "Sports": {
            "description": "Manages sports facilities, equipment, and athletic programs",
            "common_issues": ["Equipment damage", "Facility maintenance", "Sports scheduling", "Coach availability"],
            "priority": "Low"
        },
        "Transportation": {
            "description": "Oversees campus transportation, bus services, and vehicle management",
            "common_issues": ["Bus delays", "Route issues", "Driver availability", "Vehicle maintenance"],
            "priority": "Medium"
        },
        "Hostel": {
            "description": "Manages hostel accommodation, room assignments, and residential facilities",
            "common_issues": ["Room maintenance", "Warden issues", "Facility problems", "Room allocation"],
            "priority": "High"
        },
        "Cafeteria": {
            "description": "Handles food services, cafeteria operations, and nutrition programs",
            "common_issues": ["Food quality", "Pricing issues", "Hygiene concerns", "Service timing"],
            "priority": "Medium"
        },
        "Examination": {
            "description": "Conducts examinations, manages exam logistics, and handles exam-related issues",
            "common_issues": ["Exam scheduling", "Hall arrangements", "Question papers", "Result delays"],
            "priority": "High"
        },
        "Library": {
            "description": "Manages library services, book collections, and study facilities",
            "common_issues": ["Book availability", "Facility issues", "Service timing", "Resource access"],
            "priority": "Low"
        },
        "Laboratory": {
            "description": "Oversees lab facilities, equipment, and experimental work",
            "common_issues": ["Equipment malfunction", "Chemical availability", "Safety issues", "Lab access"],
            "priority": "Medium"
        },
        "Teaching": {
            "description": "Handles academic teaching, curriculum, and educational services",
            "common_issues": ["Faculty issues", "Curriculum problems", "Teaching quality", "Class scheduling"],
            "priority": "High"
        },
        "Event": {
            "description": "Manages campus events, functions, and special programs",
            "common_issues": ["Event organization", "Venue booking", "Resource allocation", "Event scheduling"],
            "priority": "Medium"
        },
        "Administration": {
            "description": "Handles administrative processes, paperwork, and official procedures",
            "common_issues": ["Documentation", "Process delays", "Administrative support", "Policy issues"],
            "priority": "Low"
        },
        "Student Affairs": {
            "description": "Manages student welfare, activities, and support services",
            "common_issues": ["Student support", "Activity coordination", "Welfare issues", "Counseling"],
            "priority": "Medium"
        }
    }
    
    department_stats = []
    for dept in departments:
        dept_complaints = Complaint.query.filter_by(category=dept).all()
        dept_count = len(dept_complaints)
        dept_percentage = (dept_count / total_complaints * 100) if total_complaints > 0 else 0
        dept_info = department_info.get(dept, {
            "description": "Department information not available",
            "common_issues": [],
            "priority": "Medium"
        })
        
        department_stats.append({
            'name': dept,
            'count': dept_count,
            'percentage': round(dept_percentage, 1),
            'color': department_colors.get(dept, '#6b7280'),
            'description': dept_info['description'],
            'common_issues': dept_info['common_issues'],
            'priority': dept_info['priority']
        })
    
    # Sort by count (descending)
    department_stats.sort(key=lambda x: x['count'], reverse=True)
    
    return render_template('admin_department_analytics.html', 
                         department_stats=department_stats,
                         total_complaints=total_complaints)

@app.route('/admin/assign/<int:complaint_id>', methods=['GET', 'POST'])
def admin_assign_complaint(complaint_id):
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    complaint = Complaint.query.get_or_404(complaint_id)
    
    if request.method == 'POST':
        staff_id = request.form.get('staff_id')
        if staff_id:
            complaint.assigned_staff_id = staff_id
            complaint.status = 'Processing'
            complaint.updated_at = datetime.utcnow()
            db.session.commit()
            flash(f'Complaint #{complaint_id} assigned successfully!')
            return redirect('/admin/dashboard')
        else:
            flash('Please select a staff member')
    
    # Get staff members matching the complaint category
    matching_staff = User.query.filter_by(role='staff').all()
    
    return render_template('admin_assign_complaint.html', 
                         complaint=complaint, 
                         staff_members=matching_staff)

@app.route('/admin/delete_complaint/<int:complaint_id>', methods=['POST'])
def admin_delete_complaint(complaint_id):
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    complaint = Complaint.query.get_or_404(complaint_id)
    
    try:
        # Delete related notifications first
        Notification.query.filter_by(complaint_id=complaint_id).delete()
        
        # Delete the complaint
        db.session.delete(complaint)
        db.session.commit()
        
        flash(f'Complaint #{complaint_id} deleted successfully!')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting complaint: {str(e)}')
    
    return redirect('/admin/dashboard')

@app.route('/admin/register_staff', methods=['GET', 'POST'])
def register_staff():
    if session.get('role') != 'admin': return redirect('/')
    if request.method == 'POST':
        # Check if this is a department removal request
        if 'remove_department' in request.form:
            dept_id = request.form.get('dept_id')
            if dept_id:
                department = StaffDepartment.query.get(dept_id)
                if department:
                    # Check if any staff is using this department
                    staff_using_dept = User.query.filter(User.department.like(f'%{department.name}%')).all()
                    if staff_using_dept:
                        flash(f'Cannot remove {department.name} - {len(staff_using_dept)} staff member(s) are using this department')
                    else:
                        db.session.delete(department)
                        db.session.commit()
                        flash(f'Department "{department.name}" removed successfully')
        else:
            # Regular staff registration
            new_staff = User(
                username=request.form['username'],
                email=request.form['email'],
                password=request.form['password'],
                department=','.join(request.form.getlist('departments')),
                role='staff'
            )
            db.session.add(new_staff)
            db.session.commit()
            flash('Staff registered successfully')
    
    depts = StaffDepartment.query.all()
    return render_template('admin_register_staff.html', departments=depts)

@app.route('/admin/send_otp', methods=['POST'])
def admin_send_otp():
    if session.get('role') != 'admin': 
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    try:
        email = request.form.get('email')
        purpose = request.form.get('purpose')
        
        if not email or not purpose:
            return jsonify({'success': False, 'message': 'Missing required parameters'}), 400
        
        # Import OTP service
        from email_otp_service import otp_service
        
        # Send OTP
        success, message = otp_service.send_and_store_otp(email, purpose)
        
        if success:
            return jsonify({
                'success': True, 
                'message': message,
                'redirect': f'/admin/verify_otp?email={email}&purpose={purpose}'
            })
        else:
            return jsonify({'success': False, 'message': message}), 400
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/verify_otp', methods=['GET', 'POST'])
def admin_verify_otp():
    if session.get('role') != 'admin': 
        return redirect('/admin/login')
    
    if request.method == 'GET':
        email = request.args.get('email')
        purpose = request.args.get('purpose')
        
        if not email or not purpose:
            return redirect('/admin/profile')
            
        return render_template('admin_otp_verification.html', email=email, purpose=purpose)
    
    elif request.method == 'POST':
        print(f"DEBUG: OTP verification POST request received")
        print(f"DEBUG: Form data: {dict(request.form)}")
        
        email = request.form.get('email')
        purpose = request.form.get('purpose')
        otp = request.form.get('otp')
        
        print(f"DEBUG: Extracted - Email: {email}, Purpose: {purpose}, OTP: {otp}")
        
        if not email or not purpose or not otp:
            print(f"DEBUG: Missing parameters detected")
            return jsonify({'success': False, 'message': 'Missing required parameters'}), 400
        
        # Import OTP service
        from email_otp_service import otp_service
        
        # Verify OTP
        success, message = otp_service.verify_otp(email, otp, purpose)
        
        print(f"DEBUG: OTP verification result: {success} - {message}")
        
        if success:
            if purpose == 'email_change':
                # Store email change in session for final confirmation
                session['pending_email_change'] = email
                redirect_url = f'/admin/profile?purpose=email_change&email={email}&verified=true'
                print(f"DEBUG: Redirecting to: {redirect_url}")
                return jsonify({
                    'success': True, 
                    'message': 'OTP verified successfully. You can now update your email.',
                    'redirect': redirect_url
                })
            elif purpose == 'password_change':
                # Store password change permission in session
                session['can_change_password'] = True
                redirect_url = f'/admin/profile?purpose=password_change&email={email}&verified=true'
                print(f"DEBUG: Redirecting to: {redirect_url}")
                return jsonify({
                    'success': True, 
                    'message': 'OTP verified successfully. You can now update your password.',
                    'redirect': redirect_url
                })
        else:
            print(f"DEBUG: OTP verification failed")
            return jsonify({'success': False, 'message': message}), 400

@app.route('/admin/resend_otp', methods=['POST'])
def admin_resend_otp():
    if session.get('role') != 'admin': 
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    try:
        email = request.form.get('email')
        purpose = request.form.get('purpose')
        
        if not email or not purpose:
            return jsonify({'success': False, 'message': 'Missing required parameters'}), 400
        
        # Import OTP service
        from email_otp_service import otp_service
        
        # Send OTP
        success, message = otp_service.send_and_store_otp(email, purpose)
        
        if success:
            return jsonify({'success': True, 'message': message})
        else:
            return jsonify({'success': False, 'message': message}), 400
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/update_email', methods=['POST'])
def admin_update_email():
    if session.get('role') != 'admin': 
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    try:
        # Check if OTP verification was completed
        if 'pending_email_change' not in session:
            return jsonify({'success': False, 'message': 'OTP verification required'}), 400
        
        new_email = request.form.get('new_email')
        current_email = request.form.get('email')
        
        if not new_email or not current_email:
            return jsonify({'success': False, 'message': 'Missing required parameters'}), 400
        
        # Get admin user
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            return jsonify({'success': False, 'message': 'Admin not found'}), 404
        
        # Validate new email
        if new_email == admin.email:
            return jsonify({'success': False, 'message': 'New email must be different from current email'}), 400
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=new_email).first()
        if existing_user:
            return jsonify({'success': False, 'message': 'Email already exists'}), 400
        
        # Update email
        admin.email = new_email
        db.session.commit()
        
        # Clear session
        session.pop('pending_email_change', None)
        
        return jsonify({
            'success': True, 
            'message': 'Email updated successfully',
            'redirect': '/admin/profile'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/update_password', methods=['POST'])
def admin_update_password():
    if session.get('role') != 'admin': 
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    try:
        # Check if OTP verification was completed
        if session.get('can_change_password') != True:
            return jsonify({'success': False, 'message': 'OTP verification required'}), 400
        
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        email = request.form.get('email')
        
        if not new_password or not confirm_password:
            return jsonify({'success': False, 'message': 'Missing required parameters'}), 400
        
        # Validate passwords match
        if new_password != confirm_password:
            return jsonify({'success': False, 'message': 'Passwords do not match'}), 400
        
        # Validate password strength
        if len(new_password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters long'}), 400
        
        # Get admin user
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            return jsonify({'success': False, 'message': 'Admin not found'}), 404
        
        # Update password
        admin.password = new_password
        db.session.commit()
        
        # Clear session
        session.pop('can_change_password', None)
        
        return jsonify({
            'success': True, 
            'message': 'Password updated successfully',
            'redirect': '/admin/profile'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/add_department', methods=['POST'])
def admin_add_department():
    if session.get('role') != 'admin': 
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        dept_name = data.get('name', '').strip()
        dept_keywords = data.get('keywords', '').strip()
        dept_description = data.get('description', '').strip()
        
        if not dept_name:
            return jsonify({'success': False, 'message': 'Department name is required'}), 400
        
        # Check if department already exists
        existing_dept = StaffDepartment.query.filter_by(name=dept_name).first()
        if existing_dept:
            return jsonify({'success': False, 'message': 'Department already exists'}), 400
        
        # Create new department
        new_department = StaffDepartment(
            name=dept_name,
            description=dept_description,
            keywords=dept_keywords  # Store keywords even though we don't use them in classification
        )
        
        db.session.add(new_department)
        db.session.commit()
        
        # For logic-based system, new departments will work automatically
        # since the classifier uses hardcoded list, but we can print confirmation
        print(f"✅ Department '{dept_name}' added successfully to database")
        print(f"📝 Description: {dept_description}")
        print(f"🔑 Keywords: {dept_keywords}")
        
        return jsonify({'success': True, 'message': f'Department "{dept_name}" added successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

def update_ai_classifier_with_new_department(dept_name, keywords):
    """Update AI classifier to include new department"""
    try:
        # Import the classifier
        from ai_classifier import AIComplaintClassifier
        
        # Get the classifier instance
        classifier = AIComplaintClassifier()
        
        # Add new department to keywords
        if keywords:
            keyword_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]
            classifier.KEYWORDS[dept_name] = keyword_list
            
            # Update training data with new department
            for kw in keyword_list:
                # Add training examples for new keywords
                training_text = f"I have a problem with {kw}. Please help me with {kw} issue."
                classifier.training_data.append([training_text, dept_name])
            
            # Retrain the model with updated keywords
            classifier.train_model()
            
            print(f"✅ AI Classifier updated with new department: {dept_name}")
            print(f"📝 Added {len(keyword_list)} keywords: {', '.join(keyword_list)}")
        
    except Exception as e:
        print(f"❌ Error updating AI classifier: {str(e)}")

def refresh_ai_classifier():
    """Refresh AI classifier with latest departments from database"""
    try:
        from ai_classifier import AIComplaintClassifier
        
        # Create new classifier instance
        classifier = AIComplaintClassifier()
        
        # Load departments from database again
        classifier.load_departments_from_database()
        
        # Retrain model
        classifier.train_model()
        
        print("✅ AI Classifier refreshed with latest departments")
        
    except Exception as e:
        print(f"❌ Error refreshing AI classifier: {str(e)}")

@app.route('/admin/view_staff')
def admin_view_staff():
    if session.get('role') != 'admin': return redirect('/')
    
    staff_members = User.query.filter_by(role='staff').all()
    
    print("=== CURRENT STAFF MEMBERS ===")
    for staff in staff_members:
        print(f"ID: {staff.id}, Username: {staff.username}, Department: {staff.department}")
    print("=== END STAFF LIST ===")
    
    return render_template('admin_view_staff.html', staff_members=staff_members)

@app.route('/admin/delete_staff/<int:staff_id>', methods=['POST'])
def admin_delete_staff(staff_id):
    if session.get('role') != 'admin': return redirect('/admin/login')
    
    staff = User.query.get_or_404(staff_id)
    
    # Allow deletion even if staff has assigned complaints
    # Staff will be removed and complaints will be unassigned
    assigned_complaints = Complaint.query.filter_by(assigned_staff_id=staff_id).all()
    
    # Unassign all complaints from this staff
    for complaint in assigned_complaints:
        complaint.assigned_staff_id = None
        complaint.status = 'Pending'  # Reset status to pending
        complaint.updated_at = datetime.utcnow()
    
    # Delete the staff member
    db.session.delete(staff)
    db.session.commit()
    
    flash(f'Staff member "{staff.username}" deleted successfully. {len(assigned_complaints)} complaints unassigned.')
    
    return redirect('/admin/view_staff')

@app.route('/admin/force_remove_department/<int:dept_id>')
def force_remove_department(dept_id):
    if session.get('role') != 'admin': return redirect('/')
    
    try:
        department = StaffDepartment.query.get(dept_id)
        if department:
            dept_name = department.name
            db.session.delete(department)
            db.session.commit()
            flash(f'Department "{dept_name}" force deleted successfully!')
        else:
            flash('Department not found')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting department: {str(e)}')
    
    return redirect('/admin/register_staff')

@app.route('/admin/test_remove_department/<int:dept_id>')
def test_remove_department(dept_id):
    if session.get('role') != 'admin': return redirect('/')
    
    department = StaffDepartment.query.get(dept_id)
    if not department:
        return f"Department with ID {dept_id} not found"
    
    return f"Found department: {department.name} (ID: {department.id})"

@app.route('/admin/remove_department/<int:dept_id>', methods=['GET', 'POST'])
def remove_department(dept_id):
    if session.get('role') != 'admin': return redirect('/')
    
    department = StaffDepartment.query.get_or_404(dept_id)
    
    # Check if any staff is using this department
    staff_using_dept = User.query.filter(User.department.like(f'%{department.name}%')).all()
    
    print(f"DEBUG: Trying to remove department: {department.name}")
    print(f"DEBUG: Staff using department: {len(staff_using_dept)}")
    for staff in staff_using_dept:
        print(f"DEBUG: Staff using dept - {staff.username}: {staff.department}")
    
    if staff_using_dept:
        flash(f'Cannot remove {department.name} - {len(staff_using_dept)} staff member(s) are using this department')
    else:
        db.session.delete(department)
        db.session.commit()
        flash(f'Department "{department.name}" removed successfully')
    
    return redirect('/admin/register_staff')

# ================= COMMON ROUTES =================
@app.route('/delete_complaint/<int:complaint_id>', methods=['POST'])
def delete_complaint(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    
    # Check permissions: admin can delete any, staff can delete any, students can only delete their own
    user_role = session.get('role')
    if user_role == "admin":
        pass  # Admin can delete any complaint
    elif user_role == "staff":
        pass  # Staff can delete any complaint
    elif user_role == "student":
        # Students can only delete their own complaints
        if complaint.user_id != session.get('user_id'):
            flash('You can only delete your own complaints!')
            return redirect('/student/home')
    else:
        return redirect('/')
    
    try:
        # Delete related notifications first
        Notification.query.filter_by(complaint_id=complaint_id).delete()
        
        # Delete complaint
        db.session.delete(complaint)
        db.session.commit()
        
        flash(f'Complaint #{complaint_id} deleted successfully!')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting complaint: {str(e)}')
    
    # Redirect based on user role
    if user_role == 'admin':
        return redirect('/admin/dashboard')
    elif user_role == 'staff':
        return redirect('/staff/dashboard')
    else:
        return redirect('/student/home')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)