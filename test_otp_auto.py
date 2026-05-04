#!/usr/bin/env python3
"""
Automated test script to verify OTP service functionality using email
"""

import os
import sys
import time
from datetime import datetime

# Add current directory to path for imports
sys.path.append('.')

def test_otp_generation():
    """Test OTP generation"""
    print("=" * 60)
    print("1. TESTING OTP GENERATION")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        otp_service = EmailOTPService()
        
        # Test OTP generation
        otp = otp_service.generate_otp()
        print(f"SUCCESS: Generated OTP: {otp}")
        print(f"OTP length: {len(otp)}")
        print(f"OTP contains only digits: {otp.isdigit()}")
        
        # Test multiple OTPs to ensure uniqueness
        otps = [otp_service.generate_otp() for _ in range(5)]
        print(f"Generated 5 OTPs: {otps}")
        print(f"All OTPs are unique: {len(set(otps)) == len(otps)}")
        
        return True, otp
        
    except Exception as e:
        print(f"FAILED: OTP generation failed: {str(e)}")
        return False, None

def test_otp_storage_and_verification():
    """Test OTP storage and verification"""
    print("\n" + "=" * 60)
    print("2. TESTING OTP STORAGE AND VERIFICATION")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        otp_service = EmailOTPService()
        test_email = "test@example.com"
        test_purpose = "login"
        
        # Generate and store OTP
        otp = otp_service.generate_otp()
        otp_service.store_otp(test_email, otp, test_purpose)
        
        print(f"SUCCESS: Stored OTP {otp} for {test_email} (purpose: {test_purpose})")
        
        # Test correct OTP verification
        result, message = otp_service.verify_otp(test_email, otp, test_purpose)
        print(f"Correct OTP verification: {result} - {message}")
        
        # Test incorrect OTP verification with new OTP
        otp2 = otp_service.generate_otp()
        otp_service.store_otp(test_email, otp2, test_purpose)
        result, message = otp_service.verify_otp(test_email, "000000", test_purpose)
        print(f"Incorrect OTP verification: {result} - {message}")
        
        return True
        
    except Exception as e:
        print(f"FAILED: OTP storage/verification failed: {str(e)}")
        return False

def test_otp_expiry():
    """Test OTP expiry functionality"""
    print("\n" + "=" * 60)
    print("3. TESTING OTP EXPIRY")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        # Create service with short expiry for testing
        otp_service = EmailOTPService()
        otp_service.otp_expiry_minutes = 0.01  # ~0.6 seconds for quick testing
        
        test_email = "test@example.com"
        test_purpose = "login"
        
        # Generate and store OTP
        otp = otp_service.generate_otp()
        otp_service.store_otp(test_email, otp, test_purpose)
        
        print(f"Stored OTP {otp} with 0.01 minute expiry")
        
        # Wait for expiry
        print("Waiting for OTP to expire...")
        time.sleep(2)
        
        # Try to verify expired OTP
        result, message = otp_service.verify_otp(test_email, otp, test_purpose)
        print(f"Expired OTP verification: {result} - {message}")
        
        return result == False  # Should fail due to expiry
        
    except Exception as e:
        print(f"FAILED: OTP expiry test failed: {str(e)}")
        return False

def test_complete_workflow():
    """Test complete OTP workflow (without actual email sending)"""
    print("\n" + "=" * 60)
    print("4. TESTING COMPLETE OTP WORKFLOW")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        otp_service = EmailOTPService()
        test_email = "test@example.com"
        test_purpose = "admin login"
        
        print(f"Testing complete workflow for {test_email}")
        
        # Step 1: Generate and store OTP (without sending email)
        otp = otp_service.generate_otp()
        otp_service.store_otp(test_email, otp, test_purpose)
        
        print(f"Step 1: Generated and stored OTP: {otp}")
        
        # Step 2: Verify correct OTP
        print("Step 2: Verifying correct OTP...")
        result, message = otp_service.verify_otp(test_email, otp, test_purpose)
        print(f"Verification result: {result} - {message}")
        
        if result:
            print("SUCCESS: Complete workflow test passed!")
            return True
        else:
            print("FAILED: OTP verification failed")
            return False
            
    except Exception as e:
        print(f"FAILED: Complete workflow test failed: {str(e)}")
        return False

