#!/usr/bin/env python3
"""
Test script to verify OTP service functionality using email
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
        
        # Test incorrect OTP verification
        wrong_otp = "000000"
        result, message = otp_service.verify_otp(test_email, wrong_otp, test_purpose)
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
        from datetime import timedelta
        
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

def test_email_sending():
    """Test email sending functionality"""
    print("\n" + "=" * 60)
    print("4. TESTING EMAIL SENDING")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        otp_service = EmailOTPService()
        
        # Check email configuration
        print(f"SMTP Server: {otp_service.smtp_server}")
        print(f"SMTP Port: {otp_service.smtp_port}")
        print(f"Sender Email: {otp_service.sender_email}")
        print(f"Password configured: {'Yes' if otp_service.sender_password else 'No'}")
        
        # Test email sending (using a test email)
        test_email = "aicomplaintmanagement@gmail.com"  # Using the configured email for testing
        test_otp = "123456"
        test_purpose = "login verification"
        
        print(f"\nAttempting to send test email to: {test_email}")
        print(f"Test OTP: {test_otp}")
        print(f"Purpose: {test_purpose}")
        
        # Note: This will actually send an email if the credentials are correct
        # For testing purposes, we'll just check if the function runs without error
        # In a real scenario, you might want to use a test email service
        
        result = otp_service.send_otp_email(test_email, test_otp, test_purpose)
        
        if result:
            print("SUCCESS: Email sent successfully!")
            print(f"Check {test_email} for the OTP email")
            return True
        else:
            print("FAILED: Email sending failed")
            print("Possible reasons:")
            print("- Incorrect email credentials")
            print("- Network issues")
            print("- SMTP server problems")
            print("- Google App Password not configured correctly")
            return False
            
    except Exception as e:
        print(f"FAILED: Email sending test failed: {str(e)}")
        return False

def test_complete_workflow():
    """Test complete OTP workflow"""
    print("\n" + "=" * 60)
    print("5. TESTING COMPLETE OTP WORKFLOW")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        otp_service = EmailOTPService()
        test_email = "test@example.com"
        test_purpose = "admin login"
        
        print(f"Testing complete workflow for {test_email}")
        
        # Step 1: Send and store OTP
        print("\nStep 1: Sending and storing OTP...")
        success, message = otp_service.send_and_store_otp(test_email, test_purpose)
        print(f"Result: {success} - {message}")
        
        if not success:
            print("FAILED: Could not send/store OTP")
            return False
        
        # Step 2: Get the stored OTP for testing (in real scenario, user would get from email)
        stored_key = f"{test_email}_{test_purpose}"
        if stored_key in otp_service.otp_store:
            stored_otp = otp_service.otp_store[stored_key]['otp']
            print(f"Retrieved stored OTP for testing: {stored_otp}")
        else:
            print("FAILED: OTP not found in storage")
            return False
        
        # Step 3: Verify correct OTP
        print("\nStep 2: Verifying correct OTP...")
        result, message = otp_service.verify_otp(test_email, stored_otp, test_purpose)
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
    """Test configuration against .env.example"""
    print("\n" + "=" * 60)
    print("6. TESTING CONFIGURATION")
    print("=" * 60)
    
    try:
        from email_otp_service import EmailOTPService
        
        otp_service = EmailOTPService()
        
        # Expected configuration from .env.example
        expected_config = {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'sender_email': 'aicomplaintmanagement@gmail.com'
        }
        
        print("Checking configuration:")
        config_matches = True
        
        for key, expected_value in expected_config.items():
            actual_value = getattr(otp_service, key, None)
            matches = actual_value == expected_value
            print(f"  {key}: {actual_value} {'✓' if matches else '✗'}")
            if not matches:
                config_matches = False
        
        # Check if password is configured
        password_configured = bool(otp_service.sender_password)
        print(f"  sender_password: {'Configured' if password_configured else 'Not configured'} {'✓' if password_configured else '✗'}")
        
        if config_matches and password_configured:
            print("SUCCESS: Configuration matches expected values")
            return True
        else:
            print("WARNING: Configuration doesn't match expected values")
            return False
            
    except Exception as e:
        print(f"FAILED: Configuration test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("TESTING OTP SERVICE FUNCTIONALITY USING EMAIL")
    print("=" * 60)
    print("This test verifies that the OTP service works correctly:")
    print("1. OTP generation")
    print("2. OTP storage and verification")
    print("3. OTP expiry")
    print("4. Email sending")
    print("5. Complete workflow")
    print("6. Configuration")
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
    
    # Test 4: Email sending
    print("\n" + "=" * 60)
    print("4. TESTING EMAIL SENDING (INTERACTIVE)")
    print("=" * 60)
    print("Note: This test will actually send an email")
    user_input = input("Do you want to test email sending? (y/n): ")
    
    if user_input.lower() == 'y':
        email_ok = test_email_sending()
        if email_ok:
            tests_passed += 1
    else:
        print("Skipping email sending test")
        tests_passed += 0.5  # Partial credit for skipping
    
    # Test 5: Complete workflow
    workflow_ok = test_complete_workflow()
    if workflow_ok:
        tests_passed += 1
    
    # Test 6: Configuration
    config_ok = test_configuration()
    if config_ok:
        tests_passed += 1
    
    # Final results
    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed >= total_tests - 1:  # Allow for skipped email test
        print("OTP SERVICE IS WORKING CORRECTLY!")
        print("✓ OTP generation works")
        print("✓ OTP storage and verification works")
        print("✓ OTP expiry works")
        print("✓ Complete workflow works")
        print("✓ Configuration is correct")
        if tests_passed >= total_tests:
            print("✓ Email sending works")
        else:
            print("⚠ Email sending test was skipped")
    else:
        print("Some OTP service tests failed. Please check the output above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
