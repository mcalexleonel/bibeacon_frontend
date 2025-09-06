from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from apps.app_profile.models import Profile
from apps.app_profile.forms import ProfileEditForm, CreateProfileForm
from django.shortcuts import render, redirect, get_object_or_404

from .forms import AuthForm, CustomPasswordChangeForm
from django.utils.text import slugify

from django.core.exceptions import PermissionDenied



import csv
from django.http import HttpResponse

import logging
from django.contrib import messages

logger = logging.getLogger(__name__)




def generate_unique_username(first_name, last_name):
    base_username = (first_name[0] + last_name).lower()
    base_username = slugify(base_username)  # just in case there's special chars
    username = base_username
    counter = 1

    while User.objects.filter(username=username).exists():
        username = f"{base_username}{counter}"
        counter += 1

    return username

def printInTermina(profiles):
    for profile in profiles:
        print("---- Profile ----")
        print(f"User: {profile.user.username}")
        print(f"Email: {profile.user.email}")
        print(f"UserStatus: {profile.user.is_active}")
        print(f"profileStatus: {profile.status}")
        print(f"Phone: {profile.phone}")
        print(f"Company: {profile.company}")
        print(f"Position: {profile.position}")
        print(f"Join Date: {profile.join}")
        print(f"Country: {profile.country}")
        print(f"City: {profile.city}")
        print(f"Image: {profile.image.url if profile.image else 'N/A'}")
        print(f"Image: {profile.image}")
        print(f"Wall: {profile.wall.url if profile.wall else 'N/A'}")
        print("")

def CreateFromMessages(from_):
    error_list = []
    for field, errors in from_.errors.items():
        for error in errors:
            error_list.append(f"{field}: {error}")

    full_error_message = "\n".join(error_list)

    return full_error_message


# CRUD

# profile list
@login_required
def CRUD_List(request):
    
    profiles = Profile.objects.select_related('user').filter(user__is_superuser=False)
    count_profiles = profiles.count()
    
    # printInTermina(profiles)
    job_titles = Profile.objects.values_list('position', flat=True).distinct()
    
    context = {'profiles':profiles,
               'job_titles': list(job_titles),
               'count_profiles':count_profiles}

    return render(request, 'apps/app_profile/profile_list.html',context)


# new profile
@login_required
def CRUD_Create(request):
    
    user_form = AuthForm()
    profile_form = CreateProfileForm()

    context = {'step_stage': 1,
            'user_form':user_form,
            'profile_form':profile_form}
    
    return render(request, 'apps/app_profile/profile_create.html',context)

# show profile by id
@login_required
def CRUD_Review(request, id):
    profile = get_object_or_404(Profile, id=id)

    profile_form = ProfileEditForm(instance=profile)
    password_form = CustomPasswordChangeForm(user=profile.user)
    
    context = {
        'profile': profile,
        'profile_form': profile_form,
        'password_form': password_form,
    }
    
    return render(request, 'apps/app_profile/profile_review.html',context)

# show profile by id
@login_required
def CRUD_Update(request, id):
    profile = get_object_or_404(Profile, id=id)

    profile_form = ProfileEditForm(instance=profile)
    password_form = CustomPasswordChangeForm(user=profile.user)

    context = {
        'profile': profile,
        'profile_form': profile_form,
        'password_form': password_form,
    }
    return render(request, 'apps/app_profile/profile_update.html',context)

# delete customer
@login_required
def CRUD_Delete(request, id):
    
    user = get_object_or_404(User, id=id)

    if not user.is_superuser:
        
        user.delete()
        print(f"user {user.get_full_name()} - ({user.username})  is removed")

    return redirect('/en/profile/CRUD/profile-list')


