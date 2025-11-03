#!/usr/bin/env python3
"""
Daily.co Backend API Test Script
Tests the specific Daily.co endpoints as requested in the review
"""

import requests
import sys
import json
import time

class DailyCoTester:
    def __init__(self):
        # Get backend URL from frontend .env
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
        self.tests_passed = 0
        self.tests_total = 0

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_total += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        if details and success:
            print(f"   └─ {details}")

    def test_daily_co_endpoints(self):
        """Test Daily.co backend APIs as requested in review"""
        print("🎥 TESTING DAILY.CO BACKEND APIs (Review Request)")
        print("=" * 80)
        print("🎯 SPECIFIC REQUIREMENTS:")
        print("  1. GET /api/daily/rooms - Liste alle aktiven Räume auf")
        print("  2. POST /api/daily/rooms - Erstelle einen Test-Raum namens 'test_stream_fix'")
        print("  3. POST /api/daily/meeting-tokens - Erstelle Admin-Token für den Test-Raum (is_owner: true)")
        print("  4. POST /api/daily/meeting-tokens - Erstelle Viewer-Token für den Test-Raum (is_owner: false)")
        print()
        print("🔧 KONFIGURATION ÜBERPRÜFEN:")
        print("  - Daily.co API Key: aba8e4fd108657ded029e6b6f1a5d221a24b4da3f25ec85c605ac43cf85e7219")
        print("  - Daily.co Domain: live-shopping-demo")
        print("=" * 80)
        
        test_room_name = "test_stream_fix"
        created_room_url = None
        admin_token = None
        viewer_token = None
        
        try:
            # TEST 1: GET /api/daily/rooms - Liste alle aktiven Räume auf
            print("\n📋 TEST 1: GET /api/daily/rooms - Liste alle aktiven Räume auf")
            response = requests.get(f"{self.api_url}/daily/rooms", timeout=15)
            
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                rooms_data = data.get('data', [])
                success = isinstance(rooms_data, list)
                details += f", Räume gefunden: {len(rooms_data)}"
                
                if rooms_data:
                    print(f"  📊 {len(rooms_data)} aktive Räume gefunden:")
                    for i, room in enumerate(rooms_data[:5]):  # Show first 5 rooms
                        print(f"    {i+1}. {room.get('name', 'Unknown')} (URL: {room.get('url', 'N/A')})")
                    if len(rooms_data) > 5:
                        print(f"    ... und {len(rooms_data) - 5} weitere Räume")
                else:
                    print("  📊 Keine aktiven Räume gefunden")
            else:
                print(f"  ❌ Fehler beim Abrufen der Räume: {response.status_code}")
                if response.text:
                    print(f"     Response: {response.text[:200]}")
            
            self.log_test("GET /api/daily/rooms", success, details)
            
            # TEST 2: POST /api/daily/rooms - Erstelle Test-Raum 'test_stream_fix'
            print(f"\n🏗️ TEST 2: POST /api/daily/rooms - Erstelle Raum '{test_room_name}'")
            
            room_request = {
                "room_name": test_room_name,
                "privacy": "public",
                "max_participants": 100
            }
            
            print(f"  📤 Sende Request: {json.dumps(room_request, indent=2)}")
            
            response = requests.post(
                f"{self.api_url}/daily/rooms",
                json=room_request,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                required_fields = ['id', 'name', 'api_created', 'privacy', 'url', 'created_at', 'config']
                has_all_fields = all(field in data for field in required_fields)
                correct_name = data.get('name') == test_room_name
                has_url = data.get('url') and 'daily.co' in data.get('url', '')
                
                success = has_all_fields and correct_name and has_url
                details += f", Alle Felder vorhanden: {has_all_fields}, Korrekter Name: {correct_name}, Gültige URL: {has_url}"
                
                if success:
                    created_room_url = data.get('url')
                    print(f"  ✅ Raum erfolgreich erstellt!")
                    print(f"    - Raum ID: {data.get('id')}")
                    print(f"    - Raum Name: {data.get('name')}")
                    print(f"    - Raum URL: {created_room_url}")
                    print(f"    - Privacy: {data.get('privacy')}")
                    print(f"    - Max Teilnehmer: {data.get('config', {}).get('max_participants', 'N/A')}")
                else:
                    print(f"  ❌ Raum-Erstellung unvollständig: {data}")
            else:
                print(f"  ❌ Fehler beim Erstellen des Raums: {response.status_code}")
                if response.text:
                    print(f"     Response: {response.text[:500]}")
            
            self.log_test("POST /api/daily/rooms", success, details)
            
            if not success:
                print("❌ Raum-Erstellung fehlgeschlagen - Token-Tests können nicht fortgesetzt werden")
                return False
            
            # TEST 3: POST /api/daily/meeting-tokens - Erstelle Admin-Token (is_owner: true)
            print(f"\n🔑 TEST 3: POST /api/daily/meeting-tokens - Erstelle Admin-Token")
            
            admin_token_request = {
                "room_name": test_room_name,
                "user_name": "admin_user",
                "is_owner": True,
                "enable_screenshare": True,
                "enable_recording": False,
                "enable_live_streaming": True
            }
            
            print(f"  📤 Sende Admin Token Request: {json.dumps(admin_token_request, indent=2)}")
            
            response = requests.post(
                f"{self.api_url}/daily/meeting-tokens",
                json=admin_token_request,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                required_fields = ['token', 'room_name', 'user_name', 'is_owner', 'expires_in']
                has_all_fields = all(field in data for field in required_fields)
                is_owner_true = data.get('is_owner') == True
                correct_room = data.get('room_name') == test_room_name
                token_valid = isinstance(data.get('token'), str) and len(data.get('token', '')) > 100
                
                success = has_all_fields and is_owner_true and correct_room and token_valid
                details += f", Alle Felder: {has_all_fields}, Is owner: {is_owner_true}, Korrekter Raum: {correct_room}, Token gültig: {token_valid}"
                
                if success:
                    admin_token = data.get('token')
                    print(f"  ✅ Admin-Token erfolgreich erstellt!")
                    print(f"    - Token Länge: {len(admin_token)} Zeichen")
                    print(f"    - Raum: {data.get('room_name')}")
                    print(f"    - Benutzer: {data.get('user_name')}")
                    print(f"    - Is Owner: {data.get('is_owner')}")
                    print(f"    - Läuft ab in: {data.get('expires_in')} Sekunden")
                    print(f"    - Token (erste 50 Zeichen): {admin_token[:50]}...")
                else:
                    print(f"  ❌ Admin-Token unvollständig: {data}")
            else:
                print(f"  ❌ Fehler beim Erstellen des Admin-Tokens: {response.status_code}")
                if response.text:
                    print(f"     Response: {response.text[:500]}")
            
            self.log_test("POST /api/daily/meeting-tokens (Admin)", success, details)
            
            # TEST 4: POST /api/daily/meeting-tokens - Erstelle Viewer-Token (is_owner: false)
            print(f"\n👁️ TEST 4: POST /api/daily/meeting-tokens - Erstelle Viewer-Token")
            
            viewer_token_request = {
                "room_name": test_room_name,
                "user_name": "viewer_user",
                "is_owner": False,
                "enable_screenshare": False,
                "enable_recording": False,
                "enable_live_streaming": False
            }
            
            print(f"  📤 Sende Viewer Token Request: {json.dumps(viewer_token_request, indent=2)}")
            
            response = requests.post(
                f"{self.api_url}/daily/meeting-tokens",
                json=viewer_token_request,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                required_fields = ['token', 'room_name', 'user_name', 'is_owner', 'expires_in']
                has_all_fields = all(field in data for field in required_fields)
                is_owner_false = data.get('is_owner') == False
                correct_room = data.get('room_name') == test_room_name
                token_valid = isinstance(data.get('token'), str) and len(data.get('token', '')) > 100
                
                success = has_all_fields and is_owner_false and correct_room and token_valid
                details += f", Alle Felder: {has_all_fields}, Is owner: {is_owner_false}, Korrekter Raum: {correct_room}, Token gültig: {token_valid}"
                
                if success:
                    viewer_token = data.get('token')
                    print(f"  ✅ Viewer-Token erfolgreich erstellt!")
                    print(f"    - Token Länge: {len(viewer_token)} Zeichen")
                    print(f"    - Raum: {data.get('room_name')}")
                    print(f"    - Benutzer: {data.get('user_name')}")
                    print(f"    - Is Owner: {data.get('is_owner')}")
                    print(f"    - Läuft ab in: {data.get('expires_in')} Sekunden")
                    print(f"    - Token (erste 50 Zeichen): {viewer_token[:50]}...")
                else:
                    print(f"  ❌ Viewer-Token unvollständig: {data}")
            else:
                print(f"  ❌ Fehler beim Erstellen des Viewer-Tokens: {response.status_code}")
                if response.text:
                    print(f"     Response: {response.text[:500]}")
            
            self.log_test("POST /api/daily/meeting-tokens (Viewer)", success, details)
            
            # CLEANUP: Delete the test room
            print(f"\n🧹 CLEANUP: DELETE /api/daily/rooms/{test_room_name}")
            
            response = requests.delete(f"{self.api_url}/daily/rooms/{test_room_name}", timeout=15)
            
            cleanup_success = response.status_code == 200
            cleanup_details = f"Status: {response.status_code}"
            
            if cleanup_success:
                data = response.json()
                has_message = 'message' in data
                cleanup_success = has_message
                cleanup_details += f", Hat Erfolgsmeldung: {has_message}"
                
                if cleanup_success:
                    print(f"  ✅ Test-Raum erfolgreich gelöscht!")
                    print(f"    - Nachricht: {data.get('message')}")
                else:
                    print(f"  ⚠️ Raum gelöscht, aber unvollständige Response: {data}")
            else:
                print(f"  ❌ Fehler beim Löschen des Raums: {response.status_code}")
                if response.text:
                    print(f"     Response: {response.text[:200]}")
            
            self.log_test("DELETE /api/daily/rooms", cleanup_success, cleanup_details)
            
            return True
            
        except Exception as e:
            print(f"❌ Daily.co Integration Test fehlgeschlagen mit Exception: {str(e)}")
            self.log_test("Daily.co Integration Exception", False, str(e))
            return False

    def run_tests(self):
        """Run all Daily.co tests"""
        print(f"🚀 Daily.co Backend API Tester")
        print(f"📡 Testing against: {self.base_url}")
        print(f"🔗 API URL: {self.api_url}")
        print()
        
        # Run the Daily.co endpoint tests
        success = self.test_daily_co_endpoints()
        
        # Print final summary
        print("\n" + "=" * 80)
        print("📊 DAILY.CO TEST ZUSAMMENFASSUNG")
        print("=" * 80)
        print(f"Tests durchgeführt: {self.tests_total}")
        print(f"Tests bestanden: {self.tests_passed}")
        print(f"Tests fehlgeschlagen: {self.tests_total - self.tests_passed}")
        print(f"Erfolgsrate: {(self.tests_passed/self.tests_total)*100:.1f}%")
        
        print("\n🎯 ERWARTETE ERGEBNISSE ÜBERPRÜFUNG:")
        if self.tests_passed == self.tests_total:
            print("✅ Alle API-Calls erfolgreich (200 Status)")
            print("✅ Raum-Erstellung gab gültige URL zurück")
            print("✅ Token-Erstellung gab gültige JWT-Tokens zurück")
            print("✅ Alle Endpoints funktionsfähig")
            print("\n🚀 BEREIT FÜR FRONTEND-INTEGRATION!")
            print("Die Daily.co Backend APIs sind vollständig funktionsfähig und bereit für Frontend-Code-Änderungen.")
        else:
            print("❌ Einige Tests sind fehlgeschlagen")
            print("⚠️ Frontend-Integration sollte warten bis alle Backend-APIs funktionieren")
        
        return success

if __name__ == "__main__":
    tester = DailyCoTester()
    success = tester.run_tests()
    sys.exit(0 if success else 1)