from django import template
from django.utils import timezone

register = template.Library()

@register.filter
def format_message_time(value):
    """Si el mensaje es de hoy, solo mostrar la hora; si no, mostrar fecha y hora."""
    if not value:
        return ""
    now = timezone.localtime(timezone.now())
    value_local = timezone.localtime(value)

    if value_local.date() == now.date():
        return value_local.strftime("%I:%M %p")  # Ej: 09:09 AM
    else:
        return value_local.strftime("%b. %d, %Y, %I:%M %p")  # Ej: Aug. 30, 2025, 09:09 AM

@register.filter
def format_long_text(value):
    """si el texto es mayor a 35 caracteres recortarlo"""
    if not value:
        return "New Chat, start conversation"

    if len(value) > 35:
        return value[:31] + ' ...'
    else:
        return value