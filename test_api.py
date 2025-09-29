#!/usr/bin/env python
"""
Test script for JobOps API endpoints using Django test client
"""
import os
import sys
import django
import json
from datetime import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobops.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import User
from jobs.models import Job, JobTask
from equipment.models import Equipment

def test_endpoints():
    """Test all API endpoints using Django test client"""
    print("🚀 Testing JobOps API Endpoints")
    print("=" * 50)
    
    # Create test client
    client = Client()
    
    # Get admin user
    try:
        admin_user = User.objects.get(email='admin@jobops.com')
        print(f"✅ Found admin user: {admin_user.get_full_name()}")
    except User.DoesNotExist:
        print("❌ Admin user not found")
        return
    
    # Generate JWT token
    refresh = RefreshToken.for_user(admin_user)
    access_token = str(refresh.access_token)
    
    # Headers for authenticated requests
    headers = {
        'HTTP_AUTHORIZATION': f'Bearer {access_token}',
        'CONTENT_TYPE': 'application/json'
    }
    
    # Test 1: Login endpoint
    print("\n1. Testing Authentication - Login")
    login_data = {
        "email": "admin@jobops.com",
        "password": "admin123"
    }
    
    response = client.post('/api/auth/login/', 
                          data=json.dumps(login_data),
                          content_type='application/json')
    
    if response.status_code == 200:
        auth_data = response.json()
        print("✅ Login successful")
        print(f"   User: {auth_data['user']['first_name']} {auth_data['user']['last_name']}")
        print(f"   Role: {auth_data['user']['role_display']}")
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 2: Get Users
    print("\n2. Testing User Management - List Users")
    response = client.get('/api/auth/users/', **headers)
    
    if response.status_code == 200:
        users = response.json()
        print(f"✅ Retrieved {len(users['results'])} users")
        for user in users['results'][:3]:  # Show first 3 users
            print(f"   - {user['full_name']} ({user['role_display']})")
    else:
        print(f"❌ Failed to get users: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 3: Get Jobs
    print("\n3. Testing Job Management - List Jobs")
    response = client.get('/api/jobs/', **headers)
    
    if response.status_code == 200:
        jobs = response.json()
        print(f"✅ Retrieved {len(jobs['results'])} jobs")
        for job in jobs['results'][:3]:  # Show first 3 jobs
            print(f"   - {job['title']} ({job['status_display']}) - {job['client_name']}")
    else:
        print(f"❌ Failed to get jobs: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 4: Get Equipment
    print("\n4. Testing Equipment Management - List Equipment")
    response = client.get('/api/equipment/', **headers)
    
    if response.status_code == 200:
        equipment = response.json()
        print(f"✅ Retrieved {len(equipment['results'])} equipment items")
        for eq in equipment['results'][:3]:  # Show first 3 equipment
            print(f"   - {eq['name']} ({eq['status_display']}) - {eq['serial_number']}")
    else:
        print(f"❌ Failed to get equipment: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 5: Get Tasks
    print("\n5. Testing Task Management - List Tasks")
    response = client.get('/api/jobs/tasks/', **headers)
    
    if response.status_code == 200:
        tasks = response.json()
        print(f"✅ Retrieved {len(tasks['results'])} tasks")
        for task in tasks['results'][:3]:  # Show first 3 tasks
            print(f"   - {task['title']} ({task['status_display']}) - Job: {task['job']}")
    else:
        print(f"❌ Failed to get tasks: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 6: Technician Dashboard
    print("\n6. Testing Technician Dashboard")
    response = client.get('/api/jobs/technician-dashboard/', **headers)
    
    if response.status_code == 200:
        dashboard = response.json()
        print("✅ Technician dashboard retrieved")
        print(f"   Total tasks: {dashboard['total_tasks']}")
        print(f"   Date range: {dashboard['date_range']['start_date']} to {dashboard['date_range']['end_date']}")
        print(f"   Dashboard data entries: {len(dashboard['dashboard_data'])}")
    else:
        print(f"❌ Failed to get dashboard: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 7: Job Statistics
    print("\n7. Testing Job Statistics")
    response = client.get('/api/jobs/stats/', **headers)
    
    if response.status_code == 200:
        stats = response.json()
        print("✅ Job statistics retrieved")
        print(f"   Total jobs: {stats['total_jobs']}")
        print(f"   Completed jobs: {stats['completed_jobs']}")
        print(f"   Overdue jobs: {stats['overdue_jobs']}")
        print(f"   Completion rate: {stats['completion_rate']}%")
    else:
        print(f"❌ Failed to get job stats: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 8: Equipment Statistics
    print("\n8. Testing Equipment Statistics")
    response = client.get('/api/equipment/stats/', **headers)
    
    if response.status_code == 200:
        stats = response.json()
        print("✅ Equipment statistics retrieved")
        print(f"   Total equipment: {stats['total_equipment']}")
        print(f"   Available equipment: {stats['available_equipment']}")
        print(f"   In use equipment: {stats['in_use_equipment']}")
        print(f"   Utilization rate: {stats['utilization_rate']}%")
    else:
        print(f"❌ Failed to get equipment stats: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 9: Create a new job
    print("\n9. Testing Job Creation")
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
    
    response = client.post('/api/jobs/', 
                          data=json.dumps(new_job_data),
                          **headers)
    
    if response.status_code == 201:
        job = response.json()
        print("✅ Job created successfully")
        print(f"   Job ID: {job['id']}")
        print(f"   Title: {job['title']}")
        print(f"   Status: {job['status_display']}")
    else:
        print(f"❌ Failed to create job: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 10: Get My Jobs
    print("\n10. Testing My Jobs")
    response = client.get('/api/jobs/my-jobs/', **headers)
    
    if response.status_code == 200:
        my_jobs = response.json()
        print(f"✅ Retrieved {len(my_jobs)} jobs for current user")
        for job in my_jobs[:2]:  # Show first 2 jobs
            print(f"   - {job['title']} ({job['status_display']})")
    else:
        print(f"❌ Failed to get my jobs: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 11: Get Available Equipment
    print("\n11. Testing Available Equipment")
    response = client.get('/api/equipment/available/', **headers)
    
    if response.status_code == 200:
        available_equipment = response.json()
        print(f"✅ Retrieved {len(available_equipment)} available equipment items")
        for eq in available_equipment[:3]:  # Show first 3
            print(f"   - {eq['name']} ({eq['serial_number']})")
    else:
        print(f"❌ Failed to get available equipment: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 12: Get Overdue Jobs
    print("\n12. Testing Overdue Jobs")
    response = client.get('/api/jobs/overdue/', **headers)
    
    if response.status_code == 200:
        overdue_jobs = response.json()
        print(f"✅ Retrieved {len(overdue_jobs)} overdue jobs")
        for job in overdue_jobs[:2]:  # Show first 2
            print(f"   - {job['title']} - {job['client_name']}")
    else:
        print(f"❌ Failed to get overdue jobs: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 13: Get User Profile
    print("\n13. Testing User Profile")
    response = client.get('/api/auth/users/profile/', **headers)
    
    if response.status_code == 200:
        profile = response.json()
        print("✅ User profile retrieved")
        print(f"   Name: {profile['full_name']}")
        print(f"   Role: {profile['role_display']}")
        print(f"   Email: {profile['email']}")
    else:
        print(f"❌ Failed to get user profile: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 14: Get User Permissions
    print("\n14. Testing User Permissions")
    response = client.get('/api/auth/users/permissions/', **headers)
    
    if response.status_code == 200:
        permissions = response.json()
        print("✅ User permissions retrieved")
        print(f"   Can create users: {permissions['can_create_users']}")
        print(f"   Can create jobs: {permissions['can_create_jobs']}")
        print(f"   Can update job progress: {permissions['can_update_job_progress']}")
    else:
        print(f"❌ Failed to get user permissions: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    # Test 15: Get Equipment Needing Maintenance
    print("\n15. Testing Equipment Needing Maintenance")
    response = client.get('/api/equipment/needing-maintenance/', **headers)
    
    if response.status_code == 200:
        maintenance_equipment = response.json()
        print(f"✅ Retrieved {len(maintenance_equipment)} equipment needing maintenance")
        for eq in maintenance_equipment[:2]:  # Show first 2
            print(f"   - {eq['name']} ({eq['serial_number']})")
    else:
        print(f"❌ Failed to get equipment needing maintenance: {response.status_code}")
        print(f"   Response: {response.content.decode()}")
    
    print("\n" + "=" * 50)
    print("🎉 API Endpoint Testing Complete!")
    print("=" * 50)
    
    # Summary
    print("\n📊 Database Summary:")
    print(f"   Users: {User.objects.count()}")
    print(f"   Jobs: {Job.objects.count()}")
    print(f"   Tasks: {JobTask.objects.count()}")
    print(f"   Equipment: {Equipment.objects.count()}")

if __name__ == "__main__":
    test_endpoints()
