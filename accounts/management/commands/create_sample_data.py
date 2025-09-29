from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta
from accounts.models import User, UserProfile
from equipment.models import Equipment
from jobs.models import Job, JobTask


class Command(BaseCommand):
    help = 'Create sample data for testing and development'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset existing data before creating sample data',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Resetting existing data...')
            JobTask.objects.all().delete()
            Job.objects.all().delete()
            Equipment.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

        self.stdout.write('Creating sample users...')
        self.create_users()
        
        self.stdout.write('Creating sample equipment...')
        self.create_equipment()
        
        self.stdout.write('Creating sample jobs...')
        self.create_jobs()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created sample data!')
        )

    def create_users(self):
        """Create sample users with different roles."""
        
        # Create Admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@jobops.com',
                'first_name': 'System',
                'last_name': 'Administrator',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            UserProfile.objects.create(
                user=admin_user,
                employee_id='EMP001',
                department='IT',
                hire_date=timezone.now().date() - timedelta(days=365)
            )

        # Create Sales Agent
        sales_user, created = User.objects.get_or_create(
            username='sales1',
            defaults={
                'email': 'sales@jobops.com',
                'first_name': 'John',
                'last_name': 'Sales',
                'role': 'sales_agent',
            }
        )
        if created:
            sales_user.set_password('sales123')
            sales_user.save()
            UserProfile.objects.create(
                user=sales_user,
                employee_id='EMP002',
                department='Sales',
                hire_date=timezone.now().date() - timedelta(days=180)
            )

        # Create Technicians
        technicians_data = [
            {
                'username': 'tech1',
                'email': 'tech1@jobops.com',
                'first_name': 'Mike',
                'last_name': 'Technician',
                'employee_id': 'EMP003',
            },
            {
                'username': 'tech2',
                'email': 'tech2@jobops.com',
                'first_name': 'Sarah',
                'last_name': 'Engineer',
                'employee_id': 'EMP004',
            },
            {
                'username': 'tech3',
                'email': 'tech3@jobops.com',
                'first_name': 'David',
                'last_name': 'Specialist',
                'employee_id': 'EMP005',
            }
        ]

        for tech_data in technicians_data:
            user, created = User.objects.get_or_create(
                username=tech_data['username'],
                defaults={
                    'email': tech_data['email'],
                    'first_name': tech_data['first_name'],
                    'last_name': tech_data['last_name'],
                    'role': 'technician',
                }
            )
            if created:
                user.set_password('tech123')
                user.save()
                UserProfile.objects.create(
                    user=user,
                    employee_id=tech_data['employee_id'],
                    department='Operations',
                    hire_date=timezone.now().date() - timedelta(days=90)
                )

    def create_equipment(self):
        """Create sample equipment."""
        
        equipment_data = [
            {
                'name': 'Drill Machine Pro',
                'type': 'tool',
                'serial_number': 'DRILL001',
                'model_number': 'DM-PRO-2024',
                'manufacturer': 'TechTools Inc',
                'description': 'Professional grade drill machine for heavy-duty work',
                'status': 'available',
                'location': 'Tool Shed A',
            },
            {
                'name': 'Safety Helmet',
                'type': 'safety_equipment',
                'serial_number': 'HELMET001',
                'model_number': 'SH-2024',
                'manufacturer': 'SafeGear',
                'description': 'Industrial safety helmet with LED light',
                'status': 'available',
                'location': 'Safety Storage',
            },
            {
                'name': 'Multimeter Digital',
                'type': 'testing_equipment',
                'serial_number': 'MULTI001',
                'model_number': 'MM-DIG-2024',
                'manufacturer': 'ElectroTest',
                'description': 'Digital multimeter for electrical testing',
                'status': 'available',
                'location': 'Electronics Lab',
            },
            {
                'name': 'Service Van',
                'type': 'vehicle',
                'serial_number': 'VAN001',
                'model_number': 'SV-2024',
                'manufacturer': 'AutoCorp',
                'description': 'Service van equipped with tools and equipment',
                'status': 'available',
                'location': 'Vehicle Pool',
            },
            {
                'name': 'Wireless Radio',
                'type': 'communication',
                'serial_number': 'RADIO001',
                'model_number': 'WR-2024',
                'manufacturer': 'CommTech',
                'description': 'Long-range wireless communication device',
                'status': 'in_use',
                'location': 'Field Operations',
            },
            {
                'name': 'Pressure Gauge',
                'type': 'testing_equipment',
                'serial_number': 'GAUGE001',
                'model_number': 'PG-2024',
                'manufacturer': 'PressureTech',
                'description': 'High-precision pressure measurement device',
                'status': 'maintenance',
                'location': 'Maintenance Bay',
                'next_maintenance_date': timezone.now().date() + timedelta(days=7),
            }
        ]

        admin_user = User.objects.get(username='admin')
        
        for eq_data in equipment_data:
            Equipment.objects.get_or_create(
                serial_number=eq_data['serial_number'],
                defaults={
                    **eq_data,
                    'created_by': admin_user,
                    'purchase_date': timezone.now().date() - timedelta(days=30),
                    'warranty_expiry': timezone.now().date() + timedelta(days=365),
                }
            )

    def create_jobs(self):
        """Create sample jobs with tasks."""
        
        sales_user = User.objects.get(username='sales1')
        tech1 = User.objects.get(username='tech1')
        tech2 = User.objects.get(username='tech2')
        
        jobs_data = [
            {
                'title': 'Office Network Installation',
                'description': 'Install and configure network infrastructure for new office building',
                'client_name': 'ABC Corporation',
                'client_contact': 'John Smith - 555-0123',
                'client_address': '123 Business Ave, City, State 12345',
                'assigned_to': tech1,
                'priority': 'high',
                'scheduled_date': timezone.now() + timedelta(days=1),
                'estimated_duration': timedelta(hours=8),
                'tasks': [
                    {
                        'title': 'Site Survey',
                        'description': 'Conduct site survey and plan network layout',
                        'order': 1,
                        'estimated_duration': timedelta(hours=2),
                    },
                    {
                        'title': 'Cable Installation',
                        'description': 'Install network cables and infrastructure',
                        'order': 2,
                        'estimated_duration': timedelta(hours=4),
                    },
                    {
                        'title': 'Equipment Setup',
                        'description': 'Install and configure network equipment',
                        'order': 3,
                        'estimated_duration': timedelta(hours=2),
                    }
                ]
            },
            {
                'title': 'Equipment Maintenance Check',
                'description': 'Routine maintenance check for client equipment',
                'client_name': 'XYZ Manufacturing',
                'client_contact': 'Jane Doe - 555-0456',
                'client_address': '456 Industrial Blvd, City, State 12345',
                'assigned_to': tech2,
                'priority': 'medium',
                'scheduled_date': timezone.now() + timedelta(days=2),
                'estimated_duration': timedelta(hours=6),
                'tasks': [
                    {
                        'title': 'Equipment Inspection',
                        'description': 'Inspect all equipment for wear and damage',
                        'order': 1,
                        'estimated_duration': timedelta(hours=3),
                    },
                    {
                        'title': 'Maintenance Report',
                        'description': 'Generate maintenance report and recommendations',
                        'order': 2,
                        'estimated_duration': timedelta(hours=1),
                    },
                    {
                        'title': 'Client Consultation',
                        'description': 'Discuss findings with client and schedule repairs',
                        'order': 3,
                        'estimated_duration': timedelta(hours=2),
                    }
                ]
            },
            {
                'title': 'Emergency Repair Service',
                'description': 'Urgent repair for critical system failure',
                'client_name': 'Emergency Services Inc',
                'client_contact': 'Bob Wilson - 555-0789',
                'client_address': '789 Emergency St, City, State 12345',
                'assigned_to': tech1,
                'priority': 'urgent',
                'scheduled_date': timezone.now() + timedelta(hours=1),  # Future date
                'estimated_duration': timedelta(hours=4),
                'status': 'in_progress',
                'tasks': [
                    {
                        'title': 'Initial Assessment',
                        'description': 'Assess the extent of the system failure',
                        'order': 1,
                        'estimated_duration': timedelta(hours=1),
                        'status': 'completed',
                        'started_at': timezone.now() - timedelta(hours=1),
                        'completed_at': timezone.now() - timedelta(minutes=30),
                    },
                    {
                        'title': 'System Repair',
                        'description': 'Perform necessary repairs to restore functionality',
                        'order': 2,
                        'estimated_duration': timedelta(hours=2),
                        'status': 'in_progress',
                        'started_at': timezone.now() - timedelta(minutes=30),
                    },
                    {
                        'title': 'Testing & Validation',
                        'description': 'Test system functionality and validate repairs',
                        'order': 3,
                        'estimated_duration': timedelta(hours=1),
                    }
                ]
            }
        ]

        for job_data in jobs_data:
            tasks_data = job_data.pop('tasks')
            
            job, created = Job.objects.get_or_create(
                title=job_data['title'],
                client_name=job_data['client_name'],
                defaults={
                    **job_data,
                    'created_by': sales_user,
                }
            )
            
            if created:
                # Create tasks for the job
                for task_data in tasks_data:
                    JobTask.objects.create(
                        job=job,
                        **task_data
                    )
                
                # Assign equipment to some tasks
                if job.title == 'Office Network Installation':
                    drill = Equipment.objects.get(serial_number='DRILL001')
                    helmet = Equipment.objects.get(serial_number='HELMET001')
                    
                    cable_task = job.tasks.get(title='Cable Installation')
                    cable_task.required_equipment.add(drill, helmet)
                    
                elif job.title == 'Equipment Maintenance Check':
                    multimeter = Equipment.objects.get(serial_number='MULTI001')
                    gauge = Equipment.objects.get(serial_number='GAUGE001')
                    
                    inspection_task = job.tasks.get(title='Equipment Inspection')
                    inspection_task.required_equipment.add(multimeter, gauge)
