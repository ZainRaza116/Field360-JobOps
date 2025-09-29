# JobOps API Documentation

## Overview

JobOps provides a comprehensive REST API for managing internal operations, jobs, tasks, equipment, and users. All API endpoints require JWT authentication unless otherwise specified.

## Base URL
```
http://localhost:8000/api/
```

## Authentication

### Login
```http
POST /api/auth/login/
Content-Type: application/json

{
    "email": "admin@jobops.com",
    "password": "admin123"
}
```

**Response:**
```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
        "id": 1,
        "username": "admin",
        "email": "admin@jobops.com",
        "first_name": "System",
        "last_name": "Administrator",
        "role": "admin",
        "role_display": "Admin"
    }
}
```

### Refresh Token
```http
POST /api/auth/refresh/
Content-Type: application/json

{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### Logout
```http
POST /api/auth/logout/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## User Management

### List Users (Admin Only)
```http
GET /api/auth/users/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `search` - Search by name, email, or username
- `role` - Filter by role (admin, technician, sales_agent)
- `is_active` - Filter by active status (true/false)

### Create User (Admin Only)
```http
POST /api/auth/users/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "username": "newuser",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "technician",
    "phone_number": "+1234567890",
    "password": "securepassword",
    "password_confirm": "securepassword",
    "profile": {
        "employee_id": "EMP006",
        "department": "Operations"
    }
}
```

### Get User Details
```http
GET /api/auth/users/{id}/
Authorization: Bearer <access_token>
```

### Update User
```http
PUT /api/auth/users/{id}/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "first_name": "Updated Name",
    "role": "technician",
    "is_active": true
}
```

### Get Current User Profile
```http
GET /api/auth/users/profile/
Authorization: Bearer <access_token>
```

### Change Password
```http
POST /api/auth/users/change-password/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "old_password": "oldpassword",
    "new_password": "newpassword",
    "new_password_confirm": "newpassword"
}
```

## Job Management

### List Jobs
```http
GET /api/jobs/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `search` - Search by title, client name, or description
- `status` - Filter by status (pending, in_progress, on_hold, completed, cancelled)
- `priority` - Filter by priority (low, medium, high, urgent)
- `assigned_to` - Filter by assigned technician ID
- `overdue` - Filter by overdue status (true/false)
- `start_date` - Filter by scheduled date (YYYY-MM-DD)
- `end_date` - Filter by scheduled date (YYYY-MM-DD)

### Create Job (Admin/SalesAgent Only)
```http
POST /api/jobs/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "title": "New Installation Job",
    "description": "Install new equipment at client site",
    "client_name": "ABC Corporation",
    "client_contact": "John Smith - 555-0123",
    "client_address": "123 Business Ave, City, State 12345",
    "assigned_to": 3,
    "priority": "high",
    "scheduled_date": "2024-01-15T09:00:00Z",
    "estimated_duration": "08:00:00",
    "notes": "Special requirements noted",
    "tasks": [
        {
            "title": "Site Preparation",
            "description": "Prepare site for installation",
            "order": 1,
            "estimated_duration": "02:00:00"
        },
        {
            "title": "Equipment Installation",
            "description": "Install the main equipment",
            "order": 2,
            "estimated_duration": "04:00:00"
        }
    ]
}
```

### Get Job Details
```http
GET /api/jobs/{id}/
Authorization: Bearer <access_token>
```

### Update Job
```http
PUT /api/jobs/{id}/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "title": "Updated Job Title",
    "priority": "urgent",
    "notes": "Updated notes"
}
```

### Update Job Status
```http
POST /api/jobs/{id}/update-status/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "status": "in_progress",
    "notes": "Started work on the job"
}
```

### Get My Jobs
```http
GET /api/jobs/my-jobs/
Authorization: Bearer <access_token>
```

### Get Overdue Jobs
```http
GET /api/jobs/overdue/
Authorization: Bearer <access_token>
```

## Task Management

### List Tasks
```http
GET /api/jobs/tasks/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `job` - Filter by job ID
- `status` - Filter by status (pending, in_progress, completed, on_hold, cancelled)

### Create Task
```http
POST /api/jobs/tasks/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "job": 1,
    "title": "New Task",
    "description": "Task description",
    "order": 3,
    "estimated_duration": "02:00:00",
    "equipment_ids": [1, 2]
}
```

### Get Task Details
```http
GET /api/jobs/tasks/{id}/
Authorization: Bearer <access_token>
```

### Update Task Status
```http
POST /api/jobs/tasks/{id}/update-status/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "status": "completed",
    "notes": "Task completed successfully"
}
```

## Equipment Management

### List Equipment
```http
GET /api/equipment/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `search` - Search by name, serial number, model, or manufacturer
- `type` - Filter by type (tool, vehicle, safety_equipment, testing_equipment, communication, other)
- `status` - Filter by status (available, in_use, maintenance, retired)
- `is_active` - Filter by active status (true/false)
- `available_only` - Show only available equipment (true)

