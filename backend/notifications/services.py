import logging
import ipaddress
import re
from urllib.parse import urlparse

from django.conf import settings
from django.core.mail import EmailMessage, send_mail


logger = logging.getLogger(__name__)


def _is_public_http_url(url: str) -> bool:
    """Return True only for http(s) URLs with a public hostname/IP."""
    if not url:
        return False
    try:
        parsed = urlparse(url.strip())
    except Exception:
        return False

    if parsed.scheme not in {'http', 'https'}:
        return False

    host = (parsed.hostname or '').strip().lower()
    if not host:
        return False
    if host in {'localhost'}:
        return False

    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_unspecified:
            return False
    except ValueError:
        # Host is a domain name; allow it.
        pass

    return True


def send_email_notification(
    to_email: str,
    subject: str,
    message: str,
    attachments: list[dict] | None = None,
) -> dict:
    """Send an email notification and return a structured result."""
    if not to_email:
        return {'success': False, 'error': 'Missing recipient email address.'}

    try:
        if attachments:
            email = EmailMessage(
                subject=subject,
                body=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[to_email],
            )
            for attachment in attachments:
                if attachment.get('path'):
                    email.attach_file(attachment['path'])
                elif attachment.get('filename') and attachment.get('content') is not None:
                    email.attach(
                        attachment['filename'],
                        attachment['content'],
                        attachment.get('mimetype', 'application/octet-stream'),
                    )
            email.send(fail_silently=False)
        else:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                fail_silently=False,
            )
        return {'success': True, 'error': None}
    except Exception as exc:
        logger.exception("Email delivery failed for %s", to_email)
        return {'success': False, 'error': str(exc)}


def normalize_phone_number(phone: str) -> str:
    digits = re.sub(r'\D', '', phone or '')
    if not digits:
        return ''
    if (phone or '').strip().startswith('+'):
        return f'+{digits}'
    if len(digits) == 10:
        return f'+91{digits}'
    return f'+{digits}'


def send_whatsapp_notification(phone: str, message: str, media_url: str = None) -> dict:
    """Send a WhatsApp message via Twilio and return a structured result."""
    normalized_phone = normalize_phone_number(phone)
    if not normalized_phone:
        return {'success': False, 'error': 'Missing or invalid phone number.'}

    account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', '')
    auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', '')
    from_number = getattr(settings, 'TWILIO_WHATSAPP_FROM', '')

    if not account_sid or not auth_token or not from_number:
        return {'success': False, 'error': 'Twilio WhatsApp credentials are not fully configured.'}

    try:
        from twilio.http.http_client import TwilioHttpClient
        from twilio.rest import Client
    except ImportError:
        logger.exception("Twilio client import failed")
        return {'success': False, 'error': 'Twilio library is not installed.'}

    try:
        http_client = TwilioHttpClient()
        if http_client.session is not None:
            http_client.session.trust_env = False
        client = Client(account_sid, auth_token, http_client=http_client)
        kwargs = {
            'body': message,
            'from_': from_number,
            'to': f'whatsapp:{normalized_phone}',
        }
        if media_url and _is_public_http_url(media_url):
            kwargs['media_url'] = [media_url]
        elif media_url:
            logger.warning(
                "Skipping WhatsApp media attachment because URL is not publicly reachable: %s",
                media_url,
            )
        msg = client.messages.create(**kwargs)
        logger.info("WhatsApp sent to %s with SID %s", normalized_phone, msg.sid)
        return {'success': True, 'error': None, 'sid': msg.sid}
    except Exception as exc:
        logger.exception("WhatsApp delivery failed for %s", normalized_phone)
        return {'success': False, 'error': str(exc)}


def send_approval_email(to_email: str, subject: str, message: str) -> bool:
    return send_email_notification(to_email, subject, message)['success']


def send_whatsapp_message(phone: str, message: str) -> bool:
    return send_whatsapp_notification(phone, message)['success']
