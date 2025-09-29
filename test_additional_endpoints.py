#!/usr/bin/env python
"""
Test additional JobOps API endpoints
"""
import os
import sys
import django
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobops.settings')
django.setup()

from django.test import Client
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import User
from jobs.models import Job, JobTask
from equipment.models import Equipment

def test_additional_endpoints():
    """Test additional API endpoints"""
    print("🚀 Testing Additional JobOps API Endpoints")
    print("=" * 50)
    
    # Create test client
    client = Client()
    
    # Get admin user
    admin_user = User.objects.get(email='admin@jobops.com')
    
    # Generate JWT token
    refresh = RefreshToken.for_user(admin_user)
    access_token = str(refresh.access_token)
    
    # Headers for authenticated requests
    headers = {
        'HTTP_AUTHORIZATION': f'Bearer {access_token}',
        'CONTENT_TYPE': 'application/json'
    }
    
    # Test 1: Get specific job details
    print("\n1. Testing Job Detail View")
    jobs = Job.objects.all()
    if jobs.exists():
        job = jobs.first()
        response = client.get(f'/api/jobs/{job.id}/', **headers)
        if response.status_code == 200:
            job_data = response.json()
            print("✅ Job detail retrieved")
            print(f"   Job: {job_data['title']}")
            print(f"   Client: {job_data['client_name']}")
            print(f"   Status: {job_data['status_display']}")
            print(f"   Tasks: {len(job_data['tasks'])}")
        else:
            print(f"❌ Failed to get job detail: {response.status_code}")
    
    # Test 2: Get specific equipment details
    print("\n2. Testing Equipment Detail View")
    equipment = Equipment.objects.all()
    if equipment.exists():
        eq = equipment.first()
        response = client.get(f'/api/equipment/{eq.id}/', **headers)
        if response.status_code == 200:
            eq_data = response.json()
            print("✅ Equipment detail retrieved")
            print(f"   Equipment: {eq_data['name']}")
            print(f"   Serial: {eq_data['serial_number']}")
            print(f"   Status: {eq_data['status_display']}")
        else:
            print(f"❌ Failed to get equipment detail: {response.status_code}")
    
    # Test 3: Get specific task details
    print("\n3. Testing Task Detail View")
    tasks = JobTask.objects.all()
    if tasks.exists():
        task = tasks.first()
        response = client.get(f'/api/jobs/tasks/{task.id}/', **headers)
        if response.status_code == 200:
            task_data = response.json()
            print("✅ Task detail retrieved")
            print(f"   Task: {task_data['title']}")
            print(f"   Status: {task_data['status_display']}")
            print(f"   Order: {task_data['order']}")
        else:
            print(f"❌ Failed to get task detail: {response.status_code}")
    
    # Test 4: Test job filtering
    print("\n4. Testing Job Filtering")
    response = client.get('/api/jobs/?status=pending', **headers)
    if response.status_code == 200:
        jobs = response.json()
        print(f"✅ Filtered jobs by status: {len(jobs['results'])} pending jobs")
    else:
        print(f"❌ Failed to filter jobs: {response.status_code}")
    
    # Test 5: Test equipment filtering
    print("\n5. Testing Equipment Filtering")
    response = client.get('/api/equipment/?status=available', **headers)
    if response.status_code == 200:
        equipment = response.json()
        print(f"✅ Filtered equipment by status: {len(equipment['results'])} available items")
    else:
        print(f"❌ Failed to filter equipment: {response.status_code}")
    
    # Test 6: Test task filtering by job
    print("\n6. Testing Task Filtering by Job")
    job_objects = Job.objects.all()
    if job_objects.exists():
        job = job_objects.first()
        response = client.get(f'/api/jobs/tasks/?job={job.id}', **headers)
        if response.status_code == 200:
            tasks = response.json()
            print(f"✅ Filtered tasks by job: {len(tasks['results'])} tasks for job {job.id}")
        else:
            print(f"❌ Failed to filter tasks: {response.status_code}")
    
    # Test 7: Test search functionality
    print("\n7. Testing Search Functionality")
    response = client.get('/api/jobs/?search=Emergency', **headers)
    if response.status_code == 200:
        jobs = response.json()
        print(f"✅ Search results: {len(jobs['results'])} jobs matching 'Emergency'")
    else:
        print(f"❌ Failed to search jobs: {response.status_code}")
    
    # Test 8: Test equipment search
    print("\n8. Testing Equipment Search")
    response = client.get('/api/equipment/?search=Drill', **headers)
    if response.status_code == 200:
        equipment = response.json()
        print(f"✅ Equipment search results: {len(equipment['results'])} items matching 'Drill'")
    else:
        print(f"❌ Failed to search equipment: {response.status_code}")
    
    # Test 9: Test user search
    print("\n9. Testing User Search")
    response = client.get('/api/auth/users/?search=David', **headers)
    if response.status_code == 200:
        users = response.json()
        print(f"✅ User search results: {len(users['results'])} users matching 'David'")
    else:
        print(f"❌ Failed to search users: {response.status_code}")
    
    # Test 10: Test technician dashboard with different parameters
    print("\n10. Testing Technician Dashboard with Parameters")
    response = client.get('/api/jobs/technician-dashboard/?days=14', **headers)
    if response.status_code == 200:
        dashboard = response.json()
        print("✅ Technician dashboard with 14 days retrieved")
        print(f"   Date range: {dashboard['date_range']['start_date']} to {dashboard['date_range']['end_date']}")
        print(f"   Total tasks: {dashboard['total_tasks']}")
    else:
        print(f"❌ Failed to get dashboard with parameters: {response.status_code}")
    
    # Test 11: Test maintenance logs
    print("\n11. Testing Equipment Maintenance Logs")
    response = client.get('/api/equipment/maintenance-logs/', **headers)
    if response.status_code == 200:
        logs = response.json()
        print(f"✅ Retrieved {len(logs['results'])} maintenance logs")
    else:
        print(f"❌ Failed to get maintenance logs: {response.status_code}")
    
    # Test 12: Test job comments
    print("\n12. Testing Job Comments")
    response = client.get('/api/jobs/comments/', **headers)
    if response.status_code == 200:
        comments = response.json()
        print(f"✅ Retrieved {len(comments['results'])} job comments")
    else:
        print(f"❌ Failed to get job comments: {response.status_code}")
    
    print("\n" + "=" * 50)
    print("🎉 Additional API Endpoint Testing Complete!")
    print("=" * 50)

if __name__ == "__main__":
    test_additional_endpoints()
