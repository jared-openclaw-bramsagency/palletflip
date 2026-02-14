#!/usr/bin/env python3

import requests
import sys
import os
import time
from datetime import datetime

class PalletFlipAPITester:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')
        self.session_token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        
    def log(self, message, status="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {status}: {message}")
        
    def run_test(self, name, method, endpoint, expected_status, data=None, files=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint.lstrip('/')}"
        test_headers = {'Content-Type': 'application/json'}
        if headers:
            test_headers.update(headers)
        if self.session_token:
            test_headers['Cookie'] = f'session_token={self.session_token}'
        
        if files:
            # Remove Content-Type for file uploads
            test_headers.pop('Content-Type', None)
            
        self.tests_run += 1
        self.log(f"Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                if files:
                    response = requests.post(url, data=data, files=files, headers=test_headers, timeout=30)
                else:
                    response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'PUT':
                if files:
                    response = requests.put(url, data=data, files=files, headers=test_headers, timeout=30)
                else:
                    response = requests.put(url, json=data, headers=test_headers, timeout=30)
            else:
                self.log(f"Unsupported method: {method}", "ERROR")
                return False, {}
                
            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                self.log(f"✅ PASSED - Status: {response.status_code}", "SUCCESS")
            else:
                error_msg = f"Expected {expected_status}, got {response.status_code}"
                try:
                    error_detail = response.json().get('detail', 'No detail')
                    error_msg += f" - Detail: {error_detail}"
                except:
                    error_msg += f" - Text: {response.text[:100]}"
                self.log(f"❌ FAILED - {error_msg}", "ERROR")
                self.failed_tests.append(f"{name}: {error_msg}")
                
            try:
                return success, response.json() if response.content else {}
            except:
                return success, {"raw_response": response.text}
                
        except Exception as e:
            self.log(f"❌ FAILED - Exception: {str(e)}", "ERROR")
            self.failed_tests.append(f"{name}: Exception - {str(e)}")
            return False, {}

    def create_test_session(self):
        """Create test user and session using MongoDB"""
        self.log("Creating test user and session in MongoDB...")
        
        import subprocess
        
        # Create MongoDB command to insert test data
        mongo_command = f"""
        var userId = 'test-user-' + Date.now();
        var sessionToken = 'test_session_' + Date.now();
        db.users.insertOne({{
          user_id: userId,
          email: 'test.user.' + Date.now() + '@example.com',
          name: 'Test User',
          picture: 'https://via.placeholder.com/150',
          ebay_connected: false,
          created_at: new Date()
        }});
        db.user_sessions.insertOne({{
          user_id: userId,
          session_token: sessionToken,
          expires_at: new Date(Date.now() + 7*24*60*60*1000),
          created_at: new Date()
        }});
        print('USER_ID:' + userId);
        print('SESSION_TOKEN:' + sessionToken);
        """
        
        try:
            # Execute MongoDB command
            result = subprocess.run(
                ['mongosh', 'pallet_flip_app', '--eval', mongo_command, '--quiet'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                output_lines = result.stdout.strip().split('\n')
                for line in output_lines:
                    if line.startswith('USER_ID:'):
                        self.user_id = line.replace('USER_ID:', '')
                    elif line.startswith('SESSION_TOKEN:'):
                        self.session_token = line.replace('SESSION_TOKEN:', '')
                        
                if self.user_id and self.session_token:
                    self.log(f"✅ Test session created - User: {self.user_id[:12]}...", "SUCCESS")
                    return True
                else:
                    self.log("❌ Failed to extract user credentials from MongoDB output", "ERROR")
                    self.log(f"MongoDB output: {result.stdout}", "DEBUG")
                    return False
            else:
                self.log(f"❌ MongoDB command failed: {result.stderr}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"❌ Failed to create test session: {str(e)}", "ERROR")
            return False

    def cleanup_test_data(self):
        """Clean up test data from MongoDB"""
        if not self.user_id:
            return
            
        self.log("Cleaning up test data...")
        
        mongo_command = f"""
        db.users.deleteOne({{user_id: '{self.user_id}'}});
        db.user_sessions.deleteOne({{user_id: '{self.user_id}'}});
        db.jobs.deleteMany({{user_id: '{self.user_id}'}});
        db.listing_drafts.deleteMany({{user_id: '{self.user_id}'}});
        """
        
        try:
            import subprocess
            subprocess.run(['mongosh', 'pallet_flip_app', '--eval', mongo_command, '--quiet'], timeout=30)
            self.log("✅ Test data cleaned up", "SUCCESS")
        except Exception as e:
            self.log(f"⚠️  Cleanup warning: {str(e)}", "WARNING")

    def test_suite(self):
        """Run complete test suite"""
        self.log("=== PalletFlip API Testing Suite ===")
        self.log(f"Testing backend at: {self.base_url}")
        
        # Create test session
        if not self.create_test_session():
            self.log("❌ Cannot proceed without test session", "ERROR")
            return False
            
        try:
            # Test 1: API Root
            success, _ = self.run_test(
                "API Root",
                "GET", 
                "/",
                200
            )
            
            # Test 2: Get current user (should work with session)
            success, user_data = self.run_test(
                "Get Current User",
                "GET",
                "/auth/me", 
                200
            )
            
            if not success:
                self.log("❌ Auth failed - cannot test protected endpoints", "ERROR")
                return False
            
            # Test 3: eBay status check
            self.run_test(
                "eBay Status Check",
                "GET",
                "/ebay/status",
                200
            )
            
            # Test 4: eBay auth start (should return auth URL)
            self.run_test(
                "eBay Auth Start",
                "GET",
                "/ebay/auth/start",
                200
            )
            
            # Test 5: Image upload (simulate with small test file)
            # Create a small dummy image file for testing
            test_image_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82'
            
            files = [
                ('files', ('test1.jpg', test_image_data, 'image/jpeg')),
                ('files', ('test2.jpg', test_image_data, 'image/jpeg'))
            ]
            
            success, upload_result = self.run_test(
                "Image Upload",
                "POST",
                "/listing/upload",
                200,
                files=files
            )
            
            job_id = None
            if success and 'job_id' in upload_result:
                job_id = upload_result['job_id']
                self.log(f"Upload successful - Job ID: {job_id}")
                
                # Test 6: Analyze listing (will test AI integration)
                analyze_data = {
                    'job_id': job_id,
                    'condition': 'Used',
                    'notes': 'Test listing for API testing'
                }
                
                # This might take time due to AI processing
                self.log("Starting AI analysis (may take 30-60 seconds)...")
                
                # Use form data instead of JSON for this endpoint
                test_headers = {}
                if self.session_token:
                    test_headers['Cookie'] = f'session_token={self.session_token}'
                
                try:
                    response = requests.post(
                        f"{self.base_url}/api/listing/analyze", 
                        data=analyze_data, 
                        headers=test_headers,
                        timeout=120  # Longer timeout for AI processing
                    )
                    
                    success = response.status_code == 200
                    self.tests_run += 1
                    
                    if success:
                        self.tests_passed += 1
                        self.log("✅ PASSED - AI Analysis completed", "SUCCESS")
                        analyze_result = response.json()
                    else:
                        error_msg = f"Expected 200, got {response.status_code}"
                        try:
                            error_detail = response.json().get('detail', 'No detail')
                            error_msg += f" - Detail: {error_detail}"
                        except:
                            error_msg += f" - Text: {response.text[:200]}"
                        self.log(f"❌ FAILED - {error_msg}", "ERROR")
                        self.failed_tests.append(f"AI Analysis: {error_msg}")
                        analyze_result = {}
                    
                except Exception as e:
                    self.tests_run += 1
                    self.log(f"❌ FAILED - Exception: {str(e)}", "ERROR")
                    self.failed_tests.append(f"AI Analysis: Exception - {str(e)}")
                    success = False
                    analyze_result = {}
                
                if success:
                    # Test 7: Get listing draft
                    self.run_test(
                        "Get Listing Draft",
                        "GET",
                        f"/listing/draft/{job_id}",
                        200
                    )
                    
                    # Test 8: Update listing draft
                    update_data = {
                        'title': 'Updated Test Product',
                        'description': 'Updated description',
                        'price': 25.99,
                        'use_processed': True
                    }
                    
                    # Use form data for this endpoint too
                    try:
                        response = requests.put(
                            f"{self.base_url}/api/listing/draft/{job_id}",
                            data=update_data,
                            headers=test_headers,
                            timeout=30
                        )
                        
                        success = response.status_code == 200
                        self.tests_run += 1
                        
                        if success:
                            self.tests_passed += 1
                            self.log("✅ PASSED - Draft updated", "SUCCESS")
                        else:
                            error_msg = f"Expected 200, got {response.status_code}"
                            try:
                                error_detail = response.json().get('detail', 'No detail')
                                error_msg += f" - Detail: {error_detail}"
                            except:
                                error_msg += f" - Text: {response.text[:200]}"
                            self.log(f"❌ FAILED - {error_msg}", "ERROR")
                            self.failed_tests.append(f"Update Draft: {error_msg}")
                    
                    except Exception as e:
                        self.tests_run += 1
                        self.log(f"❌ FAILED - Exception: {str(e)}", "ERROR")
                        self.failed_tests.append(f"Update Draft: Exception - {str(e)}")
                    
                    # Test 9: Publish listing (mock response expected)
                    self.run_test(
                        "Publish to eBay (Mock)",
                        "POST",
                        f"/listing/publish/{job_id}",
                        200
                    )
                    
                    # Test 10: Get listing images
                    self.run_test(
                        "Get Original Image",
                        "GET",
                        f"/listing/image/{job_id}/original/0",
                        200
                    )
                    
                    self.run_test(
                        "Get Processed Image",
                        "GET", 
                        f"/listing/image/{job_id}/processed/0",
                        200
                    )
            
            # Test 11: Logout
            self.run_test(
                "Logout",
                "POST",
                "/auth/logout",
                200
            )
            
        finally:
            # Clean up test data
            self.cleanup_test_data()
            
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
    backend_url = os.getenv('REACT_APP_BACKEND_URL', 'https://emergency-fix-8.preview.emergentagent.com')
    
    if len(sys.argv) > 1:
        backend_url = sys.argv[1]
    
    print(f"Starting PalletFlip API testing...")
    print(f"Backend URL: {backend_url}")
    
    tester = PalletFlipAPITester(backend_url)
    
    try:
        success = tester.test_suite()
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