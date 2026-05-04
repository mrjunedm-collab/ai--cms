from flask import Blueprint, render_template, redirect, url_for, flash, session
from flask_login import login_required, current_user
from models import User, Complaint, StaffDepartment
from datetime import datetime

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page - accessible to all"""
    return render_template('home_material.html')

@main_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@main_bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')

@main_bp.route('/logout')
def logout():
    """Logout user and clear session"""
    session.clear()
    flash('You have been logged out successfully.')
    return redirect(url_for('main.index'))

@main_bp.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return {'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()}, 200
