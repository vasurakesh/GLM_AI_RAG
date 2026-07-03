# audit/models.py
from django.db import models
from core.models import BaseModel
from django.conf import settings

class AuditLog(BaseModel):
    """Immutable log of system and user actions."""
    class Action(models.TextChoices):
        UPLOAD = 'upload', 'File Upload'
        DELETE = 'delete', 'File Delete'
        SEARCH = 'search', 'Vector Search'
        CHAT = 'chat', 'AI Chat'
        LOGIN = 'login', 'User Login'
        SETTINGS_CHANGE = 'settings_change', 'Settings Modified'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=30, choices=Action.choices, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    details = models.JSONField(default=dict, help_text="Stores context like file names, search queries, etc.")
    
    # Override to ensure audit logs are NEVER soft-deleted
    def soft_delete(self):
        pass 

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"

    def __str__(self):
        return f"{self.user} - {self.action} at {self.created_at}"