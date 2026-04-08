from rest_framework.test import APITestCase

from accounts.models import User
from complaints.models import Complaint
from students.models import StudentProfile


class ComplaintAPITests(APITestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='student1',
            email='student1@test.com',
            password='pass12345',
            role='STUDENT',
        )
        self.other_student = User.objects.create_user(
            username='student2',
            email='student2@test.com',
            password='pass12345',
            role='STUDENT',
        )
        self.warden = User.objects.create_user(
            username='warden1',
            email='warden@test.com',
            password='pass12345',
            role='WARDEN',
        )
        StudentProfile.objects.create(
            user=self.student,
            full_name='Alice Student',
            phone='9999999999',
            department='CSE',
            year=2,
            parent_contact='8888888888',
            room_number='A-101',
            hostel_block='A',
        )
        StudentProfile.objects.create(
            user=self.other_student,
            full_name='Bob Student',
            phone='9999999998',
            department='ECE',
            year=3,
            parent_contact='8888888887',
            room_number='B-202',
            hostel_block='B',
        )
        self.own_complaint = Complaint.objects.create(
            student=self.student,
            category='MAINTENANCE',
            title='Fan not working',
            description='Ceiling fan stops every few minutes.',
        )
        self.other_complaint = Complaint.objects.create(
            student=self.other_student,
            category='INTERNET',
            title='Wi-Fi issue',
            description='No internet in room.',
        )

    def test_student_only_sees_own_complaints(self):
        self.client.force_authenticate(self.student)
        response = self.client.get('/api/complaints/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.own_complaint.id)

    def test_warden_sees_all_complaints(self):
        self.client.force_authenticate(self.warden)
        response = self.client.get('/api/complaints/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

    def test_student_cannot_view_other_student_complaint(self):
        self.client.force_authenticate(self.student)
        response = self.client.get(f'/api/complaints/{self.other_complaint.id}/')
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_update_status(self):
        self.client.force_authenticate(self.student)
        response = self.client.patch(
            f'/api/complaints/{self.own_complaint.id}/',
            {'status': 'RESOLVED'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

    def test_warden_can_update_only_status(self):
        self.client.force_authenticate(self.warden)
        response = self.client.patch(
            f'/api/complaints/{self.own_complaint.id}/',
            {'status': 'IN_PROGRESS'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.own_complaint.refresh_from_db()
        self.assertEqual(self.own_complaint.status, 'IN_PROGRESS')

    def test_warden_cannot_modify_complaint_content(self):
        self.client.force_authenticate(self.warden)
        response = self.client.patch(
            f'/api/complaints/{self.own_complaint.id}/',
            {'status': 'RESOLVED', 'title': 'Changed'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)

