"""
Logging utilities for College Complaint Management System
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime

def setup_logging(app):
    """Setup application logging"""
    
    # Create logs directory if it doesn't exist
    if not app.debug and not app.testing:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        # File handler for application logs
        file_handler = RotatingFileHandler(
            'logs/college_complaints.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        # Error log handler
        error_handler = RotatingFileHandler(
            'logs/error.log',
            maxBytes=10240000,  # 10MB
            backupCount=5
        )
        error_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        error_handler.setLevel(logging.ERROR)
        app.logger.addHandler(error_handler)
        
        # Access log handler
        access_handler = RotatingFileHandler(
            'logs/access.log',
            maxBytes=10240000,  # 10MB
            backupCount=5
        )
        access_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        access_handler.setLevel(logging.INFO)
        app.logger.addHandler(access_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('College Complaints System startup')

def log_user_action(user_id, action, details=None):
    """Log user actions for audit trail"""
    logger = logging.getLogger('user_actions')
    
    if not logger.handlers:
        # Create user action log handler
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        handler = RotatingFileHandler(
            'logs/user_actions.log',
            maxBytes=10240000,
            backupCount=10
        )
        handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s'
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    log_message = f"User {user_id}: {action}"
    if details:
        log_message += f" | Details: {details}"
    
    logger.info(log_message)

def log_complaint_action(complaint_id, action, user_id=None, details=None):
    """Log complaint-related actions"""
    logger = logging.getLogger('complaint_actions')
    
    if not logger.handlers:
        # Create complaint action log handler
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        handler = RotatingFileHandler(
            'logs/complaint_actions.log',
            maxBytes=10240000,
            backupCount=10
        )
        handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s'
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    log_message = f"Complaint {complaint_id}: {action}"
    if user_id:
        log_message += f" | User: {user_id}"
    if details:
        log_message += f" | Details: {details}"
    
    logger.info(log_message)

def log_error(error, context=None):
    """Log errors with context"""
    logger = logging.getLogger('errors')
    
    if not logger.handlers:
        # Create error log handler
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        handler = RotatingFileHandler(
            'logs/errors.log',
            maxBytes=10240000,
            backupCount=5
        )
        handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.ERROR)
    
    log_message = f"Error: {str(error)}"
    if context:
        log_message += f" | Context: {context}"
    
    logger.error(log_message)

def log_firebase_notification(user_id, notification_type, status, details=None):
    """Log Firebase notification attempts"""
    logger = logging.getLogger('firebase_notifications')
    
    if not logger.handlers:
        # Create Firebase notification log handler
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        handler = RotatingFileHandler(
            'logs/firebase_notifications.log',
            maxBytes=10240000,
            backupCount=5
        )
        handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s'
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    log_message = f"Firebase notification to {user_id}: {notification_type} - {status}"
    if details:
        log_message += f" | Details: {details}"
    
    logger.info(log_message)
