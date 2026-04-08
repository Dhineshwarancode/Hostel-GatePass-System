from django.shortcuts import get_object_or_404
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from notifications.services import send_email_notification
from permissions import IsWarden

from .models import Complaint
from .serializers import ComplaintCreateSerializer, ComplaintSerializer, ComplaintStatusUpdateSerializer


def _complaint_queryset():
    return Complaint.objects.select_related('student', 'student__student_profile').order_by('-created_at')


class ComplaintListCreateView(APIView):
    def get_permissions(self):
        return [IsAuthenticated()]

    def get(self, request):
        if request.user.role not in ('STUDENT', 'WARDEN'):
            return Response({'error': 'Access denied.'}, status=status.HTTP_403_FORBIDDEN)

        complaints = _complaint_queryset()
        if request.user.role == 'STUDENT':
            complaints = complaints.filter(student=request.user)

        status_filter = request.query_params.get('status')
        if status_filter:
            complaints = complaints.filter(status=status_filter.upper())

        search = request.query_params.get('search', '').strip()
        if search:
            if request.user.role == 'WARDEN':
                complaints = complaints.filter(
                    Q(student__student_profile__full_name__icontains=search) |
                    Q(student__student_profile__room_number__icontains=search) |
                    Q(category__icontains=search) |
                    Q(title__icontains=search)
                )
            else:
                complaints = complaints.filter(
                    Q(title__icontains=search) |
                    Q(category__icontains=search)
                )

        serializer = ComplaintSerializer(complaints.order_by('-created_at'), many=True)
        return Response(serializer.data)

    def post(self, request):
        if request.user.role != 'STUDENT':
            return Response({'error': 'Only students can register complaints.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ComplaintCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        complaint = serializer.save(student=request.user)
        return Response(
            ComplaintSerializer(complaint).data,
            status=status.HTTP_201_CREATED,
        )


class ComplaintDetailView(APIView):
    def get_permissions(self):
        permissions = [IsAuthenticated()]
        if self.request.method == 'PATCH':
            permissions.append(IsWarden())
        return permissions

    def get_object(self, request, pk):
        complaint = get_object_or_404(_complaint_queryset(), pk=pk)
        if request.user.role == 'WARDEN':
            return complaint
        if request.user.role == 'STUDENT' and complaint.student_id == request.user.id:
            return complaint
        return None

    def get(self, request, pk):
        complaint = self.get_object(request, pk)
        if complaint is None:
            return Response({'error': 'Complaint not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ComplaintSerializer(complaint).data)

    def patch(self, request, pk):
        complaint = get_object_or_404(_complaint_queryset(), pk=pk)

        invalid_fields = set(request.data.keys()) - {'status'}
        if invalid_fields:
            return Response(
                {'error': 'Wardens can only update complaint status.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ComplaintStatusUpdateSerializer(complaint, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        previous_status = complaint.status
        complaint = serializer.save()

        notifications = None
        if previous_status != complaint.status:
            notifications = _send_status_change_email(complaint)

        return Response({
            'message': 'Complaint status updated successfully.',
            'complaint': ComplaintSerializer(complaint).data,
            'notifications': notifications,
        })


def _send_status_change_email(complaint):
    try:
        name = complaint.student.student_profile.full_name
    except Exception:
        name = complaint.student.username

    subject = f"Complaint Update - {complaint.title}"
    message = (
        f"Hello {name},\n\n"
        f"Your hostel complaint has been updated.\n\n"
        f"Category: {complaint.get_category_display()}\n"
        f"Title: {complaint.title}\n"
        f"New Status: {complaint.get_status_display()}\n\n"
        f"If you need more help, please contact the hostel office.\n\n"
        f"Hostel Management"
    )
    return {'email': send_email_notification(complaint.student.email, subject, message)}
