import json
from datetime import datetime, date, time as dtime
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from permissions import IsSecurity
from gatepass.models import GatepassRequest
from gatepass.serializers import GatepassRequestSerializer
from .models import EntryExitLog


@api_view(['POST'])
@permission_classes([IsSecurity])
def scan_qr(request):
    """
    Accepts raw QR JSON string or parsed dict.
    Returns VALID / INVALID / EXPIRED.
    """
    raw = request.data.get('qr_data') or request.data.get('data', '')
    gatepass_id = request.data.get('gatepass_id')

    # Try to parse gatepass_id from raw QR data
    if not gatepass_id and raw:
        try:
            if isinstance(raw, str):
                parsed = json.loads(raw)
            else:
                parsed = raw
            gatepass_id = parsed.get('gatepass_id')
        except (json.JSONDecodeError, AttributeError):
            return Response({'result': 'INVALID', 'message': 'Invalid QR code format.'}, status=400)

    if not gatepass_id:
        return Response({'result': 'INVALID', 'message': 'No gatepass ID found in QR data.'}, status=400)

    try:
        gatepass = GatepassRequest.objects.get(pk=gatepass_id)
    except GatepassRequest.DoesNotExist:
        return Response({'result': 'INVALID', 'message': 'Gatepass not found.'}, status=404)

    # ── Validation logic ──────────────────────────────────────────────────────
    if gatepass.status != 'APPROVED':
        log = EntryExitLog.objects.create(
            gatepass=gatepass, verified_by=request.user, scan_result='INVALID',
            notes=f'Status is {gatepass.status}'
        )
        return Response({
            'result': 'INVALID',
            'message': f'Gatepass is not approved (status: {gatepass.status}).',
            'gatepass': GatepassRequestSerializer(gatepass, context={'request': request}).data
        })

    if gatepass.is_used:
        log = EntryExitLog.objects.create(
            gatepass=gatepass, verified_by=request.user, scan_result='INVALID',
            notes='Already used'
        )
        return Response({
            'result': 'INVALID',
            'message': 'This gatepass has already been used.',
            'gatepass': GatepassRequestSerializer(gatepass, context={'request': request}).data
        })

    today = date.today()
    now = timezone.now()
    now_time = now.time()

    if gatepass.date != today:
        result = 'EXPIRED' if gatepass.date < today else 'INVALID'
        log = EntryExitLog.objects.create(
            gatepass=gatepass, verified_by=request.user, scan_result=result,
            notes=f'Date mismatch: gatepass date {gatepass.date}, today {today}'
        )
        return Response({
            'result': result,
            'message': f'Gatepass date ({gatepass.date}) does not match today ({today}).',
            'gatepass': GatepassRequestSerializer(gatepass, context={'request': request}).data
        })

    # Mark as used
    gatepass.is_used = True
    gatepass.save()

    log = EntryExitLog.objects.create(
        gatepass=gatepass, verified_by=request.user, scan_result='VALID',
        exit_time=now, notes='Scanned at gate'
    )

    return Response({
        'result': 'VALID',
        'message': '✅ Gatepass verified successfully. Student may proceed.',
        'gatepass': GatepassRequestSerializer(gatepass, context={'request': request}).data,
        'log_id': log.id
    })


@api_view(['GET'])
@permission_classes([IsSecurity])
def security_logs(request):
    logs = EntryExitLog.objects.select_related('gatepass', 'verified_by').order_by('-scan_time')[:100]
    data = [
        {
            'id': log.id,
            'gatepass_id': log.gatepass_id,
            'student_email': log.gatepass.student.email,
            'student_name': _safe_name(log.gatepass.student),
            'scan_result': log.scan_result,
            'scan_time': log.scan_time,
            'verified_by': log.verified_by.email if log.verified_by else 'N/A',
            'notes': log.notes,
        }
        for log in logs
    ]
    return Response(data)


def _safe_name(user):
    try:
        return user.student_profile.full_name
    except Exception:
        return user.username
