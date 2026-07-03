from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    """
    Enterprise Custom User Model.
    We extend AbstractUser to allow adding custom fields later (e.g., department, role flags).
    """
    # Add any custom fields here in future phases (e.g., is_ai_user = models.BooleanField(default=False))
    
    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.username