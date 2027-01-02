import json
import hashlib
import hmac

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import WhatsAppNotification


@csrf_exempt
@require_http_methods(["GET", "POST"])
def whatsapp_webhook(request):

    # Meta webhook verification
    if request.method == "GET":

        verify_token = (
    request.GET.get("hub.verify_token")
    or request.GET.get("hub_verify_token")
)

        challenge = (
    request.GET.get("hub.challenge")
    or request.GET.get("hub_challenge")
)

        mode = (
    request.GET.get("hub.mode")
    or request.GET.get("hub_mode")
)

        if (
            mode == "subscribe"
            and verify_token == settings.WHATSAPP_VERIFY_TOKEN
            and challenge
        ):
            return HttpResponse(challenge, status=200)

        return HttpResponse("Verification failed", status=403)

    # Receive WhatsApp webhook events
    try:
        payload = json.loads(request.body)

        for entry in payload.get("entry", []):

            for change in entry.get("changes", []):

                value = change.get("value", {})

                for status_data in value.get("statuses", []):

                    message_id = status_data.get("id")
                    message_status = status_data.get("status")
                    timestamp = status_data.get("timestamp")

                    if not message_id:
                        continue

                    notification = WhatsAppNotification.objects.filter(
                        provider_message_id=message_id
                    ).first()

                    if not notification:
                        continue

                    from datetime import datetime, timezone

                    event_time = (
                        datetime.fromtimestamp(
                            int(timestamp),
                            tz=timezone.utc
                        )
                        if timestamp
                        else None
                    )

                    if message_status == "sent":
                        notification.status = "SENT"
                        notification.sent_at = event_time

                    elif message_status == "delivered":
                        notification.status = "DELIVERED"
                        notification.delivered_at = event_time

                    elif message_status == "read":
                        notification.status = "READ"
                        notification.read_at = event_time

                    elif message_status == "failed":
                        notification.status = "FAILED"
                        notification.error_message = json.dumps(
                            status_data.get("errors", [])
                        )

                    notification.save()

        return HttpResponse("EVENT_RECEIVED", status=200)

    except (ValueError, TypeError, KeyError):
        return HttpResponse("Invalid payload", status=400)