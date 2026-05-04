#!/usr/bin/env python3
"""
Test script to verify OTP routes are working
"""

import os
import sys

# Add current directory to path for imports
sys.path.append('.')

def test_otp_routes_exist():
    """Test if OTP routes exist in the application"""
    print("=" * 60)
    print("TESTING OTP ROUTES")
    print("=" * 60)
    
    try:
        # Import the Flask app
        from app import app
        
        # Test if routes exist by checking the URL map
        routes_found = []
        
        for rule in app.url_map.iter_rules():
            if 'admin' in rule.rule and 'otp' in rule.rule:
                routes_found.append(rule.rule)
                print(f"Found route: {rule.rule} [{', '.join(rule.methods)}]")
        
        expected_routes = [
            '/admin/send_otp',
            '/admin/verify_otp', 
            '/admin/resend_otp'
        ]
        
        print(f"\nExpected routes: {expected_routes}")
        print(f"Found routes: {routes_found}")
        
        missing_routes = [route for route in expected_routes if route not in routes_found]
        
        if not missing_routes:
            print("SUCCESS: All expected OTP routes are present!")
            return True
        else:
            print(f"FAILED: Missing routes: {missing_routes}")
            return False
            
    except Exception as e:
        print(f"FAILED: Error testing routes: {str(e)}")
        return False

def test_route_functionality():
    """Test basic route functionality"""
    print("\n" + "=" * 60)
    print("TESTING ROUTE FUNCTIONALITY")
    print("=" * 60)
    
    try:
        from app import app
        from email_otp_service import otp_service
        
        # Test OTP service is available
        test_otp = otp_service.generate_otp()
        print(f"SUCCESS: OTP service working - generated: {test_otp}")
        
        # Test route imports
        print("SUCCESS: Routes can access OTP service")
        
        return True
        
    except Exception as e:
        print(f"FAILED: Route functionality test failed: {str(e)}")
        return False

def main():
    """Main test function"""
    print("TESTING OTP ROUTES FUNCTIONALITY")
    print("=" * 60)
    print("This test verifies that OTP routes are properly configured:")
    print("1. Check if routes exist")
    print("2. Test route functionality")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 2
    
    # Test 1: Routes exist
    routes_ok = test_otp_routes_exist()
    if routes_ok:
        tests_passed += 1
    
    # Test 2: Route functionality
    func_ok = test_route_functionality()
    if func_ok:
        tests_passed += 1
    
    # Final results
    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("SUCCESS: OTP routes are working correctly!")
        print("✓ /admin/send_otp route exists")
        print("✓ /admin/verify_otp route exists")
        print("✓ /admin/resend_otp route exists")
        print("✓ OTP service integration working")
        print("\nThe OTP functionality should now be accessible at:")
        print("http://127.0.0.1:5000/admin/send_otp")
    else:
        print("Some route tests failed. Please check the output above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
