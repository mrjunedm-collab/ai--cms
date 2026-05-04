from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models import User, Complaint
from firebase_notifications import send_firebase_notification
from datetime import datetime

staff_bp = Blueprint('staff', __name__)

@staff_bp.route('/login', methods=['GET', 'POST'])
def staff_login():
    """Staff login page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        firebase_token = request.form.get('firebase_token', '')
        
        user = User.query.filter_by(username=username, role='staff').first()
        
        if user and user.password == password:
            login_user(user)
            session['user'] = user.username
            session['role'] = user.role
            session['user_id'] = user.id
            
            # Update Firebase token if provided
            if firebase_token:
                user.firebase_token = firebase_token
                from models import db
                db.session.commit()
            
            return redirect(url_for('staff.dashboard'))
        else:
            flash('Invalid staff credentials')
    
    return render_template('staff_login.html')

@staff_bp.route('/dashboard')
@login_required
def dashboard():
    """Staff dashboard - shows only complaints from their assigned departments"""
    if current_user.role != 'staff':
        return redirect(url_for('main.index'))
    
    # Get staff's departments from their profile
    staff_departments = current_user.department.split(', ') if current_user.department else []
    
    # Get complaints assigned to this staff member OR from their departments
    complaints = Complaint.query.filter(
        db.or_(
            Complaint.assigned_staff_id == current_user.id,
            Complaint.category.in_(staff_departments)
        )
    ).order_by(Complaint.created_at.desc()).all()
    
    # Get statistics for this staff member
    total_complaints = len(complaints)
    pending_complaints = len([c for c in complaints if c.status == 'Pending'])
    processing_complaints = len([c for c in complaints if c.status == 'Processing'])
    resolved_complaints = len([c for c in complaints if c.status == 'Resolved'])
    
    # Get workload by department
    dept_stats = {}
    for dept in staff_departments:
        dept_complaints = [c for c in complaints if c.category == dept]
        dept_stats[dept] = {
            'total': len(dept_complaints),
            'pending': len([c for c in dept_complaints if c.status == 'Pending']),
            'processing': len([c for c in dept_complaints if c.status == 'Processing']),
            'resolved': len([c for c in dept_complaints if c.status == 'Resolved'])
        }
    
    # Log dashboard access
    from utils.logger import log_user_action
    log_user_action(
        current_user.id,
        'dashboard_accessed',
        details=f"Viewed {total_complaints} complaints from departments: {', '.join(staff_departments)}"
    )
    
    return render_template('staff_dashboard.html',
                         user=current_user,
                         complaints=complaints,
                         total_complaints=total_complaints,
                         pending_complaints=pending_complaints,
                         processing_complaints=processing_complaints,
                         resolved_complaints=resolved_complaints,
                         staff_departments=staff_departments,
                         dept_stats=dept_stats)

@staff_bp.route('/accept/<int:complaint_id>')
@login_required
def accept_complaint(complaint_id):
    """Accept a complaint and mark it as processing"""
    if current_user.role != 'staff':
        return redirect(url_for('main.index'))
    
    complaint = Complaint.query.get_or_404(complaint_id)
    
    # Check if staff can handle this complaint
    staff_departments = current_user.department.split(', ') if current_user.department else []
    if complaint.category not in staff_departments:
        flash('You are not authorized to handle complaints from this department.')
        return redirect(url_for('staff.dashboard'))
    
    # Update complaint status
    complaint.status = 'Processing'
    complaint.assigned_staff_id = current_user.id
    complaint.updated_at = datetime.utcnow()
    
    from models import db
    db.session.commit()
    
    # Send Firebase notification to student
    try:
        student = User.query.get(complaint.user_id)
        if student and student.firebase_token:
            notification_data = {
                'title': 'Complaint Processing',
                'body': f'Your complaint "{complaint.topic}" is now being processed by {current_user.username}',
                'click_action': f'/student/status/{complaint.id}',
                'data': {
                    'type': 'complaint_processing',
                    'complaint_id': str(complaint.id),
                    'staff_name': current_user.username
                }
            }
            
            send_firebase_notification(
                student.firebase_token,
                'student',
                'status_update',
                notification_data
            )
            
    except Exception as e:
        print(f"Firebase notification error: {e}")
    
    flash(f'Complaint #{complaint_id} accepted and is now being processed!')
    return redirect(url_for('staff.dashboard'))

@staff_bp.route('/resolve/<int:complaint_id>', methods=['GET', 'POST'])
@login_required
def resolve_complaint(complaint_id):
    """Resolve a complaint"""
    if current_user.role != 'staff':
        return redirect(url_for('main.index'))
    
    complaint = Complaint.query.get_or_404(complaint_id)
    
    # Check if staff can handle this complaint
    staff_departments = current_user.department.split(', ') if current_user.department else []
    if complaint.category not in staff_departments:
        flash('You are not authorized to resolve complaints from this department.')
        return redirect(url_for('staff.dashboard'))
    
    if request.method == 'POST':
        resolution_response = request.form.get('resolution_response', '')
        
        if resolution_response:
            # Update complaint status
            complaint.status = 'Resolved'
            complaint.admin_response = resolution_response
            complaint.resolved_at = datetime.utcnow()
            complaint.updated_at = datetime.utcnow()
            
            from models import db
            db.session.commit()
            
            # Send Firebase notifications
            try:
                # Notify student
                student = User.query.get(complaint.user_id)
                if student and student.firebase_token:
                    notification_data = {
                        'title': 'Complaint Resolved',
                        'body': f'Your complaint "{complaint.topic}" has been resolved by {current_user.username}',
                        'click_action': f'/student/status/{complaint.id}',
                        'data': {
                            'type': 'complaint_resolved',
                            'complaint_id': str(complaint.id),
                            'topic': complaint.topic,
                            'resolution': resolution_response[:100] + '...' if len(resolution_response) > 100 else resolution_response,
                            'staff_name': current_user.username
                        }
                    }
                    
                    send_firebase_notification(
                        student.firebase_token,
                        'student',
                        'status_update',
                        notification_data
                    )
                
                # Notify admin
                admin = User.query.filter_by(role='admin').first()
                if admin and admin.firebase_token:
                    notification_data = {
                        'title': 'Staff Resolved Complaint',
                        'body': f'{current_user.username} resolved complaint #{complaint.id}: {complaint.topic}',
                        'click_action': f'/admin/view/{complaint.id}',
                        'data': {
                            'type': 'staff_resolved',
                            'complaint_id': str(complaint.id),
                            'staff_name': current_user.username,
                            'category': complaint.category,
                            'topic': complaint.topic
                        }
                    }
                    
                    send_firebase_notification(
                        admin.firebase_token,
                        'admin',
                        'status_update',
                        notification_data
                    )
                
                flash(f'Complaint #{complaint_id} resolved successfully! Student and admin notified.')
                    
            except Exception as e:
                print(f"Firebase notification error: {e}")
                flash(f'Complaint #{complaint_id} resolved successfully! (Notification error: {str(e)})')
            
            return redirect(url_for('staff.dashboard'))
        else:
            flash('Please provide a resolution response.')
    
    return render_template('staff_resolve_complaint.html', complaint=complaint)
