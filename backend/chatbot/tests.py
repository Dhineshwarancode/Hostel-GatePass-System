from unittest.mock import MagicMock, patch

from rest_framework.test import APITestCase

from accounts.models import User


class ChatbotAPITests(APITestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='chatstudent',
            email='chatstudent@test.com',
            password='pass12345',
            role='STUDENT',
        )

    def test_requires_authentication(self):
        response = self.client.post('/api/chatbot/', {'message': 'How to apply gatepass?'}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_out_of_scope_message_is_rejected(self):
        self.client.force_authenticate(self.student)
        response = self.client.post('/api/chatbot/', {'message': 'Who won the football match?'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['reply'], 'Sorry, I can only help with hostel-related queries.')

    @patch('chatbot.views.urllib.request.urlopen')
    @patch('chatbot.views.settings.GROQ_API_KEY', 'test-key')
    def test_hostel_query_calls_groq(self, mock_urlopen):
        self.client.force_authenticate(self.student)

        mock_response = MagicMock()
        mock_response.read.return_value = (
            b'{"choices":[{"message":{"content":"Apply from the student dashboard and wait for warden approval."}}]}'
        )
        mock_urlopen.return_value.__enter__.return_value = mock_response

        response = self.client.post(
            '/api/chatbot/',
            {'message': 'How do I apply gatepass?', 'role': 'student'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('Apply from the student dashboard', response.data['reply'])
