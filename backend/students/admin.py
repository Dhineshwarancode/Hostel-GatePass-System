from django.contrib import admin
from .models import StudentProfile

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'department', 'year', 'phone', 'room_number']
    search_fields = ['full_name', 'department', 'user__email']
    list_filter = ['department', 'year']
