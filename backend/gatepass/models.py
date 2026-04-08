from django.db import models
from accounts.models import User
import qrcode
import json
import os
from io import BytesIO
from django.core.files import File
from django.conf import settings


class GatepassRequest(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gatepass_requests')
    reason = models.TextField()
    date = models.DateField()
    out_time = models.TimeField()
    in_time = models.TimeField()
    emergency_contact = models.CharField(max_length=15)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    remarks = models.TextField(blank=True, null=True)
    qr_code = models.ImageField(upload_to='qrcodes/', blank=True, null=True)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'gatepass_requests'
        ordering = ['-created_at']

    def __str__(self):
        return f"GP-{self.id} | {self.student.email} | {self.status}"

    def generate_qr_code(self):
        """Generate QR code image for this gatepass."""
        try:
            profile = self.student.student_profile
            student_name = profile.full_name
            department = profile.department
        except Exception:
            student_name = self.student.email
            department = "N/A"

        qr_data = {
            "gatepass_id": self.id,
            "student": student_name,
            "email": self.student.email,
            "department": department,
            "date": str(self.date),
            "out_time": str(self.out_time),
            "in_time": str(self.in_time),
            "status": "APPROVED",
        }

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(json.dumps(qr_data))
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)

        filename = f'qr_gatepass_{self.id}.png'
        self.qr_code.save(filename, File(buffer), save=False)
        return self.qr_code
