from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from permissions import IsStudent

from .models import GatepassRequest
from .pdf_utils import REPORTLAB_AVAILABLE, build_gatepass_pdf_bytes
from .serializers import GatepassCreateSerializer, GatepassRequestSerializer


@api_view(['POST'])
@permission_classes([IsStudent])
def create_gatepass(request):
    serializer = GatepassCreateSerializer(data=request.data)
    if serializer.is_valid():
        gatepass = serializer.save(student=request.user)
        return Response(
            GatepassRequestSerializer(gatepass, context={'request': request}).data,
            status=201,
        )
    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([IsStudent])
def my_gatepasses(request):
    gatepasses = GatepassRequest.objects.filter(student=request.user)
    serializer = GatepassRequestSerializer(gatepasses, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsStudent])
def gatepass_history(request):
    status_filter = request.query_params.get('status', None)
    qs = GatepassRequest.objects.filter(student=request.user)
    if status_filter:
        qs = qs.filter(status=status_filter.upper())
    serializer = GatepassRequestSerializer(qs, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def gatepass_detail(request, pk):
    gatepass = get_object_or_404(GatepassRequest, pk=pk)
    if request.user.role == 'STUDENT' and gatepass.student != request.user:
        return Response({'error': 'Not authorized'}, status=403)
    serializer = GatepassRequestSerializer(gatepass, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def gatepass_qrcode(request, pk):
    gatepass = get_object_or_404(GatepassRequest, pk=pk)
    if request.user.role == 'STUDENT' and gatepass.student != request.user:
        return Response({'error': 'Not authorized'}, status=403)
    if not gatepass.qr_code:
        return Response({'error': 'QR code not generated yet. Gatepass must be approved first.'}, status=404)
    serializer = GatepassRequestSerializer(gatepass, context={'request': request})
    return Response({'qr_code_url': serializer.data['qr_code_url']})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_pdf(request, pk):
    gatepass = get_object_or_404(GatepassRequest, pk=pk)
    if request.user.role == 'STUDENT' and gatepass.student != request.user:
        return Response({'error': 'Not authorized'}, status=403)

    if not REPORTLAB_AVAILABLE:
        return Response({'error': 'PDF generation not available. Install reportlab.'}, status=500)

    pdf_bytes = build_gatepass_pdf_bytes(gatepass)
    if not pdf_bytes:
        return Response({'error': 'PDF generation failed.'}, status=500)

    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="gatepass_{gatepass.id}.pdf"'
    return response
