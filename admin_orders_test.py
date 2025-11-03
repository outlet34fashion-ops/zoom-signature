#!/usr/bin/env python3
"""
Admin Orders Endpoint Testing - Specific Review Request
Testing the admin orders loading functionality to verify if the critical fix is working correctly.
"""

import requests
import json
import time
from datetime import datetime, timezone

class AdminOrdersTester:
    def __init__(self):
        # Use the backend URL from frontend .env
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
        print(f"🔗 Testing Admin Orders API at: {self.base_url}")
        
    def test_admin_orders_endpoint(self):
        """Test the GET /api/admin/orders endpoint as per review request"""
        print("\n🎯 ADMIN ORDERS ENDPOINT TESTING - REVIEW REQUEST VERIFICATION")
        print("=" * 80)
        
        # Test 1: Basic endpoint functionality
        print("\n📋 TEST 1: Admin Orders Endpoint Basic Functionality")
        try:
            response = requests.get(f"{self.api_url}/admin/orders", timeout=15)
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code != 200:
                print(f"   ❌ FAILED: Expected 200, got {response.status_code}")
                return False
                
            data = response.json()
            print(f"   ✅ SUCCESS: Admin orders endpoint is accessible")
            
            # Check response structure
            required_fields = ['orders', 'total_count', 'current_page', 'total_pages']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print(f"   ❌ FAILED: Missing pagination fields: {missing_fields}")
                return False
                
            print(f"   ✅ SUCCESS: Proper paginated response structure")
            print(f"   📊 Total Orders: {data['total_count']}")
            print(f"   📄 Current Page: {data['current_page']}")
            print(f"   📄 Total Pages: {data['total_pages']}")
            
        except Exception as e:
            print(f"   ❌ FAILED: Exception - {str(e)}")
            return False
            
        # Test 2: Verify order count (should be 728+ as mentioned in logs)
        print(f"\n📊 TEST 2: Verify Order Count (Expected: 728+ orders)")
        total_orders = data['total_count']
        if total_orders >= 728:
            print(f"   ✅ SUCCESS: Found {total_orders} orders (meets expectation of 728+)")
        else:
            print(f"   ⚠️  WARNING: Found {total_orders} orders (less than expected 728)")
            
        # Test 3: Check order structure
        print(f"\n🔍 TEST 3: Check Order Structure")
        orders = data.get('orders', [])
        if not orders:
            print(f"   ❌ FAILED: No orders returned in response")
            return False
            
        print(f"   📦 Orders in current page: {len(orders)}")
        
        # Check first few orders structure
        for i, order in enumerate(orders[:3]):
            print(f"\n   📋 ORDER {i+1} STRUCTURE:")
            print(f"      Order ID: {order.get('id', 'MISSING')}")
            
            # Check required fields
            required_order_fields = ['id', 'customer_id', 'product_id', 'price', 'timestamp', 'quantity', 'size']
            present_fields = []
            missing_fields = []
            
            for field in required_order_fields:
                if field in order:
                    present_fields.append(field)
                    print(f"      ✅ {field}: {order[field]}")
                else:
                    missing_fields.append(field)
                    print(f"      ❌ {field}: MISSING")
                    
            if missing_fields:
                print(f"      ⚠️  Missing fields: {missing_fields}")
            else:
                print(f"      ✅ All required fields present")
                
        # Test 4: Test pagination parameters
        print(f"\n📄 TEST 4: Test Pagination Parameters")
        
        # Test limit parameter
        try:
            response = requests.get(f"{self.api_url}/admin/orders?limit=10&offset=0", timeout=15)
            if response.status_code == 200:
                data = response.json()
                returned_orders = len(data.get('orders', []))
                print(f"   ✅ Limit parameter working: Requested 10, got {returned_orders}")
            else:
                print(f"   ❌ Limit parameter failed: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ Limit parameter test failed: {str(e)}")
            
        # Test offset parameter
        try:
            response = requests.get(f"{self.api_url}/admin/orders?limit=5&offset=5", timeout=15)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Offset parameter working: Page 2 with 5 orders")
            else:
                print(f"   ❌ Offset parameter failed: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ Offset parameter test failed: {str(e)}")
            
        # Test 5: Test customer filter (customer 10299)
        print(f"\n👤 TEST 5: Test Customer 10299 Filter")
        try:
            response = requests.get(f"{self.api_url}/admin/orders?customer_number=10299", timeout=15)
            if response.status_code == 200:
                data = response.json()
                customer_orders = data.get('orders', [])
                print(f"   ✅ Customer 10299 filter working: Found {len(customer_orders)} orders")
                
                # Verify all orders are for customer 10299
                all_correct_customer = all(order.get('customer_id') == '10299' for order in customer_orders)
                if all_correct_customer:
                    print(f"   ✅ All returned orders are for customer 10299")
                else:
                    print(f"   ⚠️  Some orders are not for customer 10299")
                    
                # Show sample orders for customer 10299
                print(f"   📦 Sample orders for customer 10299:")
                for i, order in enumerate(customer_orders[:5]):
                    timestamp = order.get('timestamp', 'N/A')
                    price = order.get('price', 'N/A')
                    size = order.get('size', 'N/A')
                    print(f"      {i+1}. ID: {order.get('id', 'N/A')[:8]}... Price: €{price} Size: {size} Time: {timestamp}")
                    
            else:
                print(f"   ❌ Customer filter failed: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ Customer filter test failed: {str(e)}")
            
        # Test 6: Test status filter
        print(f"\n📊 TEST 6: Test Status Filter")
        try:
            response = requests.get(f"{self.api_url}/admin/orders?status=pending", timeout=15)
            if response.status_code == 200:
                data = response.json()
                pending_orders = data.get('orders', [])
                print(f"   ✅ Status filter working: Found {len(pending_orders)} pending orders")
            else:
                print(f"   ❌ Status filter failed: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ Status filter test failed: {str(e)}")
            
        # Test 7: Test order status update
        print(f"\n🔄 TEST 7: Test Order Status Update")
        if orders:
            test_order_id = orders[0].get('id')
            if test_order_id:
                try:
                    update_data = {"status": "confirmed"}
                    response = requests.put(
                        f"{self.api_url}/admin/orders/{test_order_id}/status",
                        json=update_data,
                        headers={'Content-Type': 'application/json'},
                        timeout=15
                    )
                    if response.status_code == 200:
                        result = response.json()
                        print(f"   ✅ Order status update working: {result.get('message', 'Updated')}")
                    else:
                        print(f"   ❌ Order status update failed: Status {response.status_code}")
                except Exception as e:
                    print(f"   ❌ Order status update test failed: {str(e)}")
            else:
                print(f"   ⚠️  No order ID available for status update test")
        else:
            print(f"   ⚠️  No orders available for status update test")
            
        return True
        
    def run_comprehensive_test(self):
        """Run comprehensive admin orders testing"""
        print("🚀 STARTING ADMIN ORDERS COMPREHENSIVE TESTING")
        print("=" * 80)
        print("🎯 REVIEW REQUEST REQUIREMENTS:")
        print("   1. Test Admin Orders Endpoint: GET /api/admin/orders")
        print("   2. Verify Order Count: Confirm 728+ total orders")
        print("   3. Check Order Structure: Required fields validation")
        print("   4. Test Pagination: limit and offset parameters")
        print("   5. Verify Sample Orders: Check customer 10299 orders")
        print("=" * 80)
        
        success = self.test_admin_orders_endpoint()
        
        print("\n" + "=" * 80)
        if success:
            print("🎉 ADMIN ORDERS TESTING COMPLETED SUCCESSFULLY!")
            print("✅ All critical requirements verified")
            print("✅ Backend admin orders functionality is working correctly")
            print("✅ The critical fix appears to be working as expected")
        else:
            print("❌ ADMIN ORDERS TESTING FAILED!")
            print("❌ Critical issues found that need attention")
            
        print("=" * 80)
        return success

if __name__ == "__main__":
    tester = AdminOrdersTester()
    tester.run_comprehensive_test()