// Firebase Cloud Messaging Integration
class FirebaseManager {
    constructor() {
        this.apiKey = 'YOUR_FIREBASE_API_KEY'; // Replace with actual Firebase API key
        this.messaging = null;
        this.token = null;
        this.isSupported = false;
    }

    // Initialize Firebase
    async initialize() {
        try {
            // Check if Firebase is supported
            if ('serviceWorker' in navigator && 'PushManager' in window) {
                this.isSupported = true;
                console.log('Firebase is supported');
                
                // Initialize Firebase (would normally use actual Firebase SDK)
                await this.requestPermission();
            } else {
                console.warn('Firebase is not supported in this browser');
                this.isSupported = false;
            }
        } catch (error) {
            console.error('Firebase initialization error:', error);
            this.isSupported = false;
        }
    }

    // Request notification permission
    async requestPermission() {
        if (!this.isSupported) {
            return null;
        }

        try {
            const permission = await Notification.requestPermission();
            
            if (permission === 'granted') {
                console.log('Notification permission granted');
                return await this.getToken();
            } else {
                console.warn('Notification permission denied');
                return null;
            }
        } catch (error) {
            console.error('Error requesting notification permission:', error);
            return null;
        }
    }

    // Get Firebase token
    async getToken() {
        if (!this.isSupported) {
            return this.generateMockToken();
        }

        try {
            // Mock implementation - replace with actual Firebase SDK
            const token = this.generateMockToken();
            this.token = token;
            
            // Save token to localStorage
            localStorage.setItem('firebase_token', token);
            
            return token;
        } catch (error) {
            console.error('Error getting Firebase token:', error);
            return null;
        }
    }

    // Generate mock token for testing
    generateMockToken() {
        const timestamp = Date.now();
        const random = Math.random().toString(36).substring(2, 15);
        return `mock_firebase_token_${timestamp}_${random}`;
    }

    // Send notification via Firebase
    async sendNotification(token, title, body, data = {}) {
        if (!this.isSupported) {
            console.warn('Firebase not supported, falling back to local notification');
            this.showLocalNotification(title, body);
            return false;
        }

        try {
            // Mock implementation - replace with actual Firebase API call
            const notification = {
                to: token,
                notification: {
                    title: title,
                    body: body,
                    icon: '/static/images/icon-192x192.png',
                    click_action: data.clickAction || '/'
                },
                data: data
            };

            console.log('Sending Firebase notification:', notification);
            
            // In real implementation, you would send this to Firebase API
            // await fetch('https://fcm.googleapis.com/fcm/send', { ... });
            
            return true;
        } catch (error) {
            console.error('Error sending notification:', error);
            return false;
        }
    }

    // Show local notification as fallback
    showLocalNotification(title, body, options = {}) {
        if ('Notification' in window && Notification.permission === 'granted') {
            const notification = new Notification(title, {
                body: body,
                icon: '/static/images/icon-192x192.png',
                ...options
            });

            // Auto-close after 5 seconds
            setTimeout(() => {
                notification.close();
            }, 5000);

            return notification;
        }
        return null;
    }

    // Subscribe to topic
    async subscribeToTopic(topic) {
        if (!this.isSupported || !this.token) {
            console.warn('Cannot subscribe to topic: Firebase not supported or no token');
            return false;
        }

        try {
            console.log(`Subscribing to topic: ${topic}`);
            
            // Mock implementation - replace with actual Firebase subscription
            // In real implementation: await firebase.messaging().subscribeToTopic(topic);
            
            return true;
        } catch (error) {
            console.error('Error subscribing to topic:', error);
            return false;
        }
    }

    // Unsubscribe from topic
    async unsubscribeFromTopic(topic) {
        if (!this.isSupported || !this.token) {
            console.warn('Cannot unsubscribe from topic: Firebase not supported or no token');
            return false;
        }

        try {
            console.log(`Unsubscribing from topic: ${topic}`);
            
            // Mock implementation - replace with actual Firebase unsubscription
            // In real implementation: await firebase.messaging().unsubscribeFromTopic(topic);
            
            return true;
        } catch (error) {
            console.error('Error unsubscribing from topic:', error);
            return false;
        }
    }

