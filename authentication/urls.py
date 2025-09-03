from django.urls import path
from .views import UserLogin, IsLogged

urlpatterns = [
    path('login/google/', UserLogin.as_view(), name='google_login'),
    path('is_logged/', IsLogged.as_view(), name='is_logged'),
]