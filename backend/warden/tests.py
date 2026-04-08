from datetime import date, time
from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import User
from gatepass.models import GatepassRequest
from students.models import StudentProfile


class WardenApprovalTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.warden = User.objects.create_user(
            email='warden-test@hostel.com',
            username='warden-test',
            password='warden123',
            role='WARDEN',
        )
        self.student = User.objects.create_user(
            email='student-test@hostel.com',
            username='student-test',
            password='student123',
            role='STUDENT',
        )
        StudentProfile.objects.create(
            user=self.student,
            full_name='Student Test',
            phone='9080036762',
            department='CSE',
            year=3,
            parent_contact='9876543210',
        )
        self.gatepass = GatepassRequest.objects.create(
            student=self.student,
            reason='Visit home',
            date=date.today(),
            out_time=time(9, 0),
            in_time=time(18, 0),
            emergency_contact='9876543210',
            status='PENDING',
        )
        self.client.force_authenticate(user=self.warden)

    @patch('notifications.services.send_whatsapp_notification')
    @patch('notifications.services.send_email_notification')
    def test_approve_request_returns_notification_results(self, mock_email, mock_whatsapp):
        mock_email.return_value = {'success': True, 'error': None}
        mock_whatsapp.return_value = {'success': True, 'error': None, 'sid': 'SM123'}

        response = self.client.post(f'/api/warden/approve/{self.gatepass.id}/', {}, format='json')

        self.assertEqual(response.status_code, 200)
        self.gatepass.refresh_from_db()
        self.assertEqual(self.gatepass.status, 'APPROVED')
        self.assertIn('notifications', response.data)
        self.assertTrue(response.data['notifications']['email']['success'])
        self.assertTrue(response.data['notifications']['whatsapp']['success'])

    @patch('notifications.services.send_email_notification')
    def test_reject_request_returns_notification_results(self, mock_email):
        mock_email.return_value = {'success': False, 'error': 'SMTP auth failed'}

        response = self.client.post(
            f'/api/warden/reject/{self.gatepass.id}/',
            {'remarks': 'Insufficient details'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.gatepass.refresh_from_db()
        self.assertEqual(self.gatepass.status, 'REJECTED')
        self.assertEqual(response.data['notifications']['email']['error'], 'SMTP auth failed')
