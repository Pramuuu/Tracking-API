#!/usr/bin/env python3
"""
Sample Tracking API Test Script
This script demonstrates the core functionality of the Sample Tracking API.
"""

import requests
import json
from datetime import datetime, timedelta

# API Configuration
BASE_URL = "http://localhost:8000/api/v1"
HEADERS = {"Content-Type": "application/json"}

def test_api():
    """Test the Sample Tracking API functionality"""
    
    print("🚀 Testing Sample Tracking API")
    print("=" * 50)
    
    # Test 1: Register Admin User
    print("\n1. Registering Admin User...")
    admin_data = {
        "email": "admin@sampletracking.com",
        "username": "admin",
        "password": "admin123",
        "full_name": "System Administrator",
        "role": "admin"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=admin_data, headers=HEADERS)
    if response.status_code == 200:
        print("✅ Admin user registered successfully")
        admin_user = response.json()
    else:
        print(f"❌ Failed to register admin: {response.text}")
        return
    
    # Test 2: Login and Get Token
    print("\n2. Logging in...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data["access_token"]
        print("✅ Login successful")
        print(f"   Token: {access_token[:20]}...")
    else:
        print(f"❌ Login failed: {response.text}")
        return
    
    # Update headers with token
    auth_headers = {**HEADERS, "Authorization": f"Bearer {access_token}"}
    
    # Test 3: Register Agent User
    print("\n3. Registering Agent User...")
    agent_data = {
        "email": "agent@sampletracking.com",
        "username": "agent1",
        "password": "agent123",
        "full_name": "John Agent",
        "role": "agent"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=agent_data, headers=auth_headers)
    if response.status_code == 200:
        print("✅ Agent user registered successfully")
        agent_user = response.json()
    else:
        print(f"❌ Failed to register agent: {response.text}")
        return
    
    # Test 4: Create Hospital
    print("\n4. Creating Hospital...")
    hospital_data = {
        "name": "City General Hospital",
        "address": "123 Main Street, Downtown City",
        "contact_person": "Dr. Sarah Johnson",
        "contact_phone": "+1-555-0123",
        "contact_email": "contact@cityhospital.com"
    }
    
    response = requests.post(f"{BASE_URL}/hospitals/", json=hospital_data, headers=auth_headers)
    if response.status_code == 200:
        print("✅ Hospital created successfully")
        hospital = response.json()
        hospital_id = hospital["id"]
    else:
        print(f"❌ Failed to create hospital: {response.text}")
        return
    
    # Test 5: Add New Sample
    print("\n5. Adding New Sample...")
    sample_data = {
        "patient_name": "John Doe",
        "sample_type": "Blood",
        "priority": "normal",
        "scheduled_pickup_time": (datetime.now() + timedelta(hours=2)).isoformat(),
        "hospital_id": hospital_id,
        "notes": "Routine blood work for annual checkup"
    }
    
    response = requests.post(f"{BASE_URL}/samples/", json=sample_data, headers=auth_headers)
    if response.status_code == 200:
        print("✅ Sample added successfully")
        sample = response.json()
        sample_id = sample["id"]
        print(f"   Sample ID: {sample['sample_id']}")
    else:
        print(f"❌ Failed to add sample: {response.text}")
        return
    
    # Test 6: Add Another Sample (High Priority)
    print("\n6. Adding High Priority Sample...")
    urgent_sample_data = {
        "patient_name": "Jane Smith",
        "sample_type": "Urine",
        "priority": "urgent",
        "scheduled_pickup_time": (datetime.now() + timedelta(hours=1)).isoformat(),
        "hospital_id": hospital_id,
        "notes": "Emergency testing required"
    }
    
    response = requests.post(f"{BASE_URL}/samples/", json=urgent_sample_data, headers=auth_headers)
    if response.status_code == 200:
        print("✅ Urgent sample added successfully")
        urgent_sample = response.json()
        urgent_sample_id = urgent_sample["id"]
        print(f"   Sample ID: {urgent_sample['sample_id']}")
    else:
        print(f"❌ Failed to add urgent sample: {response.text}")
        return
    
    # Test 7: Get All Samples
    print("\n7. Fetching All Samples...")
    response = requests.get(f"{BASE_URL}/samples/", headers=auth_headers)
    if response.status_code == 200:
        samples = response.json()
        print(f"✅ Retrieved {len(samples)} samples")
        for sample in samples:
            print(f"   - {sample['sample_id']}: {sample['patient_name']} ({sample['status']})")
    else:
        print(f"❌ Failed to fetch samples: {response.text}")
    
    # Test 8: Get Sample Statistics
    print("\n8. Getting Sample Statistics...")
    response = requests.get(f"{BASE_URL}/samples/statistics/overview", headers=auth_headers)
    if response.status_code == 200:
        stats = response.json()
        print("✅ Sample statistics retrieved")
        print(f"   Total: {stats['total_samples']}")
        print(f"   Scheduled: {stats['scheduled_samples']}")
        print(f"   Collected: {stats['collected_samples']}")
        print(f"   Delivered: {stats['delivered_samples']}")
    else:
        print(f"❌ Failed to get statistics: {response.text}")
    
    # Test 9: Login as Agent
    print("\n9. Logging in as Agent...")
    agent_login_data = {
        "username": "agent1",
        "password": "agent123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=agent_login_data)
    if response.status_code == 200:
        agent_token_data = response.json()
        agent_access_token = agent_token_data["access_token"]
        print("✅ Agent login successful")
    else:
        print(f"❌ Agent login failed: {response.text}")
        return
    
    agent_auth_headers = {**HEADERS, "Authorization": f"Bearer {agent_access_token}"}
    
    # Test 10: Get Agent's Samples
    print("\n10. Getting Agent's Samples...")
    response = requests.get(f"{BASE_URL}/samples/agent/me/samples", headers=agent_auth_headers)
    if response.status_code == 200:
        agent_samples = response.json()
        print(f"✅ Agent has {agent_samples['total_count']} samples")
        print(f"   Pending: {agent_samples['pending_count']}")
        print(f"   Collected: {agent_samples['collected_count']}")
    else:
        print(f"❌ Failed to get agent samples: {response.text}")
    
    # Test 11: Mark Sample as Collected
    print("\n11. Marking Sample as Collected...")
    collection_data = {
        "sample_id": sample_id,
        "notes": "Sample collected successfully, patient was cooperative"
    }
    
    response = requests.post(f"{BASE_URL}/collections/mark-collected", 
                           params={"sample_id": sample_id, "notes": "Sample collected successfully"}, 
                           headers=agent_auth_headers)
    if response.status_code == 200:
        print("✅ Sample marked as collected")
        collection_result = response.json()
        print(f"   Collection ID: {collection_result['collection_id']}")
    else:
        print(f"❌ Failed to mark sample as collected: {response.text}")
    
    # Test 12: Report Delay
    print("\n12. Reporting Delay...")
    delay_data = {
        "sample_id": urgent_sample_id,
        "delay_reason": "Traffic congestion on main highway",
        "estimated_delay_hours": 2
    }
    
    response = requests.post(f"{BASE_URL}/delays/report", json=delay_data, headers=agent_auth_headers)
    if response.status_code == 200:
        print("✅ Delay reported successfully")
        delay_report = response.json()
        print(f"   Delay ID: {delay_report['id']}")
        print(f"   Reason: {delay_report['delay_reason']}")
    else:
        print(f"❌ Failed to report delay: {response.text}")
    
    # Test 13: Get Updated Statistics
    print("\n13. Getting Updated Statistics...")
    response = requests.get(f"{BASE_URL}/samples/statistics/overview", headers=auth_headers)
    if response.status_code == 200:
        updated_stats = response.json()
        print("✅ Updated statistics retrieved")
        print(f"   Total: {updated_stats['total_samples']}")
        print(f"   Scheduled: {updated_stats['scheduled_samples']}")
        print(f"   Collected: {updated_stats['collected_samples']}")
        print(f"   Delayed: {updated_stats['delayed_samples']}")
    else:
        print(f"❌ Failed to get updated statistics: {response.text}")
    
    print("\n" + "=" * 50)
    print("🎉 API Testing Completed Successfully!")
    print("📚 Visit http://localhost:8000/docs for interactive API documentation")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the API server.")
        print("   Make sure the server is running with: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"❌ An error occurred: {e}") 