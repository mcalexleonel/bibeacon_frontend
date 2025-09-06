from django.urls import path
from . import views

app_name = 'home'

urlpatterns = [
    path('', views.home, name='home'),
    path('about', views.about, name='about'),
    path('services', views.services, name='services'),
    path('blog', views.blog, name='blog'),
    path('contact', views.contact, name='contact'),
    path('mail_contact', views.mail_contact, name='mail_contact'),
    path('resend-email', views.resend_email_verification, name='resend-email'),
]