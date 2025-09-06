from django.contrib import messages
from django.conf import settings
from django.shortcuts import render, redirect
from django.utils.translation import gettext as _

from .tasks import send_email_task

from django.core.mail import send_mail
import logging

logger = logging.getLogger(__name__)


def home(request):
    return render(request, "home/pages/home.html")

def about(request):
    return render(request, "home/pages/about/about.html")

def services(request):
    return render(request, "home/pages/services/services.html")

def blog(request):
    return render(request, "home/pages/blog/blog.html")

def contact(request):
    return render(request, "home/pages/contact/contact.html")

def mail_contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        full_subject = f"{settings.DOMAIN_NAME} - {subject}"
        full_message = (
            f"From: {name} <{email}>\n\n"
            f"---------- {settings.DOMAIN_NAME} ----------\n"
            f"Contact Form Submission\n\n"
            f"***********************\n\n"
            f"{message}"
        )

        try:
            send_email_task.delay(full_subject, full_message, [settings.EMAIL_HOST_USER])
            messages.success(request, "✅ Your message has been sent successfully!")
        except Exception as e:
            logger.error(f"Error sending contact email: {e}", exc_info=True)
            messages.error(request, "❌ Error sending message. Please try again later.")

        return redirect("home:contact")

    return render(request, "home/pages/contact/contact.html")


from django.shortcuts import redirect
from django.contrib import messages
from allauth.account.models import EmailAddress
from allauth.account.views import EmailConfirmation  # ✅ Import correcto para versiones recientes

def resend_email_verification(request):
    if not request.user.is_authenticated:
        messages.error(request, "Debes iniciar sesión para reenviar el correo.")
        return redirect("account_login")

    # Verificamos si el correo ya está confirmado
    email_verified = EmailAddress.objects.filter(
        user=request.user, verified=True
    ).exists()

    if email_verified:
        messages.info(request, "Tu correo ya está verificado.")
    else:
        try:
            EmailConfirmation(request, request.user)
            messages.success(request, "Hemos enviado un nuevo correo de verificación.")
        except Exception as e:
            messages.error(request, f"Ocurrió un error: {str(e)}")

    return redirect("account_email")  # Puedes cambiar esta URL si usas otra vista