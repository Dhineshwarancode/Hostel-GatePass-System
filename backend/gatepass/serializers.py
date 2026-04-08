from rest_framework import serializers
from .models import GatepassRequest
from django.conf import settings


class GatepassRequestSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    student_email = serializers.SerializerMethodField()
    student_department = serializers.SerializerMethodField()
    parent_phone_number = serializers.SerializerMethodField()
    qr_code_url = serializers.SerializerMethodField()

    class Meta:
        model = GatepassRequest
        fields = [
            'id', 'student', 'student_name', 'student_email', 'student_department',
            'parent_phone_number',
            'reason', 'date', 'out_time', 'in_time', 'emergency_contact',
            'status', 'remarks', 'qr_code', 'qr_code_url', 'is_used', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'student', 'status', 'qr_code', 'is_used', 'created_at', 'updated_at']

    def get_student_name(self, obj):
        try:
            return obj.student.student_profile.full_name
        except Exception:
            return obj.student.username

    def get_student_email(self, obj):
        return obj.student.email

    def get_student_department(self, obj):
        try:
            return obj.student.student_profile.department
        except Exception:
            return "N/A"

    def get_parent_phone_number(self, obj):
        try:
            return obj.student.student_profile.parent_contact
        except Exception:
            return None

    def get_qr_code_url(self, obj):
        if obj.qr_code:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.qr_code.url)
            return obj.qr_code.url
        return None


class GatepassCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = GatepassRequest
        fields = ['reason', 'date', 'out_time', 'in_time', 'emergency_contact']

    def validate(self, data):
        if data['out_time'] >= data['in_time']:
            raise serializers.ValidationError("Return time must be after departure time.")
        return data
