import logging

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.models import User
from gatepass.models import GatepassRequest
from gatepass.serializers import GatepassRequestSerializer
from permissions import IsWarden
from students.models import StudentProfile
from students.serializers import StudentProfileSerializer


logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([IsWarden])
def warden_dashboard(request):
    all_requests = GatepassRequest.objects.all()
    total = all_requests.count()
    approved = all_requests.filter(status='APPROVED').count()
    pending = all_requests.filter(status='PENDING').count()
    rejected = all_requests.filter(status='REJECTED').count()
    total_students = User.objects.filter(role='STUDENT').count()

    recent = all_requests.order_by('-created_at')[:10]
    recent_data = GatepassRequestSerializer(recent, many=True, context={'request': request}).data

    return Response({
        'stats': {
            'total_requests': total,
            'approved': approved,
            'pending': pending,
            'rejected': rejected,
            'total_students': total_students,
        },
        'recent_requests': recent_data,
    })


@api_view(['GET'])
@permission_classes([IsWarden])
def all_requests(request):
    status_filter = request.query_params.get('status', None)
    qs = GatepassRequest.objects.all().order_by('-created_at')
    if status_filter:
        qs = qs.filter(status=status_filter.upper())
    serializer = GatepassRequestSerializer(qs, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsWarden])
def request_detail(request, pk):
    gatepass = get_object_or_404(GatepassRequest, pk=pk)
    serializer = GatepassRequestSerializer(gatepass, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsWarden])
def student_detail(request, pk):
    student = get_object_or_404(User, pk=pk, role='STUDENT')
    try:
        profile = student.student_profile
        profile_data = StudentProfileSerializer(profile).data
    except StudentProfile.DoesNotExist:
        profile_data = {}

    gatepass_qs = GatepassRequest.objects.filter(student=student)
    gatepasses = GatepassRequestSerializer(gatepass_qs, many=True, context={'request': request}).data

    return Response({
        'profile': profile_data,
        'gatepasses': gatepasses,
        'stats': {
            'total': gatepass_qs.count(),
            'approved': gatepass_qs.filter(status='APPROVED').count(),
            'pending': gatepass_qs.filter(status='PENDING').count(),
            'rejected': gatepass_qs.filter(status='REJECTED').count(),
        }
    })


@api_view(['POST'])
@permission_classes([IsWarden])
def approve_request(request, pk):
    gatepass = get_object_or_404(GatepassRequest, pk=pk)
    if gatepass.status != 'PENDING':
        return Response({'error': f'Cannot approve a {gatepass.status} request.'}, status=400)

    gatepass.status = 'APPROVED'
    gatepass.remarks = request.data.get('remarks', '')
    gatepass.generate_qr_code()
    gatepass.save()

    notifications = _send_approval_notifications(gatepass, request)

    serializer = GatepassRequestSerializer(gatepass, context={'request': request})
    return Response({
        'message': 'Gatepass approved successfully.',
        'gatepass': serializer.data,
        'notifications': notifications,
    })


@api_view(['POST'])
@permission_classes([IsWarden])
def reject_request(request, pk):
    gatepass = get_object_or_404(GatepassRequest, pk=pk)
    if gatepass.status != 'PENDING':
        return Response({'error': f'Cannot reject a {gatepass.status} request.'}, status=400)

    remarks = request.data.get('remarks', 'Request rejected by warden.')
    gatepass.status = 'REJECTED'
    gatepass.remarks = remarks
    gatepass.save()

    notifications = _send_rejection_notifications(gatepass)

    serializer = GatepassRequestSerializer(gatepass, context={'request': request})
    return Response({
        'message': 'Gatepass rejected.',
        'gatepass': serializer.data,
        'notifications': notifications,
    })


