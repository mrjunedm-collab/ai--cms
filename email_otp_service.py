import smtplib
import random
import string
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import ssl

class EmailOTPService:
    def __init__(self):
        # Google App Account credentials (matching .env.example)
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = "aicomplaintmanagement@gmail.com"  # Updated to match .env.example
        self.sender_password = "ohjb ipqv uhbf ngsw"  # Updated to match .env.example
        self.otp_expiry_minutes = 10
        self.otp_store = {}  # In production, use database or Redis
    
    def generate_otp(self, length=6):
        """Generate a random OTP"""
        return ''.join(random.choices(string.digits, k=length))
    
    def send_otp_email(self, recipient_email, otp, purpose):
        """Send OTP email using Google App Account"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = f"AI Complaint System - OTP for {purpose}"
            message["From"] = self.sender_email
            message["To"] = recipient_email
            
            # HTML email content
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; margin: 0; padding: 20px; }}
                    .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.1); }}
                    .header {{ text-align: center; color: #333; margin-bottom: 30px; }}
                    .otp-code {{ font-size: 36px; font-weight: bold; color: #007bff; text-align: center; margin: 20px 0; padding: 20px; background-color: #f8f9fa; border-radius: 5px; letter-spacing: 5px; }}
                    .footer {{ text-align: center; color: #666; font-size: 14px; margin-top: 30px; }}
                    .warning {{ color: #dc3545; font-weight: bold; text-align: center; margin: 15px 0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h2>AI Complaint Management System</h2>
                        <h3>One-Time Password (OTP) Verification</h3>
                    </div>
                    
                    <p>Hello Admin,</p>
                    <p>You have requested to {purpose.lower()}. Please use the following OTP to proceed:</p>
                    
                    <div class="otp-code">{otp}</div>
                    
                    <p><strong>Important:</strong></p>
                    <ul>
                        <li>This OTP will expire in {self.otp_expiry_minutes} minutes</li>
                        <li>Do not share this OTP with anyone</li>
                        <li>If you didn't request this, please ignore this email</li>
                    </ul>
                    
                    <div class="warning">
                        For security reasons, never share your OTP with anyone.
                    </div>
                    
                    <div class="footer">
                        <p>Thank you for using AI Complaint Management System</p>
                        <p>This is an automated message. Please do not reply to this email.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Attach HTML content
            message.attach(MIMEText(html_content, "html"))
            
            # Create SMTP session
            context = ssl.create_default_context()
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls(context=context)
            
            # Login and send email
            server.login(self.sender_email, self.sender_password)
            server.sendmail(self.sender_email, recipient_email, message.as_string())
            server.quit()
            
            return True
            
        except Exception as e:
            print(f"Error sending OTP email: {e}")
            return False
    
    def store_otp(self, email, otp, purpose):
        """Store OTP with expiry time"""
        expiry_time = datetime.now() + timedelta(minutes=self.otp_expiry_minutes)
        self.otp_store[f"{email}_{purpose}"] = {
            'otp': otp,
            'expiry': expiry_time,
            'attempts': 0
        }
    
    def verify_otp(self, email, otp, purpose):
        """Verify OTP"""
        key = f"{email}_{purpose}"
        
        if key not in self.otp_store:
            return False, "OTP not found. Please request a new OTP."
        
        stored_data = self.otp_store[key]
        
        # Check expiry
        if datetime.now() > stored_data['expiry']:
            del self.otp_store[key]
            return False, "OTP has expired. Please request a new OTP."
        
        # Check attempts
        if stored_data['attempts'] >= 3:
            del self.otp_store[key]
            return False, "Too many failed attempts. Please request a new OTP."
        
        # Verify OTP
        if stored_data['otp'] == otp:
            del self.otp_store[key]  # Remove OTP after successful verification
            return True, "OTP verified successfully."
        else:
            stored_data['attempts'] += 1
            remaining_attempts = 3 - stored_data['attempts']
            return False, f"Invalid OTP. {remaining_attempts} attempts remaining."
    
    def send_and_store_otp(self, email, purpose):
        """Send OTP and store it"""
        otp = self.generate_otp()
        
        # Store OTP first
        self.store_otp(email, otp, purpose)
        
        # Send email
        if self.send_otp_email(email, otp, purpose):
            print(f"OTP sent successfully to {email} for {purpose}")
            return True, "OTP sent successfully to your email."
        else:
            # Remove OTP if email failed
            key = f"{email}_{purpose}"
            if key in self.otp_store:
                del self.otp_store[key]
            print(f"Failed to send OTP to {email} for {purpose}")
            return False, "Failed to send OTP. Please try again."

# Global OTP service instance
otp_service = EmailOTPService()
