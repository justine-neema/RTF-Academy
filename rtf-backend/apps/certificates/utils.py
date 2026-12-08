import uuid

from django.db import IntegrityError, transaction

from apps.certificates.models import Certificate


def generate_certificate(student, course):
    """
    Generates a certificate for a student who has completed a course.
    Idempotent, returns the existing certificate if one already exists.
    """
    with transaction.atomic():
        existing = Certificate.objects.select_for_update().filter(
            student=student,
            course=course,
        ).first()
        if existing:
            return existing, False

        for _ in range(10):
            verification_code = (
                f"RTF-{course.created_at.year}-CERT-{uuid.uuid4().hex[:8].upper()}"
            )
            try:
                with transaction.atomic():
                    certificate = Certificate.objects.create(
                        student=student,
                        course=course,
                        verification_code=verification_code,
                        pdf_s3_url=None,
                    )
                return certificate, True
            except IntegrityError:
                continue

    raise IntegrityError("Could not generate a unique certificate verification code.")