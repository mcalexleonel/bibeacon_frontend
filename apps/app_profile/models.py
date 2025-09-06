from django.db import models
from django.contrib.auth.models import User

from .choices import *

def image_file_upload_handler():
    pass


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True, null=True)
    company = models.CharField(max_length=100, blank=True, null=True)
    position = models.CharField(max_length=100, blank=True, null=True)
    join = models.DateField(blank=True, null=True)
    image = models.ImageField(upload_to='app_profile/image', default='app_profile/image/default.jpg')
    wall = models.ImageField(upload_to='app_profile/wall', default='app_profile/wall/default.jpg')
    country = models.CharField(max_length=100, choices=COUNTRY_CHOICES, blank=True, null=True)
    city = models.CharField(max_length=100, choices=CITY_CHOICES, blank=True, null=True)
    website = models.URLField(max_length=200, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='deactivate')
    bio = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"

    @property
    def name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def email(self):
        return self.user.email
