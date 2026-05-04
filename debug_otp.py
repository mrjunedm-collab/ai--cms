#!/usr/bin/env python3
"""
Debug script to test OTP verification step by step
"""

import os
import sys

# Add current directory to path for imports
sys.path.append('.')

def test_otp_service_directly():
    """Test OTP service directly without Flask"""
    print("=" * 60)
    print("1. TESTING OTP SERVICE DIRECTLY")
    print("=" * 60)
    
    try:
        from email_otp_service import otp_service
        
        test_email = "mrjunedm@gmail.com"
        test_purpose = "email_change"
        
        # Generate and store OTP
        otp = otp_service.generate_otp()
        print(f"Generated OTP: {otp}")
        
        otp_service.store_otp(test_email, otp, test_purpose)
        print(f"Stored OTP for {test_email} (purpose: {test_purpose})")
        
        # Verify OTP
        success, message = otp_service.verify_otp(test_email, otp, test_purpose)
        print(f"OTP verification result: {success} - {message}")
        
        return success, otp
        
    except Exception as e:
        print(f"FAILED: OTP service test failed: {str(e)}")
        return False, None

def test_flask_route_directly():
    """Test Flask route directly"""
    print("\n" + "=" * 60)
    print("2. TESTING FLASK ROUTE DIRECTLY")
    print("=" * 60)
    
    try:
        from app import app
        from flask import request
        
        with app.test_client() as client:
            # Test the route with form data
            test_email = "mrjunedm@gmail.com"
            test_purpose = "email_change"
            
            # First, generate and store OTP
            from email_otp_service import otp_service
            otp = otp_service.generate_otp()
            otp_service.store_otp(test_email, otp, test_purpose)
            
            print(f"Testing with OTP: {otp}")
            
            # Test POST request to verify OTP
            response = client.post('/admin/verify_otp', data={
                'email': test_email,
                'purpose': test_purpose,
                'otp': otp
            })
            
            print(f"Response status: {response.status_code}")
            print(f"Response data: {response.get_json()}")
            
            return response.status_code == 200
            
    except Exception as e:
        print(f"FAILED: Flask route test failed: {str(e)}")
        return False

def test_missing_parameters():
    """Test what happens with missing parameters"""
    print("\n" + "=" * 60)
    print("3. TESTING MISSING PARAMETERS")
    print("=" * 60)
    
    try:
        from app import app
        
        with app.test_client() as client:
            # Test with missing OTP
            response = client.post('/admin/verify_otp', data={
                'email': 'mrjunedm@gmail.com',
                'purpose': 'email_change'
                # Missing 'otp'
            })
            
            print(f"Missing OTP - Status: {response.status_code}")
            print(f"Missing OTP - Response: {response.get_json()}")
            
            # Test with missing email
            response = client.post('/admin/verify_otp', data={
                'purpose': 'email_change',
                'otp': '123456'
                # Missing 'email'
            })
            
            print(f"Missing email - Status: {response.status_code}")
            print(f"Missing email - Response: {response.get_json()}")
            
            # Test with missing purpose
            response = client.post('/admin/verify_otp', data={
                'email': 'mrjunedm@gmail.com',
                'otp': '123456'
                # Missing 'purpose'
            })
            
            print(f"Missing purpose - Status: {response.status_code}")
            print(f"Missing purpose - Response: {response.get_json()}")
            
            return True
            
    except Exception as e:
        print(f"FAILED: Missing parameters test failed: {str(e)}")
        return False

def test_wrong_otp():
    """Test with wrong OTP"""
    print("\n" + "=" * 60)
    print("4. TESTING WRONG OTP")
    print("=" * 60)
    
    try:
        from app import app
        from email_otp_service import otp_service
        
        with app.test_client() as client:
            test_email = "mrjunedm@gmail.com"
            test_purpose = "email_change"
            
            # Generate and store correct OTP
            correct_otp = otp_service.generate_otp()
            otp_service.store_otp(test_email, correct_otp, test_purpose)
            
            print(f"Correct OTP: {correct_otp}")
            
            # Test with wrong OTP
            response = client.post('/admin/verify_otp', data={
                'email': test_email,
                'purpose': test_purpose,
                'otp': '000000'  # Wrong OTP
            })
            
            print(f"Wrong OTP - Status: {response.status_code}")
            print(f"Wrong OTP - Response: {response.get_json()}")
            
            return response.status_code == 200
            
    except Exception as e:
        print(f"FAILED: Wrong OTP test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("DEBUGGING OTP VERIFICATION ISSUE")
    print("=" * 60)
    print("This script tests OTP verification step by step:")
    print("1. OTP service directly")
    print("2. Flask route directly")
    print("3. Missing parameters")
    print("4. Wrong OTP")
    print("=" * 60)
    
    # Run all tests
    tests_passed = 0
    total_tests = 4
    
    # Test 1: OTP service directly
    service_ok, otp = test_otp_service_directly()
    if service_ok:
        tests_passed += 1
    
    # Test 2: Flask route directly
    route_ok = test_flask_route_directly()
    if route_ok:
        tests_passed += 1
    
    # Test 3: Missing parameters
    missing_ok = test_missing_parameters()
    if missing_ok:
        tests_passed += 1
    
    # Test 4: Wrong OTP
    wrong_ok = test_wrong_otp()
    if wrong_ok:
        tests_passed += 1
    
    # Final results
    print("\n" + "=" * 60)
    print("DEBUG RESULTS")
    print("=" * 60)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("SUCCESS: All OTP verification tests passed!")
        print("The issue might be browser caching or frontend related.")
    else:
        print("Some tests failed. Check the output above for details.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