### Create Equipment
```http
POST /api/equipment/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "name": "New Tool",
    "type": "tool",
    "serial_number": "TOOL001",
    "model_number": "NT-2024",
    "manufacturer": "ToolCorp",
    "description": "Professional tool for various tasks",
    "location": "Tool Shed B",
    "purchase_date": "2024-01-01",
    "warranty_expiry": "2025-01-01"
}
```

### Get Equipment Details
```http
GET /api/equipment/{id}/
Authorization: Bearer <access_token>
```

### Update Equipment
```http
PUT /api/equipment/{id}/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "status": "in_use",
    "location": "Field Site A"
}
```

### Mark Equipment In Use
```http
POST /api/equipment/{id}/mark-in-use/
Authorization: Bearer <access_token>
```

### Mark Equipment Available
```http
POST /api/equipment/{id}/mark-available/
Authorization: Bearer <access_token>
```

### Mark Equipment Maintenance
```http
POST /api/equipment/{id}/mark-maintenance/
Authorization: Bearer <access_token>
```

### Get Available Equipment
```http
GET /api/equipment/available/
Authorization: Bearer <access_token>
```

### Get Equipment Needing Maintenance
```http
GET /api/equipment/needing-maintenance/
Authorization: Bearer <access_token>
```

## Maintenance Logs

### List Maintenance Logs
```http
GET /api/equipment/maintenance-logs/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `equipment` - Filter by equipment ID
- `maintenance_type` - Filter by maintenance type
- `start_date` - Filter by date range (YYYY-MM-DD)
- `end_date` - Filter by date range (YYYY-MM-DD)

### Create Maintenance Log
```http
POST /api/equipment/maintenance-logs/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "equipment": 1,
    "maintenance_date": "2024-01-15",
    "maintenance_type": "routine",
    "description": "Routine maintenance performed",
    "cost": 150.00,
    "next_maintenance_date": "2024-04-15"
}
```

## Dashboard & Statistics

### Technician Dashboard
```http
GET /api/jobs/technician-dashboard/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `days` - Number of days to look ahead (default: 7)

**Response:**
```json
{
    "dashboard_data": [
        {
            "date": "2024-01-15",
            "tasks": [...],
            "job_count": 3,
            "completed_count": 1,
            "overdue_count": 0
        }
    ],
    "total_tasks": 5,
    "date_range": {
        "start_date": "2024-01-15",
        "end_date": "2024-01-22",
        "days": 7
    },
    "technician": {
        "id": 3,
        "name": "Mike Technician",
        "role": "Technician"
    }
}
```

### Job Statistics (Admin Only)
```http
GET /api/jobs/stats/
Authorization: Bearer <access_token>
```

### Equipment Statistics
```http
GET /api/equipment/stats/
Authorization: Bearer <access_token>
```

## Comments

### List Comments
```http
GET /api/jobs/comments/
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `job` - Filter by job ID
- `task` - Filter by task ID

### Create Comment
```http
POST /api/jobs/comments/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "job": 1,
    "content": "This is a comment about the job",
    "is_internal": true
}
```

## Error Responses

### 400 Bad Request
```json
{
    "field_name": ["Error message for this field"],
    "non_field_errors": ["General error message"]
}
```

### 401 Unauthorized
```json
{
    "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
    "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
    "detail": "Not found."
}
```

## Rate Limiting

API requests are not currently rate-limited, but this may be implemented in production.

## Pagination

List endpoints support pagination with the following parameters:
- `page` - Page number (default: 1)
- `page_size` - Items per page (default: 20, max: 100)

**Response Format:**
```json
{
    "count": 100,
    "next": "http://localhost:8000/api/jobs/?page=2",
    "previous": null,
    "results": [...]
}
```

## Webhooks

Webhooks are not currently implemented but may be added in future versions for real-time notifications.

## SDKs and Libraries

Official SDKs are not currently available, but the API follows REST conventions and can be easily integrated with any HTTP client library.

## Support

For API support or questions, contact the development team.