def _send_approval_notifications(gatepass, request):
    from gatepass.pdf_utils import build_gatepass_pdf_bytes
    from notifications.services import send_email_notification, send_whatsapp_notification

    try:
        profile = gatepass.student.student_profile
        name = profile.full_name
        phone = profile.phone
    except Exception:
        name = gatepass.student.username
        phone = None

    qr_url = ''
    if gatepass.qr_code:
        qr_url = request.build_absolute_uri(gatepass.qr_code.url)
    destination = getattr(gatepass, 'destination', None) or 'N/A'
    email_attachments = []
    if gatepass.qr_code and getattr(gatepass.qr_code, 'path', None):
        try:
            with open(gatepass.qr_code.path, 'rb') as f:
                img_data = f.read()
            email_attachments.append({
                'filename': f'qr_gatepass_{gatepass.id}.png',
                'content': img_data,
                'mimetype': 'image/png'
            })
        except Exception as e:
            logger.error(f"Failed to attach QR code: {e}")
    pdf_bytes = build_gatepass_pdf_bytes(gatepass)
    if pdf_bytes:
        email_attachments.append({
            'filename': f'gatepass_{gatepass.id}.pdf',
            'content': pdf_bytes,
            'mimetype': 'application/pdf',
        })

    email_subject = f"Gatepass Approved - GP-{gatepass.id:04d}"
    email_body = (
        f"Hello {name},\n\n"
        f"Your Gatepass Request has been APPROVED.\n\n"
        f"Date: {gatepass.date}\n"
        f"Out Time: {gatepass.out_time}\n"
        f"In Time: {gatepass.in_time}\n"
        f"Destination: {destination}\n"
        f"Reason: {gatepass.reason}\n\n"
        f"Your QR image and gatepass PDF are attached with this email. Please show the QR code at the hostel gate during exit and entry.\n\n"
        f"Important Instructions:\n"
        f"- Carry your ID card along with this QR code\n"
        f"- Follow the approved timings strictly\n"
        f"- Late entry may lead to disciplinary action\n\n"
        f"If you have any questions, please contact the warden.\n\n"
        f"Thank you,\n"
        f"Hostel Management"
    )
    email_result = send_email_notification(
        gatepass.student.email,
        email_subject,
        email_body,
        attachments=email_attachments,
    )

    whatsapp_result = {'success': False, 'error': 'No phone number found for student.'}
    if phone:
        wa_msg = (
            f"Hello {name},\n\n"
            f"Your Gatepass Request has been *APPROVED*.\n\n"
            f"Date: {gatepass.date}\n"
            f"Out Time: {gatepass.out_time}\n"
            f"In Time: {gatepass.in_time}\n"
            f"Destination: {destination}\n"
            f"Reason: {gatepass.reason}\n\n"
            f"Please show your QR code at the hostel gate during exit and entry.\n\n"
            f"Important Instructions:\n"
            f"- Carry your ID card along with this QR code\n"
            f"- Follow the approved timings strictly\n"
            f"- Late entry may lead to disciplinary action\n\n"
            f"If you have any questions, please contact the warden.\n\n"
            f"Thank you,\n"
            f"Hostel Management"
        )
        if qr_url:
            wa_msg = f"{wa_msg}\n\nQR Code: {qr_url}"
        whatsapp_result = send_whatsapp_notification(phone, wa_msg, media_url=qr_url if qr_url else None)

    if not email_result['success'] or not whatsapp_result['success']:
        logger.warning(
            "Notification issues for gatepass %s: email=%s whatsapp=%s",
            gatepass.id,
            email_result,
            whatsapp_result,
        )

    return {
        'email': email_result,
        'whatsapp': whatsapp_result,
    }


def _send_rejection_notifications(gatepass):
    from notifications.services import send_email_notification

    try:
        name = gatepass.student.student_profile.full_name
    except Exception:
        name = gatepass.student.username

    subject = f"Gatepass Rejected - GP-{gatepass.id:04d}"
    body = (
        f"Dear {name},\n\n"
        f"Your gatepass request (GP-{gatepass.id:04d}) has been REJECTED.\n\n"
        f"Remarks: {gatepass.remarks}\n\n"
        f"Please contact your warden for more details.\n\n"
        f"- Hostel Warden"
    )
    email_result = send_email_notification(gatepass.student.email, subject, body)
    if not email_result['success']:
        logger.warning("Rejection email failed for gatepass %s: %s", gatepass.id, email_result)
    return {'email': email_result}
