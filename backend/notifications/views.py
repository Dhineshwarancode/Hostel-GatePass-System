from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .services import send_email_notification, send_whatsapp_notification


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_email(request):
    to_email = request.data.get('to_email')
    subject = request.data.get('subject', 'Notification from Smart Hostel')
    message = request.data.get('message', '')

    if not to_email:
        return Response({'error': 'to_email is required.'}, status=400)

    result = send_email_notification(to_email, subject, message)
    if result['success']:
        return Response({'message': f'Email sent successfully to {to_email}.'})
    return Response({'error': result['error'] or 'Failed to send email. Check SMTP configuration.'}, status=500)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_whatsapp(request):
    phone = request.data.get('phone')
    message = request.data.get('message', '')

    if not phone:
        return Response({'error': 'phone is required.'}, status=400)

    result = send_whatsapp_notification(phone, message)
    if result['success']:
        return Response({'message': f'WhatsApp message sent to {phone}.'})
    return Response({'error': result['error'] or 'Failed to send WhatsApp message. Check Twilio configuration.'}, status=500)
