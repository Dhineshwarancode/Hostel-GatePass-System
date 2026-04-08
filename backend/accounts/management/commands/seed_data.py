"""
Management command to seed demo data.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand

from accounts.models import User
from complaints.models import Complaint
from students.models import StudentProfile


class Command(BaseCommand):
    help = 'Seed demo users, student profiles, and sample complaints'

    def handle(self, *args, **options):
        self.stdout.write('Seeding demo data...')

        if not User.objects.filter(email='admin@hostel.com').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@hostel.com',
                password='admin123',
                role='WARDEN',
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Admin created: admin@hostel.com / admin123'))

        if not User.objects.filter(email='warden@hostel.com').exists():
            User.objects.create_user(
                username='warden1',
                email='warden@hostel.com',
                password='warden123',
                role='WARDEN',
                is_staff=True,
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Warden created: warden@hostel.com / warden123'))

        if not User.objects.filter(email='security@hostel.com').exists():
            User.objects.create_user(
                username='security1',
                email='security@hostel.com',
                password='security123',
                role='SECURITY',
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Security created: security@hostel.com / security123'))

        students_data = [
            {
                'username': 'student1',
                'email': 'alice@student.com',
                'password': 'student123',
                'full_name': 'Alice Johnson',
                'phone': '9876543210',
                'department': 'Computer Science',
                'year': 2,
                'parent_contact': '9876543200',
                'room_number': 'A-101',
                'hostel_block': 'Block A',
            },
            {
                'username': 'student2',
                'email': 'bob@student.com',
                'password': 'student123',
                'full_name': 'Bob Williams',
                'phone': '9876543211',
                'department': 'Electronics',
                'year': 3,
                'parent_contact': '9876543201',
                'room_number': 'B-205',
                'hostel_block': 'Block B',
            },
            {
                'username': 'student3',
                'email': 'carol@student.com',
                'password': 'student123',
                'full_name': 'Carol Smith',
                'phone': '9876543212',
                'department': 'Mechanical',
                'year': 1,
                'parent_contact': '9876543202',
                'room_number': 'A-302',
                'hostel_block': 'Block A',
            },
        ]

        for item in students_data:
            if User.objects.filter(email=item['email']).exists():
                continue

            user = User.objects.create_user(
                username=item['username'],
                email=item['email'],
                password=item['password'],
                role='STUDENT',
            )
            StudentProfile.objects.create(
                user=user,
                full_name=item['full_name'],
                phone=item['phone'],
                department=item['department'],
                year=item['year'],
                parent_contact=item['parent_contact'],
                room_number=item['room_number'],
                hostel_block=item['hostel_block'],
            )
            self.stdout.write(
                self.style.SUCCESS(f"  [OK] Student created: {item['email']} / {item['password']}")
            )

        sample_complaints = [
            {
                'student_email': 'alice@student.com',
                'category': 'MAINTENANCE',
                'title': 'Room fan making noise',
                'description': 'The ceiling fan in my room is making a loud noise and slows down at night.',
                'status': 'PENDING',
            },
            {
                'student_email': 'bob@student.com',
                'category': 'INTERNET',
                'title': 'Wi-Fi unstable in Block B',
                'description': 'The hostel Wi-Fi disconnects repeatedly in the evening near room B-205.',
                'status': 'IN_PROGRESS',
            },
        ]

        for item in sample_complaints:
            student = User.objects.filter(email=item['student_email'], role='STUDENT').first()
            if not student or Complaint.objects.filter(student=student, title=item['title']).exists():
                continue

            Complaint.objects.create(
                student=student,
                category=item['category'],
                title=item['title'],
                description=item['description'],
                status=item['status'],
            )
            self.stdout.write(self.style.SUCCESS(f"  [OK] Complaint seeded: {item['title']}"))

        self.stdout.write(self.style.SUCCESS('\n[OK] Demo data seeded successfully.\n'))
        self.stdout.write('Login credentials:')
        self.stdout.write('  Admin/Warden : admin@hostel.com    / admin123')
        self.stdout.write('  Warden       : warden@hostel.com   / warden123')
        self.stdout.write('  Security     : security@hostel.com / security123')
        self.stdout.write('  Student      : alice@student.com   / student123')
        self.stdout.write('  Student      : bob@student.com     / student123')
        self.stdout.write('  Student      : carol@student.com   / student123')
