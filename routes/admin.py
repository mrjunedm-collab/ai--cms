from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Complaint, StaffDepartment
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()
    stats = {
        'total': Complaint.query.count(),
        'pending': Complaint.query.filter_by(status='Pending').count(),
        'resolved': Complaint.query.filter_by(status='Resolved').count()
    }
    return render_template('admin_dashboard.html', complaints=complaints, stats=stats)

@admin_bp.route('/manage_staff', methods=['GET', 'POST'])
@login_required
def manage_staff():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        dept = request.form.get('department') # Must match one of the 24 names
        
        new_staff = User(
            username=username,
            email=email,
            password=password,
            role='staff',
            department=dept
        )
        db.session.add(new_staff)
        db.session.commit()
        flash('Staff member added successfully.')
        
    staff_list = User.query.filter_by(role='staff').all()
    # Pass all 24 departments for the dropdown menu
    departments = [
        "Security", "Health Center", "Maintenance", "IT", "Sports", "Transportation", 
        "Hostel", "Cafeteria", "Examination", "Library", "Laboratory", "Teaching", 
        "Placement", "Research", "Legal", "Alumni", "International", "Event", 
        "Student Affairs", "Administration", "Finance", "Construction", "Gardening", "Sanitation"
    ]
    return render_template('admin_manage_staff.html', staff=staff_list, departments=departments)

@admin_bp.route('/resolve/<int:id>', methods=['POST'])
@login_required
def resolve_complaint(id):
    complaint = Complaint.query.get_or_404(id)
    complaint.status = 'Resolved'
    complaint.resolved_at = datetime.utcnow()
    db.session.commit()
    flash(f'Complaint #{id} resolved.')
    return redirect(url_for('admin.dashboard'))