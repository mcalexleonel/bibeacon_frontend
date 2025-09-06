from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'profile'

urlpatterns = [

    # CRUD
    path('CRUD/profile-list', views.CRUD_List, name='profile-list'),

    path('CRUD/profile-create', views.CRUD_Create, name='profile-create'),
    path('CRUD/profile-review/<int:id>', views.CRUD_Review, name='profile-review'),
    path('CRUD/profile-update/<int:id>', views.CRUD_Update, name='profile-update'),
    path('CRUD/profile-delete/<int:id>', views.CRUD_Delete, name='profile-delete'),

    path('CRUD/create-user', views.CreateUser, name='create-user'),
    path('CRUD/create-profile', views.CreateProfile, name='create-profile'),
    
    path('CRUD/update-profile/<int:id>', views.UpdateProfile, name='update-profile'),
    path('CRUD/update-password/<int:id>', views.UpdatePassword, name='update-password'),
    path('CRUD/update-password/done/', TemplateView.as_view(template_name="apps/app_profile/password_change_done.html"), name='password_change_done'),

    
    # Displays
    
    path('export-csv/', views.export_csv, name='export-csv'),
    path('print-report/', views.print_report, name='print-report'),
    path('upload-users/', views.upload_users, name='upload-users'),
    path('profile-delete-all/', views.CRUD_ProfileDeleteAll, name='profile-delete-all'),


    
    path('apps/user', views.user, name='user'),
    path('apps/user-settings', views.userSettings, name='userSettings'),


]