# insert user
@login_required
def CreateUser(request):

    profile_form = CreateProfileForm()

    if request.method == 'POST':

        user_form = AuthForm(request.POST)

        if user_form.is_valid():

            first_name = user_form.cleaned_data['first_name']
            last_name = user_form.cleaned_data['last_name']
            username = user_form.cleaned_data['username']
            email = user_form.cleaned_data['email']
            password = user_form.cleaned_data['password']

            user = User.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                password=password,
                is_active=False
            )

            # Create profile safely
            profile, created = Profile.objects.get_or_create(user=user)

            # Optional: set initial profile fields
            profile.status = 'deactivate'
            profile.save()
            
            # context = {'step_stage': 2}
            # context['user_form'] = user_form
            # context['profile_form'] = profile_form
            # context['username'] = username
            # return render(request, 'apps/app_profile/profile_create.html', context)
            
            profiles = Profile.objects.select_related('user').filter(user__is_superuser=False)
            count_profiles = profiles.count()
            context = {'profiles':profiles,'count_profiles':count_profiles}
            return render(request, 'apps/app_profile/profile_list.html',context)
        
        else:
            context = {'step_stage': 1}
            context['user_form'] = user_form
            context['profile_form'] = profile_form
            return render(request, 'apps/app_profile/profile_create.html', context)
    else:
        user_form = AuthForm()
        context = {'step_stage': 1}
        context['user_form'] = user_form
        context['profile_form'] = profile_form
        return render(request, 'apps/app_profile/profile_create.html', context)

# insert profile new to continue
@login_required
def CreateProfile(request):

    user_form = AuthForm()
    profile_form = CreateProfileForm()
    username = request.POST.get('username')
      
    if request.method == 'POST':
        
        profile_form = CreateProfileForm(request.POST, request.FILES)  

        
        print(profile_form.is_valid())

        error_list = []
        for field, errors in profile_form.errors.items():
            for error in errors:
                error_list.append(f"{field}: {error}")

        full_error_message = "\n".join(error_list)
        print("Validation errors:", full_error_message) 
        if profile_form.is_valid():
            
            profile = Profile.objects.get(user=request.user)
            
            for field, value in profile_form.cleaned_data.items():
                setattr(profile, field, value)
            profile.save()

            context = {'step_stage': 3}
            context['profile_form'] = profile_form

            return render(request, 'apps/app_profile/profile_create.html', context)

        else:

            context = {'step_stage': 2}
            context['user_form'] = user_form
            context['profile_form'] = profile_form
            context['username'] = username
            return render(request, 'apps/app_profile/profile_create.html', context)

    else:  # GET method

        context = {'step_stage': 2}
        context['user_form'] = user_form
        context['profile_form'] = profile_form
        
        return render(request, 'apps/app_profile/profile_create.html', context)

# update profile
@login_required
def UpdateProfile(request, id):
    profile = get_object_or_404(Profile, id=id)

    password_form = CustomPasswordChangeForm(user=profile.user)

    if not request.user.is_superuser:
        raise PermissionDenied

    if request.method == 'POST':
        profile_form = ProfileEditForm(request.POST, instance=profile)
        if profile_form.is_valid():
            profile_form.save()
            return redirect('profile:profile-update', id=profile.id)
        else:
            full_error_message = CreateFromMessages(profile_form)
            print("Validation errors:", full_error_message) 
            messages.error(request, full_error_message)

    # fallback: show form again if GET or invalid POST
    profile_form = ProfileEditForm(instance=profile)

    context = {
        'profile': profile,
        'profile_form': profile_form,
        'password_form': password_form,
    }

    return render(request, 'apps/app_profile/profile_update.html', context)

@login_required
def UpdatePassword(request, id):
    profile = get_object_or_404(Profile, id=id)

    profile_form = ProfileEditForm(instance=profile)

    if not request.user.is_superuser:
        raise PermissionDenied


    if request.method == 'POST':
        password_form = CustomPasswordChangeForm(user=profile.user, data=request.POST)
        if password_form.is_valid():
            print('Success: pasword changed')
            user = password_form.save()

            # 🎉 Success message
            _message = f"Password for user '{profile.user.username}' has been changed successfully."
            messages.success(request, _message)
            print(_message)

            return redirect('profile:profile-update', id=profile.id)
        else:

            full_error_message = CreateFromMessages(password_form)
            print("Validation errors:", full_error_message) 
            messages.error(request, full_error_message)


    else:
        print('error Post')

    password_form = CustomPasswordChangeForm(user=profile.user)

    context = {
        'profile': profile,
        'profile_form': profile_form,
        'password_form': password_form,
    }

    return render(request, 'apps/app_profile/profile_update.html', context)



