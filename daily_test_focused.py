#!/usr/bin/env python3
"""
Daily.co Backend API Testing Script
Focus: Test the exact APIs mentioned in the review request
"""

import requests
import json
import time
import sys

class DailyCoAPITester:
    def __init__(self):
        # Use the production URL from frontend .env
        try:
            with open('/app/frontend/.env', 'r') as f:
                for line in f:
                    if line.startswith('REACT_APP_BACKEND_URL='):
                        self.base_url = line.split('=', 1)[1].strip()
                        break
                else:
                    self.base_url = "http://localhost:8001"
        except:
            self.base_url = "http://localhost:8001"
        
        self.api_url = f"{self.base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        
        print(f"🎯 Daily.co Backend API Testing")
        print(f"📡 Backend URL: {self.base_url}")
        print(f"🔗 API URL: {self.api_url}")
        print("=" * 80)

    def log_test(self, name, success, details="", response_data=None):
        """Log test results with detailed information"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
            if details:
                print(f"   📋 {details}")
            if response_data:
                print(f"   📊 Response: {json.dumps(response_data, indent=6)}")
        else:
            print(f"❌ {name}")
            print(f"   ⚠️  {details}")
            if response_data:
                print(f"   📊 Error Response: {json.dumps(response_data, indent=6)}")
        print()

    def test_room_creation_api(self):
        """Test POST /api/daily/rooms with exact request from review"""
        print("🏠 TESTING ROOM CREATION API")
        print("   📋 Endpoint: POST /api/daily/rooms")
        
        # Exact request body from review request
        request_body = {
            "room_name": "live-shopping-test",
            "privacy": "public", 
            "max_participants": 100,
            "properties": {
                "enable_screenshare": True,
                "enable_chat": True,
                "lang": "de"
            }
        }
        
        print(f"   📤 Request Body: {json.dumps(request_body, indent=6)}")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{self.api_url}/daily/rooms",
                json=request_body,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            response_time = time.time() - start_time
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                required_fields = ['id', 'name', 'url', 'privacy', 'api_created']
                has_all_fields = all(field in data for field in required_fields)
                
                # Verify specific values
                correct_name = data.get('name') == request_body['room_name']
                correct_privacy = data.get('privacy') == request_body['privacy']
                has_url = data.get('url', '').startswith('https://')
                
                success = has_all_fields and correct_name and correct_privacy and has_url
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s, Fields: {has_all_fields}, Name: {correct_name}, Privacy: {correct_privacy}, URL: {has_url}"
                self.log_test("Room Creation API", success, details, data)
                
                return success, data
            else:
                try:
                    error_data = response.json()
                except:
                    error_data = {"error": response.text}
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s"
                self.log_test("Room Creation API", False, details, error_data)
                return False, None
                
        except Exception as e:
            self.log_test("Room Creation API", False, f"Exception: {str(e)}")
            return False, None

    def test_admin_token_generation(self):
        """Test POST /api/daily/meeting-tokens with exact request from review"""
        print("🔑 TESTING ADMIN TOKEN GENERATION")
        print("   📋 Endpoint: POST /api/daily/meeting-tokens")
        
        # Exact request body from review request
        request_body = {
            "room_name": "live-shopping-test",
            "user_name": "Admin",
            "is_owner": True,
            "enable_screenshare": True,
            "enable_recording": False,
            "enable_live_streaming": True
        }
        
        print(f"   📤 Request Body: {json.dumps(request_body, indent=6)}")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{self.api_url}/daily/meeting-tokens",
                json=request_body,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            response_time = time.time() - start_time
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                required_fields = ['token', 'room_name', 'user_name', 'is_owner', 'expires_in']
                has_all_fields = all(field in data for field in required_fields)
                
                # Verify specific values
                correct_room = data.get('room_name') == request_body['room_name']
                correct_user = data.get('user_name') == request_body['user_name']
                correct_owner = data.get('is_owner') == request_body['is_owner']
                token_valid = isinstance(data.get('token'), str) and len(data.get('token', '')) > 200
                
                success = has_all_fields and correct_room and correct_user and correct_owner and token_valid
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s, Fields: {has_all_fields}, Room: {correct_room}, User: {correct_user}, Owner: {correct_owner}, Token Length: {len(data.get('token', ''))}"
                
                # Don't log the full token for security, just show length and first/last chars
                display_data = data.copy()
                if 'token' in display_data:
                    token = display_data['token']
                    display_data['token'] = f"{token[:20]}...{token[-20:]} (Length: {len(token)})"
                
                self.log_test("Admin Token Generation", success, details, display_data)
                
                return success, data
            else:
                try:
                    error_data = response.json()
                except:
                    error_data = {"error": response.text}
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s"
                self.log_test("Admin Token Generation", False, details, error_data)
                return False, None
                
        except Exception as e:
            self.log_test("Admin Token Generation", False, f"Exception: {str(e)}")
            return False, None

    def test_rooms_list_api(self):
        """Test GET /api/daily/rooms"""
        print("📋 TESTING ROOMS LIST API")
        print("   📋 Endpoint: GET /api/daily/rooms")
        
        try:
            start_time = time.time()
            response = requests.get(
                f"{self.api_url}/daily/rooms",
                timeout=15
            )
            response_time = time.time() - start_time
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                
                # Check if response has 'data' field with list of rooms
                has_data_field = 'data' in data
                rooms_list = data.get('data', []) if has_data_field else data
                is_list = isinstance(rooms_list, list)
                
                # Check if our test room exists
                test_room_found = False
                if is_list:
                    for room in rooms_list:
                        if isinstance(room, dict) and room.get('name') == 'live-shopping-test':
                            test_room_found = True
                            break
                
                success = has_data_field and is_list
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s, Has Data Field: {has_data_field}, Is List: {is_list}, Rooms Count: {len(rooms_list)}, Test Room Found: {test_room_found}"
                
                # Show room names for debugging
                room_names = []
                if is_list:
                    for room in rooms_list[:5]:  # Show first 5 rooms
                        if isinstance(room, dict):
                            room_names.append(room.get('name', 'Unknown'))
                
                display_data = {
                    "rooms_count": len(rooms_list),
                    "sample_room_names": room_names,
                    "test_room_found": test_room_found
                }
                
                self.log_test("Rooms List API", success, details, display_data)
                
                return success, data
            else:
                try:
                    error_data = response.json()
                except:
                    error_data = {"error": response.text}
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s"
                self.log_test("Rooms List API", False, details, error_data)
                return False, None
                
        except Exception as e:
            self.log_test("Rooms List API", False, f"Exception: {str(e)}")
            return False, None

    def test_daily_config(self):
        """Test Daily.co configuration endpoint"""
        print("⚙️  TESTING DAILY.CO CONFIGURATION")
        print("   📋 Endpoint: GET /api/daily/config")
        
        try:
            start_time = time.time()
            response = requests.get(
                f"{self.api_url}/daily/config",
                timeout=10
            )
            response_time = time.time() - start_time
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                
                # Check for expected config fields
                has_domain = 'domain' in data or 'daily_domain' in data
                
                success = has_domain
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s, Has Domain: {has_domain}"
                self.log_test("Daily.co Configuration", success, details, data)
                
                return success, data
            else:
                try:
                    error_data = response.json()
                except:
                    error_data = {"error": response.text}
                
                details = f"Status: {response.status_code}, Time: {response_time:.2f}s"
                self.log_test("Daily.co Configuration", False, details, error_data)
                return False, None
                
        except Exception as e:
            self.log_test("Daily.co Configuration", False, f"Exception: {str(e)}")
            return False, None

    def run_all_tests(self):
        """Run all Daily.co API tests in sequence"""
        print("🚀 STARTING DAILY.CO BACKEND API TESTS")
        print("📋 Testing the exact APIs mentioned in review request:")
        print("   1. Room Creation API: POST /api/daily/rooms")
        print("   2. Admin Token Generation: POST /api/daily/meeting-tokens")
        print("   3. Rooms List: GET /api/daily/rooms")
        print("   4. Daily.co Configuration: GET /api/daily/config")
        print()
        
        # Test 1: Daily.co Configuration (first to verify service is working)
        config_success, config_data = self.test_daily_config()
        
        # Test 2: Room Creation API
        room_success, room_data = self.test_room_creation_api()
        
        # Test 3: Admin Token Generation
        token_success, token_data = self.test_admin_token_generation()
        
        # Test 4: Rooms List API
        list_success, list_data = self.test_rooms_list_api()
        
        # Summary
        print("=" * 80)
        print("📊 DAILY.CO BACKEND API TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        print()
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL DAILY.CO BACKEND APIS ARE WORKING PERFECTLY!")
            print("✅ Room Creation API: WORKING")
            print("✅ Admin Token Generation: WORKING") 
            print("✅ Rooms List API: WORKING")
            print("✅ Daily.co Configuration: WORKING")
            print()
            print("🔍 ANALYSIS FOR REVIEW REQUEST:")
            print("   The backend APIs are functioning correctly.")
            print("   If 'Stream starten' button does nothing, the issue is likely:")
            print("   1. Frontend not calling these backend APIs")
            print("   2. Frontend not handling API responses properly")
            print("   3. Frontend Daily.co integration not using backend tokens")
            print("   4. Missing error handling in frontend for API failures")
        else:
            print("⚠️  SOME DAILY.CO BACKEND APIS HAVE ISSUES!")
            print(f"❌ Failed Tests: {self.tests_run - self.tests_passed}")
            print()
            print("🔍 ANALYSIS FOR REVIEW REQUEST:")
            print("   Backend API issues found that could prevent streaming:")
            if not config_success:
                print("   - Daily.co service configuration problems")
            if not room_success:
                print("   - Room creation API not working")
            if not token_success:
                print("   - Token generation API not working")
            if not list_success:
                print("   - Rooms list API not working")
        
        return self.tests_passed == self.tests_run

if __name__ == "__main__":
    tester = DailyCoAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)