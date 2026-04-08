import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle


logger = logging.getLogger(__name__)

OUT_OF_SCOPE_REPLY = "Sorry, I can only help with hostel-related queries."
SERVICE_UNAVAILABLE_REPLY = "Chat service is temporarily unavailable. Please try again later."

HOSTEL_KEYWORDS = {
    'gatepass', 'gate pass', 'qr', 'scan', 'scanner', 'entry', 'exit', 'complaint',
    'hostel', 'warden', 'security', 'student', 'approval', 'approve', 'reject',
    'request', 'pass', 'rules', 'rule', 'timing', 'timings', 'curfew', 'room',
    'dashboard', 'status', 'track', 'tracking', 'pdf', 'notification', 'apply',
    'application', 'raise complaint', 'register complaint', 'qr code',
}


class ChatbotRateThrottle(UserRateThrottle):
    scope = 'chatbot'


def _is_hostel_related(message: str) -> bool:
    msg = message.lower().strip()
    return any(keyword in msg for keyword in HOSTEL_KEYWORDS)


def _role_prompt(role: str) -> str:
    normalized = (role or '').upper()
    prompts = {
        'STUDENT': (
            "The user is a student. Focus on applying for gatepasses, checking status, "
            "using QR codes, hostel timings, and registering or tracking complaints."
        ),
        'WARDEN': (
            "The user is a warden. Focus on reviewing gatepass approvals and rejections, "
            "managing student complaints, and hostel supervision workflows."
        ),
        'SECURITY': (
            "The user is security staff. Focus on QR scanning, entry and exit validation, "
            "verifying approved passes, and gate-level checks."
        ),
    }
    return prompts.get(normalized, "Focus on general hostel workflow help within this system.")


def _build_messages(message: str, role: str) -> list[dict]:
    return [
        {
            "role": "system",
            "content": (
                "You are the AI chatbot for a Smart Hostel Gatepass System. "
                "Only answer questions about hostel gatepasses, approvals, QR code usage, "
                "complaint registration and tracking, hostel rules or timings, and the roles "
                "of student, warden, and security. Keep answers concise, helpful, and practical. "
                f"If a question is outside that scope, reply exactly with: {OUT_OF_SCOPE_REPLY} "
                f"{_role_prompt(role)}"
            ),
        },
        {
            "role": "user",
            "content": message,
        },
    ]


def _call_groq_chat_api(message: str, role: str) -> str:
    api_key = getattr(settings, 'GROQ_API_KEY', '')
    model = getattr(settings, 'GROQ_MODEL', 'llama-3.3-70b-versatile')

    if not api_key:
        logger.warning("GROQ_API_KEY is missing; chatbot cannot call Groq.")
        return SERVICE_UNAVAILABLE_REPLY

    payload = json.dumps({
        "model": model,
        "messages": _build_messages(message, role),
        "temperature": 0.2,
        "max_completion_tokens": 220,
    }).encode('utf-8')

    request = urllib.request.Request(
        url='https://api.groq.com/openai/v1/chat/completions',
        data=payload,
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        },
        method='POST',
    )

    try:
        # Ignore machine-level proxy env vars for this direct API call.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(request, timeout=20) as response:
            response_data = json.loads(response.read().decode('utf-8'))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        logger.exception("Groq chatbot request failed")
        return SERVICE_UNAVAILABLE_REPLY

    try:
        reply = response_data['choices'][0]['message']['content'].strip()
    except (KeyError, IndexError, TypeError):
        logger.error("Unexpected Groq chatbot response shape: %s", response_data)
        return SERVICE_UNAVAILABLE_REPLY

    return reply or SERVICE_UNAVAILABLE_REPLY


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([ChatbotRateThrottle])
def chatbot(request):
    message = request.data.get('message', '').strip()
    role = request.data.get('role') or getattr(request.user, 'role', '')

    if not message:
        return Response({'error': 'Message is required.'}, status=400)

    if not _is_hostel_related(message):
        return Response({'reply': OUT_OF_SCOPE_REPLY, 'message': message})

    reply = _call_groq_chat_api(message, role)
    return Response({'reply': reply, 'message': message, 'role': role})
