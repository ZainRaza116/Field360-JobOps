# JobOps - Internal Operations Management System

A comprehensive Django-based system for managing internal operations through job flows, multi-step tasks, and equipment tracking. Built with professional software engineering practices and designed for scalability.

## 🚀 Features

### Core Functionality
- **User Authentication & Role-Based Access Control**
  - JWT-based authentication with SimpleJWT
  - Three user roles: Admin, Technician, SalesAgent
  - Granular permission system

- **Job Management**
  - Complete job lifecycle management
  - Multi-step task workflows
  - Priority and scheduling system
  - Automatic overdue detection

- **Equipment Management**
  - Global equipment catalog
  - Equipment assignment to tasks
  - Maintenance tracking and scheduling
  - Status management (Available, In Use, Maintenance, Retired)

- **Technician Dashboard**
  - Daily task grouping
  - Upcoming and in-progress task views
  - Equipment requirements display
  - Progress tracking

- **Background Processing**
  - Celery-based task scheduling
  - Automatic overdue job detection
  - Equipment maintenance reminders
  - Statistics and reporting

## 🏗️ Architecture

### Technology Stack
- **Backend**: Django 5.2.6 + Django REST Framework
- **Authentication**: JWT with SimpleJWT
- **Database**: SQLite (development) / PostgreSQL (production)
- **Task Queue**: Celery + Redis
- **API**: RESTful API with comprehensive serializers

### Project Structure
```
jobops/
├── accounts/          # User management and authentication
├── jobs/             # Job and task management
├── equipment/        # Equipment catalog and maintenance
├── jobops/          # Main project configuration
└── manage.py        # Django management script
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Redis (for Celery)
- PostgreSQL (for production)

### 1. Clone and Setup
```bash
cd Field360-task
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Configuration
```bash
cp env.example .env
# Edit .env with your configuration
```

### 3. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. Start Services
```bash
# Terminal 1: Django development server
python manage.py runserver

# Terminal 2: Celery worker
celery -A jobops worker --loglevel=info

# Terminal 3: Celery beat (scheduler)
celery -A jobops beat --loglevel=info
```

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/auth/login/` - User login
- `POST /api/auth/refresh/` - Refresh JWT token
- `POST /api/auth/logout/` - User logout

### User Management
- `GET /api/auth/users/` - List users (Admin only)
- `POST /api/auth/users/` - Create user (Admin only)
- `GET /api/auth/users/{id}/` - User details
- `PUT /api/auth/users/{id}/` - Update user
- `GET /api/auth/users/profile/` - Current user profile

### Job Management
- `GET /api/jobs/` - List jobs
- `POST /api/jobs/` - Create job (Admin/SalesAgent only)
- `GET /api/jobs/{id}/` - Job details
- `PUT /api/jobs/{id}/` - Update job
- `GET /api/jobs/my-jobs/` - User's assigned jobs
- `GET /api/jobs/overdue/` - Overdue jobs
- `POST /api/jobs/{id}/update-status/` - Update job status

### Task Management
- `GET /api/jobs/tasks/` - List tasks
- `POST /api/jobs/tasks/` - Create task
- `GET /api/jobs/tasks/{id}/` - Task details
- `POST /api/jobs/tasks/{id}/update-status/` - Update task status

### Equipment Management
- `GET /api/equipment/` - List equipment
- `POST /api/equipment/` - Create equipment
- `GET /api/equipment/{id}/` - Equipment details
- `GET /api/equipment/available/` - Available equipment
- `GET /api/equipment/needing-maintenance/` - Equipment needing maintenance

### Dashboard & Statistics
- `GET /api/jobs/technician-dashboard/` - Technician dashboard
- `GET /api/jobs/stats/` - Job statistics (Admin only)
- `GET /api/equipment/stats/` - Equipment statistics

## 🔐 User Roles & Permissions

### Admin
- Full system access
- Create/edit users
- Create/edit jobs and tasks
- View all statistics
- Manage equipment

### SalesAgent
- Create jobs
- View assigned jobs
- Basic equipment viewing

### Technician
- Update assigned job progress
- View technician dashboard
- Update task status
- View assigned equipment

## 🔄 Business Rules

### Job Lifecycle
1. **Creation**: Only Admins and SalesAgents can create jobs
2. **Assignment**: Jobs must be assigned to Technicians
3. **Progress**: Only assigned Technicians can update job progress
4. **Completion**: Jobs can only be completed when all tasks are done
5. **Overdue Detection**: Automatic detection via Celery tasks

### Task Workflow
1. **Sequential Execution**: Tasks must be completed in order
2. **Equipment Assignment**: Equipment can be assigned to multiple tasks
3. **Status Tracking**: Automatic time tracking for started/completed tasks
4. **Equipment Release**: Equipment is automatically released when tasks complete

### Equipment Management
1. **Availability**: Equipment must be available and not needing maintenance
2. **Status Updates**: Automatic status updates when assigned/released
3. **Maintenance Scheduling**: Automatic reminders for maintenance due dates

## 🚀 Deployment

### Production Setup
1. **Environment Variables**: Configure production settings in `.env`
2. **Database**: Use PostgreSQL for production
3. **Static Files**: Configure static file serving
4. **Celery**: Set up Celery workers and beat scheduler
5. **Redis**: Configure Redis for Celery broker
6. **Web Server**: Use Gunicorn with Nginx

### Docker Deployment (Optional)
```bash
# Build and run with Docker Compose
docker-compose up -d
```

## 📊 Monitoring & Logging

### Logging Configuration
- File logging to `logs/django.log`
- Console logging for development
- Structured logging with timestamps

### Celery Monitoring
- Task execution monitoring
- Failed task handling
- Periodic task scheduling

## 🧪 Testing

```bash
# Run tests
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## 📈 Performance Considerations

### Database Optimization
- Proper indexing on frequently queried fields
- Select_related and prefetch_related for foreign keys
- Database connection pooling

### API Optimization
- Pagination for large datasets
- Filtering and searching capabilities
- Caching for frequently accessed data

## 🔧 Development

### Code Quality
- Type hints where appropriate
- Comprehensive docstrings
- PEP 8 compliance
- Professional error handling

### Extensibility
- Modular app structure
- Configurable business rules
- Plugin-ready architecture
- API versioning support

## 📝 License

This project is proprietary software developed for internal operations management.

## 🤝 Contributing

1. Follow the established code style
2. Write comprehensive tests
3. Update documentation
4. Submit pull requests for review

## 📞 Support

For technical support or questions, contact the development team.

---

**Built with ❤️ using Django and modern software engineering practices**