### display

# social profile page
@login_required
def user(request):

    profile = get_object_or_404(Profile, user=request.user)
    
    return render(request, 'apps/app_profile/display_profile.html',{'profile': profile})

# social profile settings page
@login_required
def userSettings(request):
    return render(request, 'apps/app_profile/display_settings.html')

# social profile timeline page
@login_required
def timeline(request, id):
    return render(request, 'apps/app_profile/display_timeline.html')

# social profile activity page
@login_required
def activity(request, id):
    return render(request, 'apps/app_profile/display_activity.html')




@login_required
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="report.csv"'

    writer = csv.writer(response)
    writer.writerow(['ID'])  # Replace with your model fields

    for obj in User.objects.all():
        writer.writerow([obj.id])  # Adjust accordingly

    return response

@login_required
def print_report(request):
    data = User.objects.all()
    return render(request, 'apps/app_profile/profile_print.html', {'data': data})


@login_required
def upload_users(request):
    logger.info('=== upload_users view reached ===')
    print('=== upload_users view reached ===')

    if request.method == 'POST' and request.FILES.get('upload_file'):
        csv_file = request.FILES['upload_file']

        if not csv_file.name.endswith('.csv'):
            messages.error(request, 'Please upload a CSV file.')
            return redirect('profile:upload-users')

        decoded_file = csv_file.read().decode('utf-8').splitlines()
        reader = csv.DictReader(decoded_file)

        row_counter = 0
        skipped_rows = []

        for row in reader:
            row_counter += 1

            # Extract and clean required fields
            username = row.get('username', '').strip()
            email = row.get('email', '').strip()
            first_name = row.get('first_name', '').strip()
            last_name = row.get('last_name', '').strip()
            password = row.get('password', '').strip()

            # Check for missing critical fields
            if not all([username, email, first_name, last_name, password]):
                skipped_rows.append(f"Row {row_counter}: Missing required fields.")
                continue

            # Create or Update User
            user, created = User.objects.update_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'password': password  # NOTE: this sets plain text! use set_password if needed.
                }
            )

            # Check if user exists by username
            try:
                user = User.objects.get(username=username)
                user.email = email
                user.first_name = first_name
                user.last_name = last_name
                user.set_password(password)  # securely hash the password
                user.save()
                created = False
            except User.DoesNotExist:
                user = User.objects.create(
                    username=username,
                    email=email,
                    first_name=first_name,
                    last_name=last_name
                )
                user.set_password(password)  # securely hash the password
                user.save()
                created = True
                

            # Prepare profile fields
            profile_data = {
                'phone': row.get('phone', '').strip(),
                'company': row.get('company', '').strip(),
                'position': row.get('position', '').strip(),
                'country': row.get('country', '').strip(),
                'city': row.get('city', '').strip(),
                'bio': row.get('bio', '').strip(),
                'status': row.get('status', '').strip(),
            }

            # Create or Update Profile
            Profile.objects.update_or_create(
                user=user,
                defaults=profile_data
            )

        # Feedback messages
        if skipped_rows:
            for msg in skipped_rows:
                messages.warning(request, msg)

        messages.success(request, f'Upload complete. {row_counter - len(skipped_rows)} users processed successfully. {len(skipped_rows)} skipped.')

        # Reload list after upload
        profiles = Profile.objects.select_related('user').filter(user__is_superuser=False)
        count_profiles = profiles.count()
        context = {'profiles': profiles, 'count_profiles': count_profiles}
        return render(request, 'apps/app_profile/profile_list.html', context)

    # Initial GET request: show the profile list
    profiles = Profile.objects.select_related('user').filter(user__is_superuser=False)
    count_profiles = profiles.count()
    context = {'profiles': profiles, 'count_profiles': count_profiles}
    return render(request, 'apps/app_profile/profile_list.html', context)


# delete all
@login_required
def CRUD_ProfileDeleteAll(request):

    profiles = Profile.objects.select_related('user').filter(user__is_superuser=False)
    profiles.delete()
    
    User.objects.filter(is_superuser=False).delete()
    
    return redirect('/en/profile/CRUD/profile-list')

