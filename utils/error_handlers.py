"""
Error handlers for College Complaint Management System
"""

from flask import render_template, request, jsonify, current_app
from werkzeug.exceptions import HTTPException
import logging
from utils.logger import log_error

def register_error_handlers(app):
    """Register custom error handlers"""
    
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 Not Found errors"""
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Resource not found'}), 404
        
        log_error(error, f"404 - Path: {request.path}")
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server Error"""
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Internal server error'}), 500
        
        log_error(error, f"500 - Path: {request.path}")
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(403)
    def forbidden_error(error):
        """Handle 403 Forbidden errors"""
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Access forbidden'}), 403
        
        log_error(error, f"403 - Path: {request.path}")
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(401)
    def unauthorized_error(error):
        """Handle 401 Unauthorized errors"""
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Unauthorized access'}), 401
        
        log_error(error, f"401 - Path: {request.path}")
        return render_template('errors/401.html'), 401
    
    @app.errorhandler(400)
    def bad_request_error(error):
        """Handle 400 Bad Request errors"""
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Bad request'}), 400
        
        log_error(error, f"400 - Path: {request.path}")
        return render_template('errors/400.html'), 400
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """Handle all other exceptions"""
        if isinstance(error, HTTPException):
            return error
        
        # Log the error
        current_app.logger.error(f"Unhandled exception: {str(error)}")
        log_error(error, f"Exception - Path: {request.path}")
        
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Internal server error'}), 500
        
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(413)
    def too_large(error):
        """Handle 413 Request Entity Too Large errors"""
        if request.path.startswith('/api/'):
            return jsonify({'error': 'File too large'}), 413
        
        log_error(error, f"413 - Path: {request.path}")
        return render_template('errors/413.html'), 413
