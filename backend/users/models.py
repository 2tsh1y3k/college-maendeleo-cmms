from django.contrib.auth.models import AbstractUser, PermissionsMixin, Group
from django.db import models

class User(AbstractUser, PermissionsMixin):
    groups = models.ManyToManyField(
       Group,
       verbose_name='groups',
         blank=True,
         help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
         related_name='custom_user_groups_set', # UNIQUE RELATED NAME
         related_query_name='user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_permissions_set', # UNIQUE RELATED NAME
        related_query_name='user',
    )