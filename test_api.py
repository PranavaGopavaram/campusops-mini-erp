#!/usr/bin/env python3
"""
CampusOps Mini ERP - API Test Suite
Tests all implemented endpoints with realistic scenarios
"""

import requests
import json
import time
import sys

BASE_URL = "http://localhost:8001"

def test_endpoint(method, url, data=None, expected_status=200):
    """Test an API endpoint and return the response"""
    response = None
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        
        if response is None:
            print(f"  ERROR: No response for {method} {url}")
            return None
            
        print(f"{method} {url} -> {response.status_code}")
        
        if response.status_code != expected_status:
            print(f"  ERROR: Expected {expected_status}, got {response.status_code}")
            print(f"  Response: {response.text}")
            return None
        
        if response.status_code < 300:
            result = response.json()
            print(f"  SUCCESS: {json.dumps(result, indent=2)[:200]}...")
            return result
        else:
            print(f"  Expected error response: {response.text}")
            return None
            
    except Exception as e:
        print(f"  ERROR: {e}")
        return None

def run_tests():
    """Run comprehensive API tests"""
    print("=" * 60)
    print("CampusOps Mini ERP API Test Suite")
    print("=" * 60)
    
    # Test health check
    print("\n1. Testing Health Check")
    test_endpoint("GET", f"{BASE_URL}/health")
    
    # Seed sample data
    print("\n2. Seeding Sample Data")
    test_endpoint("POST", f"{BASE_URL}/seed-data")
    
    # Test Users CRUD
    print("\n3. Testing Users API")
    users = test_endpoint("GET", f"{BASE_URL}/users/")
    if users:
        print(f"  Found {len(users)} users")
    
    # Get specific user
    test_endpoint("GET", f"{BASE_URL}/users/1")
    
    # Create new user
    new_user = {
        "username": "test_admin",
        "role": "admin",
        "email": "admin@test.edu",
        "full_name": "Test Administrator",
        "department": "IT"
    }
    created_user = test_endpoint("POST", f"{BASE_URL}/users/", new_user)
    user_id = created_user["id"] if created_user else None
    
    # Update user
    if user_id:
        updated_user = new_user.copy()
        updated_user["department"] = "IT Administration"
        test_endpoint("PUT", f"{BASE_URL}/users/{user_id}", updated_user)
    
    # Test Assets CRUD
    print("\n4. Testing Assets API")
    assets = test_endpoint("GET", f"{BASE_URL}/assets/")
    if assets:
        print(f"  Found {len(assets)} assets")
    
    # Filter assets by type
    test_endpoint("GET", f"{BASE_URL}/assets/?type=Laptop")
    
    # Get specific asset
    test_endpoint("GET", f"{BASE_URL}/assets/1")
    
    # Create new asset
    new_asset = {
        "name": "Test Server",
        "type": "Server",
        "location": "Test Data Center",
        "status": "In Use",
        "criticality": "High",
        "serial_number": "SRV-TEST-001"
    }
    created_asset = test_endpoint("POST", f"{BASE_URL}/assets/", new_asset)
    asset_id = created_asset["id"] if created_asset else None
    
    # Update asset
    if asset_id:
        updated_asset = new_asset.copy()
        updated_asset["status"] = "Maintenance"
        test_endpoint("PUT", f"{BASE_URL}/assets/{asset_id}", updated_asset)
    
    # Test Tickets CRUD
    print("\n5. Testing Tickets API")
    tickets = test_endpoint("GET", f"{BASE_URL}/tickets/")
    if tickets:
        print(f"  Found {len(tickets)} tickets")
    
    # Filter tickets
    test_endpoint("GET", f"{BASE_URL}/tickets/?status=Open")
    test_endpoint("GET", f"{BASE_URL}/tickets/?priority=High")
    test_endpoint("GET", f"{BASE_URL}/tickets/?status=Open&priority=Critical")
    
    # Get specific ticket
    test_endpoint("GET", f"{BASE_URL}/tickets/1")
    
    # Create new ticket
    new_ticket = {
        "asset_id": 1,
        "description": "Test ticket for critical router issue",
        "created_by_user_id": 1,
        "cost_estimate": 500.0
    }
    created_ticket = test_endpoint("POST", f"{BASE_URL}/tickets/", new_ticket)
    ticket_id = created_ticket["id"] if created_ticket else None
    
    # Update ticket
    if ticket_id:
        ticket_update = {
            "status": "In Progress",
            "priority": "High",
            "assigned_to": 2
        }
        test_endpoint("PUT", f"{BASE_URL}/tickets/{ticket_id}", ticket_update)
        
        # Close ticket
        test_endpoint("POST", f"{BASE_URL}/tickets/{ticket_id}/close", "Resolved test issue")
    
    # Test Approvals CRUD
    print("\n6. Testing Approvals API")
    approvals = test_endpoint("GET", f"{BASE_URL}/approvals/")
    if approvals:
        print(f"  Found {len(approvals)} approvals")
    
    # Filter approvals
    test_endpoint("GET", f"{BASE_URL}/approvals/?status=Pending")
    
    # Get specific approval
    test_endpoint("GET", f"{BASE_URL}/approvals/1")
    
    # Create new approval
    new_approval = {
        "ticket_id": 2,
        "approver_user_id": 3,
        "notes": "High cost repair requires approval"
    }
    created_approval = test_endpoint("POST", f"{BASE_URL}/approvals/", new_approval)
    approval_id = created_approval["id"] if created_approval else None
    
    # Make approval decision
    if approval_id:
        decision = {
            "status": "Approved",
            "notes": "Budget allocation approved"
        }
        test_endpoint("PUT", f"{BASE_URL}/approvals/{approval_id}", decision)
    
    # Test Dashboard Metrics
    print("\n7. Testing Dashboard Metrics")
    metrics = test_endpoint("GET", f"{BASE_URL}/dashboard/metrics")
    if metrics:
        print(f"  MTTR: {metrics.get('mttr_hours', 'N/A')} hours")
        print(f"  Open High Priority: {metrics.get('open_high_priority', 'N/A')} tickets")
        print(f"  Top Problematic Assets: {len(metrics.get('assets_top', []))}")
        print(f"  Top Problematic Locations: {len(metrics.get('locations_top', []))}")
    
    # Test error scenarios
    print("\n8. Testing Error Scenarios")
    # Non-existent resources
    test_endpoint("GET", f"{BASE_URL}/users/999", expected_status=404)
    test_endpoint("GET", f"{BASE_URL}/assets/999", expected_status=404)
    test_endpoint("GET", f"{BASE_URL}/tickets/999", expected_status=404)
    
    # Invalid data
    invalid_user = {"username": "", "role": "invalid"}
    test_endpoint("POST", f"{BASE_URL}/users/", invalid_user, expected_status=400)
    
    print("\n" + "=" * 60)
    print("API Test Suite Completed!")
    print("=" * 60)

if __name__ == "__main__":
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            run_tests()
        else:
            print("Server is not responding correctly. Please start the server first.")
            print("Run: python -m backend.main")
    except requests.exceptions.RequestException:
        print("Server is not running. Please start the server first.")
        print("Run: python -m backend.main")
        sys.exit(1)