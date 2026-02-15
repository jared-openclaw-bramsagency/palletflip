#!/usr/bin/env python3

import requests
import sys
import os
from datetime import datetime

class AuthFocusedTester:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        
    def log(self, message, status="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {status}: {message}")
        
    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, check_cors=False):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint.lstrip('/')}"
        test_headers = {}
        if headers:
            test_headers.update(headers)
        
        self.tests_run += 1
        self.log(f"Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            else:
                self.log(f"Unsupported method: {method}", "ERROR")
                return False, {}
                
            success = response.status_code == expected_status
            
            # Check CORS headers if requested
            cors_headers_present = True
            if check_cors:
                required_cors = ['Access-Control-Allow-Origin']
                cors_headers_present = all(header in response.headers for header in required_cors)
                if not cors_headers_present:
                    self.log(f"⚠️  Missing CORS headers: {response.headers}", "WARNING")
                else:
                    self.log(f"✅ CORS header 'Access-Control-Allow-Origin' present: {response.headers.get('Access-Control-Allow-Origin')}", "SUCCESS")
            
            if success and cors_headers_present:
                self.tests_passed += 1
                self.log(f"✅ PASSED - Status: {response.status_code}", "SUCCESS")
                if check_cors:
                    self.log(f"✅ CORS headers present", "SUCCESS")
            else:
                error_msg = f"Expected {expected_status}, got {response.status_code}"
                if not cors_headers_present:
                    error_msg += " (CORS headers missing)"
                
                try:
                    error_detail = response.json().get('detail', 'No detail')
                    error_msg += f" - Detail: {error_detail}"
                except:
                    # For 520 errors, show first part of HTML
                    error_msg += f" - Text: {response.text[:100]}"
                    
                self.log(f"❌ FAILED - {error_msg}", "ERROR")
                self.failed_tests.append(f"{name}: {error_msg}")
                
            try:
                return success and cors_headers_present, response.json() if response.content and response.status_code != 520 else {"raw_response": response.text[:200]}
            except:
                return success and cors_headers_present, {"raw_response": response.text[:200]}
                
        except Exception as e:
            self.log(f"❌ FAILED - Exception: {str(e)}", "ERROR")
            self.failed_tests.append(f"{name}: Exception - {str(e)}")
            return False, {}

    def test_specific_requirements(self):
        """Test the specific requirements from the review request"""
        self.log("=== Auth-Focused Testing Suite ===")
        self.log(f"Testing backend at: {self.base_url}")
        
        # Test 1: Backend API health check - GET /api/ should return 200
        success, _ = self.run_test(
            "API Health Check",
            "GET", 
            "/",
            200,
            check_cors=True
        )
        
        # Test 2: POST /api/auth/session with invalid session returns 401 (not 500/520)
        invalid_session_data = {"session_id": "invalid_session_123_fake"}
        self.run_test(
            "Invalid Session - Should Return 401",
            "POST",
            "/auth/session",
            401,
            data=invalid_session_data,
            check_cors=True
        )
        
        # Test 3: GET /api/auth/me without cookie returns 401 'Not authenticated'
        self.run_test(
            "Auth Me Without Cookie - Should Return 401",
            "GET",
            "/auth/me",
            401,
            check_cors=True
        )
        
        # Test 4: POST /api/auth/logout without cookie returns 401
        self.run_test(
            "Logout Without Cookie - Should Return 401",
            "POST",
            "/auth/logout",
            401,
            check_cors=True
        )
        
        # Test 5: Try other auth endpoints without crashing (checking for 500/520 errors)
        # Test ebay auth endpoints without crashing
        self.run_test(
            "eBay Status Without Auth - Should Return 401",
            "GET",
            "/ebay/status",
            401
        )
        
        self.run_test(
            "eBay Auth Start Without Auth - Should Return 401",
            "GET",
            "/ebay/auth/start",
            401
        )
        
        return True

    def print_summary(self):
        """Print test summary"""
        self.log("=== TEST SUMMARY ===")
        self.log(f"Tests Run: {self.tests_run}")
        self.log(f"Tests Passed: {self.tests_passed}")
        self.log(f"Tests Failed: {len(self.failed_tests)}")
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        self.log(f"Success Rate: {success_rate:.1f}%")
        
        if self.failed_tests:
            self.log("\n=== FAILED TESTS ===", "ERROR")
            for failure in self.failed_tests:
                self.log(f"• {failure}", "ERROR")
        
        return len(self.failed_tests) == 0

def main():
    # Get backend URL from environment
    backend_url = os.getenv('REACT_APP_BACKEND_URL', 'https://flipper-hub-2.preview.emergentagent.com')
    
    if len(sys.argv) > 1:
        backend_url = sys.argv[1]
    
    print(f"Starting Auth-Focused API testing...")
    print(f"Backend URL: {backend_url}")
    
    tester = AuthFocusedTester(backend_url)
    
    try:
        success = tester.test_specific_requirements()
        tester.print_summary()
        
        return 0 if success else 1
    except KeyboardInterrupt:
        tester.log("Testing interrupted by user", "WARNING")
        return 1
    except Exception as e:
        tester.log(f"Testing failed with exception: {str(e)}", "ERROR")
        return 1

if __name__ == "__main__":
    sys.exit(main())