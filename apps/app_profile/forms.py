from django import forms

from .models import Profile

from .choices import COUNTRY_CHOICES, CITY_CHOICES

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.contrib.auth.forms import PasswordChangeForm


class AuthForm(forms.ModelForm):  
    
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['first_name','last_name','username','email','password']

    def clean_username(self):
        username = self.cleaned_data['username']
        username = username.strip() 
        # Check for spaces
        if ' ' in username:
            raise ValidationError("Username cannot contain spaces.")

        # Check for only alphanumeric and hyphens using slugify
        slugified = slugify(username)
        if username != slugified:
            raise ValidationError("Username can only contain letters, numbers, hyphens, and no special characters.")

        return username
    
class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label='Old password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter old password'})
    )
    new_password1 = forms.CharField(
        label='New password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter new password'})
    )
    new_password2 = forms.CharField(
        label='Confirm new password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repeat new password'})
    )


###

class ProfileForm(forms.ModelForm):

    country = forms.ChoiceField(choices=COUNTRY_CHOICES)
    city = forms.ChoiceField(choices=[], required=False)
    status = forms.BooleanField(required=False, label='deactivate')  # Linked to user.is_active


    class Meta:
        model = Profile
        fields = ['phone', 'company', 'position', 'join', 'image', 'wall', 'country', 'city', 'status', 'bio']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)  # Capture passed user
        super().__init__(*args, **kwargs)

        # Set city choices dynamically
        if 'country' in self.data:
            country = self.data.get('country')
            self.fields['city'].choices = CITY_CHOICES.get(country, [])
        elif self.instance and getattr(self.instance, 'country', None):
            country = self.instance.country
            self.fields['city'].choices = CITY_CHOICES.get(country, [])
        else:
            self.fields['city'].choices = []  # Safe fallback

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['phone', 'company', 'position', 'image', 'wall', 'status',  'website', 'bio']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)  # Capture passed user
        super().__init__(*args, **kwargs)

        # Make sure 'city' is a defined field before trying to set choices
        if 'city' in self.fields:
            if 'country' in self.data:
                country = self.data.get('country')
                self.fields['city'].choices = CITY_CHOICES.get(country, [])
            elif self.instance and getattr(self.instance, 'country', None):
                country = self.instance.country
                self.fields['city'].choices = CITY_CHOICES.get(country, [])
            else:
                self.fields['city'].choices = []  # Fallback to empty

class CreateProfileForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['phone', 'company', 'position', 'website', 'bio']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)  # Capture passed user
        super().__init__(*args, **kwargs)





class UserProfileForm(forms.ModelForm):
    # User model fields
    username = forms.CharField()
    first_name = forms.CharField()
    last_name = forms.CharField()
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, required=False)

    # Profile model fields
    phone = forms.CharField(required=False)
    company = forms.CharField(required=False)
    position = forms.CharField(required=False)
    join = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    image = forms.ImageField(required=False)
    wall = forms.ImageField(required=False)
    country = forms.ChoiceField(choices=COUNTRY_CHOICES, required=False)
    city = forms.ChoiceField(choices=[], required=False)
    status = forms.BooleanField(required=False, label='Deactivate')
    bio = forms.CharField(widget=forms.Textarea, required=False)

    class Meta:
        model = Profile
        fields = []  # We’ll manually handle the save()

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # if 'country' in self.data:
        #     country = self.data.get('country')
        #     self.fields['city'].choices = CITY_CHOICES.get(country, [])
        # elif hasattr(self.instance, 'country'):
        #     self.fields['city'].choices = CITY_CHOICES.get(self.instance.country, [])

    def save(self, commit=True):
        user = self.user

        # Update User fields
        user.username = self.cleaned_data['username']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if self.cleaned_data['password']:
            user.set_password(self.cleaned_data['password'])
        user.is_active = not self.cleaned_data['status']
        if commit:
            user.save()

        # Update Profile fields
        profile, created = Profile.objects.get_or_create(user=user)
        for field in ['phone', 'company', 'position', 'join', 'image', 'wall', 'country', 'city', 'bio']:
            setattr(profile, field, self.cleaned_data.get(field))
        if commit:
            profile.save()

        return profile
    
class CreateProfileFormOne(forms.ModelForm):

    country = forms.ChoiceField(choices=COUNTRY_CHOICES)
    city = forms.ChoiceField(choices=[], required=False)


    class Meta:
        model = Profile
        fields = ['phone', 'company', 'position', 'website', 'bio']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)  # Capture passed user
        super().__init__(*args, **kwargs)

        # Set city choices dynamically
        if 'country' in self.data:
            country = self.data.get('country')
            self.fields['city'].choices = CITY_CHOICES.get(country, [])
        elif self.instance and self.instance.country:
            self.fields['city'].choices = CITY_CHOICES.get(self.instance.country, [])
            




