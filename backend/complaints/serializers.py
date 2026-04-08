from rest_framework import serializers

from .models import Complaint


class ComplaintSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    student_email = serializers.SerializerMethodField()
    room_number = serializers.SerializerMethodField()
    hostel_block = serializers.SerializerMethodField()
    category_label = serializers.SerializerMethodField()
    status_label = serializers.SerializerMethodField()
    is_unresolved = serializers.SerializerMethodField()
    is_new = serializers.SerializerMethodField()

    class Meta:
        model = Complaint
        fields = [
            'id',
            'student',
            'student_name',
            'student_email',
            'room_number',
            'hostel_block',
            'category',
            'category_label',
            'title',
            'description',
            'status',
            'status_label',
            'is_unresolved',
            'is_new',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'student',
            'student_name',
            'student_email',
            'room_number',
            'hostel_block',
            'category_label',
            'status',
            'status_label',
            'is_unresolved',
            'is_new',
            'created_at',
            'updated_at',
        ]

    def get_student_name(self, obj):
        try:
            return obj.student.student_profile.full_name
        except Exception:
            return obj.student.username

    def get_student_email(self, obj):
        return obj.student.email

    def get_room_number(self, obj):
        try:
            return obj.student.student_profile.room_number
        except Exception:
            return None

    def get_hostel_block(self, obj):
        try:
            return obj.student.student_profile.hostel_block
        except Exception:
            return None

    def get_category_label(self, obj):
        return obj.get_category_display()

    def get_status_label(self, obj):
        return obj.get_status_display()

    def get_is_unresolved(self, obj):
        return obj.status != Complaint.STATUS_RESOLVED

    def get_is_new(self, obj):
        return obj.status == Complaint.STATUS_PENDING


class ComplaintCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = ['category', 'title', 'description']


class ComplaintStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = ['status']