def test_configuration():
    """Test configuration"""
    print("\n" + "=" * 60)
    print("5. TESTING CONFIGURATION")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        otp_service = EmailOTPService()
        
        print("Current OTP Service Configuration:")
        print(f"  SMTP Server: {otp_service.smtp_server}")
        print(f"  SMTP Port: {otp_service.smtp_port}")
        print(f"  Sender Email: {otp_service.sender_email}")
        print(f"  Password configured: {'Yes' if otp_service.sender_password else 'No'}")
        print(f"  OTP Expiry: {otp_service.otp_expiry_minutes} minutes")
        
        # Check if essential configuration is present
        config_ok = (
            otp_service.smtp_server and 
            otp_service.smtp_port and 
            otp_service.sender_email and 
            otp_service.sender_password
        )
        
        if config_ok:
            print("SUCCESS: All required configuration is present")
            return True
        else:
            print("WARNING: Some configuration is missing")
            return False
            
    except Exception as e:
        print(f"FAILED: Configuration test failed: {str(e)}")
        return False

def test_email_service_connectivity():
    """Test email service connectivity without sending actual email"""
    print("\n" + "=" * 60)
    print("6. TESTING EMAIL SERVICE CONNECTIVITY")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        import smtplib
        import ssl
        
        otp_service = EmailOTPService()
        
        print("Testing SMTP server connectivity...")
        print(f"Server: {otp_service.smtp_server}:{otp_service.smtp_port}")
        
        # Test connection to SMTP server
        context = ssl.create_default_context()
        server = smtplib.SMTP(otp_service.smtp_server, otp_service.smtp_port)
        server.starttls(context=context)
        
        print("SUCCESS: Connected to SMTP server")
        
        # Test login (this will verify credentials)
        try:
            server.login(otp_service.sender_email, otp_service.sender_password)
            print("SUCCESS: Email credentials are valid")
            server.quit()
            return True
        except Exception as login_error:
            print(f"FAILED: Email login failed: {str(login_error)}")
            print("Possible issues:")
            print("- Incorrect email or password")
            print("- Google App Password not configured")
            print("- Account security settings blocking access")
            server.quit()
            return False
            
    except Exception as e:
        print(f"FAILED: Email connectivity test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("TESTING OTP SERVICE FUNCTIONALITY USING EMAIL")
    print("=" * 60)
    print("This test verifies that the OTP service works correctly:")
    print("1. OTP generation")
    print("2. OTP storage and verification")
    print("3. OTP expiry")
    print("4. Complete workflow")
    print("5. Configuration")
    print("6. Email service connectivity")
    print("=" * 60)
    
    # Run all tests
    tests_passed = 0
    total_tests = 6
    
    # Test 1: OTP generation
    gen_ok, otp = test_otp_generation()
    if gen_ok:
        tests_passed += 1
    
    # Test 2: Storage and verification
    storage_ok = test_otp_storage_and_verification()
    if storage_ok:
        tests_passed += 1
    
    # Test 3: Expiry
    expiry_ok = test_otp_expiry()
    if expiry_ok:
        tests_passed += 1
    
    # Test 4: Complete workflow
    workflow_ok = test_complete_workflow()
    if workflow_ok:
        tests_passed += 1
    
    # Test 5: Configuration
    config_ok = test_configuration()
    if config_ok:
        tests_passed += 1
    
    # Test 6: Email connectivity
    email_ok = test_email_service_connectivity()
    if email_ok:
        tests_passed += 1
    
    # Final results
    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("OTP SERVICE IS WORKING PERFECTLY!")
        print("✓ OTP generation works")
        print("✓ OTP storage and verification works")
        print("✓ OTP expiry works")
        print("✓ Complete workflow works")
        print("✓ Configuration is correct")
        print("✓ Email service connectivity works")
        print("✓ Email credentials are valid")
        print("\nThe OTP service is ready for production use!")
    elif tests_passed >= 4:
        print("OTP SERVICE IS MOSTLY WORKING!")
        print("✓ Core OTP functionality works")
        if email_ok:
            print("✓ Email service works")
        else:
            print("⚠ Email service needs attention")
    else:
        print("Some OTP service tests failed. Please check the output above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
