import json
import requests
from datetime import datetime
import os

class FirebaseNotificationService:
    def __init__(self):
        # Firebase configuration (you'll need to set these up)
        self.firebase_api_key = os.getenv('FIREBASE_API_KEY', 'your_firebase_api_key_here')
        self.firebase_url = f"https://fcm.googleapis.com/fcm/send"
        self.headers = {
            'Authorization': f'key={self.firebase_api_key}',
            'Content-Type': 'application/json'
        }
    
    def send_notification(self, token, title, body, data=None):
        """Send push notification to a specific device"""
        try:
            payload = {
                'to': token,
                'notification': {
                    'title': title,
                    'body': body,
                    'sound': 'default',
                    'click_action': 'FLUTTER_NOTIFICATION_CLICK',
                    'icon': 'ic_notification'
                },
                'data': data or {},
                'priority': 'high',
                'time_to_live': 2419200  # 28 days in seconds
            }
            
            response = requests.post(
                self.firebase_url,
                headers=self.headers,
                data=json.dumps(payload)
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success', 0) > 0:
                    print(f"Notification sent successfully to {token}")
                    return True
                else:
                    print(f"Failed to send notification: {result}")
                    return False
            else:
                print(f"Firebase API error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"Error sending Firebase notification: {e}")
            return False
    
    def send_topic_notification(self, topic, title, body, data=None):
        """Send notification to a topic (multiple users)"""
        try:
            payload = {
                'to': f'/topics/{topic}',
                'notification': {
                    'title': title,
                    'body': body,
                    'sound': 'default',
                    'click_action': 'FLUTTER_NOTIFICATION_CLICK',
                    'icon': 'ic_notification'
                },
                'data': data or {},
                'priority': 'high'
            }
            
            response = requests.post(
                self.firebase_url,
                headers=self.headers,
                data=json.dumps(payload)
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"Topic notification sent to {topic}: {result}")
                return True
            else:
                print(f"Firebase topic error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"Error sending topic notification: {e}")
            return False
    
    def send_complaint_notification(self, user_token, user_role, complaint_data):
        """Send notification based on complaint submission"""
        if user_role == 'admin':
            title = "🔴 New Complaint Received"
            body = f"New {complaint_data.get('priority', 'Medium')} priority complaint: {complaint_data.get('topic', 'Unknown')}"
            data = {
                'type': 'new_complaint',
                'complaint_id': complaint_data.get('id'),
                'category': complaint_data.get('category'),
                'priority': complaint_data.get('priority')
            }
        elif user_role == 'staff':
            title = "📋 New Complaint Assigned"
            body = f"Complaint assigned: {complaint_data.get('topic', 'Unknown')}"
            data = {
                'type': 'assigned_complaint',
                'complaint_id': complaint_data.get('id'),
                'category': complaint_data.get('category'),
                'priority': complaint_data.get('priority')
            }
        else:  # student
            title = "✅ Complaint Submitted"
            body = f"Your complaint has been received: {complaint_data.get('topic', 'Unknown')}"
            data = {
                'type': 'complaint_submitted',
                'complaint_id': complaint_data.get('id'),
                'status': 'Pending'
            }
        
        return self.send_notification(user_token, title, body, data)
    
    def send_status_update_notification(self, user_token, user_role, complaint_data):
        """Send notification for status updates"""
        status = complaint_data.get('status', 'Unknown')
        
        if user_role == 'student':
            title = "📊 Complaint Status Update"
            body = f"Your complaint status: {status}"
            data = {
                'type': 'status_update',
                'complaint_id': complaint_data.get('id'),
                'status': status
            }
        else:  # admin or staff
            title = "🔄 Status Changed"
            body = f"Complaint status updated to: {status}"
            data = {
                'type': 'status_changed',
                'complaint_id': complaint_data.get('id'),
                'status': status
            }
        
        return self.send_notification(user_token, title, body, data)
    
    def send_resolved_notification(self, user_token, complaint_data):
        """Send notification when complaint is resolved"""
        title = "🎉 Complaint Resolved"
        body = f"Your complaint has been resolved: {complaint_data.get('topic', 'Unknown')}"
        data = {
            'type': 'resolved',
            'complaint_id': complaint_data.get('id'),
            'resolution': complaint_data.get('admin_response', '')
        }
        
        return self.send_notification(user_token, title, body, data)
    
    def broadcast_notification(self, title, body, data=None):
        """Send broadcast notification to all users"""
        return self.send_topic_notification('all_users', title, body, data)
    
    def send_admin_broadcast(self, message):
        """Send notification to all admins"""
        return self.send_topic_notification('admins', "🔔 Admin Alert", message)
    
    def send_staff_broadcast(self, department, message):
        """Send notification to staff in specific department"""
        return self.send_topic_notification(f'staff_{department}', f"📋 {department}", message)

# Global Firebase service instance
firebase_service = FirebaseNotificationService()

def send_firebase_notification(user_token, user_role, notification_type, complaint_data=None, message=None):
    """Main function to send Firebase notifications"""
    try:
        if notification_type == 'new_complaint':
            return firebase_service.send_complaint_notification(user_token, user_role, complaint_data)
        elif notification_type == 'status_update':
            return firebase_service.send_status_update_notification(user_token, user_role, complaint_data)
        elif notification_type == 'resolved':
            return firebase_service.send_resolved_notification(user_token, complaint_data)
        elif notification_type == 'broadcast':
            return firebase_service.broadcast_notification(message.get('title', ''), message.get('body', ''), message.get('data'))
        elif notification_type == 'admin_alert':
            return firebase_service.send_admin_broadcast(message)
        elif notification_type == 'staff_alert':
            return firebase_service.send_staff_broadcast(message.get('department', ''), message.get('message', ''))
        else:
            print(f"Unknown notification type: {notification_type}")
            return False
    except Exception as e:
        print(f"Error in Firebase notification: {e}")
        return False

def update_firebase_token(user_id, token):
    """Update user's Firebase token in database"""
    try:
        from models import User, db
        from app import app
        
        with app.app_context():
            user = User.query.get(user_id)
            if user:
                user.firebase_token = token
                db.session.commit()
                print(f"Updated Firebase token for user {user_id}")
                return True
    except Exception as e:
        print(f"Error updating Firebase token: {e}")
        return False
