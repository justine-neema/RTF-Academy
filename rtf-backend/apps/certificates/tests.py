import re

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.certificates.models import Certificate
from apps.certificates.utils import generate_certificate
from apps.courses.models import Course
from apps.users.models import UserProfile


class CertificateTests(APITestCase):
    def setUp(self):
        self.student = UserProfile.objects.create_user(
            email='student@example.com', full_name='Student One', password='testpass123'
        )
        self.other = UserProfile.objects.create_user(
            email='other@example.com', full_name='Student Two', password='testpass123'
        )
        self.course = Course.objects.create(title='Test Course', is_published=True)

    def test_generation_is_idempotent_and_code_format_is_valid(self):
        first, created = generate_certificate(self.student, self.course)
        second, created_again = generate_certificate(self.student, self.course)

        self.assertTrue(created)
        self.assertFalse(created_again)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(Certificate.objects.filter(student=self.student, course=self.course).count(), 1)
        self.assertIsInstance(first.verification_code, str)
        self.assertRegex(
            first.verification_code,
            re.compile(rf'^RTF-{self.course.created_at.year}-CERT-[A-Z0-9]{{8}}$'),
        )

    def test_download_requires_authentication_and_rejects_another_student(self):
        certificate, _ = generate_certificate(self.student, self.course)
        url = reverse('certificate-download', kwargs={'cert_id': certificate.pk})

        unauthenticated = self.client.get(url)
        self.assertIn(unauthenticated.status_code, (401, 403))

        self.client.force_authenticate(self.other)
        forbidden = self.client.get(url)
        self.assertEqual(forbidden.status_code, 404)

        self.client.force_authenticate(self.student)
        pending = self.client.get(url)
        self.assertEqual(pending.status_code, 503)

    def test_public_verification_accepts_valid_code(self):
        certificate, _ = generate_certificate(self.student, self.course)
        url = reverse('certificate-verify', kwargs={'code': certificate.verification_code})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['valid'])
        self.assertEqual(response.data['student_name'], self.student.full_name)
        self.assertEqual(response.data['course_title'], self.course.title)
        self.assertEqual(response.data['verification_code'], certificate.verification_code)

    def test_public_verification_rejects_invalid_code(self):
        response = self.client.get(
            reverse('certificate-verify', kwargs={'code': 'RTF-INVALID-CODE'})
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.data['valid'])
