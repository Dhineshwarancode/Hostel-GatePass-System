from django.db import models
from accounts.models import User


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15)
    department = models.CharField(max_length=100)
    year = models.PositiveIntegerField(default=1)
    parent_contact = models.CharField(max_length=15)
    room_number = models.CharField(max_length=20, blank=True, null=True)
    hostel_block = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'student_profiles'

    def __str__(self):
        return f"{self.full_name} - {self.department}"
