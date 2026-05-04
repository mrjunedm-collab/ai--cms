"""
Department-based complaint assignment system
Routes complaints to appropriate staff based on department specialization
"""

from models import User, Complaint
from firebase_notifications import send_firebase_notification
from utils.logger import log_complaint_action, log_firebase_notification
import random

def assign_complaint_to_department(category, complaint_id):
    """
    Assign complaint to staff based on department category
    Uses database logic to approach department and store complaint
    """
    
    # Step 1: Find the department in database
    from models import StaffDepartment
    department = StaffDepartment.query.filter_by(name=category).first()
    
    if not department:
        print(f"Department '{category}' not found in database")
        return None
    
    print(f"🏢 Approaching department: {department.name}")
    
    # Step 2: Find all active staff who handle this department
    staff_members = User.query.filter(
        User.role == 'staff',
        User.department.like(f'%{category}%'),
        User.is_active == True
    ).all()
    
    if not staff_members:
        print(f"No staff found for department: {category}")
        return None
    
    print(f"👥 Found {len(staff_members)} staff members for {category} department")
    
    # Step 3: Implement round-robin assignment for multiple staff in same department
    # Get the staff member with the least assigned complaints
    selected_staff = None
    min_assigned = float('inf')
    
    for staff in staff_members:
        assigned_count = Complaint.query.filter_by(assigned_staff_id=staff.id).count()
        if assigned_count < min_assigned:
            min_assigned = assigned_count
            selected_staff = staff
    
    if selected_staff:
        # Step 4: Store complaint assignment in database
        complaint = Complaint.query.get(complaint_id)
        if complaint:
            complaint.assigned_staff_id = selected_staff.id
            complaint.status = 'Processing'
            from models import db
            db.session.commit()
            print(f"💾 Complaint #{complaint_id} stored and assigned to {category} department")
        
        # Log the assignment
        log_complaint_action(
            complaint_id,
            'auto_assigned',
            details=f"Assigned to {selected_staff.username} ({selected_staff.department}) in {category} department"
        )
        
        print(f"🎯 Complaint #{complaint_id} ({category}) assigned to {selected_staff.username} ({selected_staff.department})")
        return selected_staff
    
    return None

def notify_department_staff(category, complaint_data):
    """
    Notify all staff in a department about a new complaint
    Uses database logic to approach department and send notifications
    """
    
    # Step 1: Find the department in database
    from models import StaffDepartment
    department = StaffDepartment.query.filter_by(name=category).first()
    
    if not department:
        print(f"Department '{category}' not found in database for notification")
        return 0
    
    print(f"📢 Notifying {category} department staff")
    
    # Step 2: Find all staff in the department
    staff_members = User.query.filter(
        User.role == 'staff',
        User.department.like(f'%{category}%'),
        User.is_active == True
    ).all()
    
    notifications_sent = 0
    
    for staff in staff_members:
        if staff.firebase_token:
            try:
                send_firebase_notification(
                    staff.firebase_token,
                    'staff',
                    'new_complaint_department',
                    {
                        **complaint_data,
                        'department': category,
                        'department_description': department.description,
                        'broadcast': True
                    }
                )
                
                log_firebase_notification(
                    staff.id,
                    'new_complaint_department',
                    'sent',
                    f"Department {category} notification sent"
                )
                
                notifications_sent += 1
                print(f"📱 Department notification sent to {staff.username} ({staff.department})")
                
            except Exception as e:
                log_firebase_notification(
                    staff.id,
                    'new_complaint_department',
                    'failed',
                    f"Error: {str(e)}"
                )
                print(f"❌ Failed to notify {staff.username}: {e}")
    
    print(f"📊 Sent {notifications_sent} notifications to {category} department staff")
    return notifications_sent

def get_department_stats():
    """
    Get statistics for each department
    """
    departments = [
        'Teaching', 'Sports', 'Event', 'Laboratory', 'Hostel',
        'Cafeteria', 'Library', 'Transportation', 'Infrastructure',
        'Technology', 'Administrative', 'Financial', 'Security',
        'Health', 'Other'
    ]
    
    stats = {}
    for dept in departments:
        staff_count = User.query.filter(
            User.role == 'staff',
            User.department.like(f'%{dept}%'),
            User.is_active == True
        ).count()
        
        complaint_count = Complaint.query.filter(
            Complaint.category == dept
        ).count()
        
        stats[dept] = {
            'staff_count': staff_count,
            'complaint_count': complaint_count
        }
    
    return stats

def get_staff_workload(staff_id):
    """
    Get workload statistics for a staff member
    """
    staff = User.query.get(staff_id)
    if not staff:
        return None
    
    # Get all complaints assigned to this staff
    assigned_complaints = Complaint.query.filter_by(assigned_staff_id=staff_id).all()
    
    # Calculate workload metrics
    total_assigned = len(assigned_complaints)
    pending_count = len([c for c in assigned_complaints if c.status == 'Pending'])
    processing_count = len([c for c in assigned_complaints if c.status == 'Processing'])
    resolved_count = len([c for c in assigned_complaints if c.status == 'Resolved'])
    
    # Get complaints by department
    departments = staff.department.split(', ') if staff.department else []
    dept_stats = {}
    for dept in departments:
        dept_complaints = [c for c in assigned_complaints if c.category == dept]
        dept_stats[dept] = {
            'total': len(dept_complaints),
            'pending': len([c for c in dept_complaints if c.status == 'Pending']),
            'processing': len([c for c in dept_complaints if c.status == 'Processing']),
            'resolved': len([c for c in dept_complaints if c.status == 'Resolved'])
        }
    
    return {
        'staff': staff,
        'total_assigned': total_assigned,
        'pending': pending_count,
        'processing': processing_count,
        'resolved': resolved_count,
        'departments': dept_stats
    }

def reassign_complaint_if_needed(complaint_id):
    """
    Reassign complaint if staff is unavailable or overloaded
    """
    complaint = Complaint.query.get(complaint_id)
    if not complaint:
        return False
    
    # Check if assigned staff is available
    if complaint.assigned_staff_id:
        assigned_staff = User.query.get(complaint.assigned_staff_id)
        
        # Reassign if staff is inactive or has too many pending complaints
        if assigned_staff and (not assigned_staff.is_active or 
            len(Complaint.query.filter_by(assigned_staff_id=assigned_staff.id, status='Pending').all()) > 10):
            
            # Find alternative staff
            alternative_staff = assign_complaint_to_department(complaint.category, complaint_id)
            
            if alternative_staff:
                # Update complaint assignment
                complaint.assigned_staff_id = alternative_staff.id
                complaint.status = 'Pending'
                complaint.updated_at = datetime.utcnow()
                
                from models import db
                db.session.commit()
                
                log_complaint_action(
                    complaint_id,
                    'reassigned',
                    details=f"Reassigned from {assigned_staff.username} to {alternative_staff.username}"
                )
                
                print(f"🔄 Complaint #{complaint_id} reassigned to {alternative_staff.username}")
                return True
    
    return False
