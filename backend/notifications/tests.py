from django.test import SimpleTestCase

from notifications.services import normalize_phone_number


class NotificationServiceTests(SimpleTestCase):
    def test_normalize_phone_number_for_indian_mobile(self):
        self.assertEqual(normalize_phone_number('90800 36762'), '+919080036762')

    def test_normalize_phone_number_preserves_country_code(self):
        self.assertEqual(normalize_phone_number('+1 (415) 555-2671'), '+14155552671')

    def test_normalize_phone_number_rejects_empty_value(self):
        self.assertEqual(normalize_phone_number(''), '')
