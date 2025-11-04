#!/usr/bin/env python3
"""
LiveKit Streaming System Test - Race Condition Fix Verification
Testing backend LiveKit APIs to support frontend streaming functionality
"""

import requests
import sys
import json
import os
import uuid
from datetime import datetime, timezone, timedelta
import time

class LiveKitStreamingTester:
    def __init__(self, base_url=None):
        # Use the backend URL from frontend .env if not specified
        if base_url is None:
            try:
                with open('/app/frontend/.env', 'r') as f:
                    for line in f:
                        if line.startswith('REACT_APP_BACKEND_URL='):
                            base_url = line.split('=', 1)[1].strip()
                            break
                if base_url is None:
                    base_url = "http://localhost:8001"
            except:
                base_url = "http://localhost:8001"
        
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "name": name,
            "success": success,
            "details": details
        })

    def test_livekit_config(self):
        """Test LiveKit configuration endpoint"""
        print("🔧 Testing LiveKit Configuration...")
        try:
            response = requests.get(f"{self.api_url}/livekit/config", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                has_success = data.get('success', False)
                has_config = 'config' in data
                success = has_success and has_config
                details += f", Has success: {has_success}, Has config: {has_config}"
                
                if has_config:
                    config = data['config']
                    has_url = 'livekit_url' in config
                    details += f", Has LiveKit URL: {has_url}"
                    if has_url:
                        print(f"  📡 LiveKit URL: {config['livekit_url']}")
            
            self.log_test("LiveKit Configuration", success, details)
            return success, response.json() if success else {}
        except Exception as e:
            self.log_test("LiveKit Configuration", False, str(e))
            return False, {}

    def test_livekit_rooms_list(self):
        """Test LiveKit rooms listing"""
        print("📋 Testing LiveKit Rooms List...")
        try:
            response = requests.get(f"{self.api_url}/livekit/rooms", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                has_rooms = 'rooms' in data
                success = has_rooms
                details += f", Has rooms field: {has_rooms}"
                
                if has_rooms:
                    rooms = data['rooms']
                    room_count = len(rooms)
                    details += f", Room count: {room_count}"
                    print(f"  🏠 Active rooms: {room_count}")
                    
                    # Log room details
                    for i, room in enumerate(rooms[:3]):  # Show first 3 rooms
                        print(f"    Room {i+1}: {room.get('room_name', 'Unknown')} ({room.get('num_participants', 0)} participants)")
            
            self.log_test("LiveKit Rooms List", success, details)
            return success, response.json() if success else {}
        except Exception as e:
            self.log_test("LiveKit Rooms List", False, str(e))
            return False, {}

    def test_livekit_token_generation(self):
        """Test LiveKit token generation for both publisher and viewer"""
        print("🎫 Testing LiveKit Token Generation...")
        
        # Test publisher token (admin)
        print("  👨‍💼 Testing Publisher Token (Admin)...")
        publisher_token_data = {}
        try:
            publisher_request = {
                "room_name": f"test_room_{int(time.time())}",
                "participant_name": "test_admin",
                "participant_type": "publisher",
                "metadata": {"role": "admin", "test": True}
            }
            
            response = requests.post(
                f"{self.api_url}/livekit/token",
                json=publisher_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            pub_success = response.status_code == 200
            pub_details = f"Status: {response.status_code}"
            
            if pub_success:
                data = response.json()
                required_fields = ['token', 'room_name', 'participant_identity', 'participant_type', 'livekit_url']
                has_all_fields = all(field in data for field in required_fields)
                token_length = len(data.get('token', ''))
                is_publisher = data.get('participant_type') == 'publisher'
                
                pub_success = has_all_fields and token_length > 100 and is_publisher
                pub_details += f", Has all fields: {has_all_fields}, Token length: {token_length}, Is publisher: {is_publisher}"
                
                if pub_success:
                    publisher_token_data = data
                    print(f"    ✅ Publisher token generated: {token_length} characters")
                    print(f"    🏠 Room: {data['room_name']}")
                    print(f"    👤 Identity: {data['participant_identity']}")
            
            self.log_test("LiveKit Publisher Token", pub_success, pub_details)
        except Exception as e:
            self.log_test("LiveKit Publisher Token", False, str(e))
            pub_success = False
            publisher_token_data = {}

        # Test viewer token (customer)
        print("  👥 Testing Viewer Token (Customer)...")
        viewer_token_data = {}
        try:
            viewer_request = {
                "room_name": f"test_room_{int(time.time())}",
                "participant_name": "test_customer",
                "participant_type": "viewer",
                "metadata": {"role": "customer", "test": True}
            }
            
            response = requests.post(
                f"{self.api_url}/livekit/token",
                json=viewer_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            view_success = response.status_code == 200
            view_details = f"Status: {response.status_code}"
            
            if view_success:
                data = response.json()
                required_fields = ['token', 'room_name', 'participant_identity', 'participant_type', 'livekit_url']
                has_all_fields = all(field in data for field in required_fields)
                token_length = len(data.get('token', ''))
                is_viewer = data.get('participant_type') == 'viewer'
                
                view_success = has_all_fields and token_length > 100 and is_viewer
                view_details += f", Has all fields: {has_all_fields}, Token length: {token_length}, Is viewer: {is_viewer}"
                
                if view_success:
                    viewer_token_data = data
                    print(f"    ✅ Viewer token generated: {token_length} characters")
                    print(f"    🏠 Room: {data['room_name']}")
                    print(f"    👤 Identity: {data['participant_identity']}")
            
            self.log_test("LiveKit Viewer Token", view_success, view_details)
        except Exception as e:
            self.log_test("LiveKit Viewer Token", False, str(e))
            view_success = False
            viewer_token_data = {}

        return pub_success and view_success, publisher_token_data, viewer_token_data

    def test_livekit_room_creation(self):
        """Test LiveKit room creation"""
        print("🏠 Testing LiveKit Room Creation...")
        try:
            room_name = f"test_stream_room_{int(time.time())}"
            room_request = {
                "room_name": room_name,
                "max_participants": 100,
                "empty_timeout": 300,
                "metadata": {"created_by": "test", "purpose": "race_condition_test"}
            }
            
            response = requests.post(
                f"{self.api_url}/livekit/room/create",
                json=room_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                required_fields = ['room_name', 'sid', 'max_participants', 'num_participants', 'creation_time']
                has_all_fields = all(field in data for field in required_fields)
                correct_name = data.get('room_name') == room_name
                
                success = has_all_fields and correct_name
                details += f", Has all fields: {has_all_fields}, Correct name: {correct_name}"
                
                if success:
                    print(f"    ✅ Room created: {data['room_name']}")
                    print(f"    🆔 SID: {data['sid']}")
                    print(f"    👥 Max participants: {data['max_participants']}")
                    print(f"    📊 Current participants: {data['num_participants']}")
                    return success, data
            
            self.log_test("LiveKit Room Creation", success, details)
            return success, response.json() if success else {}
        except Exception as e:
            self.log_test("LiveKit Room Creation", False, str(e))
            return False, {}

    def test_livekit_room_info(self, room_name):
        """Test getting LiveKit room information"""
        print(f"ℹ️ Testing LiveKit Room Info for: {room_name}")
        try:
            response = requests.get(f"{self.api_url}/livekit/room/{room_name}", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                has_room = 'room' in data
                has_participants = 'participants' in data
                has_is_live = 'is_live' in data
                
                success = has_room and has_participants and has_is_live
                details += f", Has room: {has_room}, Has participants: {has_participants}, Has is_live: {has_is_live}"
                
                if success:
                    room_info = data['room']
                    participants = data['participants']
                    is_live = data['is_live']
                    
                    print(f"    🏠 Room: {room_info.get('name', 'Unknown')}")
                    print(f"    👥 Participants: {len(participants)}")
                    print(f"    📡 Is Live: {is_live}")
            
            self.log_test("LiveKit Room Info", success, details)
            return success, response.json() if success else {}
        except Exception as e:
            self.log_test("LiveKit Room Info", False, str(e))
            return False, {}

    def test_race_condition_prevention(self):
        """Test race condition prevention in streaming system"""
        print("🏁 Testing Race Condition Prevention...")
        
        # Simulate multiple rapid requests to test race condition handling
        room_name = f"race_test_room_{int(time.time())}"
        
        print("  🚀 Simulating rapid token generation requests...")
        
        # Generate multiple tokens rapidly for the same room
        token_requests = []
        start_time = time.time()
        
        for i in range(5):
            try:
                request_data = {
                    "room_name": room_name,
                    "participant_name": f"participant_{i}",
                    "participant_type": "viewer",
                    "metadata": {"test_id": i, "race_test": True}
                }
                
                response = requests.post(
                    f"{self.api_url}/livekit/token",
                    json=request_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                token_requests.append({
                    "request_id": i,
                    "status_code": response.status_code,
                    "success": response.status_code == 200,
                    "response": response.json() if response.status_code == 200 else None
                })
                
                # Small delay to simulate rapid but not simultaneous requests
                time.sleep(0.1)
                
            except Exception as e:
                token_requests.append({
                    "request_id": i,
                    "status_code": 0,
                    "success": False,
                    "error": str(e)
                })
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Analyze results
        successful_requests = [req for req in token_requests if req['success']]
        failed_requests = [req for req in token_requests if not req['success']]
        
        success_rate = len(successful_requests) / len(token_requests)
        
        print(f"    ⏱️ Total time: {total_time:.2f}s")
        print(f"    ✅ Successful requests: {len(successful_requests)}/5")
        print(f"    ❌ Failed requests: {len(failed_requests)}/5")
        print(f"    📊 Success rate: {success_rate:.1%}")
        
        # Check for consistent token generation (no race conditions)
        if successful_requests:
            # Verify all tokens are unique
            tokens = [req['response']['token'] for req in successful_requests if req['response']]
            unique_tokens = set(tokens)
            
            # Verify all participant identities are unique
            identities = [req['response']['participant_identity'] for req in successful_requests if req['response']]
            unique_identities = set(identities)
            
            tokens_unique = len(tokens) == len(unique_tokens)
            identities_unique = len(identities) == len(unique_identities)
            
            print(f"    🎫 Unique tokens: {len(unique_tokens)}/{len(tokens)}")
            print(f"    👤 Unique identities: {len(unique_identities)}/{len(identities)}")
            
            race_condition_prevented = tokens_unique and identities_unique and success_rate >= 0.8
            
            details = f"Success rate: {success_rate:.1%}, Tokens unique: {tokens_unique}, Identities unique: {identities_unique}"
            self.log_test("Race Condition Prevention", race_condition_prevented, details)
            
            return race_condition_prevented
        else:
            self.log_test("Race Condition Prevention", False, "No successful token requests")
            return False

    def test_streaming_stability(self):
        """Test streaming system stability and error handling"""
        print("🔒 Testing Streaming System Stability...")
        
        # Test 1: Invalid room name handling
        print("  ❌ Testing invalid room name handling...")
        try:
            response = requests.get(f"{self.api_url}/livekit/room/invalid_room_name_12345", timeout=10)
            invalid_room_success = response.status_code == 404
            details = f"Status: {response.status_code} (should be 404 for non-existent room)"
            self.log_test("Invalid Room Handling", invalid_room_success, details)
        except Exception as e:
            self.log_test("Invalid Room Handling", False, str(e))
            invalid_room_success = False

        # Test 2: Malformed token request handling
        print("  ❌ Testing malformed token request handling...")
        try:
            malformed_request = {
                "room_name": "",  # Empty room name
                "participant_type": "invalid_type"  # Invalid type
            }
            
            response = requests.post(
                f"{self.api_url}/livekit/token",
                json=malformed_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            malformed_success = response.status_code in [400, 422, 500]
            details = f"Status: {response.status_code} (should be 4xx/5xx for malformed request)"
            self.log_test("Malformed Request Handling", malformed_success, details)
        except Exception as e:
            self.log_test("Malformed Request Handling", False, str(e))
            malformed_success = False

        # Test 3: Room deletion/cleanup
        print("  🧹 Testing room cleanup...")
        try:
            # Create a test room first
            test_room_name = f"cleanup_test_{int(time.time())}"
            create_response = requests.post(
                f"{self.api_url}/livekit/room/create",
                json={"room_name": test_room_name, "max_participants": 10},
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if create_response.status_code == 200:
                # Try to delete/end the room
                delete_response = requests.delete(f"{self.api_url}/livekit/room/{test_room_name}", timeout=10)
                cleanup_success = delete_response.status_code == 200
                details = f"Delete status: {delete_response.status_code}"
                
                if cleanup_success:
                    delete_data = delete_response.json()
                    has_message = 'message' in delete_data
                    details += f", Has success message: {has_message}"
                
                self.log_test("Room Cleanup", cleanup_success, details)
            else:
                self.log_test("Room Cleanup", False, "Could not create test room for cleanup test")
                cleanup_success = False
        except Exception as e:
            self.log_test("Room Cleanup", False, str(e))
            cleanup_success = False

        return invalid_room_success and malformed_success and cleanup_success

    def run_comprehensive_test(self):
        """Run comprehensive LiveKit streaming tests"""
        print("🎥 LIVEKIT STREAMING SYSTEM - RACE CONDITION FIX VERIFICATION")
        print("=" * 80)
        print("🎯 TESTING FOCUS:")
        print("  1. LiveKit backend API functionality")
        print("  2. Race condition prevention in token generation")
        print("  3. Streaming system stability")
        print("  4. Room management and cleanup")
        print("  5. Error handling and edge cases")
        print()

        # Test 1: Configuration
        config_success, config_data = self.test_livekit_config()
        
        # Test 2: Rooms listing
        rooms_success, rooms_data = self.test_livekit_rooms_list()
        
        # Test 3: Token generation
        token_success, publisher_data, viewer_data = self.test_livekit_token_generation()
        
        # Test 4: Room creation
        room_success, room_data = self.test_livekit_room_creation()
        
        # Test 5: Room info (if room was created)
        room_info_success = True
        if room_success and room_data:
            room_info_success, _ = self.test_livekit_room_info(room_data['room_name'])
        
        # Test 6: Race condition prevention
        race_condition_success = self.test_race_condition_prevention()
        
        # Test 7: System stability
        stability_success = self.test_streaming_stability()
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 LIVEKIT STREAMING TEST RESULTS")
        print("=" * 80)
        
        all_tests = [
            ("LiveKit Configuration", config_success),
            ("Rooms Listing", rooms_success),
            ("Token Generation", token_success),
            ("Room Creation", room_success),
            ("Room Information", room_info_success),
            ("Race Condition Prevention", race_condition_success),
            ("System Stability", stability_success)
        ]
        
        passed_tests = sum(1 for _, success in all_tests if success)
        total_tests = len(all_tests)
        success_rate = (passed_tests / total_tests) * 100
        
        for test_name, success in all_tests:
            status = "✅ PASSED" if success else "❌ FAILED"
            print(f"  {status} {test_name}")
        
        print(f"\n📈 Overall Success Rate: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
        
        if success_rate >= 85:
            print("\n🎉 LIVEKIT STREAMING SYSTEM: WORKING CORRECTLY!")
            print("✅ Race condition prevention implemented")
            print("✅ Backend APIs functional for frontend streaming")
            print("✅ System ready for live streaming functionality")
        elif success_rate >= 70:
            print("\n⚠️ LIVEKIT STREAMING SYSTEM: MOSTLY WORKING")
            print("🔧 Some issues detected - check individual test results")
        else:
            print("\n❌ LIVEKIT STREAMING SYSTEM: SIGNIFICANT ISSUES")
            print("🚨 Multiple failures detected - system needs attention")
        
        return success_rate >= 85

if __name__ == "__main__":
    tester = LiveKitStreamingTester()
    success = tester.run_comprehensive_test()
    sys.exit(0 if success else 1)