from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from permissions import IsStudent
from .models import StudentProfile
from .serializers import StudentProfileSerializer
from gatepass.models import GatepassRequest


@api_view(['GET'])
@permission_classes([IsStudent])
def student_profile(request):
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        return Response({'error': 'Profile not found. Please contact admin.'}, status=404)
    serializer = StudentProfileSerializer(profile)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsStudent])
def student_dashboard(request):
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=404)

    requests = GatepassRequest.objects.filter(student=request.user)
    total = requests.count()
    approved = requests.filter(status='APPROVED').count()
    pending = requests.filter(status='PENDING').count()
    rejected = requests.filter(status='REJECTED').count()

    recent = requests.order_by('-created_at')[:5]
    recent_data = [
        {
            'id': r.id,
            'reason': r.reason,
            'date': r.date,
            'status': r.status,
            'out_time': str(r.out_time),
            'in_time': str(r.in_time),
            'created_at': r.created_at,
        }
        for r in recent
    ]

    return Response({
        'profile': StudentProfileSerializer(profile).data,
        'stats': {
            'total': total,
            'approved': approved,
            'pending': pending,
            'rejected': rejected,
        },
        'recent_requests': recent_data,
    })
