#!/usr/bin/env python3
"""
Focused test for Zebra Manual Print Endpoint
Tests the POST /api/zebra/manual-print endpoint as specified in review request
"""

import requests
import json
import time

class ZebraManualPrintTester:
    def __init__(self):
        # Use the backend URL from frontend .env
        try:
            with open('/app/frontend/.env', 'r') as f:
                for line in f:
                    if line.startswith('REACT_APP_BACKEND_URL='):
                        base_url = line.split('=', 1)[1].strip()
                        break
                else:
                    base_url = "http://localhost:8001"
        except:
            base_url = "http://localhost:8001"
        
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        if details and success:
            print(f"   Details: {details}")

    def test_zebra_manual_print_endpoint(self):
        """Test the new manual label printing API endpoint POST /api/zebra/manual-print"""
        print("🖨️  Testing Zebra Manual Label Printing API...")
        print(f"🔗 API URL: {self.api_url}")
        print("=" * 80)
        
        # Test 1: Successful manual label print with valid data
        print("\n✅ Test 1: Valid manual label print request...")
        try:
            valid_request = {
                "customer_number": "10299",
                "price": "19,99 €",
                "quantity": 2
            }
            
            response = requests.post(
                f"{self.api_url}/zebra/manual-print",
                json=valid_request,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            
            success = response.status_code == 200
            details = f"POST Status: {response.status_code}"
            
            if success:
                data = response.json()
                print(f"   📋 Response: {json.dumps(data, indent=2)}")
                
                # Check required response fields
                required_fields = ['success', 'total_requested', 'successful_prints', 'customer_number', 'price', 'message', 'results']
                has_all_fields = all(field in data for field in required_fields)
                
                # Validate response structure
                correct_quantity = data.get('total_requested') == 2
                customer_echo = data.get('customer_number') == "10299"
                price_echo = data.get('price') == "19,99 €"
                has_results = isinstance(data.get('results'), list) and len(data.get('results')) == 2
                
                success = has_all_fields and correct_quantity and customer_echo and price_echo and has_results
                details += f", Has all fields: {has_all_fields}, Quantity correct: {correct_quantity}, Customer echo: {customer_echo}, Price echo: {price_echo}, Results array: {has_results}"
                
                if success and has_results:
                    # Check individual result structure
                    first_result = data['results'][0]
                    result_fields = ['label_number', 'total_labels', 'customer_number', 'price', 'timestamp', 'manual_print']
                    has_result_fields = all(field in first_result for field in result_fields)
                    is_manual_print = first_result.get('manual_print') == True
                    
                    success = has_result_fields and is_manual_print
                    details += f", Result structure valid: {has_result_fields}, Manual print flag: {is_manual_print}"
                    
                    print(f"   📋 First Result: {json.dumps(first_result, indent=2)}")
            else:
                try:
                    error_data = response.json()
                    print(f"   ❌ Error Response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"   ❌ Raw Response: {response.text}")
            
            self.log_test("Zebra Manual Print - Valid Request", success, details)
            
        except Exception as e:
            self.log_test("Zebra Manual Print - Valid Request", False, str(e))
        
        # Test 2: Empty customer_number validation
        print("\n❌ Test 2: Empty customer_number validation...")
        try:
            invalid_request = {
                "customer_number": "",
                "price": "19,99 €",
                "quantity": 1
            }
            
            response = requests.post(
                f"{self.api_url}/zebra/manual-print",
                json=invalid_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            success = response.status_code == 400
            details = f"Status: {response.status_code} (should be 400 for empty customer_number)"
            
            if success:
                error_data = response.json()
                has_error_message = 'detail' in error_data and 'kundennummer' in error_data['detail'].lower()
                success = has_error_message
                details += f", Has proper error message: {has_error_message}"
                print(f"   📋 Error Response: {json.dumps(error_data, indent=2)}")
            else:
                try:
                    error_data = response.json()
                    print(f"   📋 Unexpected Response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"   📋 Raw Response: {response.text}")
            
            self.log_test("Zebra Manual Print - Empty Customer Number", success, details)
            
        except Exception as e:
            self.log_test("Zebra Manual Print - Empty Customer Number", False, str(e))
        
        # Test 3: Empty price validation
        print("\n❌ Test 3: Empty price validation...")
        try:
            invalid_request = {
                "customer_number": "10299",
                "price": "",
                "quantity": 1
            }
            
            response = requests.post(
                f"{self.api_url}/zebra/manual-print",
                json=invalid_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            success = response.status_code == 400
            details = f"Status: {response.status_code} (should be 400 for empty price)"
            
            if success:
                error_data = response.json()
                has_error_message = 'detail' in error_data and 'preis' in error_data['detail'].lower()
                success = has_error_message
                details += f", Has proper error message: {has_error_message}"
                print(f"   📋 Error Response: {json.dumps(error_data, indent=2)}")
            else:
                try:
                    error_data = response.json()
                    print(f"   📋 Unexpected Response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"   📋 Raw Response: {response.text}")
            
            self.log_test("Zebra Manual Print - Empty Price", success, details)
            
        except Exception as e:
            self.log_test("Zebra Manual Print - Empty Price", False, str(e))
        
        # Test 4: Invalid quantity (0) validation
        print("\n❌ Test 4: Invalid quantity (0) validation...")
        try:
            invalid_request = {
                "customer_number": "10299",
                "price": "19,99 €",
                "quantity": 0
            }
            
            response = requests.post(
                f"{self.api_url}/zebra/manual-print",
                json=invalid_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            success = response.status_code == 422  # Pydantic validation error
            details = f"Status: {response.status_code} (should be 422 for invalid quantity)"
            
            if success:
                error_data = response.json()
                has_validation_error = 'detail' in error_data
                success = has_validation_error
                details += f", Has validation error: {has_validation_error}"
                print(f"   📋 Validation Error: {json.dumps(error_data, indent=2)}")
            else:
                try:
                    error_data = response.json()
                    print(f"   📋 Unexpected Response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"   📋 Raw Response: {response.text}")
            
            self.log_test("Zebra Manual Print - Invalid Quantity Zero", success, details)
            
        except Exception as e:
            self.log_test("Zebra Manual Print - Invalid Quantity Zero", False, str(e))
        
        # Test 5: Invalid quantity (negative) validation
        print("\n❌ Test 5: Invalid quantity (negative) validation...")
        try:
            invalid_request = {
                "customer_number": "10299",
                "price": "19,99 €",
                "quantity": -1
            }
            
            response = requests.post(
                f"{self.api_url}/zebra/manual-print",
                json=invalid_request,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            success = response.status_code == 422  # Pydantic validation error
            details = f"Status: {response.status_code} (should be 422 for negative quantity)"
            
            if success:
                error_data = response.json()
                has_validation_error = 'detail' in error_data
                success = has_validation_error
                details += f", Has validation error: {has_validation_error}"
                print(f"   📋 Validation Error: {json.dumps(error_data, indent=2)}")
            else:
                try:
                    error_data = response.json()
                    print(f"   📋 Unexpected Response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"   📋 Raw Response: {response.text}")
            
            self.log_test("Zebra Manual Print - Invalid Quantity Negative", success, details)
            
        except Exception as e:
            self.log_test("Zebra Manual Print - Invalid Quantity Negative", False, str(e))
        
        # Test 6: ZebraPrinterService integration
        print("\n🔧 Test 6: ZebraPrinterService integration...")
        try:
            integration_request = {
                "customer_number": "12345",
                "price": "25,50 €",
                "quantity": 1
            }
            
            response = requests.post(
                f"{self.api_url}/zebra/manual-print",
                json=integration_request,
                headers={'Content-Type': 'application/json'},
                timeout=15
            )
            
            success = response.status_code == 200
            details = f"POST Status: {response.status_code}"
            
            if success:
                data = response.json()
                print(f"   📋 Integration Response: {json.dumps(data, indent=2)}")
                
                # Check that ZebraPrinterService was called (results should contain ZPL processing info)
                has_results = isinstance(data.get('results'), list) and len(data.get('results')) > 0
                
                if has_results:
                    result = data['results'][0]
                    # Check for ZebraPrinterService integration indicators
                    has_zpl_processing = any(key in result for key in ['method', 'zpl_code', 'file_path', 'message'])
                    has_timestamp = 'timestamp' in result
                    has_manual_flag = result.get('manual_print') == True
                    
                    success = has_zpl_processing and has_timestamp and has_manual_flag
                    details += f", ZPL processing: {has_zpl_processing}, Timestamp: {has_timestamp}, Manual flag: {has_manual_flag}"
                    
                    print(f"   📋 Service Integration Result: {json.dumps(result, indent=2)}")
                else:
                    success = False
                    details += ", No results array found"
            else:
                try:
                    error_data = response.json()
                    print(f"   ❌ Error Response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"   ❌ Raw Response: {response.text}")
            
            self.log_test("Zebra Manual Print - Service Integration", success, details)
            
        except Exception as e:
            self.log_test("Zebra Manual Print - Service Integration", False, str(e))

    def run_tests(self):
        """Run all zebra manual print tests"""
        print("🚀 Starting Zebra Manual Print Endpoint Testing")
        print(f"📡 Base URL: {self.base_url}")
        print(f"🔗 API URL: {self.api_url}")
        print("=" * 80)
        
        self.test_zebra_manual_print_endpoint()
        
        # Print summary
        print("\n" + "=" * 80)
        print("🏁 ZEBRA MANUAL PRINT TESTING COMPLETE")
        print(f"📊 Results: {self.tests_passed}/{self.tests_run} tests passed")
        print(f"✅ Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL TESTS PASSED!")
        else:
            print("⚠️  Some tests failed - check details above")
        
        print("=" * 80)
        
        return self.tests_passed == self.tests_run

if __name__ == "__main__":
    tester = ZebraManualPrintTester()
    success = tester.run_tests()
    exit(0 if success else 1)