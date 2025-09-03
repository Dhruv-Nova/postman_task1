# complaints/urls.py
from django.urls import path
from .views import ComplaintListCreateAPIView, ComplaintDetailAPIView, ComplaintResolveAPIView

urlpatterns = [
    path('complaints/', ComplaintListCreateAPIView.as_view(), name='complaint-list-create'),
    path('complaints/<int:pk>/', ComplaintDetailAPIView.as_view(), name='complaint-detail'),
    path('complaints/<int:pk>/resolve/', ComplaintResolveAPIView.as_view(), name='complaint-resolve'),
]