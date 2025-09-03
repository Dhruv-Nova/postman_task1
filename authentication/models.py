from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission

class User(AbstractUser):
    is_admin = models.BooleanField(default=False)
    groups = models.ManyToManyField(Group, related_name='authentication_users')
    user_permissions = models.ManyToManyField(Permission, related_name='authentication_users_permissions')