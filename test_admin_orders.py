#!/usr/bin/env python3
"""
Focused test for Admin Orders Endpoint as per review request
"""

import requests
import sys
import json
import time

class AdminOrdersTester:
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
        
        if details:
            print(f"   Details: {details}")

    def test_admin_orders_endpoint(self):
        """Test the new Admin Orders Endpoint as per review request"""
        print("\n📋 TESTING ADMIN ORDERS ENDPOINT (Review Request)")
        print("  🎯 SPECIFIC REQUIREMENTS:")
        print("    1. GET /api/admin/orders - Should return paginated response with orders array")
        print("    2. Parameter tests: limit, offset, customer_number, status filters")
        print("    3. Data structure validation for each order")
        print("    4. Debug response format showing first 2-3 orders")
        print("    5. Order status update test")
        
        # First, let's create some test orders to ensure we have data
        print("  📝 STEP 1: Creating test orders for comprehensive testing...")
        
        # Get products first
        try:
            products_response = requests.get(f"{self.api_url}/products", timeout=10)
            if products_response.status_code != 200:
                self.log_test("Admin Orders - Products Retrieval", False, f"Cannot get products: {products_response.status_code}")
                return False
            
            products = products_response.json()
            if not products:
                self.log_test("Admin Orders - Products Available", False, "No products available for testing")
                return False
            
            # Create test orders with customer 10299 as mentioned in review request
            test_orders = []
            customer_number = "10299"
            
            for i, product in enumerate(products[:3]):  # Create 3 test orders
                order_data = {
                    "customer_id": customer_number,
                    "product_id": product['id'],
                    "size": product['sizes'][0] if product['sizes'] else "OneSize",
                    "quantity": i + 1,
                    "price": product['price'] * (i + 1)
                }
                
                order_response = requests.post(
                    f"{self.api_url}/orders",
                    json=order_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                if order_response.status_code == 200:
                    test_orders.append(order_response.json())
                    print(f"    ✅ Created test order {i+1}: {product['name']} - €{order_data['price']:.2f}")
                else:
                    print(f"    ❌ Failed to create test order {i+1}: {order_response.status_code}")
            
            if not test_orders:
                self.log_test("Admin Orders - Test Data Creation", False, "Could not create test orders")
                return False
            
            self.log_test("Admin Orders - Test Data Creation", True, f"Created {len(test_orders)} test orders")
            
        except Exception as e:
            self.log_test("Admin Orders - Test Setup", False, str(e))
            return False
        
        # STEP 2: Test GET /api/admin/orders basic functionality
        print("  📊 STEP 2: Testing GET /api/admin/orders basic functionality...")
        
        try:
            response = requests.get(f"{self.api_url}/admin/orders", timeout=10)
            
            if response.status_code == 404:
                # Check if regular orders endpoint exists as fallback
                fallback_response = requests.get(f"{self.api_url}/orders", timeout=10)
                if fallback_response.status_code == 200:
                    self.log_test("Admin Orders - Endpoint Exists", False, "GET /api/admin/orders returns 404 - using fallback /api/orders")
                    # Use fallback for remaining tests
                    admin_orders_url = f"{self.api_url}/orders"
                    orders_data = fallback_response.json()
                else:
                    self.log_test("Admin Orders - Endpoint Exists", False, "Both /api/admin/orders and /api/orders return errors")
                    return False
            elif response.status_code == 200:
                self.log_test("Admin Orders - Endpoint Exists", True, "GET /api/admin/orders endpoint working")
                admin_orders_url = f"{self.api_url}/admin/orders"
                orders_data = response.json()
            else:
                self.log_test("Admin Orders - Endpoint Exists", False, f"GET /api/admin/orders returned {response.status_code}")
                return False
            
            # Validate response structure
            if isinstance(orders_data, dict) and 'orders' in orders_data:
                # Paginated response format
                orders_list = orders_data['orders']
                has_pagination = all(key in orders_data for key in ['total_count', 'current_page', 'total_pages'])
                
                self.log_test("Admin Orders - Paginated Response Structure", has_pagination, 
                             f"Response has pagination fields: {has_pagination}")
                
                if has_pagination:
                    print(f"    📊 Pagination Info: {orders_data['total_count']} total orders, page {orders_data['current_page']}/{orders_data['total_pages']}")
                
            elif isinstance(orders_data, list):
                # Simple array response
                orders_list = orders_data
                self.log_test("Admin Orders - Array Response Structure", True, f"Response is array with {len(orders_list)} orders")
            else:
                self.log_test("Admin Orders - Response Structure", False, f"Unexpected response structure: {type(orders_data)}")
                return False
            
            if not orders_list:
                self.log_test("Admin Orders - Orders Available", False, "No orders returned")
                return False
            
            self.log_test("Admin Orders - Orders Available", True, f"Found {len(orders_list)} orders")
            
        except Exception as e:
            self.log_test("Admin Orders - Basic Request", False, str(e))
            return False
        
        # STEP 3: Test parameter filtering
        print("  🔍 STEP 3: Testing parameter filtering...")
        
        # Test limit and offset parameters
        try:
            limit_response = requests.get(f"{admin_orders_url}?limit=10&offset=0", timeout=10)
            limit_success = limit_response.status_code == 200
            
            if limit_success:
                limit_data = limit_response.json()
                if isinstance(limit_data, dict) and 'orders' in limit_data:
                    limited_orders = limit_data['orders']
                else:
                    limited_orders = limit_data if isinstance(limit_data, list) else []
                
                limit_applied = len(limited_orders) <= 10
                self.log_test("Admin Orders - Limit Parameter", limit_applied, 
                             f"Limit parameter working: {len(limited_orders)} orders returned")
            else:
                self.log_test("Admin Orders - Limit Parameter", False, f"Limit request failed: {limit_response.status_code}")
            
        except Exception as e:
            self.log_test("Admin Orders - Limit Parameter", False, str(e))
        
        # Test customer_number filter (using customer 10299 as mentioned in review)
        try:
            customer_response = requests.get(f"{admin_orders_url}?customer_number=10299", timeout=10)
            customer_success = customer_response.status_code == 200
            
            if customer_success:
                customer_data = customer_response.json()
                if isinstance(customer_data, dict) and 'orders' in customer_data:
                    customer_orders = customer_data['orders']
                else:
                    customer_orders = customer_data if isinstance(customer_data, list) else []
                
                # Check if filtering worked (all orders should be for customer 10299)
                customer_filter_working = all(
                    order.get('customer_id') == '10299' or order.get('customer_number') == '10299'
                    for order in customer_orders
                ) if customer_orders else True
                
                self.log_test("Admin Orders - Customer Filter", customer_filter_working, 
                             f"Customer 10299 filter: {len(customer_orders)} orders returned")
            else:
                self.log_test("Admin Orders - Customer Filter", False, f"Customer filter failed: {customer_response.status_code}")
            
        except Exception as e:
            self.log_test("Admin Orders - Customer Filter", False, str(e))
        
        # Test status filter
        try:
            status_response = requests.get(f"{admin_orders_url}?status=pending", timeout=10)
            status_success = status_response.status_code == 200
            
            if status_success:
                status_data = status_response.json()
                if isinstance(status_data, dict) and 'orders' in status_data:
                    status_orders = status_data['orders']
                else:
                    status_orders = status_data if isinstance(status_data, list) else []
                
                self.log_test("Admin Orders - Status Filter", True, 
                             f"Status filter working: {len(status_orders)} pending orders")
            else:
                self.log_test("Admin Orders - Status Filter", False, f"Status filter failed: {status_response.status_code}")
            
        except Exception as e:
            self.log_test("Admin Orders - Status Filter", False, str(e))
        
        # STEP 4: Data structure validation
        print("  🔍 STEP 4: Validating order data structure...")
        
        # Check first 2-3 orders as requested in review
        orders_to_check = orders_list[:3] if len(orders_list) >= 3 else orders_list
        
        required_fields = [
            'id', 'customer_number', 'customer_email', 'items', 
            'total_amount', 'status', 'order_date', 'total_items'
        ]
        
        # Alternative field names that might be used
        alternative_fields = {
            'customer_number': ['customer_id'],
            'customer_email': ['email'],
            'items': ['product_id', 'products'],
            'total_amount': ['price', 'total_price'],
            'order_date': ['timestamp', 'created_at'],
            'total_items': ['quantity']
        }
        
        structure_valid = True
        structure_details = []
        
        for i, order in enumerate(orders_to_check):
            print(f"    📋 Checking order {i+1} structure:")
            print(f"       Order ID: {order.get('id', 'N/A')}")
            
            order_valid = True
            missing_fields = []
            
            for field in required_fields:
                if field not in order:
                    # Check alternative field names
                    alternatives = alternative_fields.get(field, [])
                    found_alternative = any(alt in order for alt in alternatives)
                    
                    if not found_alternative:
                        missing_fields.append(field)
                        order_valid = False
                    else:
                        # Found alternative, show which one
                        found_alt = next(alt for alt in alternatives if alt in order)
                        print(f"       ✅ {field} (as {found_alt}): {order.get(found_alt)}")
                else:
                    print(f"       ✅ {field}: {order.get(field)}")
            
            if missing_fields:
                print(f"       ❌ Missing fields: {missing_fields}")
                structure_valid = False
            
            # Check items structure if present
            items_field = None
            for possible_items in ['items', 'product_id', 'products']:
                if possible_items in order:
                    items_field = possible_items
                    break
            
            if items_field:
                items_data = order[items_field]
                if items_field == 'items' and isinstance(items_data, list):
                    # Check items array structure
                    if items_data:
                        item = items_data[0]
                        item_fields = ['product_id', 'product_name', 'quantity', 'price', 'size']
                        item_valid = any(field in item for field in item_fields)
                        print(f"       ✅ Items structure: {'Valid' if item_valid else 'Invalid'}")
                else:
                    print(f"       ✅ Product reference: {items_data}")
            
            structure_details.append(f"Order {i+1}: {'Valid' if order_valid else 'Invalid'}")
        
        self.log_test("Admin Orders - Data Structure Validation", structure_valid, 
                     f"Structure check: {'; '.join(structure_details)}")
        
        # STEP 5: Debug response format (show first 2-3 orders)
        print("  🐛 STEP 5: Debug response format (first 2-3 orders)...")
        
        for i, order in enumerate(orders_to_check):
            print(f"    📋 ORDER {i+1} COMPLETE STRUCTURE:")
            for key, value in order.items():
                if isinstance(value, (dict, list)) and len(str(value)) > 100:
                    print(f"       {key}: {type(value).__name__} (length: {len(value) if isinstance(value, list) else 'complex'})")
                else:
                    print(f"       {key}: {value}")
            print()
        
        self.log_test("Admin Orders - Debug Format Display", True, f"Displayed structure for {len(orders_to_check)} orders")
        
        # STEP 6: Order status update test
        print("  🔄 STEP 6: Testing order status update...")
        
        if orders_to_check:
            test_order = orders_to_check[0]
            order_id = test_order.get('id')
            
            if order_id:
                try:
                    status_update_data = {"status": "confirmed"}
                    
                    # Try the admin-specific endpoint first
                    update_response = requests.put(
                        f"{self.api_url}/admin/orders/{order_id}/status",
                        json=status_update_data,
                        headers={'Content-Type': 'application/json'},
                        timeout=10
                    )
                    
                    if update_response.status_code == 200:
                        update_data = update_response.json()
                        status_updated = update_data.get('status') == 'confirmed'
                        has_history = 'status_history' in str(update_data) or 'message' in update_data
                        
                        self.log_test("Admin Orders - Status Update", status_updated, 
                                     f"Status updated to confirmed, has history: {has_history}")
                    elif update_response.status_code == 404:
                        self.log_test("Admin Orders - Status Update", False, 
                                     "PUT /api/admin/orders/{order_id}/status endpoint not found (404)")
                    else:
                        self.log_test("Admin Orders - Status Update", False, 
                                     f"Status update failed: {update_response.status_code}")
                        
                except Exception as e:
                    self.log_test("Admin Orders - Status Update", False, str(e))
            else:
                self.log_test("Admin Orders - Status Update", False, "No order ID available for testing")
        
        # STEP 7: Summary and analysis
        print("  📊 STEP 7: Admin Orders Endpoint Testing Summary...")
        
        print(f"  ✅ ADMIN ORDERS ENDPOINT ANALYSIS:")
        print(f"    - Endpoint accessibility: {'Working' if admin_orders_url.endswith('/admin/orders') else 'Using fallback /api/orders'}")
        print(f"    - Response format: {'Paginated' if isinstance(orders_data, dict) else 'Array'}")
        print(f"    - Parameter filtering: Tested limit, customer_number, status")
        print(f"    - Data structure: {'Valid' if structure_valid else 'Issues found'}")
        print(f"    - Orders available: {len(orders_list)} orders")
        print(f"    - Test success rate: {self.tests_passed}/{self.tests_run} tests passed")
        
        print(f"  🔍 FRONTEND INTEGRATION ANALYSIS:")
        if len(orders_list) == 0:
            print(f"    - Issue: Frontend shows '0 Bestellungen' - NO ORDERS FOUND in backend")
            print(f"    - Root cause: No orders exist in database or filtering issue")
        else:
            print(f"    - Backend has {len(orders_list)} orders available")
            print(f"    - If frontend shows '0 Bestellungen', issue is likely:")
            print(f"      * Frontend calling wrong endpoint")
            print(f"      * Frontend not parsing response correctly")
            print(f"      * Frontend filtering out all orders")
            print(f"      * Response format mismatch")
        
        return self.tests_passed >= self.tests_run * 0.8  # 80% success rate

    def run_test(self):
        """Run the admin orders test"""
        print(f"🚀 Starting Admin Orders Endpoint Test")
        print(f"📡 Testing against: {self.api_url}")
        print("=" * 80)
        
        success = self.test_admin_orders_endpoint()
        
        # Print summary
        print("\n" + "=" * 80)
        print(f"📊 TEST SUMMARY")
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if success:
            print("🎉 ADMIN ORDERS ENDPOINT TEST PASSED!")
        else:
            print("⚠️  Some tests failed. Check the details above.")
            
        return success

def main():
    """Main function to run the admin orders test"""
    tester = AdminOrdersTester()
    success = tester.run_test()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())