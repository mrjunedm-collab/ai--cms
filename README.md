# College Complaint Management System

A comprehensive AI-powered complaint management system for educational institutions with Firebase notifications and department-based routing.

## Features

### Core Functionality
- **AI-Powered Complaint Classification**: Automatic categorization and priority assignment
- **Department-Based Routing**: Complaints automatically assigned to relevant staff departments
- **Real-Time Notifications**: Firebase Cloud Messaging for instant updates
- **Multi-Role Access**: Student, Staff, and Admin interfaces
- **Anonymous Complaints**: Option for students to submit complaints anonymously

### Department Coverage
- Teaching, Sports, Events, Laboratory
- Hostel, Cafeteria, Library, Transportation
- Infrastructure, Technology, Administrative
- Financial, Security, Health, Other

### Security Features
- Role-based access control
- Admin-only staff registration
- Session management
- Firebase token authentication

## Quick Start

### Prerequisites
- Python 3.7+
- pip package manager
- Git

### Installation

#### Option 1: Automated Setup (Recommended)

**Windows:**
```bash
# Clone the repository
git clone <repository-url>
cd college-complaints

# Run the startup script
start.bat
```

**Linux/Mac:**
```bash
# Clone the repository
git clone <repository-url>
cd college-complaints

# Make the script executable
chmod +x start.sh

# Run the startup script
./start.sh
```

#### Option 2: Manual Setup

1. **Clone and Setup**
```bash
git clone <repository-url>
cd college-complaints

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

2. **Initialize Database**
```bash
python init_db.py
```

3. **Start Application**
```bash
python run.py
```

### Default Credentials

After running the setup script, you can use these default accounts:

| Role | Username | Password | Departments |
|------|----------|----------|-------------|
| Admin | admin | admin123 | All |
| Staff | teacher1 | staff123 | Teaching |
| Staff | sports1 | staff123 | Sports |
| Staff | multi_dept1 | staff123 | Teaching, Event, Laboratory |
| Student | student1 | student123 | - |

## Application Structure

```
college-complaints/
|-- app.py                 # Main application factory
|-- config.py              # Configuration settings
|-- run.py                 # Development server entry point
|-- wsgi.py                # Production WSGI entry point
|-- init_db.py            # Database initialization
|-- requirements.txt       # Python dependencies
|-- models/                # Database models
|   |-- __init__.py
|   |-- User.py
|   |-- Complaint.py
|   |-- StaffDepartment.py
|   |-- Notification.py
|-- routes/                # Flask blueprints
|   |-- __init__.py
|   |-- main.py
|   |-- student.py
|   |-- staff.py
|   |-- admin.py
|-- templates/             # HTML templates
|   |-- home_material.html
|   |-- student_*.html
|   |-- staff_*.html
|   |-- admin_*.html
|-- static/               # Static assets
|   |-- css/
|   |-- js/
|   |-- images/
|-- uploads/              # File uploads
|-- logs/                 # Application logs
|-- instance/             # Database files
```

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Flask Configuration
FLASK_CONFIG=development
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=sqlite:///instance/db.sqlite3

# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=noreply@college.edu

# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=firebase-credentials.json

# AI Model Configuration
AI_MODEL_PATH=models/complaint_classifier.pkl
```

### Production Configuration

For production deployment:

1. **Set environment variables:**
```env
FLASK_CONFIG=production
SECRET_KEY=your-production-secret-key
DATABASE_URL=postgresql://user:password@localhost/college_complaints
```

2. **Use production web server:**
```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```

## API Endpoints

### Student Routes
- `GET /` - Home page
- `POST /student/login` - Student login
- `POST /student/register` - Student registration
- `GET /student/home` - Student dashboard
- `POST /student/complaint` - Submit complaint
- `GET /student/status` - View complaint status

### Staff Routes
- `POST /staff/login` - Staff login
- `GET /staff/dashboard` - Staff dashboard (department-filtered)
- `POST /staff/accept/<id>` - Accept complaint
- `POST /staff/resolve/<id>` - Resolve complaint

### Admin Routes
- `POST /admin/login` - Admin login
- `GET /admin/dashboard` - Admin dashboard with AI insights
- `POST /admin/register-staff` - Register new staff
- `GET /admin/view/<id>` - View complaint details
- `POST /admin/update-category/<id>` - Update complaint category
- `POST /admin/resolve/<id>` - Resolve complaint

## Firebase Integration

### Setup
1. Create Firebase project
2. Download service account credentials
3. Save as `firebase-credentials.json`
4. Update environment variables

### Client-Side Integration
```javascript
// Initialize Firebase
import { initializeApp } from "firebase/app";
import { getToken } from "firebase/messaging";

const firebaseConfig = {
  // Your Firebase config
};

const app = initializeApp(firebaseConfig);

// Get FCM token
getToken(messaging, { vapidKey: "YOUR_VAPID_KEY" })
  .then((token) => {
    // Send token to server
    fetch('/student/login', {
      method: 'POST',
      body: JSON.stringify({ firebase_token: token })
    });
  });
```

## AI Model Integration

### Training the Classifier
```python
# Train new model
from ai_classifier import train_classifier

# Prepare training data
training_data = [
    {"text": "The projector in classroom 101 is not working", "category": "Teaching"},
    # ... more training examples
]

# Train and save model
train_classifier(training_data, save_path="models/complaint_classifier.pkl")
```

### Custom Categories
Add new complaint categories by:
1. Updating the category list in `ai_classifier.py`
2. Retraining the model with new data
3. Updating the department assignment logic

## Deployment

### Docker Deployment
```bash
# Build Docker image
docker build -t college-complaints .

# Run container
docker run -p 5000:5000 college-complaints
```

### Heroku Deployment
```bash
# Install Heroku CLI
heroku create your-app-name

# Set environment variables
heroku config:set FLASK_CONFIG=production
heroku config:set SECRET_KEY=your-secret-key

# Deploy
git push heroku main
```

### AWS EC2 Deployment
1. Launch EC2 instance
2. Install Docker and Docker Compose
3. Clone repository
4. Configure environment variables
5. Run with Docker Compose

## Monitoring and Logging

### Log Files
- `logs/college_complaints.log` - Application logs
- `logs/error.log` - Error logs
- `logs/access.log` - Access logs

### Health Check
```bash
curl http://localhost:5000/health
```

## Security Considerations

1. **Change Default Passwords**: Update all default credentials
2. **Environment Variables**: Store sensitive data in environment variables
3. **HTTPS**: Use SSL in production
4. **Database Security**: Use strong database passwords
5. **Firebase Security**: Secure Firebase project settings
6. **Input Validation**: All user inputs are validated
7. **Session Security**: Secure session configuration

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check database file permissions
   - Verify database URL in config

2. **Firebase Notifications Not Working**
   - Verify Firebase credentials file
   - Check Firebase project settings
   - Ensure client tokens are valid

3. **AI Classification Not Working**
   - Verify model file exists
   - Check training data quality
   - Ensure model is properly loaded

4. **Template Not Found**
   - Check template file paths
   - Verify template directory structure

### Debug Mode
Enable debug mode for detailed error messages:
```env
FLASK_CONFIG=development
DEBUG=True
```

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation

## Version History

- **v1.0.0** - Initial release with core functionality
- **v1.1.0** - Added Firebase notifications
- **v1.2.0** - Enhanced AI classification
- **v1.3.0** - Added department-based routing
- **v1.4.0** - Production deployment support
