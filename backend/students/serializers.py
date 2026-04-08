from rest_framework import serializers
from .models import StudentProfile
from accounts.models import User


class StudentProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = StudentProfile
        fields = [
            'id', 'email', 'username', 'full_name', 'phone',
            'department', 'year', 'parent_contact',
            'room_number', 'hostel_block', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