    // Get current token
    getCurrentToken() {
        return this.token || localStorage.getItem('firebase_token');
    }

    // Clear token
    clearToken() {
        this.token = null;
        localStorage.removeItem('firebase_token');
    }

    // Check if notifications are supported
    isNotificationSupported() {
        return this.isSupported;
    }
}

// Notification System for Complaint Management
class NotificationSystem {
    constructor() {
        this.firebase = new FirebaseManager();
        this.userRole = null;
        this.userId = null;
    }

    // Initialize notification system
    async initialize(userRole, userId) {
        this.userRole = userRole;
        this.userId = userId;
        
        await this.firebase.initialize();
        
        if (this.firebase.isNotificationSupported()) {
            console.log('Notification system initialized for role:', userRole);
        }
    }

    // Send notification based on action and user role
    async sendNotification(action, data) {
        const notifications = this.getNotificationConfig(action, data);
        
        for (const notification of notifications) {
            if (notification.shouldSend) {
                await this.firebase.sendNotification(
                    notification.token,
                    notification.title,
                    notification.body,
                    notification.data
                );
            }
        }
    }

    // Get notification configuration based on action
    getNotificationConfig(action, data) {
        const configs = [];

        switch (action) {
            case 'student_submits_complaint':
                configs.push(
                    {
                        token: data.adminToken,
                        title: '🎓 New Complaint Submitted',
                        body: `Student submitted: ${data.topic}`,
                        data: { type: 'new_complaint', complaintId: data.complaintId },
                        shouldSend: !!data.adminToken
                    },
                    {
                        token: data.staffToken,
                        title: '📋 New Assignment',
                        body: `New complaint assigned: ${data.topic}`,
                        data: { type: 'new_assignment', complaintId: data.complaintId },
                        shouldSend: !!data.staffToken
                    }
                );
                break;

            case 'admin_updates_status':
                configs.push({
                    token: data.studentToken,
                    title: '📊 Status Update',
                    body: `Your complaint status: ${data.status}`,
                    data: { type: 'status_update', complaintId: data.complaintId, status: data.status },
                    shouldSend: !!data.studentToken && !data.isAnonymous
                });
                break;

            case 'staff_resolves_complaint':
                configs.push({
                    token: data.studentToken,
                    title: '✅ Complaint Resolved',
                    body: `Your complaint has been resolved: ${data.topic}`,
                    data: { type: 'resolved', complaintId: data.complaintId, resolution: data.resolution },
                    shouldSend: !!data.studentToken && !data.isAnonymous
                });
                break;

            case 'ai_assigns_complaint':
                configs.push({
                    token: data.staffToken,
                    title: '🤖 AI Assignment',
                    body: `AI assigned complaint: ${data.topic}`,
                    data: { type: 'ai_assignment', complaintId: data.complaintId, category: data.category },
                    shouldSend: !!data.staffToken
                });
                break;
        }

        return configs;
    }

    // Subscribe to role-based topics
    async subscribeToRoleTopics() {
        const topics = this.getRoleTopics();
        
        for (const topic of topics) {
            await this.firebase.subscribeToTopic(topic);
        }
    }

    // Get topics based on user role
    getRoleTopics() {
        switch (this.userRole) {
            case 'admin':
                return ['admin_updates', 'all_complaints'];
            case 'staff':
                return ['staff_assignments', 'department_updates'];
            case 'student':
                return ['student_updates', 'complaint_status'];
            default:
                return [];
        }
    }
}

// Global notification manager
let notificationManager = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', async function() {
    // Get user role from session or page context
    const userRole = document.body.dataset.userRole || 'guest';
    const userId = document.body.dataset.userId || null;
    
    if (userRole !== 'guest') {
        notificationManager = new NotificationSystem();
        await notificationManager.initialize(userRole, userId);
        await notificationManager.subscribeToRoleTopics();
    }
});

// Export for global access
window.FirebaseManager = FirebaseManager;
window.NotificationSystem = NotificationSystem;
window.notificationManager = notificationManager;
