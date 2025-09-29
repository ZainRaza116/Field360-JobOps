#!/usr/bin/env python
"""
Test script for JobOps API endpoints
"""
import os
import sys
import django
import requests
import json
from datetime import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobops.settings')
django.setup()

from accounts.models import User
from jobs.models import Job, JobTask
from equipment.models import Equipment

def test_endpoints():
    """Test all API endpoints"""
    base_url = "http://localhost:8000/api"
    
    print("🚀 Testing JobOps API Endpoints")
    print("=" * 50)
    
    # Test 1: Login
    print("\n1. Testing Authentication - Login")
    login_data = {
        "email": "admin@jobops.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{base_url}/auth/login/", json=login_data)
        if response.status_code == 200:
            auth_data = response.json()
            access_token = auth_data['access']
            print("✅ Login successful")
            print(f"   User: {auth_data['user']['first_name']} {auth_data['user']['last_name']}")
            print(f"   Role: {auth_data['user']['role_display']}")
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure Django server is running on port 8000")
        return
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    # Headers for authenticated requests
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Test 2: Get Users
    print("\n2. Testing User Management - List Users")
    try:
        response = requests.get(f"{base_url}/auth/users/", headers=headers)
        if response.status_code == 200:
            users = response.json()
            print(f"✅ Retrieved {len(users['results'])} users")
            for user in users['results'][:3]:  # Show first 3 users
                print(f"   - {user['full_name']} ({user['role_display']})")
        else:
            print(f"❌ Failed to get users: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting users: {e}")
    
    # Test 3: Get Jobs
    print("\n3. Testing Job Management - List Jobs")
    try:
        response = requests.get(f"{base_url}/jobs/", headers=headers)
        if response.status_code == 200:
            jobs = response.json()
            print(f"✅ Retrieved {len(jobs['results'])} jobs")
            for job in jobs['results'][:3]:  # Show first 3 jobs
                print(f"   - {job['title']} ({job['status_display']}) - {job['client_name']}")
        else:
            print(f"❌ Failed to get jobs: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting jobs: {e}")
    
    # Test 4: Get Equipment
    print("\n4. Testing Equipment Management - List Equipment")
    try:
        response = requests.get(f"{base_url}/equipment/", headers=headers)
        if response.status_code == 200:
            equipment = response.json()
            print(f"✅ Retrieved {len(equipment['results'])} equipment items")
            for eq in equipment['results'][:3]:  # Show first 3 equipment
                print(f"   - {eq['name']} ({eq['status_display']}) - {eq['serial_number']}")
        else:
            print(f"❌ Failed to get equipment: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting equipment: {e}")
    
    # Test 5: Get Tasks
    print("\n5. Testing Task Management - List Tasks")
    try:
        response = requests.get(f"{base_url}/jobs/tasks/", headers=headers)
        if response.status_code == 200:
            tasks = response.json()
            print(f"✅ Retrieved {len(tasks['results'])} tasks")
            for task in tasks['results'][:3]:  # Show first 3 tasks
                print(f"   - {task['title']} ({task['status_display']}) - Job: {task['job']}")
        else:
            print(f"❌ Failed to get tasks: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting tasks: {e}")
    
    # Test 6: Technician Dashboard
    print("\n6. Testing Technician Dashboard")
    try:
        response = requests.get(f"{base_url}/jobs/technician-dashboard/", headers=headers)
        if response.status_code == 200:
            dashboard = response.json()
            print("✅ Technician dashboard retrieved")
            print(f"   Total tasks: {dashboard['total_tasks']}")
            print(f"   Date range: {dashboard['date_range']['start_date']} to {dashboard['date_range']['end_date']}")
            print(f"   Dashboard data entries: {len(dashboard['dashboard_data'])}")
        else:
            print(f"❌ Failed to get dashboard: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting dashboard: {e}")
    
    # Test 7: Job Statistics
    print("\n7. Testing Job Statistics")
    try:
        response = requests.get(f"{base_url}/jobs/stats/", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            print("✅ Job statistics retrieved")
            print(f"   Total jobs: {stats['total_jobs']}")
            print(f"   Completed jobs: {stats['completed_jobs']}")
            print(f"   Overdue jobs: {stats['overdue_jobs']}")
            print(f"   Completion rate: {stats['completion_rate']}%")
        else:
            print(f"❌ Failed to get job stats: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting job stats: {e}")
    
    # Test 8: Equipment Statistics
    print("\n8. Testing Equipment Statistics")
    try:
        response = requests.get(f"{base_url}/equipment/stats/", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            print("✅ Equipment statistics retrieved")
            print(f"   Total equipment: {stats['total_equipment']}")
            print(f"   Available equipment: {stats['available_equipment']}")
            print(f"   In use equipment: {stats['in_use_equipment']}")
            print(f"   Utilization rate: {stats['utilization_rate']}%")
        else:
            print(f"❌ Failed to get equipment stats: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting equipment stats: {e}")
    
    # Test 9: Create a new job (if user has permission)
    print("\n9. Testing Job Creation")
    try:
        new_job_data = {
            "title": "Test API Job",
            "description": "This is a test job created via API",
            "client_name": "Test Client",
            "client_contact": "Test Contact - 555-9999",
            "priority": "medium",
            "scheduled_date": "2024-01-20T10:00:00Z",
            "estimated_duration": "04:00:00",
            "notes": "Created via API test"
        }
        
        response = requests.post(f"{base_url}/jobs/", json=new_job_data, headers=headers)
        if response.status_code == 201:
            job = response.json()
            print("✅ Job created successfully")
            print(f"   Job ID: {job['id']}")
            print(f"   Title: {job['title']}")
            print(f"   Status: {job['status_display']}")
        else:
            print(f"❌ Failed to create job: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error creating job: {e}")
    
    # Test 10: Get My Jobs
    print("\n10. Testing My Jobs")
    try:
        response = requests.get(f"{base_url}/jobs/my-jobs/", headers=headers)
        if response.status_code == 200:
            my_jobs = response.json()
            print(f"✅ Retrieved {len(my_jobs)} jobs for current user")
            for job in my_jobs[:2]:  # Show first 2 jobs
                print(f"   - {job['title']} ({job['status_display']})")
        else:
            print(f"❌ Failed to get my jobs: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting my jobs: {e}")
    
    # Test 11: Get Available Equipment
    print("\n11. Testing Available Equipment")
    try:
        response = requests.get(f"{base_url}/equipment/available/", headers=headers)
        if response.status_code == 200:
            available_equipment = response.json()
            print(f"✅ Retrieved {len(available_equipment)} available equipment items")
            for eq in available_equipment[:3]:  # Show first 3
                print(f"   - {eq['name']} ({eq['serial_number']})")
        else:
            print(f"❌ Failed to get available equipment: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting available equipment: {e}")
    
    # Test 12: Get Overdue Jobs
    print("\n12. Testing Overdue Jobs")
    try:
        response = requests.get(f"{base_url}/jobs/overdue/", headers=headers)
        if response.status_code == 200:
            overdue_jobs = response.json()
            print(f"✅ Retrieved {len(overdue_jobs)} overdue jobs")
            for job in overdue_jobs[:2]:  # Show first 2
                print(f"   - {job['title']} - {job['client_name']}")
        else:
            print(f"❌ Failed to get overdue jobs: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting overdue jobs: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API Endpoint Testing Complete!")
    print("=" * 50)

if __name__ == "__main__":
    test_endpoints()
