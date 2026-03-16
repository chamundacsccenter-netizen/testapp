#!/usr/bin/env python3
"""
Backend API Testing for Rigi-like Content Monetization App
Tests all authentication, content management, purchase, and earnings APIs
"""

import requests
import json
import base64
from datetime import datetime
import sys

# Backend URL from frontend .env
BACKEND_URL = "https://telegram-paid.preview.emergentagent.com/api"

class ContentMonetizationTester:
    def __init__(self):
        self.creator_token = None
        self.buyer_token = None
        self.creator_user = None
        self.buyer_user = None
        self.created_content = []
        self.test_results = []
        
    def log_test(self, test_name, success, details=""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details
        })
        
    def create_test_thumbnail(self):
        """Create a simple base64 test image"""
        # Simple 1x1 pixel PNG in base64
        return "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    
    def test_creator_registration(self):
        """Test creator user registration"""
        try:
            payload = {
                "name": "Sarah Creator",
                "email": "sarah.creator@example.com",
                "password": "CreatorPass123!",
                "role": "creator"
            }
            
            response = requests.post(f"{BACKEND_URL}/auth/register", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                if "token" in data and "user" in data:
                    self.creator_token = data["token"]
                    self.creator_user = data["user"]
                    self.log_test("Creator Registration", True, f"User ID: {data['user']['_id']}")
                    return True
                else:
                    self.log_test("Creator Registration", False, "Missing token or user in response")
            else:
                self.log_test("Creator Registration", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Creator Registration", False, f"Exception: {str(e)}")
        return False
    
    def test_buyer_registration(self):
        """Test buyer user registration"""
        try:
            payload = {
                "name": "John Buyer",
                "email": "john.buyer@example.com", 
                "password": "BuyerPass123!",
                "role": "buyer"
            }
            
            response = requests.post(f"{BACKEND_URL}/auth/register", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                if "token" in data and "user" in data:
                    self.buyer_token = data["token"]
                    self.buyer_user = data["user"]
                    self.log_test("Buyer Registration", True, f"User ID: {data['user']['_id']}")
                    return True
                else:
                    self.log_test("Buyer Registration", False, "Missing token or user in response")
            else:
                self.log_test("Buyer Registration", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Buyer Registration", False, f"Exception: {str(e)}")
        return False
    
    def test_creator_login(self):
        """Test creator login"""
        try:
            payload = {
                "email": "sarah.creator@example.com",
                "password": "CreatorPass123!"
            }
            
            response = requests.post(f"{BACKEND_URL}/auth/login", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                if "token" in data:
                    self.log_test("Creator Login", True, "Login successful")
                    return True
                else:
                    self.log_test("Creator Login", False, "Missing token in response")
            else:
                self.log_test("Creator Login", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Creator Login", False, f"Exception: {str(e)}")
        return False
    
    def test_profile_access(self):
        """Test profile access with token"""
        try:
            headers = {"Authorization": f"Bearer {self.creator_token}"}
            response = requests.get(f"{BACKEND_URL}/auth/profile", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if "_id" in data and "name" in data and "role" in data:
                    self.log_test("Profile Access", True, f"Role: {data['role']}, Name: {data['name']}")
                    return True
                else:
                    self.log_test("Profile Access", False, "Missing profile fields")
            else:
                self.log_test("Profile Access", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Profile Access", False, f"Exception: {str(e)}")
        return False
    
    def test_content_creation(self):
        """Test content creation by creator"""
        try:
            # Create multiple test content items
            test_contents = [
                {
                    "title": "Advanced Python Programming Course",
                    "description": "Learn advanced Python concepts including decorators, generators, and async programming",
                    "category": "course",
                    "thumbnail": self.create_test_thumbnail(),
                    "contentUrl": "https://example.com/python-course",
                    "price": 99.99
                },
                {
                    "title": "Web Development Masterclass",
                    "description": "Complete guide to modern web development with React and Node.js",
                    "category": "video",
                    "thumbnail": self.create_test_thumbnail(),
                    "contentUrl": "https://example.com/web-dev-video",
                    "price": 149.99
                },
                {
                    "title": "Data Science Fundamentals",
                    "description": "Introduction to data science with Python and machine learning",
                    "category": "document",
                    "thumbnail": self.create_test_thumbnail(),
                    "contentUrl": "https://example.com/data-science-doc",
                    "price": 79.99
                }
            ]
            
            headers = {"Authorization": f"Bearer {self.creator_token}"}
            
            for content_data in test_contents:
                response = requests.post(f"{BACKEND_URL}/content/create", json=content_data, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if "_id" in data and "title" in data:
                        self.created_content.append(data)
                        self.log_test(f"Content Creation - {content_data['title']}", True, f"Content ID: {data['_id']}")
                    else:
                        self.log_test(f"Content Creation - {content_data['title']}", False, "Missing content fields")
                        return False
                else:
                    self.log_test(f"Content Creation - {content_data['title']}", False, f"Status: {response.status_code}, Response: {response.text}")
                    return False
            
            return True
                
        except Exception as e:
            self.log_test("Content Creation", False, f"Exception: {str(e)}")
        return False
    
    def test_get_my_content(self):
        """Test getting creator's content"""
        try:
            headers = {"Authorization": f"Bearer {self.creator_token}"}
            response = requests.get(f"{BACKEND_URL}/content/my-content", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 3:
                    self.log_test("Get My Content", True, f"Found {len(data)} content items")
                    return True
                else:
                    self.log_test("Get My Content", False, f"Expected list with 3+ items, got: {type(data)} with {len(data) if isinstance(data, list) else 0} items")
            else:
                self.log_test("Get My Content", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Get My Content", False, f"Exception: {str(e)}")
        return False
    
    def test_get_single_content(self):
        """Test getting single content by ID"""
        if not self.created_content:
            self.log_test("Get Single Content", False, "No content created to test")
            return False
            
        try:
            content_id = self.created_content[0]["_id"]
            response = requests.get(f"{BACKEND_URL}/content/{content_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "_id" in data and "title" in data:
                    self.log_test("Get Single Content", True, f"Retrieved content: {data['title']}")
                    return True
                else:
                    self.log_test("Get Single Content", False, "Missing content fields")
            else:
                self.log_test("Get Single Content", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Get Single Content", False, f"Exception: {str(e)}")
        return False
    
    def test_update_content(self):
        """Test updating content"""
        if not self.created_content:
            self.log_test("Update Content", False, "No content created to test")
            return False
            
        try:
            content_id = self.created_content[0]["_id"]
            headers = {"Authorization": f"Bearer {self.creator_token}"}
            
            update_data = {
                "title": "Updated Python Programming Course",
                "price": 119.99
            }
            
            response = requests.put(f"{BACKEND_URL}/content/{content_id}", json=update_data, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if data["title"] == update_data["title"] and data["price"] == update_data["price"]:
                    self.log_test("Update Content", True, "Content updated successfully")
                    return True
                else:
                    self.log_test("Update Content", False, "Content not updated properly")
            else:
                self.log_test("Update Content", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Update Content", False, f"Exception: {str(e)}")
        return False
    
    def test_browse_all_content(self):
        """Test browsing all content as buyer"""
        try:
            response = requests.get(f"{BACKEND_URL}/content/all")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 3:
                    self.log_test("Browse All Content", True, f"Found {len(data)} content items")
                    return True
                else:
                    self.log_test("Browse All Content", False, f"Expected list with 3+ items, got: {len(data) if isinstance(data, list) else 0} items")
            else:
                self.log_test("Browse All Content", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Browse All Content", False, f"Exception: {str(e)}")
        return False
    
    def test_search_content(self):
        """Test searching content"""
        try:
            search_query = "Python"
            response = requests.get(f"{BACKEND_URL}/content/search/{search_query}")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 1:
                    self.log_test("Search Content", True, f"Found {len(data)} items for '{search_query}'")
                    return True
                else:
                    self.log_test("Search Content", False, f"No results found for '{search_query}'")
            else:
                self.log_test("Search Content", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Search Content", False, f"Exception: {str(e)}")
        return False
    
    def test_filter_by_category(self):
        """Test filtering content by category"""
        try:
            category = "course"
            response = requests.get(f"{BACKEND_URL}/content/category/{category}")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 1:
                    self.log_test("Filter by Category", True, f"Found {len(data)} items in '{category}' category")
                    return True
                else:
                    self.log_test("Filter by Category", False, f"No results found for category '{category}'")
            else:
                self.log_test("Filter by Category", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Filter by Category", False, f"Exception: {str(e)}")
        return False
    
    def test_purchase_content(self):
        """Test purchasing content as buyer"""
        if not self.created_content:
            self.log_test("Purchase Content", False, "No content available to purchase")
            return False
            
        try:
            content_id = self.created_content[0]["_id"]
            headers = {"Authorization": f"Bearer {self.buyer_token}"}
            
            purchase_data = {"contentId": content_id}
            response = requests.post(f"{BACKEND_URL}/purchase/buy", json=purchase_data, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if "buyerId" in data and "contentId" in data and data["paymentStatus"] == "success":
                    self.log_test("Purchase Content", True, f"Purchase successful, Transaction ID: {data.get('transactionId', 'N/A')}")
                    return True
                else:
                    self.log_test("Purchase Content", False, "Invalid purchase response")
            else:
                self.log_test("Purchase Content", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Purchase Content", False, f"Exception: {str(e)}")
        return False
    
    def test_get_my_purchases(self):
        """Test getting buyer's purchases"""
        try:
            headers = {"Authorization": f"Bearer {self.buyer_token}"}
            response = requests.get(f"{BACKEND_URL}/purchase/my-purchases", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 1:
                    self.log_test("Get My Purchases", True, f"Found {len(data)} purchases")
                    return True
                else:
                    self.log_test("Get My Purchases", False, "No purchases found")
            else:
                self.log_test("Get My Purchases", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Get My Purchases", False, f"Exception: {str(e)}")
        return False
    
    def test_check_purchase_status(self):
        """Test checking if content is purchased"""
        if not self.created_content:
            self.log_test("Check Purchase Status", False, "No content available to check")
            return False
            
        try:
            content_id = self.created_content[0]["_id"]
            headers = {"Authorization": f"Bearer {self.buyer_token}"}
            response = requests.get(f"{BACKEND_URL}/purchase/check/{content_id}", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if "purchased" in data and data["purchased"] == True:
                    self.log_test("Check Purchase Status", True, "Purchase status verified")
                    return True
                else:
                    self.log_test("Check Purchase Status", False, f"Expected purchased=True, got: {data}")
            else:
                self.log_test("Check Purchase Status", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Check Purchase Status", False, f"Exception: {str(e)}")
        return False
    
    def test_creator_earnings(self):
        """Test getting creator earnings"""
        try:
            headers = {"Authorization": f"Bearer {self.creator_token}"}
            response = requests.get(f"{BACKEND_URL}/earnings", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if "totalEarnings" in data and "totalSales" in data and "totalContent" in data:
                    earnings = data["totalEarnings"]
                    sales = data["totalSales"]
                    content_count = data["totalContent"]
                    
                    # Check if earnings increased (should be > 0 after purchase)
                    if earnings > 0 and sales >= 1 and content_count >= 3:
                        self.log_test("Creator Earnings", True, f"Earnings: ${earnings}, Sales: {sales}, Content: {content_count}")
                        return True
                    else:
                        self.log_test("Creator Earnings", False, f"Unexpected values - Earnings: ${earnings}, Sales: {sales}, Content: {content_count}")
                else:
                    self.log_test("Creator Earnings", False, "Missing earnings fields")
            else:
                self.log_test("Creator Earnings", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Creator Earnings", False, f"Exception: {str(e)}")
        return False
    
    def test_delete_content(self):
        """Test deleting content (optional - at the end)"""
        if len(self.created_content) < 2:
            self.log_test("Delete Content", False, "Not enough content to safely delete")
            return False
            
        try:
            # Delete the last created content to avoid affecting other tests
            content_id = self.created_content[-1]["_id"]
            headers = {"Authorization": f"Bearer {self.creator_token}"}
            
            response = requests.delete(f"{BACKEND_URL}/content/{content_id}", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "deleted" in data["message"].lower():
                    self.log_test("Delete Content", True, "Content deleted successfully")
                    return True
                else:
                    self.log_test("Delete Content", False, "Unexpected delete response")
            else:
                self.log_test("Delete Content", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Delete Content", False, f"Exception: {str(e)}")
        return False
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print(f"🚀 Starting Backend API Tests for Content Monetization App")
        print(f"Backend URL: {BACKEND_URL}")
        print("=" * 60)
        
        # Authentication Tests
        print("\n📝 AUTHENTICATION TESTS")
        self.test_creator_registration()
        self.test_buyer_registration()
        self.test_creator_login()
        self.test_profile_access()
        
        # Content Management Tests (Creator)
        print("\n📚 CONTENT MANAGEMENT TESTS")
        self.test_content_creation()
        self.test_get_my_content()
        self.test_get_single_content()
        self.test_update_content()
        
        # Browse Content Tests (Buyer)
        print("\n🔍 BROWSE CONTENT TESTS")
        self.test_browse_all_content()
        self.test_search_content()
        self.test_filter_by_category()
        
        # Purchase Tests
        print("\n💰 PURCHASE TESTS")
        self.test_purchase_content()
        self.test_get_my_purchases()
        self.test_check_purchase_status()
        
        # Earnings Test
        print("\n📊 EARNINGS TESTS")
        self.test_creator_earnings()
        
        # Cleanup Test
        print("\n🗑️ CLEANUP TESTS")
        self.test_delete_content()
        
        # Summary
        print("\n" + "=" * 60)
        print("📋 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if total - passed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  • {result['test']}: {result['details']}")
        
        return passed == total

if __name__ == "__main__":
    tester = ContentMonetizationTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! Backend APIs are working correctly.")
        sys.exit(0)
    else:
        print("\n⚠️ Some tests failed. Check the details above.")
        sys.exit(1)