from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.home.urls', namespace='home')),
    path("accounts/", include("allauth.urls")),  # URLs de allauth
]

urlpatterns += i18n_patterns(

    path("profile/", include("apps.app_profile.urls", namespace='profile')),
    path('chat/', include("apps.app_chat.urls", namespace='chat')), 

)

from django.conf import settings
from django.conf.urls.static import static


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



