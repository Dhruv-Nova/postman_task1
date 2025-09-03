# hostel_complaint_portal/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # The URL pattern for the Django Admin site
    path('admin/', admin.site.urls),
    path('api/auth/', include('authentication.urls')),
    path('api/', include('complaints.urls')),
]