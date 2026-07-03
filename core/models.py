# core/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone

class SoftDeleteManager(models.Manager):
    """Custom manager that excludes soft-deleted records by default."""
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

class BaseModel(models.Model):
    """Abstract base model for all enterprise entities."""
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name="%(class)s_created"
    )
    modified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name="%(class)s_modified"
    )
    is_deleted = models.BooleanField(default=False, db_index=True)
    
    # Use our custom manager for normal queries
    objects = SoftDeleteManager()
    # Keep the default manager accessible for when we DO want deleted records
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def soft_delete(self):
        """Mark the record as deleted instead of removing it from DB."""
        self.is_deleted = True
        self.save()

    def restore(self):
        """Restore a soft-deleted record."""
        self.is_deleted = False
        self.save()