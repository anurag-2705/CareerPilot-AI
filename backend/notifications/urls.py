from django.urls import include, path
from .views import whatsapp_webhook

urlpatterns = [
    path(
        'whatsapp/webhook/',
        whatsapp_webhook,
        name='whatsapp-webhook'
    ),
]